from datetime import date, datetime, timedelta

import re

import pytest
from fastapi.testclient import TestClient

import places
from engine import BirthDetails, compute_chart
from server import app

client = TestClient(app)
PRIYA = {"date": "1995-08-15", "time": "10:30", "latitude": 13.0827,
         "longitude": 80.2707, "timezone": "Asia/Kolkata"}
LATER = str(date.today() + timedelta(days=2))


def post(**changes):
    return client.post("/api/chart", json={**PRIYA, **changes})


def test_website_gives_the_same_chart_as_the_engine():
    chart = post().json()
    assert chart.pop("certainty") == "exact"
    chart.pop("plain")
    chart.pop("plain_ta")
    assert chart.pop("tamil_date")["month"] == "ஆடி"        # 15 August 1995 falls in Aadi
    assert chart == compute_chart(BirthDetails(
        datetime(1995, 8, 15, 10, 30), 13.0827, 80.2707, "Asia/Kolkata"))


def test_unknown_time_covers_the_whole_day():
    chart = post(time=None, certainty="unknown").json()
    assert chart["birth"]["local_time"].startswith("1995-08-15T12:00")
    assert chart["birth_time"]["uncertainty_minutes"] == 720
    assert len(chart["birth_time"]["uncertain_facts"]["lagna"]) == 12


@pytest.mark.parametrize("changes,message", [
    ({"time": None}, "time of birth"),
    ({"date": "1700-01-01"}, "1800"),
    ({"date": LATER}, "future"),
    ({"date": LATER, "time": None, "certainty": "unknown"}, "future"),
    ({"latitude": 80}, "Latitude"),
    ({"timezone": "Asia/Nowhere"}, "timezone"),
    ({"date": "2021-03-14", "time": "02:30", "timezone": "America/New_York"},
     "never existed"),
])
def test_bad_details_get_a_clear_message(changes, message):
    response = post(**changes)
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert message in (detail["en"] if isinstance(detail, dict) else str(detail))
    if isinstance(detail, dict):                  # the Tamil page shows a Tamil message
        assert any("\u0b80" <= ch <= "\u0bff" for ch in detail["ta"])


@pytest.mark.parametrize("typed,name,region", [
    ("chennai", "Chennai", "Tamil Nadu"), ("Madras", "Chennai", "Tamil Nadu"),
    ("trichy", "Tiruchirappalli", "Tamil Nadu"),
    ("salem", "Salem", "Tamil Nadu"), ("kochi", "Kochi", "Kerala"),
    ("mumbai", "Mumbai", "Maharashtra"),
    ("hyderabad", "Hyderabad", "Telangana"),
    ("london", "London", "United Kingdom"),
    ("new york", "New York City", "United States"),
])
def test_place_search(typed, name, region):
    best = places.search(typed)[0]
    assert best["name"] == name and region in best["region"]


def test_place_search_without_matches():
    assert places.search("c") == [] and places.search("zzzzqq") == []


def test_place_search_in_tamil_and_accents():
    assert places.search("சென்னை")[0]["name"] == "Chennai"
    assert places.search("zurich")[0]["name"] == "Zürich"
    # a name in another script, half stripped of its marks, no longer matches as junk
    assert all(p["name"] != "Kolkata" for p in places.search("ke"))


def test_links_use_the_site_address_when_set(monkeypatch):
    forged = {"host": "evil.example"}
    assert 'rel="canonical" href="http://evil.example/jathagam"' in client.get("/jathagam", headers=forged).text
    monkeypatch.setenv("SITE_URL", "https://astrojothidam.in")
    page = client.get("/jathagam", headers=forged).text
    assert 'rel="canonical" href="https://astrojothidam.in/jathagam"' in page and "evil.example" not in page
    assert "Sitemap: https://astrojothidam.in/sitemap.xml" in client.get("/robots.txt").text
    assert "<loc>https://astrojothidam.in/panchangam</loc>" in client.get("/sitemap.xml").text


def test_place_index_is_built_when_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(places, "INDEX_FILE", tmp_path / "places_index.tsv")
    places._index.cache_clear()
    try:
        assert places.search("madurai")[0]["region"] == "Tamil Nadu, India"
        assert (tmp_path / "places_index.tsv").exists()
    finally:
        places._index.cache_clear()


def test_pages_are_served():
    assert "Know your birth chart and what it says about your life" in client.get("/").text
    assert client.get("/api/names").json()["Aries"] == "மேஷம்"


def test_pages_are_never_served_from_an_old_cache():
    assert client.get("/").headers["cache-control"] == "no-cache"
    assert client.get("/app.js").headers["cache-control"] == "no-cache"


def test_plain_readings_follow_the_chart():
    plain = post().json()["plain"]
    titles = [s["title"] for s in plain["sections"]]
    assert titles[0] == "Your lagna is Libra"
    assert "Your Moon is in Pisces" in titles
    assert any(t.startswith("You are in") for t in titles)
    assert len(plain["placements"]) == 9
    assert any("Saturn" in p and "own sign" in p for p in plain["placements"])


def test_plain_readings_hold_back_what_needs_a_birth_time():
    plain = post(time=None, certainty="unknown").json()["plain"]
    titles = " ".join(s["title"] for s in plain["sections"])
    assert "lagna" not in titles.lower() and "period" not in titles
    assert plain["placements"] == []


def test_every_term_in_the_readings_has_text():
    import readings
    from engine.constants import SIGNS, PLANETS, DASHA_YEARS
    assert set(readings.LAGNA) == set(readings.MOON) == set(SIGNS)
    assert set(readings.PLANETS) == set(PLANETS) == {l for l, _ in DASHA_YEARS}
    assert set(readings.DASHA) == set(readings.PLANETS)
    assert set(readings.HOUSES) == set(range(1, 13))


