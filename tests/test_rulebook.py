"""Stage 3: the rule library, the matcher, determinism and approval."""

import json
from copy import deepcopy
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

import rulebook
from engine import BirthDetails, compute_chart
from rulebook import approve, engine as rb, review


def chart_for(**kw):
    when = datetime(1995, 8, 15, 10, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
    return compute_chart(BirthDetails(when.replace(tzinfo=None), 13.0827, 80.2707, "Asia/Kolkata", **kw))


def fake(lagna="Aries", planets=None, yogas_found=(), status="none"):
    base = {p: {"house": 2, "dignity": "neutral", "d9_sign": "Aries"} for p in
            ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]}
    for k, v in (planets or {}).items():
        base[k].update(v)
    return {"lagna": {"sign": lagna}, "planets": base, "birth_time": {"uncertain_facts": {}},
            "yogas": {"found": [{"key": k} for k in yogas_found], "not_checked": []},
            "doshas": {"sevvai": {"status": status}}}


def test_library_has_30_plus_career_and_marriage_rules_each_with_a_source():
    rules = rulebook.library()["rules"]
    assert len(rules) >= 30
    assert {r["area"] for r in rules} == {"career", "relationships"}
    assert all(r["source"]["work"] and r["text"]["en"] and r["text"]["ta"] for r in rules)
    assert len({r["id"] for r in rules}) == len(rules)


def test_no_rule_is_approved_without_a_reviewer_and_checked_source():
    for r in rulebook.library()["rules"]:
        if r["status"] == "approved":
            assert r["reviewer"] and r["approved_on"] and r["source"]["checked"] and r["source"]["locator"]


def test_same_chart_always_gives_the_same_result():
    a, b = rulebook.evaluate(chart_for()), rulebook.evaluate(chart_for())
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    assert a == chart_for()["rulebook"]


def test_example_chart_scores():
    areas = chart_for()["rulebook"]["areas"]
    assert (areas["career"]["score"], areas["career"]["level"]) == (2, "strong")
    assert (areas["relationships"]["score"], areas["relationships"]["level"]) == (-4, "patience")
    assert {m["id"] for m in areas["relationships"]["matched"]} == {"MAR-002", "MAR-006", "MAR-008", "MAR-013"}


def test_rules_match_a_hand_built_chart():
    # Aries lagna: the 10th lord is Saturn. Here it sits in its own strength in house 10;
    # Jupiter in house 6 looks at house 10 (5th from itself).
    c = fake(planets={"Saturn": {"house": 10, "dignity": "own"}, "Jupiter": {"house": 6}})
    ids = {m["id"] for m in rulebook.evaluate(c)["areas"]["career"]["matched"]}
    assert {"CAR-001", "CAR-003", "CAR-006", "CAR-107"} <= ids
    assert "CAR-002" not in ids and "CAR-004" not in ids


def test_unknown_lagna_skips_house_rules_instead_of_guessing():
    c = fake()
    c["birth_time"]["uncertain_facts"] = {"lagna": ["Aries", "Taurus"]}
    area = rulebook.evaluate(c)["areas"]["career"]
    assert "CAR-001" in area["skipped"] and not any(m["id"] == "CAR-001" for m in area["matched"])


def test_three_valued_logic():
    f = rb.Facts(fake())
    unknown = {"op": "yoga_present", "args": ["raja"]}
    f.chart["yogas"]["not_checked"] = ["raja"]
    assert rb._check(f, unknown)[0] is None
    false = {"op": "planet_in_house", "args": ["Sun", 9]}
    assert rb._check(f, {"all": [false, unknown]})[0] is False
    assert rb._check(f, {"any": [false, unknown]})[0] is None
    assert rb._check(f, {"not": unknown})[0] is None


def test_live_mode_counts_only_approved_rules(monkeypatch):
    lib = deepcopy(rulebook.library())
    lib["mode"] = "live"
    lib["rules"][0]["status"] = "approved"
    monkeypatch.setattr(rb, "library", lambda: lib)
    areas = rb.evaluate(chart_for())["areas"]
    assert sum(a["checked"] for a in areas.values()) == 1


def test_version_changes_when_a_rule_changes(tmp_path, monkeypatch):
    before = rulebook.library_version()
    copy = tmp_path / "library.json"
    copy.write_text(rb.LIBRARY_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    approve.decide("CAR-001", "Test Reviewer", True, locator="Ch. 1", today=date(2030, 1, 2), path=copy)
    monkeypatch.setattr(rb, "LIBRARY_PATH", copy)
    rb.reload()
    try:
        assert rulebook.library_version() != before
        rule = rulebook.get_rule("CAR-001")
        assert (rule["status"], rule["reviewer"], rule["approved_on"]) == ("approved", "Test Reviewer", "2030-01-02")
    finally:
        monkeypatch.undo()
        rb.reload()
    assert rulebook.library_version() == before


def test_approval_needs_reviewer_and_checked_source(tmp_path):
    copy = tmp_path / "library.json"
    copy.write_text(rb.LIBRARY_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(SystemExit):
        approve.decide("CAR-001", "  ", True, locator="Ch. 1", path=copy)
    with pytest.raises(SystemExit):
        approve.decide("CAR-001", "Someone", True, path=copy)
    with pytest.raises(SystemExit):
        approve.decide("NOPE-1", "Someone", True, locator="x", path=copy)
    assert approve.decide("CAR-001", "Someone", False, path=copy)["status"] == "rejected"


def test_review_sheet_lists_every_rule():
    page = review.build()
    assert all(r["id"] in page for r in rulebook.library()["rules"])


def test_rule_text_is_localised():
    m = next(m for m in chart_for()["rulebook"]["areas"]["career"]["matched"] if m["id"] == "CAR-005")
    assert "Venus" in rulebook.render("CAR-005", m["bindings"], "en")
    assert "சுக்கிரன்" in rulebook.render("CAR-005", m["bindings"], "ta")
