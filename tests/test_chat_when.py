"""The question box: Tamil typed in English letters, the same dates in both languages,
and the same months as the forecast page."""
import re

import pytest

import readings
import server
from rulebook import timing

PEOPLE = [("1990-02-11", "05:45", 9.92, 78.12), ("2001-12-25", "21:40", 11.0, 76.96), ("1998-06-18", "08:10", 9.92, 78.12)]
YEARS = re.compile(r"\b20\d\d\b")


def _chart(date, time, lat, lon):
    return server.calculate(server.ChartRequest(date=date, time=time, latitude=lat, longitude=lon, timezone="Asia/Kolkata"))


def _ask(question, lang, person=PEOPLE[0]):
    chart, now = _chart(*person)
    return readings.answer(question, chart, "exact", now, lang, None, lambda: [])


@pytest.mark.parametrize("question, topic", [
    ("enaku epo kalyanam", "when:marriage"), ("enakku kalyanam eppo", "when:marriage"),
    ("enakku velai eppo kidaikum", "when:career"), ("enaku velai eppo kidaikkum", "when:career")])
def test_tamil_typed_in_english_letters_is_understood(question, topic):
    for lang in ("ta", "en"):
        r = _ask(question, lang)
        assert r["topic"] == topic and r.get("understood", True)


@pytest.mark.parametrize("person", PEOPLE)
def test_marriage_dates_are_the_same_in_english_and_tamil(person):
    en = _ask("When will I marry?", "en", person)["answer"]
    ta = _ask("எனக்கு எப்போது திருமணம்?", "ta", person)["answer"]
    assert YEARS.findall(en) == YEARS.findall(ta)


def test_a_far_window_also_names_the_nearest_fair_months():
    # this chart's next good marriage window is in 2030 and the forecast has no good months before it
    r = _ask("When will I marry?", "en")["answer"]
    assert "December 2030" in r and "nearest fair months" in r


@pytest.mark.parametrize("person", PEOPLE)
def test_the_months_named_agree_with_the_forecast_page(person):
    """Good months the chat names come from the forecast page; best months it does not mark good are said so."""
    chart, now = _chart(*person)
    cal = timing.calendar(chart, now.date(), 24)
    good = {m["month"] for m in cal["months"] if m["areas"]["relationships"]["rating"] == "good"}
    answer = readings.answer("When will I marry?", chart, "exact", now, "en", None, lambda: [])["answer"]
    line = next((x for x in answer.split("\n") if "good months for this" in x), "")
    named = re.findall(r"([A-Z][a-z]+ 20\d\d)", line)
    import datetime as dt
    for name in named:
        month = dt.datetime.strptime(name, "%B %Y").strftime("%Y-%m")
        assert month in good
    best = re.search(r"The best of it is ([A-Z][a-z]+ 20\d\d)", answer)
    if best:
        first = dt.datetime.strptime(best.group(1), "%B %Y").strftime("%Y-%m")
        in_range = first in {m["month"] for m in cal["months"]}
        if in_range and first not in good:
            assert "On the forecast page" in answer