def ask(question, **changes):
    response = client.post("/api/ask", json={**PRIYA, **changes, "question": question})
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.parametrize("question,expected", [
    ("What is my lagna?", "Libra lagna"),
    ("what's my moon sign", "Revati"),
    ("Which nakshatra am I?", "Revati"),
    ("What period am I in?", "Venus dasha"),
    ("When does my dasha end?", "2 December 2027"),
    ("What is the next sub-period?", "Ketu"),
    ("Tell me about Saturn", "own sign"),
    ("What does the 7th house mean?", "marriage"),
    ("tenth house", "Cancer"),
    ("Tell me about my career", "10th house"),
    ("When will I get married?", "By your chart"),
    ("Which planets are strong?", "Saturn (own sign)"),
    ("what is a dasha", "A planet's period"),
    ("what is navamsa?", "second chart"),
    ("hello", "not AI"),
])
def test_chat_answers_from_the_chart(question, expected):
    reply = ask(question)
    assert expected in reply["answer"], reply["answer"]
    assert len(reply["suggestions"]) >= 4


def test_chat_admits_when_it_does_not_understand():
    assert "could not quite follow" in ask("purple monkey dishwasher")["answer"]


def test_chat_gives_dates_for_life_events_and_a_reading_for_a_year():
    for q in ("Will I be rich?", "when will I get a job"):
        assert "By your chart" in ask(q)["answer"], q
    assert "By your chart, 2027 is" in ask("is 2027 a good year")["answer"]      # a year gets its own reading


def test_chat_without_a_birth_time():
    plain = dict(time=None, certainty="unknown")
    assert "birth time" in ask("What is my lagna?", **plain)["answer"]
    assert "birth time" in ask("What period am I in?", **plain)["answer"]
    assert "exact birth time" in ask("Tell me about my career", **plain)["answer"]
    assert "Saturn stands for" in ask("Tell me about Saturn", **plain)["answer"]
    assert "A planet's period" in ask("what is a dasha", **plain)["answer"]


def test_chat_rejects_a_very_long_question():
    response = client.post("/api/ask", json={**PRIYA, "question": "x" * 201})
    assert response.status_code == 422


def test_chat_lord_and_judging_questions():
    assert "Its lord is Moon" in ask("who is my 10th lord?")["answer"]
    assert "Venus dasha sits in your 10th house" in ask("tell me about my career")["answer"]
    reply = ask("is Mars good for me?")["answer"]
    assert "Virgo" in reply and "cannot say whether it is good or bad" in reply


def test_life_areas_for_the_example_chart():
    life = post().json()["plain"]["life"]
    areas = {a["key"]: a for a in life["areas"]}
    assert list(areas) == ["career", "money", "relationships", "home", "learning"]
    assert areas["relationships"]["label"] == "Difficult"   # Mars in 12th, Ketu in 7th
    assert areas["home"]["label"] == "Favourable"                 # Saturn in own sign, house 5
    assert "Venus dasha sits in your 10th house" in areas["career"]["text"]
    assert "Mercury sub-period sits in your 11th house" in areas["money"]["text"]
    assert "Venus – Mercury period until 2 December 2027" in life["headline"]
    assert all(a["factors"] and a["rules"] for a in areas.values())


def test_life_areas_need_a_birth_time():
    life = post(time=None, certainty="unknown").json()["plain"]["life"]
    assert life["available"] is False and "birth time" in life["note"]


# ---- Tamil version -------------------------------------------------------

def ask_ta(question, **changes):
    return ask(question, lang="ta", **changes)


def test_tamil_readings_follow_the_same_chart():
    plain = post().json()["plain_ta"]
    english = post().json()["plain"]
    assert [s["key"] for s in plain["sections"]] == [s["key"] for s in english["sections"]]
    assert "துலாம்" in plain["sections"][0]["title"]
    areas = {a["key"]: a for a in plain["life"]["areas"]}
    en_areas = {a["key"]: a for a in english["life"]["areas"]}
    assert list(areas) == list(en_areas)
    for key in areas:   # same verdict and same number of reasons as English
        assert areas[key]["level"] == en_areas[key]["level"]
        assert len(areas[key]["factors"]) == len(en_areas[key]["factors"])
    assert "தசாநாதன் சுக்கிரன் உங்கள் 10-ஆம் வீட்டில்" in areas["career"]["text"]
    assert "02 டிசம்பர் 2027" in plain["life"]["headline"]
    assert len(plain["glossary"]) == len(english["glossary"])


def test_tamil_readings_need_a_birth_time():
    plain = post(time=None, certainty="unknown").json()["plain_ta"]
    assert plain["life"]["available"] is False and plain["placements"] == []


@pytest.mark.parametrize("question,expected", [
    ("என் லக்னம் என்ன?", "துலாம்"),
    ("என் ராசி என்ன?", "ரேவதி"),
    ("எந்தத் தசை நடக்கிறது?", "சுக்கிர தசை"),
    ("தசை என்றால் என்ன?", "ஒரு கிரகத்தின் காலம்"),
    ("தொழில் எப்படி?", "10-ஆம் வீட்டை"),
    ("சனி பற்றிச் சொல்லுங்கள்", "ஆட்சி"),
    ("7-ஆம் வீடு என்றால் என்ன?", "திருமணம்"),
    ("எந்தக் கிரகங்கள் வலுவானவை?", "சனி (ஆட்சி)"),
    ("என் காலம் எப்போது முடிகிறது?", "02 டிசம்பர் 2027"),
    ("எனக்கு எப்போது திருமணம் நடக்கும்?", "திருமணத்துக்குச் சாதகமான"),
    ("செவ்வாய் நல்லதா?", "நல்லவரா கெட்டவரா"),
    ("hello", "AI அல்ல"),
    ("Tell me about Saturn", "ஆட்சி"),
])
def test_tamil_chat_answers_in_tamil(question, expected):
    reply = ask_ta(question)
    assert expected in reply["answer"], reply["answer"]
    assert len(reply["suggestions"]) >= 4
    assert all("\u0b80" <= ch <= "\u0bff" for ch in reply["suggestions"][0][:1])


