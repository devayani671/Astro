"""Panchangam, Sevvai dosham and yogas, against known dates and hand-worked charts."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from engine import BirthDetails, compute_chart
from engine import panchangam as pc
from engine.constants import SIGNS
from engine.yogas import sevvai_dosham, yogas
from engine.zodiac import dignity

IST = ZoneInfo("Asia/Kolkata")
CHENNAI = (13.0827, 80.2707)


# ---- panchangam ------------------------------------------------------------

@pytest.mark.parametrize("when,vara,tithi,paksha", [
    (datetime(2025, 4, 6, 12, 0), "Sunday", "Navami", "shukla"),       # Rama Navami
    (datetime(2025, 7, 10, 12, 0), "Thursday", "Purnima", "shukla"),   # Guru Purnima
    (datetime(2025, 8, 16, 8, 0), "Saturday", "Ashtami", "krishna"),   # Janmashtami
    (datetime(1995, 8, 15, 10, 30), "Tuesday", "Panchami", "krishna"),
])
def test_panchangam_matches_known_dates(when, vara, tithi, paksha):
    got = pc.at(when.replace(tzinfo=IST), *CHENNAI)
    assert (got["vara"]["name"], got["tithi"]["name"], got["tithi"]["paksha"]) == (vara, tithi, paksha)


def test_a_birth_before_sunrise_belongs_to_the_previous_weekday():
    after = pc.at(datetime(2025, 4, 6, 12, 0, tzinfo=IST), *CHENNAI)["vara"]["name"]
    before = pc.at(datetime(2025, 4, 6, 4, 0, tzinfo=IST), *CHENNAI)["vara"]["name"]
    assert (before, after) == ("Saturday", "Sunday")


@pytest.mark.parametrize("sun,moon,tithi,name", [
    (0, 12, 2, "Dwitiya"), (0, 180, 16, "Pratipada"), (0, 168, 15, "Purnima"),
    (0, 359, 30, "Amavasya"), (100, 100.5, 1, "Pratipada")])
def test_tithi_from_sun_and_moon(sun, moon, tithi, name):
    got = pc.from_longitudes(sun, moon)["tithi"]
    assert (got["number"], got["name"]) == (tithi, name)


@pytest.mark.parametrize("gap,name", [
    (0, "Kimstughna"), (6, "Bava"), (12, "Balava"), (42, "Vishti"),
    (48, "Bava"), (342, "Shakuni"), (348, "Chatushpada"), (354, "Naga")])
def test_karana_names_follow_the_cycle(gap, name):
    assert pc.from_longitudes(0, gap)["karana"]["name"] == name


def test_yoga_comes_from_the_sum_of_sun_and_moon():
    assert pc.from_longitudes(0, 0)["yoga"]["name"] == "Vishkambha"
    assert pc.from_longitudes(100, 100)["yoga"]["number"] == int(200 // (360 / 27)) + 1
    assert pc.from_longitudes(180, 179.9)["yoga"]["name"] == "Vaidhriti"


def test_every_name_has_tamil():
    for kind, names in pc.NAMES.items():
        assert all(en and ta for en, ta in names), kind


def test_uncertain_time_lists_what_could_change():
    exact = pc.with_uncertainty(datetime(1995, 8, 15, 10, 30, tzinfo=IST), *CHENNAI, 0)
    assert exact["uncertain"] == {}
    unknown = pc.with_uncertainty(datetime(1995, 8, 15, 12, 0, tzinfo=IST), *CHENNAI, 720)
    assert "tithi" in unknown["uncertain"] and "karana" in unknown["uncertain"]


# ---- charts built by hand ---------------------------------------------------

def chart(lagna, signs, uncertain=None):
    """A minimal chart: each planet sits at 15 degrees of the given sign."""
    planets = {}
    for name, sign in signs.items():
        lon = SIGNS.index(sign) * 30 + 15
        planets[name] = {"sign": sign, "longitude": lon, "dignity": dignity(name, lon),
                         "house": (SIGNS.index(sign) - SIGNS.index(lagna)) % 12 + 1}
    return {"lagna": {"sign": lagna}, "planets": planets,
            "birth_time": {"uncertain_facts": uncertain or {}}}


BASE = dict(Sun="Leo", Moon="Taurus", Mars="Gemini", Mercury="Virgo", Jupiter="Aquarius",
            Venus="Libra", Saturn="Cancer", Rahu="Aries", Ketu="Libra")


def test_sevvai_dosham_present_without_relief():
    c = chart("Aries", {**BASE, "Mars": "Libra", "Jupiter": "Cancer"})   # Mars 7th from lagna
    result = sevvai_dosham(c)["status"]
    assert result in ("present", "reduced")
    c = chart("Aries", {**BASE, "Mars": "Libra", "Jupiter": "Taurus", "Moon": "Pisces"})
    got = sevvai_dosham(c)
    assert got["status"] == "present" and got["houses"]["lagna"] == 7
    assert "lagna" in got["flagged"] and got["reliefs"] == []


def test_sevvai_dosham_absent_when_mars_is_in_other_houses():
    c = chart("Aries", {**BASE, "Mars": "Gemini", "Moon": "Gemini", "Venus": "Gemini"})
    assert sevvai_dosham(c)["status"] == "none"


def test_sevvai_dosham_is_reduced_by_own_sign_or_jupiter():
    own = chart("Aries", {**BASE, "Mars": "Scorpio", "Jupiter": "Gemini", "Moon": "Leo", "Venus": "Leo"})
    got = sevvai_dosham(own)
    assert got["status"] == "reduced" and "strong_mars" in got["reliefs"]
    looked = chart("Aries", {**BASE, "Mars": "Libra", "Jupiter": "Aquarius", "Moon": "Leo", "Venus": "Leo"})
    assert "jupiter_looks" in sevvai_dosham(looked)["reliefs"]   # Aquarius to Libra is the 9th
    together = chart("Aries", {**BASE, "Mars": "Libra", "Jupiter": "Libra", "Moon": "Leo", "Venus": "Leo"})
    assert "with_jupiter" in sevvai_dosham(together)["reliefs"]


def test_sevvai_dosham_without_birth_time_does_not_claim_absence():
    c = chart("Aries", {**BASE, "Mars": "Gemini"}, {"lagna": ["Aries", "Taurus"], "moon_sign": ["Aries", "Taurus"]})
    got = sevvai_dosham(c)
    assert got["status"] == "unclear" and got["not_checked"] == ["lagna", "moon"]


def keys(c):
    return [y["key"] for y in yogas(c)["found"]]


def test_hamsa_and_other_mahapurusha_yogas():
    c = chart("Aries", {**BASE, "Jupiter": "Cancer"})      # exalted, 4th house
    assert "hamsa" in keys(c)
    c = chart("Aries", {**BASE, "Jupiter": "Cancer", "Moon": "Leo"})
    assert "hamsa" in keys(c)
    weak = chart("Aries", {**BASE, "Jupiter": "Gemini"})   # not strong, so no yoga
    assert "hamsa" not in keys(weak)
    not_kendra = chart("Aries", {**BASE, "Saturn": "Capricorn"})   # own sign but in the 10th
    assert "sasa" in keys(not_kendra)
    assert "sasa" not in keys(chart("Aries", {**BASE, "Saturn": "Aquarius"}))   # 11th


def test_gajakesari_needs_jupiter_in_a_kendra_from_the_moon():
    assert "gajakesari" in keys(chart("Aries", {**BASE, "Moon": "Taurus", "Jupiter": "Leo"}))
    assert "gajakesari" not in keys(chart("Aries", {**BASE, "Moon": "Taurus", "Jupiter": "Cancer"}))
    debilitated = chart("Aries", {**BASE, "Moon": "Aries", "Jupiter": "Capricorn"})
    assert "gajakesari" not in keys(debilitated)


def test_budhaditya_and_chandra_mangala():
    c = chart("Aries", {**BASE, "Sun": "Virgo", "Mercury": "Virgo", "Moon": "Gemini", "Mars": "Gemini"})
    found = keys(c)
    assert "budhaditya" in found and "chandra_mangala" in found
    assert "budhaditya" not in keys(chart("Aries", BASE))


def test_yogakaraka_and_raja_yoga():
    libra = chart("Libra", BASE)           # Saturn rules the 4th and 5th for Libra
    assert any(y["key"] == "yogakaraka" and y["planet"] == "Saturn" for y in yogas(libra)["found"])
    # Cancer lagna: Mars rules the 5th and 10th.
    assert any(y["planet"] == "Mars" for y in yogas(chart("Cancer", BASE))["found"]
               if y["key"] == "yogakaraka")
    # Aries lagna: 4th lord Moon and 9th lord Jupiter together make a raja yoga.
    together = chart("Aries", {**BASE, "Moon": "Pisces", "Jupiter": "Pisces"})
    assert any(y["key"] == "raja" and set(y["planets"]) == {"Moon", "Jupiter"}
               for y in yogas(together)["found"])


def test_yogas_that_need_unknown_facts_are_skipped_not_guessed():
    c = chart("Aries", {**BASE, "Jupiter": "Cancer"},
              {"lagna": ["Aries", "Taurus"], "moon_sign": ["Aries", "Taurus"]})
    result = yogas(c)
    assert "hamsa" not in keys(c) and "hamsa" in result["not_checked"]
    assert "gajakesari" in result["not_checked"] and "budhaditya" in result["checked"]


def test_full_chart_carries_the_new_facts():
    from engine import BirthDetails
    got = compute_chart(BirthDetails(datetime(1995, 8, 15, 10, 30), *CHENNAI, "Asia/Kolkata"))
    assert got["doshas"]["sevvai"]["houses"] == {"venus": 3, "lagna": 12, "moon": 7}
    assert got["doshas"]["sevvai"]["status"] == "present"
    assert [y["key"] for y in got["yogas"]["found"]] == ["yogakaraka"]
    assert got["panchangam"]["tithi"]["name"] == "Panchami"
