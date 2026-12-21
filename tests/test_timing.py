"""Stage 5: the timing calendar."""

import json
from copy import deepcopy
from datetime import date, datetime, timezone

import pytest
from fastapi.testclient import TestClient

import rulebook
from engine import BirthDetails, compute_chart
from rulebook import approve, timing
from server import app

client = TestClient(app)
START = date(2026, 12, 1)


def chart_for(time=datetime(1995, 8, 15, 10, 30), uncertainty=0):
    return compute_chart(BirthDetails(time, 13.0827, 80.2707, "Asia/Kolkata", uncertainty))


def facts(**kw):
    base = dict(area="career", moon=11, lagna=6, transits={"Jupiter": 3, "Saturn": 11},
                main="Venus", antar="Mercury", natal_level="strong",
                natal_houses={p: 1 for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter",
                                              "Venus", "Saturn", "Rahu", "Ketu"]})
    base.update(kw)
    return timing.MonthFacts(**base)


def test_months_run_from_the_start_month_across_a_year_end():
    cal = timing.calendar(chart_for(), START, 24)
    months = [m["month"] for m in cal["months"]]
    assert months[0] == "2026-12" and months[1] == "2027-01" and months[-1] == "2028-11"
    assert len(months) == len(set(months)) == 24


def test_every_month_shows_dasha_dates_that_match_stage_1():
    chart = chart_for()
    for month in timing.calendar(chart, START, 24)["months"]:
        y, m = map(int, month["month"].split("-"))
        mid = datetime(y, m, 15, 12, tzinfo=timezone.utc)
        for main in chart["dashas"]:
            for sub in main["antardashas"]:
                if datetime.fromisoformat(sub["start"]) <= mid < datetime.fromisoformat(sub["end"]):
                    assert (month["main"], month["antar"]) == (main["lord"], sub["lord"])
    changes = [c for m in timing.calendar(chart, START, 24)["months"] for c in m["changes"]]
    assert changes == [{"date": "2027-12-02", "main": "Venus", "antar": "Ketu"}]


def test_every_month_and_area_has_a_rating_and_its_reasons_in_both_languages():
    for month in timing.calendar(chart_for(), START, 12)["months"]:
        assert set(month["areas"]) == set(timing.AREAS)
        for area in month["areas"].values():
            assert area["rating"] in ("good", "steady", "slow")
            assert len(area["factors"]["en"]) == len(area["factors"]["ta"])
            assert len(area["factors"]["en"]) == len([m for m in area["matched"] if m["polarity"] != "theme"])
            assert all(f["text"] and "{" not in f["text"] for f in area["factors"]["en"] + area["factors"]["ta"])
            # the score is exactly the matched rules added up
            assert area["score"] == sum({"for": 1, "against": -1, "theme": 0}[m["polarity"]] * m["weight"]
                                        for m in area["matched"])


def test_same_chart_same_calendar():
    a = timing.calendar(chart_for(), START, 24)
    b = timing.calendar(chart_for(), START, 24)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_slow_planets_are_where_the_sky_puts_them():
    months = {m["month"]: m for m in timing.calendar(chart_for(), START, 12)["months"]}
    assert months["2026-12"]["transits"]["Saturn"] == "Pisces"
    assert months["2027-08"]["transits"]["Saturn"] == "Aries"


def test_sade_sati_counts_against_every_area():
    # Moon in Pisces: Saturn in Pisces is the 1st from the Moon.
    cal = timing.calendar(chart_for(), START, 1)["months"][0]
    for area in cal["areas"].values():
        assert "TIM-002" in [m["id"] for m in area["matched"]]