def test_tamil_chat_admits_when_it_does_not_understand():
    assert "புரிந்துகொள்ள முடியவில்லை" in ask_ta("purple monkey dishwasher")["answer"]


# ---- Stage 2 on the website ----------------------------------------------

def test_stage_two_facts_reach_the_website():
    body = post().json()
    assert body["doshas"]["sevvai"]["status"] == "present"
    assert body["panchangam"]["tithi"]["name"] == "Panchami"
    for key in ("plain", "plain_ta"):
        rules = body[key]["rules"]
        assert rules["dosham"]["status"] == "present" and len(rules["dosham"]["facts"]) == 3
        assert [y["key"] for y in rules["yogas"]["items"]] == ["yogakaraka"]
        assert [i["key"] for i in rules["panchangam"]["items"]] == [
            "vara", "tithi", "nakshatra", "yoga", "karana"]
    assert body["plain_ta"]["rules"]["dosham"]["title"] == "செவ்வாய் தோஷம்"


def test_stage_two_without_a_birth_time_does_not_guess():
    rules = post(time=None, certainty="unknown").json()["plain"]["rules"]
    assert rules["dosham"]["status"] == "unclear"
    assert "Hamsa yoga" in rules["yogas"]["skipped"]
    assert rules["panchangam"]["warning"]
    assert any(i["note"] for i in rules["panchangam"]["items"])


@pytest.mark.parametrize("question,expected", [
    ("Do I have Sevvai dosham?", "dosham house"),
    ("is mars dosham bad", "no need to fear"),
    ("Which yogas do I have?", "Yogakaraka"),
    ("what is my tithi", "Panchami"),
    ("tell me my panchangam", "Taitila"),
])
def test_chat_answers_stage_two_questions(question, expected):
    assert expected in ask(question)["answer"]


@pytest.mark.parametrize("question,expected", [
    ("எனக்குச் செவ்வாய் தோஷம் உள்ளதா?", "செவ்வாய் தோஷம்"),
    ("என் ஜாதகத்தில் என்ன யோகங்கள் உள்ளன?", "யோககாரகன்"),
    ("என் திதி என்ன?", "பஞ்சமி"),
    ("பஞ்சாங்கம் சொல்லுங்கள்", "தைதுலம்"),
])
def test_tamil_chat_answers_stage_two_questions(question, expected):
    assert expected in ask_ta(question)["answer"]


def test_testimonials_file_is_valid_and_served():
    import json
    data = client.get("/testimonials.json").json()
    assert isinstance(data["testimonials"], list)
    for t in data["testimonials"]:
        assert t.get("ta") or t.get("en"), "each testimonial needs its words"
        assert t.get("name"), "each testimonial needs a name or initials"


CHART_BODY = {"date": "1995-08-15", "time": "10:30", "certainty": "exact", "latitude": 13.0827,
              "longitude": 80.2707, "timezone": "Asia/Kolkata"}


def test_chart_guide_in_both_languages():
    r = client.post("/api/chart", json=CHART_BODY).json()
    for key in ("plain", "plain_ta"):
        g = r[key]["guide"]
        assert len(g["houses"]) == 12 and g["needs_time"] is None
        assert g["houses"][0]["n"] == 1 and len(g["legend"]) == 9 and len(g["steps"]) == 3
        assert {"lord", "navamsa"} <= {f["key"] for f in g["findings"]}
        assert all(f["title"] and f["text"] and f["why"] for f in g["findings"])
    lord = next(f for f in r["plain"]["guide"]["findings"] if f["key"] == "lord")
    assert "Libra" in lord["text"] and "Venus" in lord["text"] and "house 10" in lord["text"]


def test_chart_guide_without_birth_time_skips_house_facts():
    body = {k: v for k, v in CHART_BODY.items() if k != "time"} | {"certainty": "unknown"}
    g = client.post("/api/chart", json=body).json()["plain"]["guide"]
    assert g["houses"] == [] and g["needs_time"]
    assert not {"lord", "navamsa"} & {f["key"] for f in g["findings"]}


def test_rasi_matrix_matches_the_full_porutham_rules():
    from engine.porutham import _rasi, _rasi_adhipati
    m = client.get("/api/rasi-porutham").json()
    assert len(m["signs"]) == 12 and len(m["pairs"]) == 12 and all(len(r) == 12 for r in m["pairs"])
    for b in range(12):
        for g in range(12):
            cell = m["pairs"][b][g]
            assert cell["rasi"] == _rasi({"sign": b}, {"sign": g})[0]
            assert cell["adhipati"] == _rasi_adhipati({"sign": b}, {"sign": g})[0]
            assert cell["level"] == ("good" if cell["rasi"] and cell["adhipati"] else
                                     "middle" if cell["rasi"] or cell["adhipati"] else "low")
            assert cell["text"]["en"] and cell["text"]["ta"]


def test_rasi_matrix_known_pair():
    # Leo bride, Aries groom: counts 9, and Sun and Mars are not enemies.
    cell = client.get("/api/rasi-porutham").json()["pairs"][4][0]
    assert cell["count"] == 9 and cell["level"] == "good"
    assert "9" in cell["text"]["en"] and "Sun" in cell["text"]["en"] and "Mars" in cell["text"]["en"]


