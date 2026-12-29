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
SKIP = {"testimonials.json", "readings_ask_words.py"}   # the second holds search patterns, not text people read
SOURCE_GLOBS = ["*.py", "rulebook/*.py", "rulebook/*.json", "web/*.js", "web/*.html", "web/*.json"]

ASKED = [   # everyday questions (readings_ask.py)
    "அடுத்த வருடம் எப்படி இருக்கும்?", "2028 எப்படி இருக்கும்?", "2027-இல் எனக்குத் திருமணம் நடக்குமா?", "அடுத்த மாதம் எப்படி?", "இன்று எனக்கு எப்படி?",
    "இந்த வாரம் எப்படி?", "மன நிம்மதி எப்போது கிடைக்கும்?", "வழக்கில் வெற்றி கிடைக்குமா?", "எதிரிகள் தொல்லை தீருமா?", "கடன் எப்போது தீரும்?",
    "காதல் திருமணமா?", "என் மனைவி எப்படி இருப்பார்?", "திருமணம் ஏன் தாமதமாகிறது?", "திருமண வாழ்க்கை எப்படி இருக்கும்?", "விவாகரத்து ஆகுமா?",
    "இரண்டாம் திருமணம் எப்போது?", "அரசு வேலை கிடைக்குமா?", "வேலை மாறலாமா?", "வெளிநாட்டு வேலை கிடைக்குமா?", "நான் பணக்காரன் ஆவேனா?",
    "பங்குச்சந்தையில் முதலீடு செய்யலாமா?", "வீடு விற்பனை ஆகுமா?", "நிலம் வாங்கலாமா?", "உடல்நலம் எப்படி இருக்கும்?", "தேர்வில் வெற்றி பெறுவேனா?",
    "எந்தக் கோயிலுக்குப் போக வேண்டும்?", "எந்த ரத்தினம் அணியலாம்?", "குரு பெயர்ச்சி எப்படி?", "சனிப் பெயர்ச்சி எப்படி?", "ராகு கேது பெயர்ச்சி எப்படி?",
    "என் குணம் எப்படி?", "என் ஜாதகம் நல்ல ஜாதகமா?", "என் மகனுக்கு எப்போது திருமணம்?", "பெயர் மாற்றலாமா?", "நல்ல நாள் எப்போது?", "நண்பர்கள் எப்படி?",
    "அப்பாவுடன் உறவு எப்படி?", "அம்மாவுடன் உறவு எப்படி?", "புகழ் கிடைக்குமா?"]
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
            if path.name == "chat_guard.py":   # its search patterns hold word stems and slang, not text people read
                sys.path.insert(0, str(ROOT))
                import chat_guard
                yield from _strings([chat_guard.REPLIES, chat_guard.PREFIX])
            elif path.name not in SKIP:
                yield path.read_text(encoding="utf-8")


def _units():
    """Every request the check makes, as plain data, so the work can be shared out between processes."""
    sys.path.insert(0, str(ROOT))
    import readings_ta
    start = dt.date(2026, 1, 1)
    days = [start + dt.timedelta(days=d) for d in range(0, 731, 7)]   # two years, weekly
    out = []
    for day in days:
        out.append(("get", "/api/card", {"day": str(day)}))
        out.append(("today", str(day), None))
        for rasi in range(12):
            out.append(("get", "/api/palan", {"rasi": rasi, "period": "day", "day": str(day)}))
    for day in days[::4]:
        for rasi in range(12):
            for period in ("week", "month", "year"):
                out.append(("get", "/api/palan", {"rasi": rasi, "period": period, "day": str(day)}))
    out.append(("get", "/api/rasi-porutham", {}))
    for bride in range(12):
        for groom in range(12):
            out.append(("get", "/api/rasi-stars", {"bride": bride, "groom": groom}))
    questions = list(readings_ta.SUGGESTIONS) + [
        "என் லக்னாதிபதி யார்?", "சுக்கிரன் நல்லவரா கெட்டவரா?", "எனக்கு செவ்வாய் தோஷம் இருக்கிறதா?",
        "என் நட்சத்திரம் என்ன?", "யோகம் இருக்கிறதா?", "நவாம்சம் என்றால் என்ன?", "xyz"]
    bodies = []
    for date, time, lat, lon, tz in PEOPLE:
        body = {"date": date, "time": time, "latitude": lat, "longitude": lon, "timezone": tz}
        bodies.append(body)
        for extra in ({}, {"certainty": "approx"}, {"time": None, "certainty": "unknown"}):
            out.append(("post", "/api/chart", {**body, **extra}))
        for months in (12, 24):
            out.append(("post", "/api/calendar", {**body, "months": months}))
        for q in questions + ASKED[len(bodies) % 3::3]:      # a third of the everyday ones for each person
            out.append(("post", "/api/ask", {**body, "question": q, "lang": "ta"}))
    for i, bride in enumerate(bodies):
        for groom in bodies[i + 1::3]:
            out.append(("post", "/api/match", {"bride": bride, "groom": groom}))
    return out


def generated_texts(part: int = 0, parts: int = 1):
    """Run the site's own endpoints over many days, signs, charts and couples
    (every parts-th request, starting at part, when the work is shared out)."""
    sys.path.insert(0, str(ROOT))
    # its questions go to a throwaway file, never to data/insights.db (run on its own, it skips conftest)
    import os, tempfile
    os.environ["INSIGHTS_DB"] = str(Path(tempfile.mkdtemp()) / "insights-check.db")
    import insights
    insights.DB_PATH = Path(os.environ["INSIGHTS_DB"])
    from fastapi.testclient import TestClient
    from server import app
    import today as today_panchangam

    client = TestClient(app)
    for kind, url, data in _units()[part::parts]:
        if kind == "today":
            day = dt.date.fromisoformat(url)
            yield from _strings(today_panchangam.today(dt.datetime.combine(day, dt.time(6, 30), today_panchangam.IST)))
        elif kind == "get":
            yield from _strings(client.get(url, params=data).json())
        else:
            yield from _strings(client.post(url, json=data).json())


def _check_part(part: int, parts: int) -> dict[str, set[str]]:
    return problems(generated_texts(part, parts), known_words())


def check() -> dict[str, set[str]]:
    """The whole check, with the site's text made in several processes at once (same coverage, less waiting)."""
    import os
    from concurrent.futures import ProcessPoolExecutor
    parts = max(1, min(6, (os.cpu_count() or 2) - 1))
    found = problems(source_texts(), known_words())
    with ProcessPoolExecutor(parts) as pool:
        for got in pool.map(_check_part, range(parts), [parts] * parts):
            for kind, items in got.items():
                found[kind] |= items
    return found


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
    found = check()
    for kind, items in found.items():
        print(f"## {kind} ({len(items)})")
        print(" ".join(sorted(items)))
