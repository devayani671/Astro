"""Zodiac arithmetic, dasha and time handling against hand-worked values."""

from datetime import datetime, timedelta, timezone

import pytest

from engine import BirthDetails, compute_chart
from engine.dasha import YEAR_DAYS, current_period, vimshottari
from engine.zodiac import dasamsa_index, dignity, nakshatra, navamsa_index

BIRTH = datetime(2000, 1, 1, tzinfo=timezone.utc)


@pytest.mark.parametrize("lon,name,pada", [
    (0, "Ashwini", 1), (13.34, "Bharani", 1), (40, "Rohini", 1),
    (120, "Magha", 1), (184.08, "Chitra", 4), (359.99, "Revati", 4)])
def test_nakshatra(lon, name, pada):
    got = nakshatra(lon)
    assert (got["name"], got["pada"]) == (name, pada)


@pytest.mark.parametrize("sign,start", [
    # Movable signs start from themselves, fixed from 9th, dual from 5th.
    (0, 0), (1, 9), (2, 6), (3, 3), (4, 0), (5, 9),
    (6, 6), (7, 3), (8, 0), (9, 9), (10, 6), (11, 3)])
def test_navamsa_start(sign, start):
    assert navamsa_index(sign * 30 + 1) == start
    assert navamsa_index(sign * 30 + 29) == (start + 8) % 12


def test_dasamsa():
    assert dasamsa_index(1) == 0         # Aries, odd: from Aries
    assert dasamsa_index(31) == 9        # Taurus, even: from Capricorn
    assert dasamsa_index(59) == 6        # tenth part of Taurus


@pytest.mark.parametrize("planet,lon,expected", [
    ("Saturn", 190, "exalted"), ("Saturn", 10, "debilitated"),
    ("Sun", 130, "moolatrikona"), ("Sun", 145, "own"),
    ("Moon", 31, "exalted"), ("Moon", 40, "moolatrikona"),
    ("Mercury", 160, "exalted"), ("Mercury", 167, "moolatrikona"),
    ("Mercury", 175, "own"), ("Jupiter", 40, None), ("Rahu", 40, None)])
def test_dignity(planet, lon, expected):
    assert dignity(planet, lon) == expected


def test_dasha_full_cycle():
    periods = vimshottari(0, BIRTH)      # start of Ashwini: full Ketu dasha
    assert [p["lord"] for p in periods][:3] == ["Ketu", "Venus", "Sun"]
    assert (periods[-1]["end"] - BIRTH).days == pytest.approx(120 * YEAR_DAYS, abs=1)
    for a, b in zip(periods, periods[1:]):
        assert a["end"] == b["start"] == b["antardashas"][0]["start"]


def test_dasha_balance():
    periods = vimshottari(20, BIRTH)     # middle of Bharani: half of Venus
    assert periods[0]["lord"] == "Venus"
    assert (periods[0]["end"] - BIRTH) / timedelta(days=YEAR_DAYS) == pytest.approx(10)
    # 10 elapsed years = Ve, Su, Mo, Ma, Ra (10.5y total), so Rahu is running.
    assert current_period(periods, BIRTH) == ("Venus", "Rahu")


def birth(*when, tz="Asia/Kolkata", **kw):
    return BirthDetails(datetime(*when), 13.0827, 80.2707, tz, **kw)


def test_historical_timezones():
    assert birth(1995, 8, 15, 10, 30).moment().utcoffset() == timedelta(hours=5.5)
    assert birth(1943, 6, 1, 10, 0).moment().utcoffset() == timedelta(hours=6.5)
    assert birth(1990, 7, 1, 10, 0, tz="Europe/London").moment().utcoffset() == timedelta(hours=1)


@pytest.mark.parametrize("when,message", [
    ((2021, 3, 14, 2, 30), "never existed"), ((2021, 11, 7, 1, 30), "twice")])
def test_impossible_and_ambiguous_times(when, message):
    with pytest.raises(ValueError, match=message):
        birth(*when, tz="America/New_York").moment()


def test_chart_is_consistent_and_repeatable():
    details = birth(1995, 8, 15, 10, 30)
    chart = compute_chart(details)
    assert all(compute_chart(details) == chart for _ in range(10))
    assert chart["lagna"]["sign"] == "Libra"
    assert chart["planets"]["Saturn"]["house"] == 5    # Aquarius from Libra
    assert chart["birth_time"]["uncertain_facts"] == {}


def test_uncertain_time_is_reported():
    facts = compute_chart(birth(1995, 8, 15, 10, 30, uncertainty_minutes=60))
    assert len(facts["birth_time"]["uncertain_facts"]["lagna"]) > 1