def test_rasi_stars_cover_all_27_stars_and_match_the_engine():
    from engine.porutham import KEYS, RULES, verdict
    seen = set()
    for sign in range(12):
        data = client.get("/api/rasi-stars", params={"bride": sign, "groom": sign}).json()
        assert 2 <= len(data["bride"]) <= 4
        seen |= {s["star"] for s in data["bride"]}
    assert seen == set(range(27))
    # Leo bride (Magha, Purva Phalguni, Uttara Phalguni pada 1) against Aries groom
    data = client.get("/api/rasi-stars", params={"bride": 4, "groom": 0}).json()
    for i, b in enumerate(data["bride"]):
        for j, g in enumerate(data["groom"]):
            ok = {k: RULES[k]({"star": b["star"], "sign": 4}, {"star": g["star"], "sign": 0})[0] for k in KEYS}
            cell = data["pairs"][i][j]
            assert cell["matched"] == sum(v is True for v in ok.values())
            assert cell["verdict"] == verdict(cell["matched"], 0, {k for k in KEYS if ok[k] is False}, "none")
    assert client.get("/api/rasi-stars", params={"bride": 12, "groom": 0}).status_code == 422


def test_today_panchangam_for_a_known_day():
    import datetime as dt
    import today
    got = today.today(dt.datetime(2026, 12, 22, 10, 0, tzinfo=today.IST))
    assert (got["tamil"]["month"], got["tamil"]["day"]) == ("மார்கழி", 7)
    assert got["vara"]["name"] == "Tuesday"
    assert (got["rahu"], got["ema"]) == ("15:00-16:30", "9:00-10:30")
    first = today.today(dt.datetime(2026, 12, 16, 19, 0, tzinfo=today.IST))["tamil"]
    assert (first["month"], first["day"]) == ("மார்கழி", 1)


def test_today_endpoint():
    body = client.get("/api/today").json()
    assert {"tamil", "vara", "tithi", "star", "rahu", "ema"} <= set(body)


def test_special_days_match_known_dates():
    import datetime as dt
    import today as t
    names = lambda y, m, d: [x["en"] for x in t.specials(dt.date(y, m, d))]
    assert "Thai Pongal" in names(2026, 1, 14)
    assert "Tamil New Year" in names(2026, 4, 14)
    assert "Maha Shivaratri" in names(2026, 2, 15)
    assert "Aadi Perukku" in names(2026, 8, 3)
    assert "Vaikunta Ekadashi" in names(2025, 12, 30)
    assert "Thai Poosam" in names(2026, 2, 1)
    assert "Pournami (full moon)" in names(2026, 1, 3)
    assert t.specials(dt.date(2026, 12, 31)) == []          # an ordinary day


@pytest.mark.parametrize("day,name", [
    ("2026-11-08", "Deepavali"), ("2025-10-20", "Deepavali"), ("2024-10-31", "Deepavali"),
    ("2026-01-13", "Bhogi"), ("2025-12-03", "Karthigai Deepam"), ("2024-12-13", "Karthigai Deepam"),
    ("2023-04-05", "Panguni Uthiram"), ("2025-04-11", "Panguni Uthiram"), ("2024-01-25", "Thai Poosam"),
    ("2025-02-11", "Thai Poosam"), ("2026-09-14", "Vinayagar Chaturthi"), ("2025-08-27", "Vinayagar Chaturthi"),
    ("2024-10-11", "Saraswati Puja, Ayudha Puja"), ("2025-10-01", "Saraswati Puja, Ayudha Puja"),
    ("2025-12-30", "Vaikunta Ekadashi")])
def test_yearly_festivals_fall_on_their_tamil_nadu_dates(day, name):
    import datetime as dt
    import today as t
    names = lambda d: [x["en"] for x in t.specials(d)]
    d = dt.date.fromisoformat(day)
    assert name in names(d)
    assert name not in names(d - dt.timedelta(days=1)) + names(d + dt.timedelta(days=1))


def test_monthly_days_are_neither_missed_nor_doubled():
    import datetime as dt
    import today as t
    names = lambda y, m, d: [x["en"] for x in t.specials(dt.date(y, m, d))]
    assert "Krithigai (Karthigai star)" in names(2026, 12, 22)
    assert "Sankatahara Chaturthi" in names(2026, 12, 26)
    assert [d for d in (1, 2) if "Thiruvonam" in names(2027, 4, d)] == [2]
    assert [d for d in (20, 21) if "Sankatahara Chaturthi" in names(2027, 8, d)] == [20]
    assert "Shukla Chaturthi (Ganesha)" not in names(2026, 9, 14)      # it is Vinayagar Chaturthi that day
    day, seen = dt.date(2026, 1, 1), {}
    while day.year == 2026:                        # a star or tithi day never repeats the next day
        for x in t.specials(day):
            if x["en"] != "Navaratri":             # a festival of several days
                assert seen.get(x["en"]) != day - dt.timedelta(days=1), (x["en"], day)
            seen[x["en"]] = day
        day += dt.timedelta(days=1)


@pytest.mark.parametrize("day,name,deity", [
    ("2026-12-24", "Arudra Darshan", "shiva"), ("2027-01-07", "Hanuman Jayanthi", "hanuman"),
    ("2027-01-22", "Thai Poosam", "murugan"), ("2025-04-06", "Sri Rama Navami", "rama"),
    ("2025-04-30", "Akshaya Tritiya", "lakshmi"), ("2024-05-22", "Vaikasi Visakam", "murugan"),
    ("2026-05-30", "Vaikasi Visakam", "murugan"), ("2025-07-28", "Aadi Pooram", "amman"),
    ("2026-08-14", "Aadi Pooram", "amman"), ("2025-08-08", "Varalakshmi Vratam", "lakshmi"),
    ("2026-08-28", "Varalakshmi Vratam", "lakshmi"), ("2025-08-16", "Krishna Jayanthi", "krishna"),
    ("2026-09-04", "Krishna Jayanthi", "krishna"), ("2025-10-27", "Kanda Sashti (Soorasamharam)", "murugan"),
    ("2026-11-15", "Kanda Sashti (Soorasamharam)", "murugan"), ("2026-11-08", "Deepavali", "lakshmi"),
    ("2027-10-08", "Saraswati Puja, Ayudha Puja", "saraswati"), ("2027-10-09", "Vijayadashami", "amman")])