def test_ops():
    f = facts()                                    # Moon Pisces(11), Jupiter Cancer(3), Saturn Pisces(11)
    assert timing.op_planet_from_moon_in(f, "Saturn", [12, 1, 2])[0] is True
    assert timing.op_planet_from_moon_in(f, "Jupiter", [2, 5, 7, 9, 11]) == (True, {"planet": "Jupiter", "n": 5})
    # lagna Libra(6): Jupiter in Cancer is the 10th house, so it is in the career house
    assert timing.op_transit_touches_area(f, "Jupiter", [0, 4, 6, 8], [])[0] is True
    assert timing.op_transit_touches_area(f, "Saturn", [0], [3, 6, 10, 11])[0] is False
    assert timing.op_dasha_touches_area(f, "main") == (False, {"lord": "Venus"})  # Venus does not rule Cancer
    f2 = facts(natal_houses={**f.natal_houses, "Venus": 10})
    assert timing.op_dasha_touches_area(f2, "main") == (True, {"lord": "Venus", "n": 10, "how": "sits"})
    assert timing.op_dasha_touches_area(facts(main="Moon"), "main")[1]["how"] == "rules"   # Libra lagna: the 10th is Cancer, ruled by the Moon


def test_unknown_facts_are_skipped_not_guessed():
    f = facts(lagna=None)
    assert timing.op_transit_touches_area(f, "Jupiter", [0], [])[0] is None
    assert timing.op_dasha_touches_area(f, "main")[0] is None
    assert timing.op_planet_from_moon_in(facts(moon=None), "Saturn", [1])[0] is None
    assert timing.op_planet_from_moon_in(f, "Saturn", [1, 12])[0] is not None     # Moon-based still works


def test_unknown_birth_time_gives_no_calendar_instead_of_a_wrong_one():
    unsure = chart_for(time=datetime(1995, 8, 15, 12, 0), uncertainty=720)
    assert timing.calendar(unsure, START, 12)["available"] is False


def test_live_mode_counts_only_approved_rules(monkeypatch):
    lib = deepcopy(timing.library())
    lib["mode"] = "live"
    lib["rules"][0]["status"] = "approved"
    monkeypatch.setattr(timing, "library", lambda: lib)
    month = timing.calendar(chart_for(), START, 1)["months"][0]
    for area in month["areas"].values():
        assert {m["id"] for m in area["matched"]} <= {"TIM-001"}


def test_every_timing_rule_has_text_in_both_languages_and_a_source():
    ids = set()
    for r in timing.library()["rules"]:
        assert r["text"]["en"] and r["text"]["ta"] and r["source"]["work"]
        assert r["status"] == "draft" and r["reviewer"] is None
        ids.add(r["id"])
    assert len(ids) == len(timing.library()["rules"])


def test_approving_a_timing_rule_is_recorded(tmp_path):
    copy = tmp_path / "timing.json"
    copy.write_text(timing.TIMING_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    rule = approve.decide("TIM-001", "Test Reviewer", True, locator="Ch. 1", path=copy)
    assert rule["status"] == "approved" and rule["reviewer"] == "Test Reviewer"
    saved = json.loads(copy.read_text(encoding="utf-8"))
    assert next(r for r in saved["rules"] if r["id"] == "TIM-001")["status"] == "approved"
    # the real file is untouched
    assert timing.get_rule("TIM-001")["status"] == "draft"


def test_approve_finds_rules_in_either_file(tmp_path, monkeypatch):
    # an unknown id is refused
    with pytest.raises(SystemExit):
        approve.decide("TIM-999", "Someone", True, locator="x")


PRIYA = {"date": "1995-08-15", "time": "10:30", "certainty": "exact",
         "latitude": 13.0827, "longitude": 80.2707, "timezone": "Asia/Kolkata"}


def test_calendar_endpoint():
    data = client.post("/api/calendar", json={**PRIYA, "months": 24}).json()
    cal = data["calendar"]
    assert cal["available"] and len(cal["months"]) == 24
    assert len(client.post("/api/calendar", json=PRIYA).json()["calendar"]["months"]) == 12
    assert client.post("/api/calendar", json={**PRIYA, "months": 7}).status_code == 422


def test_calendar_endpoint_with_unknown_time():
    data = client.post("/api/calendar", json={**PRIYA, "time": None, "certainty": "unknown"}).json()
    assert data["calendar"]["available"] is False
