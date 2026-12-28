"""Site insights: what visitors do, what they ask the chat, and what they tell us.

Stored in a Turso database (hosted SQLite) when TURSO_DATABASE_URL and
TURSO_AUTH_TOKEN are set, as on the live site; otherwise in a small SQLite
file (INSIGHTS_DB, default data/insights.db).
Names and birth details are stored only when the visitor ticks the consent box
on the birth form or the matching form (table "people"), and are deleted when they
press "Forget my details". Events, chat and feedback never hold them. A visitor is
only a random id made in their browser.
"""

import csv
import io
import json
import os
import re
import sqlite3
import threading
import time
from pathlib import Path

import turso

DB_PATH = Path(os.environ.get("INSIGHTS_DB", Path(__file__).with_name("data") / "insights.db"))
_lock = threading.Lock()
_conn = None   # a sqlite3 connection, or a turso.Connection on the live site

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY, ts REAL NOT NULL, visitor TEXT, session TEXT,
  page TEXT, name TEXT NOT NULL, label TEXT, detail TEXT, lang TEXT, width INTEGER, referrer TEXT);
CREATE INDEX IF NOT EXISTS events_ts ON events(ts);
CREATE TABLE IF NOT EXISTS chat (
  id INTEGER PRIMARY KEY, ts REAL NOT NULL, visitor TEXT, session TEXT,
  question TEXT NOT NULL, lang TEXT, topic TEXT, understood INTEGER);
CREATE INDEX IF NOT EXISTS chat_ts ON chat(ts);
CREATE TABLE IF NOT EXISTS feedback (
  id INTEGER PRIMARY KEY, ts REAL NOT NULL, visitor TEXT, session TEXT,
  kind TEXT NOT NULL, rating TEXT, text TEXT, question TEXT, page TEXT, lang TEXT);
CREATE INDEX IF NOT EXISTS feedback_ts ON feedback(ts);
CREATE TABLE IF NOT EXISTS people (
  id INTEGER PRIMARY KEY, ts REAL NOT NULL, visitor TEXT, session TEXT, source TEXT, role TEXT,
  gender TEXT, name TEXT, birth_date TEXT, birth_time TEXT, certainty TEXT, place TEXT, region TEXT,
  latitude REAL, longitude REAL, timezone TEXT);