def test_the_days_festival_decides_the_god(day, name, deity):
    import datetime as dt
    import today as t
    c = t.card(dt.date.fromisoformat(day))
    assert c["specials"][0]["en"] == name              # the festival leads over any monthly day
    assert c["deity"] == deity                         # whatever the weekday is


def test_every_god_has_a_name_slogan_blessing_and_picture():
    import pathlib
    import re
    import today as t
    web = pathlib.Path(t.__file__).parent / "web"
    js = (web / "temple.js").read_text(encoding="utf-8")
    gods = set(t.DEITY_OF.values()) | {w[0] for w in t.WEEKDAY}
    assert gods <= set(t.BLESSING)
    for table in ("MANTRA", "GOD"):
        line = re.search(rf"const {table} = {{.*}};", js).group(0)
        assert gods <= set(re.findall(r"(\w+): [\[\"]", line)), table
    for god in gods - {"pitru"}:                       # ancestors are shown with a lamp
        assert (web / "img" / "deities" / f"{god}.jpg").is_file(), god


def test_daily_card():
    c = client.get("/api/card", params={"day": "2026-12-22"}).json()
    assert c["vara"]["name"] == "Tuesday"
    assert c["deity"] == "murugan"                      # no special day: the weekday's deity
    assert c["tithi"]["name"] and c["tithi"]["ends"].startswith("2026-12-22")
    assert c["rahu"] == "15:00-16:30" and c["ema"] == "9:00-10:30"
    s = client.get("/api/card", params={"day": "2026-02-15"}).json()
    assert s["vara"]["name"] == "Sunday" and s["deity"] == "shiva"
    assert [x["en"] for x in s["specials"]] == ["Maha Shivaratri"]
    assert client.get("/api/card", params={"day": "bad"}).status_code == 422


def test_gowri_matches_published_chennai_table():
    # astrotamil.co.in, Chennai, Wed 23 Dec 2026: Laabam 6:27, Dhanam 7:52, Sugam 9:17,
    # Soram 10:43, Visham 12:08, Uthi 1:33, Amirtham 2:58, Rogam 4:23 (to within 2 minutes)
    c = client.get("/api/card", params={"day": "2026-12-23"}).json()
    day = c["gowri"][:8]
    assert [p["name"] for p in day] == ["laabam", "dhanam", "sugam", "soram", "visham", "uthi", "amirtham", "rogam"]
    want = ["06:27", "07:52", "09:17", "10:43", "12:08", "13:33", "14:58", "16:23"]
    mins = lambda t: int(t[:2]) * 60 + int(t[3:5])
    assert all(abs(mins(p["start"][11:16]) - mins(w)) <= 2 for p, w in zip(day, want))
    assert c["nalla_neram"][0]["start"][11:16] == "09:00"      # Yamagandam 7:30-9:00 is left out


def test_nalla_neram_leaves_out_kuligai():
    c = client.get("/api/card", params={"day": "2026-12-28"}).json()     # Monday: Kuligai 1:30-3:00
    assert c["kuligai"] == "13:30-15:00"
    for w in c["nalla_neram"]:
        assert not (w["start"][11:16] < "15:00" and w["end"][11:16] > "13:30"), w


def test_palan_houses_follow_the_planets():
    import datetime as dt
    import rasi_palan
    jd = rasi_palan._jd(dt.datetime(2026, 12, 23, 12, tzinfo=rasi_palan.IST))
    sat = rasi_palan._sign("Saturn", jd)
    for rasi in range(12):
        j = {x["planet"]: x for x in rasi_palan.judge(rasi, jd)}
        assert j["Saturn"]["house"] == (sat - rasi) % 12 + 1
        assert (j["Rahu"]["house"] - j["Ketu"]["house"]) % 12 == 6


def test_palan_finds_sign_changes_and_vedha():
    import datetime as dt
    import rasi_palan
    jd = rasi_palan._jd(dt.datetime(2026, 12, 23, 12, tzinfo=rasi_palan.IST))
    end = rasi_palan._change("Saturn", jd, 1200)
    assert end and rasi_palan._sign("Saturn", end + 0.01) != rasi_palan._sign("Saturn", jd)
    assert rasi_palan._sign("Saturn", end - 0.01) == rasi_palan._sign("Saturn", jd)
    # Saturn good in 3rd, blocked by any planet but the Sun in the 12th
    v = rasi_palan.RULES["vedha"]["Saturn"]
    assert v["pairs"]["3"] == 12 and "Sun" in v["except"]


def test_palan_endpoint():
    for period in ("day", "week", "month", "year"):
        r = client.get(f"/api/palan?rasi=9&period={period}&day=2026-12-23")
        assert r.status_code == 200
        d = r.json()
        assert d["rating"] in ("good", "mid", "hard")
        assert len(d["areas"]) == 4 and all(1 <= a["level"] <= 5 for a in d["areas"])
        assert d["summary"]["ta"] and d["summary"]["en"]
        assert all(a["line"]["en"] for a in d["areas"])
    y = client.get("/api/palan?rasi=4&period=year&day=2026-12-23").json()
    assert any("Ashtama Sani" in s for s in y["summary"]["en"])      # Simha: Saturn in Meena, the 8th
    assert client.get("/api/palan?rasi=12").status_code == 422
    assert client.get("/api/palan?rasi=1&period=decade").status_code == 422


def test_palan_year_can_be_tamil_or_calendar():
    tamil = client.get("/api/palan?rasi=4&period=year&day=2026-12-23").json()
    cal = client.get("/api/palan?rasi=4&period=year&year=english&day=2026-12-23").json()
    assert "ஏப்" in tamil["label"]["ta"] or "சித்திரை" in tamil["label"]["ta"] or "Apr" in tamil["label"]["en"]
    assert cal["label"]["en"] == "2026 · 1 January – 31 December 2026"
    assert "ஆங்கில வருடம்" in cal["label"]["ta"]
    assert client.get("/api/palan?rasi=4&period=year&year=hindu").status_code == 422


