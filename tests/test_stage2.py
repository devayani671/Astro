"""Panchangam, Sevvai dosham and yogas, against known dates and hand-worked charts."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from engine import BirthDetails, compute_chart
from engine import panchangam as pc
from engine.constants import SIGNS
from engine.yogas import kala_sarpa, rahu_ketu_dosham, sevvai_dosham, yogas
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


# Sevvai dosham with the exception rules (Vikatan / Astrosiva). The base for
# "present": Mars in Libra, 7th from an Aries lagna, with nothing that cancels it.
CLEAR = {**BASE, "Mars": "Libra", "Jupiter": "Taurus", "Moon": "Pisces", "Sun": "Virgo", "Venus": "Gemini"}


def test_sevvai_dosham_present_when_no_exception_applies():
    got = sevvai_dosham(chart("Aries", CLEAR))
    assert got["status"] == "present" and got["houses"]["lagna"] == 7
    assert got["flagged"] == ["lagna", "moon"] and got["cancels"] == []


def test_sevvai_dosham_absent_when_mars_is_in_other_houses():
    c = chart("Aries", {**BASE, "Mars": "Gemini", "Moon": "Gemini", "Venus": "Gemini"})
    assert sevvai_dosham(c)["status"] == "none"


@pytest.mark.parametrize("change,lagna,reason", [
    ({"Mars": "Scorpio"}, "Aries", "mars_sign"),             # own sign, 8th house
    ({"Jupiter": "Aquarius"}, "Aries", "jupiter_looks"),     # Aquarius to Libra is the 9th
    ({"Jupiter": "Libra"}, "Aries", "with_jupiter"),
    ({"Moon": "Libra"}, "Aries", "with_moon"),
    ({"Mercury": "Aries"}, "Aries", "mercury_looks"),        # Mercury's 7th look
    ({"Sun": "Libra"}, "Aries", "with_sun"),
    ({"Venus": "Cancer"}, "Aries", "lord_strong"),          # Venus, lord of Libra, in the 4th (a kendra)
])
def test_sevvai_dosham_is_cancelled_by_an_exception(change, lagna, reason):
    got = sevvai_dosham(chart(lagna, {**CLEAR, **change}))
    assert got["status"] == "cancelled" and reason in got["cancels"]


def test_sevvai_dosham_exception_lagna_and_house_sign():
    assert "lagna" in sevvai_dosham(chart("Leo", {**CLEAR, "Mars": "Libra"}))["cancels"]    # 3rd from Leo, 8th from the Moon
    # Mars in Gemini as the 2nd house is itself an exception position
    got = sevvai_dosham(chart("Taurus", {**CLEAR, "Mars": "Gemini", "Moon": "Gemini", "Venus": "Gemini"}))
    assert got["status"] == "cancelled" and got["house_sign"] == ["lagna"] and got["candidates"] == []


def test_sevvai_dosham_from_venus_alone_is_mild():
    got = sevvai_dosham(chart("Aries", {**CLEAR, "Mars": "Gemini", "Moon": "Aries", "Venus": "Pisces"}))
    assert got["status"] == "reduced" and got["flagged"] == ["venus"]


def test_sevvai_dosham_with_an_uncertain_lagna_checks_every_possible_lagna():
    differs = chart("Aries", {**CLEAR, "Moon": "Taurus"}, {"lagna": ["Aries", "Taurus"]})
    assert sevvai_dosham(differs)["status"] == "unclear"      # present from Aries, absent from Taurus
    same = chart("Gemini", {**CLEAR, "Mars": "Gemini", "Moon": "Gemini", "Venus": "Gemini"}, {"lagna": ["Gemini", "Cancer"]})
    got = sevvai_dosham(same)                                  # no dosham for either lagna
    assert got["status"] in ("none", "cancelled") and got["not_checked"] == ["lagna"]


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


# ---- Rahu-Ketu and Kala Sarpa dosham ------------------------------------------

# From a Cancer lagna the 1-7 axis is Cancer-Capricorn: no benefic sign, so nothing softens it.
NODES = {**BASE, "Rahu": "Cancer", "Ketu": "Capricorn", "Jupiter": "Gemini"}


def test_rahu_ketu_dosham_on_the_1_7_or_2_8_axis_from_lagna():
    got = rahu_ketu_dosham(chart("Cancer", NODES))
    assert got["status"] == "present" and got["houses"]["lagna"] == {"rahu": 1, "ketu": 7}


def test_rahu_ketu_dosham_absent_on_other_houses():
    assert rahu_ketu_dosham(chart("Leo", NODES))["status"] == "none"       # Rahu in the 12th


def test_rahu_ketu_dosham_is_cancelled_by_jupiter_and_softened_by_a_benefic():
    assert rahu_ketu_dosham(chart("Cancer", {**NODES, "Jupiter": "Cancer"}))["cancels"] == ["with_jupiter"]
    looks = rahu_ketu_dosham(chart("Cancer", {**NODES, "Jupiter": "Scorpio"}))   # Scorpio to Cancer is the 9th
    assert looks["status"] == "cancelled" and looks["cancels"] == ["jupiter_looks"]
    soft = rahu_ketu_dosham(chart("Cancer", {**NODES, "Venus": "Cancer"}))
    assert soft["status"] == "reduced" and soft["reliefs"] == ["with_benefic"]
    sign = rahu_ketu_dosham(chart("Aries", {**NODES, "Rahu": "Aries", "Ketu": "Libra", "Jupiter": "Capricorn"}))
    assert sign["status"] == "reduced" and "benefic_sign" in sign["reliefs"]   # Ketu in Libra, a Venus sign


def test_rahu_ketu_dosham_with_an_uncertain_lagna():
    assert rahu_ketu_dosham(chart("Cancer", NODES, {"lagna": ["Cancer", "Leo"]}))["status"] == "unclear"
    got = rahu_ketu_dosham(chart("Gemini", NODES, {"lagna": ["Gemini", "Leo"]}))     # 2nd from Gemini, 12th from Leo
    assert got["status"] == "unclear"
    assert rahu_ketu_dosham(chart("Leo", NODES, {"lagna": ["Leo", "Virgo"]}))["status"] == "none"


def test_kala_sarpa_when_all_seven_planets_are_on_one_side():
    one_side = dict(Sun="Taurus", Moon="Gemini", Mars="Cancer", Mercury="Taurus", Jupiter="Leo",
                    Venus="Gemini", Saturn="Virgo", Rahu="Aries", Ketu="Libra")
    got = kala_sarpa(chart("Aries", one_side))
    assert (got["status"], got["side"], got["outside"], got["type"]) == ("present", "rahu_to_ketu", [], "anantha")
    other_side = {**one_side, "Rahu": "Libra", "Ketu": "Aries"}
    assert kala_sarpa(chart("Aries", other_side))["side"] == "ketu_to_rahu"
    got = kala_sarpa(chart("Aries", {**one_side, "Saturn": "Capricorn"}))
    assert got["status"] == "none" and got["outside"] == ["Saturn"]


def test_kala_sarpa_is_unclear_when_an_uncertain_moon_sits_near_a_node():
    planets = dict(Sun="Taurus", Moon="Gemini", Mars="Cancer", Mercury="Taurus", Jupiter="Leo",
                   Venus="Gemini", Saturn="Virgo", Rahu="Aries", Ketu="Libra")
    c = chart("Aries", planets)
    c["planets"]["Moon"]["longitude"] = c["planets"]["Rahu"]["longitude"] + 2   # 2 degrees past Rahu
    assert kala_sarpa(c)["status"] == "present"                                 # exact time
    c["birth_time"]["uncertainty_minutes"] = 720                                # time not known
    assert kala_sarpa(c)["status"] == "unclear"


def test_every_chart_carries_the_three_doshas():
    c = compute_chart(BirthDetails(datetime(1995, 6, 15, 10, 30), *CHENNAI, "Asia/Kolkata"))
    assert set(c["doshas"]) == {"sevvai", "rahu_ketu", "kala_sarpa"}
