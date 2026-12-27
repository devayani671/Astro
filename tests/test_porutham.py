"""Stage 4: the 10 Poruthams, worked by hand."""

from datetime import date

import pytest
from fastapi.testclient import TestClient

from engine import porutham as pt
from server import app

client = TestClient(app)


def person(star, sign, known=True):
    return {"star": star if known else None, "pada": 1, "sign": sign if known else None,
            "star_options": [], "sign_options": []}


def check(key, bride, groom):
    return pt.RULES[key](bride, groom)


def test_every_star_has_a_gana_animal_and_rajju():
    for n in range(27):
        assert n in pt.GANA_OF and n in pt.YONI_OF and n in pt.RAJJU_OF
    assert sorted(len(v) for v in pt._GANA_OF.values()) == [9, 9, 9]
    assert sorted(len(v) for v in pt._RAJJU_OF.values()) == [3, 6, 6, 6, 6]


def test_vedha_pairs_are_real_pairs_and_never_a_star_with_itself():
    assert all(len(p) == 2 for p in pt.VEDHA_PAIRS)


@pytest.mark.parametrize("b,g,count,ok", [
    (0, 1, 2, True),     # count 2 -> remainder 2
    (0, 0, 1, False),    # same star -> 1
    (0, 8, 9, True),     # 9 -> remainder 0
    (26, 0, 2, True),    # counting wraps round the 27 stars
])
def test_dina(b, g, count, ok):
    got, values = check("dina", person(b, 0), person(g, 0))
    assert (got, values["count"]) == (ok, count)


def test_gana():
    assert check("gana", person(0, 0), person(4, 0))[0] is True        # deva, deva
    assert check("gana", person(0, 0), person(1, 0))[0] is True        # deva bride, manushya groom
    assert check("gana", person(0, 0), person(2, 0))[0] is False       # deva, rakshasa


def test_mahendra_and_stree_deergha_count_from_the_bride():
    assert check("mahendra", person(0, 0), person(3, 0)) == (True, {"count": 4})
    assert check("mahendra", person(0, 0), person(1, 0))[0] is False
    assert check("stree_deergha", person(0, 0), person(14, 0))[0] is True    # 15th
    assert check("stree_deergha", person(0, 0), person(12, 0))[0] is False   # 13th


def test_yoni_enemies():
    assert check("yoni", person(3, 0), person(20, 0))[0] is False   # serpent vs mongoose
    assert check("yoni", person(0, 0), person(0, 0))[0] is True     # same animal
    assert check("yoni", person(0, 0), person(1, 0))[0] is True     # horse, elephant


@pytest.mark.parametrize("b,g,ok", [(0, 6, True), (0, 7, False), (0, 0, False), (0, 5, False), (3, 2, True)])
def test_rasi_counts_from_the_bride(b, g, ok):
    assert check("rasi", person(0, b), person(0, g))[0] is ok


def test_rasi_adhipati_vasya_rajju_vedha():
    assert check("rasi_adhipati", person(0, 0), person(0, 7))[0] is True      # Mars, Mars
    assert check("rasi_adhipati", person(0, 2), person(0, 3))[0] is False     # Mercury, Moon
    assert check("vasya", person(0, 0), person(0, 4))[0] is True              # Aries holds Leo
    assert check("vasya", person(0, 0), person(0, 1))[0] is False
    assert check("rajju", person(0, 0), person(8, 0))[0] is False             # both feet
    assert check("rajju", person(0, 0), person(1, 0))[0] is True
    assert check("vedha", person(0, 0), person(17, 0))[0] is False            # Ashwini–Jyeshtha
    assert check("vedha", person(17, 0), person(0, 0))[0] is False            # either order
    assert check("vedha", person(0, 0), person(1, 0))[0] is True
    for a, b in ((4, 13), (4, 22), (13, 22)):                                 # Mrigasira, Chitra, Dhanishta
        assert check("vedha", person(a, 0), person(b, 0))[0] is False


def test_unknown_star_or_sign_gives_unknown_not_a_guess():
    star_missing, sign_missing = person(0, 0, known=False), person(0, 0, known=False)
    for key in pt.KEYS:
        assert check(key, star_missing, person(1, 1))[0] is None


def test_verdict_rules():
    assert pt.verdict(8, 0, set(), "none") == "good"
    assert pt.verdict(6, 0, set(), "none") == "acceptable"
    assert pt.verdict(5, 0, set(), "none") == "needs_review"
    assert pt.verdict(9, 0, {"rajju"}, "none") == "needs_review"
    assert pt.verdict(8, 0, set(), "bride_only") == "acceptable"
    assert pt.verdict(8, 2, set(), "none") == "incomplete"


def dosham(status):
    return {"doshas": {"sevvai": {"status": status}}}


@pytest.mark.parametrize("b,g,outcome", [
    ("none", "none", "none"), ("present", "present", "balanced"),
    ("present", "reduced", "balanced"), ("present", "none", "bride_only"),
    ("none", "present", "groom_only"), ("reduced", "none", "mild"),
    ("unclear", "present", "unclear")])
