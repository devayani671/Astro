"""Spelling guard for every piece of Tamil the site can show.

The daily, weekly and chart texts are built at run time from sentence pieces
plus planet, house, star and date words, so a spelling slip can show up only
on some days or for some charts. This module produces the text for a wide
spread of days, signs, birth charts and couples, and for every Tamil string
in the source files, then checks it against two things:

* tamil_words.txt: the list of Tamil words a person has checked and found
  correctly spelt. A word that is not on it fails the test until someone
  checks it and adds it (python -m tests.tamil_check --new prints them).
* a few spelling rules that hold in any sentence: no broken letters
  (a vowel sign with no consonant, two vowel signs together) and the doubled
  consonant after அந்த / இந்த / எந்த (இந்தக் காலம், not இந்த காலம்).
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS_FILE = Path(__file__).with_name("tamil_words.txt")

WORD = re.compile(r"[\u0B80-\u0BFF]+")
BROKEN = re.compile(
    r"(?<![\u0B95-\u0BB9])[\u0BBE-\u0BCD]"   # vowel sign or pulli with no consonant before it
    r"|[\u0BBE-\u0BCC][\u0BBE-\u0BCD]"        # two vowel signs together
    r"|\u0BCD[\u0BBE-\u0BCD]")                # pulli followed by a vowel sign
NO_DOUBLE = re.compile(r"(?<![\u0B80-\u0BFF])([அஇஎ]ந்த) ([கசதப][\u0B80-\u0BFF]*)")

# Testimonials are other people's own words, quoted as they wrote them.
SKIP = {"testimonials.json"}
SOURCE_GLOBS = ["*.py", "rulebook/*.py", "rulebook/*.json", "web/*.js", "web/*.html", "web/*.json"]

PEOPLE = [  # date, time, latitude, longitude, timezone: spread over decades, places, seasons
    ("1948-03-02", "04:10", 13.0827, 80.2707, "Asia/Kolkata"),
    ("1955-07-19", "23:45", 9.9252, 78.1198, "Asia/Kolkata"),
    ("1961-11-08", "12:00", 11.0168, 76.9558, "Asia/Kolkata"),
    ("1967-01-26", "06:30", 10.7905, 78.7047, "Asia/Kolkata"),
    ("1972-05-14", "17:20", 8.7139, 77.7567, "Asia/Kolkata"),
    ("1976-09-30", "02:05", 12.9716, 77.5946, "Asia/Kolkata"),
    ("1980-12-12", "09:55", 19.0760, 72.8777, "Asia/Kolkata"),
    ("1983-04-03", "14:40", 28.6139, 77.2090, "Asia/Kolkata"),
    ("1986-08-21", "20:15", 1.3521, 103.8198, "Asia/Singapore"),
    ("1989-02-17", "07:05", 6.9271, 79.8612, "Asia/Colombo"),
    ("1991-06-09", "11:11", 51.5074, -0.1278, "Europe/London"),
    ("1993-10-25", "03:33", 40.7128, -74.0060, "America/New_York"),
    ("1995-08-15", "10:30", 13.0827, 80.2707, "Asia/Kolkata"),
    ("1997-03-28", "16:50", 11.6643, 78.1460, "Asia/Kolkata"),
    ("1999-12-31", "23:59", 13.0827, 80.2707, "Asia/Kolkata"),
    ("2001-07-04", "05:45", 25.2048, 55.2708, "Asia/Dubai"),
    ("2004-01-15", "13:25", 10.0889, 77.0595, "Asia/Kolkata"),
    ("2008-05-05", "08:08", -33.8688, 151.2093, "Australia/Sydney"),
    ("2012-09-17", "19:30", 3.1390, 101.6869, "Asia/Kuala_Lumpur"),
    ("2018-11-22", "00:40", 43.6532, -79.3832, "America/Toronto"),
]


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from _strings(v)


def source_texts():
    for pattern in SOURCE_GLOBS:
        for path in sorted(ROOT.glob(pattern)):
            if path.name not in SKIP:
                yield path.read_text(encoding="utf-8")


def generated_texts():
    """Run the site's own endpoints over many days, signs, charts and couples."""
    sys.path.insert(0, str(ROOT))
    from fastapi.testclient import TestClient
    from server import app
    import readings_ta
    import today as today_panchangam

    client = TestClient(app)
    start = dt.date(2026, 1, 1)
    days = [start + dt.timedelta(days=d) for d in range(0, 731, 7)]   # two years, weekly

    for day in days:
        yield from _strings(client.get("/api/card", params={"day": str(day)}).json())
        yield from _strings(today_panchangam.today(
            dt.datetime.combine(day, dt.time(6, 30), today_panchangam.IST)))
        for rasi in range(12):
            yield from _strings(client.get("/api/palan", params={
                "rasi": rasi, "period": "day", "day": str(day)}).json())
    for day in days[::4]:
        for rasi in range(12):
            for period in ("week", "month", "year"):
                yield from _strings(client.get("/api/palan", params={
                    "rasi": rasi, "period": period, "day": str(day)}).json())

    yield from _strings(client.get("/api/rasi-porutham").json())
    for bride in range(12):
        for groom in range(12):
            yield from _strings(client.get("/api/rasi-stars", params={
                "bride": bride, "groom": groom}).json())

    questions = list(readings_ta.SUGGESTIONS) + [
        "என் லக்னாதிபதி யார்?", "சுக்கிரன் நல்லவரா கெட்டவரா?", "எனக்கு செவ்வாய் தோஷம் இருக்கிறதா?",
        "என் நட்சத்திரம் என்ன?", "யோகம் இருக்கிறதா?", "நவாம்சம் என்றால் என்ன?", "xyz"]
    bodies = []
    for date, time, lat, lon, tz in PEOPLE:
        body = {"date": date, "time": time, "latitude": lat, "longitude": lon, "timezone": tz}
        bodies.append(body)
        for extra in ({}, {"certainty": "approx"}, {"time": None, "certainty": "unknown"}):
            yield from _strings(client.post("/api/chart", json={**body, **extra}).json())
        for months in (12, 24):
            yield from _strings(client.post("/api/calendar", json={**body, "months": months}).json())
        for q in questions:
            yield from _strings(client.post("/api/ask", json={**body, "question": q, "lang": "ta"}).json())
    for i, bride in enumerate(bodies):
        for groom in bodies[i + 1::3]:
            yield from _strings(client.post("/api/match", json={"bride": bride, "groom": groom}).json())


def all_texts():
    yield from source_texts()
    yield from generated_texts()


def known_words() -> set[str]:
    return set(WORDS_FILE.read_text(encoding="utf-8").split())


def problems(texts, words: set[str]) -> dict[str, set[str]]:
    found = {"unknown word": set(), "broken letter": set(), "missing doubled consonant": set()}
    for text in texts:
        for w in WORD.findall(text):
            if w not in words:
                found["unknown word"].add(w)
        for m in BROKEN.finditer(text):
            found["broken letter"].add(text[max(0, m.start() - 15):m.end() + 15])
        for m in NO_DOUBLE.finditer(text):
            found["missing doubled consonant"].add(m.group(0))
    return found


if __name__ == "__main__":
    # python -m tests.tamil_check --new   lists words not yet on the checked list
    found = problems(all_texts(), known_words())
    for kind, items in found.items():
        print(f"## {kind} ({len(items)})")
        print(" ".join(sorted(items)))