CREATE INDEX IF NOT EXISTS people_visitor ON people(visitor);
"""
TABLES = {"events", "chat", "feedback", "people"}


LOCAL_PATH = Path(__file__).with_name("data") / "insights.db"


def _remote() -> tuple[str, str] | None:
    url, token = os.environ.get("TURSO_DATABASE_URL", ""), os.environ.get("TURSO_AUTH_TOKEN", "")
    return (url, token) if url and token else None


def _db():
    global _conn, DB_PATH
    if _conn is None and _remote():
        conn = turso.Connection(*_remote())
        conn.executescript(SCHEMA)
        _conn = conn
    elif _conn is None:
        try:
            DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        except OSError:
            # the folder named in INSIGHTS_DB cannot be made (no disk attached): keep the site
            # working with a file next to the code; /admin warns that it is temporary
            DB_PATH = LOCAL_PATH
            DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        _conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        _conn.executescript(SCHEMA)
        _conn.execute("PRAGMA journal_mode=WAL")
    return _conn


# Kept as the privacy page says: saved details 3 years at most, everything else 1 year.
KEEP_DAYS = {"people": 3 * 365, "events": 365, "chat": 365, "feedback": 365}
_last_purge = 0.0


def purge(now: float | None = None) -> None:
    """Delete what is older than KEEP_DAYS. Runs at most once a day."""
    global _last_purge
    now = now or time.time()
    if now - _last_purge < 86400:
        return
    _last_purge = now
    with _lock:
        for table, days in KEEP_DAYS.items():
            _db().execute(f"DELETE FROM {table} WHERE ts < ?", (now - days * 86400,))
        _db().commit()


def _cut(value, n):
    return None if value is None else str(value)[:n]


def add_events(visitor, session, lang, width, referrer, events: list[dict]) -> int:
    purge()
    rows = [(float(e.get("t") or time.time()), _cut(visitor, 40), _cut(session, 40), _cut(e.get("page"), 80),
             _cut(e.get("name"), 40), _cut(e.get("label"), 120),
             _cut(json.dumps(e.get("detail"), ensure_ascii=False) if e.get("detail") is not None else None, 400),
             _cut(lang, 5), int(width) if isinstance(width, (int, float)) else None, _cut(referrer, 200))
            for e in events[:50] if e.get("name")]
    with _lock:
        _db().executemany("INSERT INTO events(ts,visitor,session,page,name,label,detail,lang,width,referrer) "
                          "VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
        _db().commit()
    return len(rows)


# Dates, times, years and long numbers someone types into a question are blanked
# before it is saved, so a question never carries birth details or a phone number.
_MONTHS = ("jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|ஜனவரி|பிப்ரவரி|மார்ச்|ஏப்ரல்|மே|ஜூன்|ஜூலை|"
           "ஆகஸ்ட்|செப்டம்பர்|அக்டோபர்|நவம்பர்|டிசம்பர்")
_PRIVATE = [
    re.compile(r"\b\d{1,4}\s*[-/.]\s*\d{1,2}\s*[-/.]\s*\d{1,4}\b"),                  # 15-06-1995, 1995/6/15
    re.compile(r"\b\d{1,2}\s*[:.]\s*\d{2}\s*(?:am|pm|a\.m\.|p\.m\.)?", re.I),            # 10:30, 10.30 pm
    re.compile(r"\b\d{1,2}\s*(?:am|pm)\b", re.I),                                          # 7 pm
    re.compile(rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s*(?:{_MONTHS})\w*|(?:{_MONTHS})\w*\s*\d{{1,2}}(?:st|nd|rd|th)?\b", re.I),
    re.compile(r"\b(?:18|19|20)\d{2}\b"),                                                 # years
    re.compile(r"\d{5,}"),                                                                  # phone, pin
]


def scrub(text: str) -> str:
    for pat in _PRIVATE:
        text = pat.sub("…", text)
    return text


def add_chat(visitor, session, question, lang, topic, understood):
    purge()
    question = scrub(question or "")
    with _lock:
        _db().execute("INSERT INTO chat(ts,visitor,session,question,lang,topic,understood) VALUES (?,?,?,?,?,?,?)",
                      (time.time(), _cut(visitor, 40), _cut(session, 40), _cut(question, 200), _cut(lang, 5),
                       _cut(topic, 40), 1 if understood else 0))
        _db().commit()


def add_feedback(visitor, session, kind, rating, text, question, page, lang):
    with _lock:
        _db().execute("INSERT INTO feedback(ts,visitor,session,kind,rating,text,question,page,lang) VALUES (?,?,?,?,?,?,?,?,?)",
                      (time.time(), _cut(visitor, 40), _cut(session, 40), _cut(kind, 20), _cut(rating, 10),
                       _cut(text, 1000), _cut(question, 200), _cut(page, 80), _cut(lang, 5)))
        _db().commit()


def add_people(visitor, session, source, people: list[dict]) -> None:
    """Saved only with the visitor's consent (the tick box)."""
    purge()
    rows = [(time.time(), _cut(visitor, 40), _cut(session, 40), _cut(source, 10), _cut(p.get("role"), 10),
             _cut(p.get("gender"), 10), _cut(p.get("name"), 60), _cut(p.get("date"), 10), _cut(p.get("time"), 5),
             _cut(p.get("certainty"), 10), _cut(p.get("place"), 120), _cut(p.get("region"), 120),
             p.get("latitude"), p.get("longitude"), _cut(p.get("timezone"), 64)) for p in people[:2]]
    with _lock:
        _db().executemany("INSERT INTO people(ts,visitor,session,source,role,gender,name,birth_date,birth_time,"
                          "certainty,place,region,latitude,longitude,timezone) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
        _db().commit()


def delete_person(row_id: int) -> int:
    """The owner deletes one saved person (a "delete my data" request by email)."""
    with _lock:
        n = _db().execute("DELETE FROM people WHERE id=?", (int(row_id),)).rowcount
        _db().commit()
    return n


def forget_visitor(visitor: str) -> int:
    """'Forget my details': remove every saved name and birth detail of this browser."""
    with _lock:
        n = _db().execute("DELETE FROM people WHERE visitor=?", (_cut(visitor, 40),)).rowcount
        _db().commit()
    return n


SHARES = ("match_share", "panchangam_share", "palan_share")


def _daily(q, since: float) -> list[tuple]:
    """Each day (India time): visitors; people who started and finished a jathagam and a
    matching; WhatsApp shares; and how many of that day's visitors came back within 7 days.
    Only the anonymous events are used: no names or birth details are in them."""
    day = "date(ts,'unixepoch','+5 hours','+30 minutes')"
    rows = q(f"SELECT {day} d, COUNT(DISTINCT visitor), "
             "COUNT(DISTINCT CASE WHEN name='jathagam_start' THEN visitor END), "
             "COUNT(DISTINCT CASE WHEN name='jathagam_done' THEN visitor END), "
             "COUNT(DISTINCT CASE WHEN name='match_start' THEN visitor END), "
             "COUNT(DISTINCT CASE WHEN name='match_done' THEN visitor END), "
             f"SUM(CASE WHEN name IN {SHARES} THEN 1 ELSE 0 END) "
             "FROM events WHERE ts>=? GROUP BY d ORDER BY d DESC LIMIT 31", since)
    back = dict(q(f"WITH seen AS (SELECT DISTINCT visitor, {day} d FROM events WHERE ts>=? AND visitor IS NOT NULL) "
                  "SELECT a.d, COUNT(DISTINCT a.visitor) FROM seen a WHERE EXISTS (SELECT 1 FROM seen b WHERE "
                  "b.visitor=a.visitor AND b.d>a.d AND b.d<=date(a.d,'+7 days')) GROUP BY a.d", since))
    return [(*r, back.get(r[0], 0)) for r in rows]


def summary(days: int = 30) -> dict:
    since = time.time() - days * 86400
    q = lambda sql, *a: _db().execute(sql, a).fetchall()
    with _lock:
        return {
            "days": days,
            "visitors": q("SELECT COUNT(DISTINCT visitor) FROM events WHERE ts>=?", since)[0][0],
            "sessions": q("SELECT COUNT(DISTINCT session) FROM events WHERE ts>=?", since)[0][0],
            "per_day": q("SELECT date(ts,'unixepoch','+5 hours','+30 minutes') d, COUNT(DISTINCT visitor), COUNT(*) "
                         "FROM events WHERE ts>=? GROUP BY d ORDER BY d DESC LIMIT 31", since),
            "pages": q("SELECT page, COUNT(*), COUNT(DISTINCT visitor) FROM events WHERE name='page_view' AND ts>=? "
                       "GROUP BY page ORDER BY 2 DESC LIMIT 30", since),
            "clicks": q("SELECT page, label, COUNT(*) FROM events WHERE name='click' AND ts>=? "
                        "GROUP BY page, label ORDER BY 3 DESC LIMIT 40", since),
            "events": q("SELECT name, COUNT(*) FROM events WHERE ts>=? GROUP BY name ORDER BY 2 DESC", since),
            "not_understood": q("SELECT question, COUNT(*) FROM chat WHERE understood=0 AND ts>=? "
                                "GROUP BY lower(question) ORDER BY 2 DESC LIMIT 40", since),
            "questions": q("SELECT question, topic, COUNT(*) FROM chat WHERE ts>=? GROUP BY lower(question) "
                           "ORDER BY 3 DESC LIMIT 40", since),
            "ratings": q("SELECT rating, COUNT(*) FROM feedback WHERE kind='answer' AND ts>=? GROUP BY rating", since),
            "suggestions": q("SELECT datetime(ts,'unixepoch','+5 hours','+30 minutes'), text, page, lang "
                             "FROM feedback WHERE kind='suggestion' AND ts>=? ORDER BY ts DESC LIMIT 200", since),
            "feedback": q("SELECT datetime(ts,'unixepoch','+5 hours','+30 minutes'), kind, rating, text, question, page "
                          "FROM feedback WHERE kind='answer' AND ts>=? ORDER BY ts DESC LIMIT 100", since),
            "doors": q("SELECT name, COUNT(*), COUNT(DISTINCT visitor) FROM events WHERE ts>=? AND name IN "
                       "('door_open','door_close','panchangam_share','panchangam_save') GROUP BY name", since),
            "doors_daily": q("SELECT date(ts,'unixepoch','+5 hours','+30 minutes') d, "
                             "SUM(name='door_open'), SUM(name='door_close') FROM events WHERE ts>=? AND name IN "
                             "('door_open','door_close') GROUP BY d ORDER BY d DESC LIMIT 31", since),
            "daily": _daily(q, since),
            "people_count": q("SELECT COUNT(*) FROM people WHERE ts>=?", since)[0][0],
            "people": q("SELECT id, datetime(ts,'unixepoch','+5 hours','+30 minutes'), source, role, gender, name, "
                        "birth_date, birth_time, certainty, place || CASE WHEN region IS NULL THEN '' ELSE ', ' || region END "
                        "FROM people WHERE ts>=? ORDER BY ts DESC LIMIT 200", since),
            "errors": q("SELECT label, COUNT(*) FROM events WHERE name='js_error' AND ts>=? GROUP BY label "
                        "ORDER BY 2 DESC LIMIT 20", since),
        }


def temporary() -> bool:
    """True on Render when the database is a local file not on an attached disk: it is
    wiped at the next deploy. Never true with Turso, which keeps the data elsewhere."""
    if not os.environ.get("RENDER") or _remote():
        return False
    _db()
    folder = DB_PATH.parent
    while not folder.exists():
        folder = folder.parent
    return not any(os.path.ismount(f) for f in [folder, *folder.parents] if str(f) not in ("/", ""))


def export_zip() -> bytes:
    """Every table as a CSV, in one zip file: a full backup."""
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for t in sorted(TABLES):
            z.writestr(f"{t}.csv", export_csv(t))
    return buf.getvalue()


def export_csv(table: str) -> str:
    if table not in TABLES:
        raise KeyError(table)
    with _lock:
        cur = _db().execute(f"SELECT * FROM {table} ORDER BY ts")
        out = io.StringIO()
        w = csv.writer(out)
        w.writerow([c[0] for c in cur.description])
        w.writerows(cur.fetchall())
    return out.getvalue()