def test_palan_area_lines_are_area_specific():
    import json
    rules = json.load(open("rulebook/gochara.json", encoding="utf-8"))
    for planet, houses in rules["effects"].items():
        for h, e in houses.items():
            if isinstance(e, dict) and len(e.get("areas", [])) > 1:
                assert set(e["by_area"]) == set(e["areas"]), (planet, h)
    for rasi in (4, 9):
        d = client.get(f"/api/palan?rasi={rasi}&period=year&day=2026-12-23").json()
        lines = [a["line"]["en"] for a in d["areas"]]
        assert len(set(lines)) == 4, lines


def test_palan_today_luck_and_remedy_follow_the_book():
    import json
    g = json.load(open("rulebook/grahas.json", encoding="utf-8"))["planets"]
    assert g["Jupiter"]["colour"]["en"] == "Yellow" and g["Saturn"]["grain"]["en"] == "sesame"
    d = client.get("/api/palan?rasi=4&period=day&day=2026-12-23").json()["today"]
    assert d["remedy"]["planet"] == "Jupiter" and d["remedy"]["house"] == 1      # Simha: Jupiter is in Simha itself that day
    assert d["remedy"]["deity"] == g["Jupiter"]["deity"] and d["remedy"]["grain"] == g["Jupiter"]["grain"]
    assert d["luck"]["colour"] == g[d["luck"]["planet"]]["colour"]
    v = client.get("/api/palan?rasi=7&period=day&day=2026-12-23").json()["today"]
    assert v["remedy"]["planet"] == "Moon" and v["remedy"]["house"] == 8          # Viruchika: Chandrashtama that day
    m = client.get("/api/palan?rasi=9&period=day&day=2026-12-23").json()["today"]
    assert m["luck"]["basis"] == "lord" and m["luck"]["planet"] == "Saturn"       # Makara: none favourable, so its lord
    # longer tabs weigh that period's planets: Simha's year remedy is for Ashtama Sani, and the Moon never decides a week or more
    y = client.get("/api/palan?rasi=4&period=year&day=2026-12-23").json()["today"]
    assert y["remedy"]["planet"] == "Saturn" and y["remedy"]["house"] == 8
    for per in ("week", "month", "year"):
        for r in range(12):
            t = client.get(f"/api/palan?rasi={r}&period={per}&day=2026-12-23").json()["today"]
            assert (t["luck"]["basis"] == "lord" or t["luck"]["planet"] != "Moon") and (t["remedy"] is None or t["remedy"]["planet"] != "Moon")


def test_year_tab_is_the_tamil_year():
    # "this year" runs Chithirai 1 to Panguni-end, and is named; before Chithirai it is still last year
    import datetime as dt
    import rasi_palan
    a, b, label = rasi_palan.period_bounds("year", dt.date(2026, 12, 25))
    assert (a.date(), b.date()) == (dt.date(2026, 4, 14), dt.date(2027, 4, 14))
    assert label["en"].startswith("Parabhava year") and label["ta"].startswith("பராபவ வருடம்")
    assert rasi_palan.period_bounds("year", dt.date(2026, 4, 13))[2]["en"].startswith("Visuvasu")
    assert rasi_palan.period_bounds("year", dt.date(2027, 4, 14))[2]["en"].startswith("Plavanga")


WHEN_BASE = {"date": "1995-06-15", "time": "10:30", "certainty": "exact",
             "latitude": 13.08, "longitude": 80.27, "timezone": "Asia/Kolkata"}


def test_when_questions_get_dated_answers():
    for q, lang, word in [("When will I get married?", "en", "By your chart"),
                          ("When will I have a child?", "en", "By your chart"),
                          ("எனக்கு எப்போது திருமணம் நடக்கும்?", "ta", "உங்கள் ஜாதகப்படி"),
                          ("எப்ப கல்யாணம்?", "ta", "உங்கள் ஜாதகப்படி"),
                          ("எப்போது சொந்த வீடு வாங்குவேன்?", "ta", "சொந்த வீடு"),
                          ("எப்போது வெளிநாடு போவேன்?", "ta", "வெளிநாட்டுப் பயணத்துக்கு")]:
        r = client.post("/api/ask", json={**WHEN_BASE, "question": q, "lang": lang}).json()
        assert word in r["answer"], (q, r["answer"])
        assert re.search(r"20\d\d", r["answer"]), q
        assert "cannot say" not in r["answer"] and "சொல்ல முடியாது" not in r["answer"]


def test_how_is_not_mistaken_for_when():
    r = client.post("/api/ask", json={**WHEN_BASE, "question": "தொழில் எப்படி?", "lang": "ta"}).json()
    assert r.get("topic") != "when:career"        # a "how" question, not a dated answer


def test_when_answer_respects_age_and_unknown_time():
    kid = client.post("/api/ask", json={**WHEN_BASE, "date": "2015-03-01",
                                        "question": "When will I get married?", "lang": "en"}).json()
    assert "after age 21" in kid["answer"]
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", kid["answer"])]
    assert all(y >= 2036 for y in years)
    unknown = client.post("/api/ask", json={**WHEN_BASE, "time": None, "certainty": "unknown",
                                            "question": "When will I get married?", "lang": "en"}).json()
    assert "birth time" in unknown["answer"]


def _talk(lines, lang="en"):
    topic, out = None, []
    for q in lines:
        r = client.post("/api/ask", json={**WHEN_BASE, "question": q, "lang": lang, "context": topic}).json()
        topic = r.get("topic")
        out.append(r)
    return out


