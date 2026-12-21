from datetime import date, datetime, timedelta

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
    assert message in response.json()["detail"]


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
    ("When does my dasha end?", "2027-12-02"),
    ("What is the next sub-period?", "Ketu"),
    ("Tell me about Saturn", "own sign"),
    ("What does the 7th house mean?", "marriage"),
    ("tenth house", "Cancer"),
    ("Tell me about my career", "10th house"),
    ("When will I get married?", "cannot say that a specific event"),
    ("Which planets are strong?", "Saturn (own sign)"),
    ("what is a dasha", "A planet's period"),
    ("what is navamsa?", "second chart"),
    ("hello", "not AI"),
])
def test_chat_answers_from_the_chart(question, expected):
    reply = ask(question)
    assert expected in reply["answer"], reply["answer"]
    assert 1 <= len(reply["suggestions"]) <= 4


def test_chat_admits_when_it_does_not_understand():
    assert "did not understand" in ask("purple monkey dishwasher")["answer"]


def test_chat_never_predicts():
    for q in ("Will I be rich?", "when will I get a job", "is 2027 a good year"):
        assert "cannot say that a specific event" in ask(q)["answer"], q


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
    assert "Venus – Mercury period until 2027-12-02" in life["headline"]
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
    assert "சுக்கிர தசை உங்கள் 10-ஆம் வீட்டில்" in areas["career"]["text"]
    assert "02 டிசம்பர் 2027" in plain["life"]["headline"]
    assert len(plain["glossary"]) == len(english["glossary"])


def test_tamil_readings_need_a_birth_time():
    plain = post(time=None, certainty="unknown").json()["plain_ta"]
    assert plain["life"]["available"] is False and plain["placements"] == []


@pytest.mark.parametrize("question,expected", [
    ("என் லக்னம் என்ன?", "துலாம்"),
    ("என் ராசி என்ன?", "ரேவதி"),
    ("எந்த தசை நடக்கிறது?", "சுக்கிர தசை"),
    ("தசை என்றால் என்ன?", "ஒரு கிரகத்தின் காலம்"),
    ("தொழில் எப்படி?", "10-ஆம் வீட்டை"),
    ("சனி பற்றிச் சொல்லுங்கள்", "ஆட்சி"),
    ("7-ஆம் வீடு என்றால் என்ன?", "திருமணம்"),
    ("எந்தக் கிரகங்கள் வலுவானவை?", "சனி (ஆட்சி)"),
    ("என் காலம் எப்போது முடிகிறது?", "02 டிசம்பர் 2027"),
    ("எனக்கு எப்போது திருமணம் நடக்கும்?", "நடக்கும் என்றோ"),
    ("செவ்வாய் நல்லதா?", "நல்லதா கெட்டதா"),
    ("hello", "AI அல்ல"),
    ("Tell me about Saturn", "ஆட்சி"),
])
def test_tamil_chat_answers_in_tamil(question, expected):
    reply = ask_ta(question)
    assert expected in reply["answer"], reply["answer"]
    assert 1 <= len(reply["suggestions"]) <= 4
    assert all("\u0b80" <= ch <= "\u0bff" for ch in reply["suggestions"][0][:1])


def test_tamil_chat_admits_when_it_does_not_understand():
    assert "புரியவில்லை" in ask_ta("purple monkey dishwasher")["answer"]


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
    ("is mars dosham bad", "not a verdict"),
    ("Which yogas do I have?", "Yogakaraka"),
    ("what is my tithi", "Panchami"),
    ("tell me my panchangam", "Taitila"),
])
def test_chat_answers_stage_two_questions(question, expected):
    assert expected in ask(question)["answer"]


@pytest.mark.parametrize("question,expected", [
    ("எனக்குச் செவ்வாய் தோஷம் உள்ளதா?", "தோஷ வீடுகளில்"),
    ("என் ஜாதகத்தில் என்ன யோகங்கள் உள்ளன?", "யோககாரகன்"),
    ("என் திதி என்ன?", "பஞ்சமி"),
    ("பஞ்சாங்கம் சொல்லுங்கள்", "தைதுலை"),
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