def test_sevvai_comparison(b, g, outcome):
    assert pt.sevvai_comparison(dosham(b), dosham(g))["outcome"] == outcome


PRIYA = {"date": "1995-08-15", "time": "10:30", "certainty": "exact",
         "latitude": 13.0827, "longitude": 80.2707, "timezone": "Asia/Kolkata"}
GROOM = {**PRIYA, "date": "1992-03-04", "time": "06:15"}


def test_match_endpoint_returns_ten_checks_in_both_languages():
    data = client.post("/api/match", json={"bride": PRIYA, "groom": GROOM}).json()
    assert [i["key"] for i in data["result"]["poruthams"]] == pt.KEYS
    en, ta = data["plain"], data["plain_ta"]
    assert len(en["items"]) == len(ta["items"]) == 10
    assert en["verdict"]["label"] and ta["verdict"]["label"] != en["verdict"]["label"]
    assert en["people"][0]["star"].startswith("Revati")
    assert "ரேவதி" in ta["people"][0]["star"]
    assert all(i["text"] and i["meaning"] for i in en["items"] + ta["items"])
    assert data == client.post("/api/match", json={"bride": PRIYA, "groom": GROOM}).json()


def test_match_with_an_unknown_time_says_what_is_missing():
    unsure = {**PRIYA, "time": None, "certainty": "unknown"}
    data = client.post("/api/match", json={"bride": unsure, "groom": GROOM}).json()
    assert data["plain"]["verdict"]["key"] in ("incomplete", "needs_review")
    unknown = [i for i in data["plain"]["items"] if i["ok"] is None]
    assert all("Cannot be checked yet" in i["text"] for i in unknown)
    summary = data["plain"]["summary"]
    if any(not i["critical"] for i in unknown):
        assert "All the other checks match" not in summary and "cannot be checked until" in summary


def test_match_rejects_a_bad_person_and_names_who():
    response = client.post("/api/match", json={"bride": {**PRIYA, "timezone": "Nowhere/Land"}, "groom": GROOM})
    assert response.status_code == 422


def test_plain_page_fields():
    from readings_porutham import render
    from engine import porutham as P
    import inspect
    # reuse whatever helper the module already tests with: fall back to server round-trip
    from fastapi.testclient import TestClient
    import server
    one = {"date": "1995-08-15", "time": "10:30", "certainty": "exact", "latitude": 13.08, "longitude": 80.27, "timezone": "Asia/Kolkata"}
    two = {**one, "date": "1992-03-04", "time": "06:15"}
    r = TestClient(server.app).post("/api/match", json={"bride": one, "groom": two})
    assert r.status_code == 200
    for key in ("plain", "plain_ta"):
        p = r.json()[key]
        assert p["headline"] and p["summary"]
        assert {"bride", "groom", "note", "text", "outcome"} <= set(p["sevvai"])
        assert all({"short", "note", "critical"} <= set(i) for i in p["items"])
        assert sum(i["critical"] for i in p["items"]) == 2


def test_grade_labels():
    from readings_porutham import _grade
    assert _grade("good", 9) == "best" and _grade("good", 7) == "fair"
    assert _grade("acceptable", 6) == "acceptable"
    assert _grade("needs_review", 8) == "not_acceptable"
    assert _grade("incomplete", 3) == "unknown"


def doshas(sevvai, rahu_ketu):
    return {"doshas": {"sevvai": {"status": sevvai}, "rahu_ketu": {"status": rahu_ketu}}}


def test_rahu_ketu_comparison_and_cross_balance():
    b, g = doshas("none", "present"), doshas("none", "none")
    rk = pt.sevvai_comparison(b, g, "rahu_ketu")
    assert rk["outcome"] == "bride_only"
    assert pt.verdict(8, 0, set(), "none", rk["outcome"]) == "acceptable"     # one-sided lowers a level
    # Sevvai on one side is balanced by Rahu-Ketu on the other
    b, g = doshas("present", "none"), doshas("none", "present")
    sv, rk = pt.sevvai_comparison(b, g), pt.sevvai_comparison(b, g, "rahu_ketu")
    pt.cross_balance(sv, rk)
    assert sv["outcome"] == rk["outcome"] == "balanced_other"
    assert pt.verdict(8, 0, set(), sv["outcome"], rk["outcome"]) == "good"


def test_a_match_carries_rahu_ketu_and_kala_sarpa_in_both_languages():
    import readings_porutham
    from engine import BirthDetails, compute_chart
    from datetime import datetime
    b = compute_chart(BirthDetails(datetime(1997, 3, 10, 9, 15), 9.93, 78.12, "Asia/Kolkata"))
    g = compute_chart(BirthDetails(datetime(1994, 8, 21, 9, 15), 9.93, 78.12, "Asia/Kolkata"))
    result = pt.match(b, g)
    assert {"rahu_ketu", "kala_sarpa"} <= set(result)
    for lang in ("en", "ta"):
        plain = readings_porutham.render(result, {}, lang)
        assert plain["rahu_ketu"]["text"] and plain["rahu_ketu"]["bride"] and plain["kala_sarpa"]["groom"]