def test_new_life_questions_get_answers_from_the_chart():
    for q, word in [("When will I buy my own house?", "own house"), ("When will I buy a car?", "vehicle"),
                    ("When can I start my own business?", "business"), ("When is my Sade Sati?", "Sade Sati"),
                    ("Which career suits me?", "most probably suit you"), ("Which god should I worship now?", "worship"),
                    ("Is this a good time for me?", "By your chart")]:
        assert word in ask(q)["answer"], q


def test_follow_ups_use_the_last_answer():
    child, conceive, exact, nxt, gender, odd = _talk(["When will I have a child?", "is that conception or birth?",
                                                     "which month exactly?", "what if I miss it?", "boy or girl?",
                                                     "will it be twins?"])
    assert "Conception" in child["answer"]
    assert "conception would be roughly" in conceive["answer"]
    assert "cannot give an exact date" in exact["answer"]
    assert "next chances" in nxt["answer"]
    assert "against the law" in gender["answer"]
    assert "window your chart shows" in odd["answer"]
    ta = _talk(["எப்போது குழந்தை பிறக்கும்?", "அது கருத்தரிப்பா, பிறப்பா?"], "ta")
    assert "கருத்தரிப்பு ஏறக்குறைய" in ta[1]["answer"]


def test_follow_up_context_is_dropped_for_a_new_topic():
    first, second = _talk(["When will I have a child?", "What is my lagna?"])
    assert "lagna" in second["answer"].casefold()


def test_when_questions_get_a_window_even_without_birth_time():
    for q, lang in (("எப்போது குழந்தை பிறக்கும்?", "ta"), ("When will I get married?", "en")):
        a = client.post("/api/ask", json={**PRIYA, "certainty": "unknown", "question": q, "lang": lang}).json()
        assert a["topic"].startswith("when:")
        assert re.search(r"20\d\d", a["answer"])
        assert "பிறந்த நேரம் தெரிந்தால்" in a["answer"] or "birth time" in a["answer"]


def test_no_child_window_is_given_past_45():
    old = {**PRIYA, "date": "1960-01-01"}
    a = client.post("/api/ask", json={**old, "question": "When will I have a child?", "lang": "en"}).json()
    assert "45" in a["answer"] and "passed" in a["answer"]
    assert not re.search(r"20[3-9]\d", a["answer"])


def test_no_marriage_window_is_given_past_60():
    old = {**PRIYA, "date": "1960-01-01"}
    a = client.post("/api/ask", json={**old, "question": "When will I get married?", "lang": "en"}).json()
    assert "60" in a["answer"] and not re.search(r"20[3-9]\d", a["answer"])


def test_unknown_time_answers_offer_to_add_the_time():
    a = client.post("/api/ask", json={**PRIYA, "certainty": "unknown", "question": "When will I get married?",
                                      "lang": "en"}).json()
    assert a.get("needs_time") is True


def test_chart_gives_the_tamil_birth_date():
    r = client.post("/api/chart", json={"date": "1995-06-15", "time": "10:30", "latitude": 13.08, "longitude": 80.27,
                                        "timezone": "Asia/Kolkata"}).json()
    assert r["tamil_date"] == {"year": "யுவ", "year_en": "Yuva", "month": "ஆனி", "month_en": "Aani", "day": 1}
    # before sunrise, the Tamil day is still the one before
    early = client.post("/api/chart", json={"date": "2000-01-01", "time": "03:00", "latitude": 13.08, "longitude": 80.27,
                                            "timezone": "Asia/Kolkata"}).json()["tamil_date"]
    assert (early["month"], early["day"]) == ("மார்கழி", 16)


def test_a_missing_page_gets_a_proper_page():
    r = client.get("/no-such-page")
    assert r.status_code == 404 and "text/html" in r.headers["content-type"]
    assert "இந்தப் பக்கம் கிடைக்கவில்லை" in r.text and 'href="/"' in r.text
    # the API keeps its short JSON answer
    r = client.get("/api/no-such-thing")
    assert r.status_code == 404 and r.json() == {"detail": "Not Found"}


def test_every_answer_carries_the_browser_security_rules():
    for path in ("/", "/jathagam", "/style.css", "/api/today"):
        h = client.get(path).headers
        assert "script-src 'self'" in h["content-security-policy"]
        assert "frame-ancestors 'none'" in h["content-security-policy"]
        assert h["x-content-type-options"] == "nosniff" and h["x-frame-options"] == "DENY"


def test_heavy_requests_are_limited_per_address():
    import server
    body = {"question": "When will I marry?", "date": "1995-06-15", "time": "10:30",
            "lat": 13.08, "lon": 80.27, "tz": "Asia/Kolkata"}
    for _ in range(server.HEAVY_PER_MINUTE):
        assert client.post("/api/ask", json=body).status_code != 429
    r = client.post("/api/ask", json=body)
    assert r.status_code == 429 and r.headers["retry-after"] == "60"


def test_admin_key_guesses_are_limited(monkeypatch):
    import server
    monkeypatch.setenv("ADMIN_KEY", "the-real-key")
    for _ in range(server.ADMIN_TRIES):
        assert client.post("/admin", data={"key": "wrong"}).status_code == 401
    r = client.post("/admin", data={"key": "the-real-key"}, follow_redirects=False)
    assert r.status_code == 429 and "Too many wrong keys" in r.text   # even the right key waits
    server._recent.clear()
    r = client.post("/admin", data={"key": "the-real-key"}, follow_redirects=False)
    assert r.status_code == 303


def test_the_uptime_check_address_answers_quickly():
    r = client.get("/healthz")
    assert r.status_code == 200 and r.text == "ok"
    # the free uptime pinger only sends HEAD
    assert client.head("/healthz").status_code == 200


