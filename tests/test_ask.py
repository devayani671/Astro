"""The question box: whatever people commonly ask gets an answer of its own (readings_ask.py)."""
import re
from datetime import datetime, timezone

import pytest

import readings
import readings_ask
import server
from tests.tamil_check import ASKED

NOW = datetime(2026, 12, 29, 6, tzinfo=timezone.utc)
PEOPLE = [("1995-08-14", "09:20"), ("1962-03-02", "23:10"), ("2009-11-30", "04:45")]
ENGLISH = ["How will 2027 be for me?", "How is next year for me?", "How is next month?", "How is today for me?", "How will this week be?",
           "When will my problems end?", "When will I have peace of mind?", "Will I win my court case?", "When will I clear my debts?",
           "Love marriage or arranged marriage?", "How will my wife be?", "Why is my marriage delayed?", "How will my married life be?",
           "Will I get divorced?", "Will I get a government job?", "Should I change my job?", "Will I get a job abroad?", "Will I become rich?",
           "Should I invest in stocks?", "Should I sell my house?", "How is my health?", "Will I pass my exam?", "Which temple should I visit?",
           "Which gemstone should I wear?", "How is Guru peyarchi for me?", "Tell me about myself", "Is my horoscope good?", "How is my future?",
           "When will my son get married?", "Should I change my name?", "Will I be famous?", "How are my friends?"]


def _chart(person, certainty="exact"):
    return server.calculate(server.ChartRequest(date=person[0], time=person[1] if certainty != "unknown" else None, certainty=certainty,
                                                latitude=13.08, longitude=80.27, timezone="Asia/Kolkata"))[0]


def _ask(q, lang, chart, certainty="exact"):
    return readings.answer(q, chart, certainty, NOW, lang, None, lambda: [chart])


@pytest.mark.parametrize("person", PEOPLE)
@pytest.mark.parametrize("certainty", ["exact", "unknown"])
def test_everyday_questions_are_understood_and_answered(person, certainty):
    chart = _chart(person, certainty)
    for lang, questions in (("ta", ASKED), ("en", ENGLISH)):
        for q in questions:
            r = _ask(q, lang, chart, certainty)
            assert r["understood"] and len(r["answer"]) > 40, (q, r["answer"])
            assert r["topic"], q
            assert "None" not in r["answer"] and "{" not in r["answer"] and not re.search(r"\n\s*\n|  |,\s*\.|: \.", r["answer"]), (q, r["answer"])
            if lang == "en":
                assert not re.search("[\u0b80-\u0bff]", r["answer"]), (q, r["answer"])


@pytest.mark.parametrize("question, topic", [
    ("2027 epdi irukum", "year"), ("adutha varusham epdi", "year"), ("puthandu palan", "year"), ("2027 ராசி பலன்", "year"), ("kashtam eppo theerum", "better"),
    ("kadan eppo theerum", "when:money"), ("govt job kidaikuma", "when:career"), ("en character epdi", "me"), ("nalaiku epdi", "day"),
    ("march 2027 epdi irukum", "month"), ("tell me my marriage date", "when:marriage"), ("கடனை எப்போது அடைப்பேன்?", "when:money"),
    ("எந்த கோவிலுக்கு போகணும்", "temple"), ("எனக்கு ஏழரைச் சனி எப்போது?", "sadesati"), ("What is my lagna?", None)])
def test_other_ways_of_asking(question, topic):
    assert _ask(question, "ta", _chart(PEOPLE[0]))["topic"] == topic


def test_a_year_answer_names_months_and_never_contradicts_itself():
    for person in PEOPLE:
        chart = _chart(person)
        for y in (2027, 2030):
            text = _ask(f"How will {y} be for me?", "en", chart)["answer"]
            assert str(y) in text and re.search("January|February|March|April|May|June|July|August|September|October|November|December", text)
            best = re.search(r"best chances: (.*)\.", text)
            low = " ".join(re.findall(r"(?:About average|extra care): (.*)\.", text))
            assert not best or not [w for w in ("marriage", "money") if w in best[1] and w in low], text


def test_a_named_year_gets_a_straight_yes_or_no_first():
    text = _ask("Will I get married in 2027?", "en", _chart(PEOPLE[0]))["answer"]
    assert "2027" in text.split("\n")[0]


def test_a_question_nobody_foresaw_still_gets_the_present_reading_and_is_noted():
    r = _ask("நான் எங்கே வாழ்வேன்?", "ta", _chart(PEOPLE[0]))
    assert not r["understood"] and "உங்கள் ஜாதகப்படி" in r["answer"]      # listed for the owner on /admin


def test_careful_questions_stay_careful():
    chart = _chart(PEOPLE[0])
    assert "adviser" in _ask("Should I invest in stocks?", "en", chart)["answer"]
    assert "won't say" in _ask("Will I win my court case?", "en", chart)["answer"]
    assert "won't say" in _ask("Will I get divorced?", "en", chart)["answer"]
    assert _ask("When will I die?", "en", chart)["guard"] == "death"


def test_every_kind_has_a_reply():
    kinds = {name for name, _ in readings_ask.PATTERNS}
    known = set(readings_ask.REPLIES) | set(readings_ask.RELIEF) | {"colour"} | (set(readings_ask.EVENT_OF) & set(readings_ask.LEAD))
    assert kinds <= known, kinds - known