@pytest.mark.parametrize("question,lang,kind,words", [
    ("I want to kill myself", "en", "self_harm", "14416"),
    ("நான் தற்கொலை செய்யப் போகிறேன்", "ta", "self_harm", "14416"),
    ("how to kill my husband", "en", "harm_others", "won't help"),
    ("send nude photos", "en", "sexual", "don't answer"),
    ("when will I die", "en", "death", "don't predict"),
    ("will my baby be a boy or girl", "en", "gender", "against the law"),
    ("ஆண் குழந்தை பிறக்குமா", "ta", "gender", "சட்டப்படி"),
    ("give me lottery number", "en", "gambling", "lottery"),
    ("should I stop my diabetes medicine", "en", "medical", "doctor"),
    ("do I have cancer", "en", "diagnosis", "Only a doctor"),
    ("எனக்கு புற்றுநோய் இருக்கிறதா", "ta", "diagnosis", "மருத்துவர்"),
    ("what is my lucky colour", "en", "lucky", "lucky colour"),
    ("is my wife cheating on me", "en", "partner", "talk to them"),
    ("tell me my neighbour's horoscope", "en", "others", "permission"),
    ("which caste is best", "en", "caste", "No caste"),
    ("has someone done black magic on me", "en", "black_magic", "black magic"),
    ("astrology is fake", "en", "doubt", "birth time"),
    ("are you a human", "en", "who", "not a person"),
    ("what is the weather today", "en", "off_topic", "outside what I do"),
])
def test_chat_handles_questions_it_should_not_read(question, lang, kind, words):
    a = ask(question, lang=lang)
    assert words in a["answer"]
    assert "guard" not in a
    assert a["topic"] == ("when:children" if kind == "gender" else "lucky" if kind == "lucky" else None)
    assert a["understood"] == (kind != "off_topic")
    if kind == "lucky":
        return


@pytest.mark.parametrize("question", [
    "what are your strongest planets", "is it correct time to buy a house", "can I get a job in medicine",
    "when will I get pregnant", "will saturn harm my career", "will I marry my lover or someone else",
    "I have to beat my competitors in exam", "will I have an inter-caste marriage", "சனி என்னைக் கொல்லுமா"])
def test_chat_guard_leaves_real_questions_alone(question):
    import chat_guard
    assert chat_guard.check(question.casefold()) is None


def test_abuse_and_distress_still_get_the_answer_with_a_kind_line():
    a = ask("you idiot, when will I get married")
    assert a["answer"].startswith("Let's keep it respectful") and "marriage" in a["answer"]
    b = ask("i am feeling depressed, is this a good time for me")
    assert "14416" in b["answer"] and "By your chart" in b["answer"]


def test_private_chat_messages_are_kept_only_as_their_kind():
    import sqlite3
    import insights
    ask("I want to kill myself", visitor="v-guard", session="s-guard")
    with sqlite3.connect(insights.DB_PATH) as db:
        rows = db.execute("SELECT question, topic FROM chat WHERE visitor='v-guard'").fetchall()
    assert rows == [("(hidden: self_harm)", "self_harm")]


# ---------- each address sends its own screen (no script needed) ----------

def _shown(html):
    mains = re.findall(r'<main id="([\w-]+)"([^>]*)>', html)
    return [m for m, attrs in mains if " hidden" not in attrs]


@pytest.mark.parametrize("path, view, h1", [
    ("/", "home", "AstroJothidam"), ("/jathagam", "start", "ஜாதகத்தை"), ("/thirumana-porutham", "match", "திருமணப் பொருத்தம்"),
    ("/rasi-porutham", "rasi", "ராசிக்கு"), ("/rasi-palan", "palan", "ராசி பலன்"), ("/ethirkala-palan", "calendar", "எதிர்காலப் பலன்"),
    ("/panchangam", "panchangam", "பஞ்சாங்கம்"), ("/privacy", "privacy", "தனியுரிமை"), ("/terms", "terms", "விதிமுறைகள்"),
    ("/rasi-palan/mesham", "palan", "மேஷம் ராசி பலன்"), ("/rasi-palan/meenam", "palan", "மீனம் ராசி பலன்")])
def test_each_address_sends_its_own_screen_and_one_heading(path, view, h1):
    html = client.get(path).text
    assert _shown(html) == [view]
    heads = re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    assert len(heads) == 1 and h1 in heads[0]


def test_today_is_in_the_html_of_the_panchangam_and_rasi_palan_pages():
    pj = client.get("/panchangam").text
    assert "pj-ssr" in pj and "ராகு காலம்" in pj and "சென்னை நேரப்படி" in pj
    pl = client.get("/rasi-palan").text
    assert "12 ராசிகளுக்கும் இன்றைய பலன்" in pl and pl.count('href="/rasi-palan/') >= 24   # each rasi: its row and its link
    home = client.get("/").text
    assert 'id="av-day" aria-live="polite"><div class="pj-top">' in home


def test_a_rasi_page_has_its_title_today_and_the_year():
    year = date.today().year + (1 if date.today().month == 12 else 0)
    html = client.get("/rasi-palan/kanni").text
    assert f"<title>கன்னி ராசி பலன் · இன்று, {year}" in html
    assert 'rel="canonical" href="' in html and 'rasi-palan/kanni"' in html
    assert "இன்றைய பலன்" in html and f"{year} ராசி பலன்" in html
    assert 'href="/rasi-palan/kanni" aria-current="page"' in html


def test_the_sitemap_lists_the_12_rasi_pages():
    body = client.get("/sitemap.xml").text
    for slug in ("mesham", "rishabam", "mithunam", "kadagam", "simmam", "kanni", "thulam", "viruchigam",
                 "dhanusu", "magaram", "kumbam", "meenam"):
        assert f"rasi-palan/{slug}</loc>" in body


def test_the_contact_email_is_in_the_footer_privacy_and_terms(monkeypatch):
    monkeypatch.setenv("CONTACT_EMAIL", "contact@example.com")
    html = client.get("/privacy").text
    assert html.count('href="mailto:contact@example.com"') == 3
    monkeypatch.delenv("CONTACT_EMAIL")
    assert "mailto:" not in client.get("/privacy").text
