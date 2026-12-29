"""Site insights: what visitors do, what they ask the chat, and what they tell us.

Stored in a Turso database (hosted SQLite) when TURSO_DATABASE_URL and
TURSO_AUTH_TOKEN are set, as on the live site; otherwise in a small SQLite
file (INSIGHTS_DB, default data/insights.db).
Names and birth details are stored only when the visitor ticks the consent box
on the birth form or the matching form (table "people"), and are deleted when they
press "Delete my saved details" on the privacy page. Events, chat and feedback never hold them. A visitor is
only a random id made in their browser. Events say which box of a form was filled,
never what was put in it. The counts leave out our own devices (table "ours"), known
bots, and visits where a page was opened and nothing else happened.
"""

import csv
import hashlib
import hmac
import io
import ipaddress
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
CREATE INDEX IF NOT EXISTS events_visitor ON events(visitor);
CREATE TABLE IF NOT EXISTS ours (visitor TEXT PRIMARY KEY, ts REAL NOT NULL);
CREATE TABLE IF NOT EXISTS networks (visitor TEXT NOT NULL, network TEXT NOT NULL, ts REAL NOT NULL, PRIMARY KEY (visitor, network));
"""
# Seen without a person doing anything: opening a page, time passing, an error, a known bot.
PASSIVE = ("page_view", "page_time", "js_error", "is_bot")
STAYED = 30      # seconds on screen that count as a person even without a tap or a scroll
BOTS = re.compile(r"(?<!cu)bot\b|crawl|spider|slurp|facebookexternalhit|facebookcatalog|meta-external|whatsapp/|preview|"
                  r"headless|lighthouse|pagespeed|uptime|monitor|python|curl|wget|scrap|phantom|selenium|playwright", re.I)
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
KEEP_DAYS = {"people": 3 * 365, "events": 365, "chat": 365, "feedback": 365, "networks": 365}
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


def network_code(ip: str) -> str | None:
    """A short code for the internet connection a visit came from, so visits from one place can be put
    together. The address itself is never saved, and without the admin key the code cannot be worked out."""
    key = os.environ.get("ADMIN_KEY", "")
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return None
    if not key:
        return None
    if addr.version == 6:                    # one home has a whole /64; phones change the rest of it often
        addr = ipaddress.ip_network((addr, 64), strict=False)
    return hmac.new(key.encode(), b"network:" + str(addr).encode(), hashlib.sha256).hexdigest()[:12]


_seen_networks: dict[tuple, float] = {}      # saved in the last hour: no need to write it with every batch


def add_network(visitor: str | None, ip: str) -> None:
    code, now = network_code(ip), time.time()
    if not visitor or not code or now - _seen_networks.get((visitor, code), 0) < 3600:
        return
    if len(_seen_networks) > 5000:
        _seen_networks.clear()
    with _lock:
        _db().execute("INSERT OR REPLACE INTO networks(visitor,network,ts) VALUES (?,?,?)", (_cut(visitor, 40), code, now))
        _db().commit()
    _seen_networks[(visitor, code)] = now


def add_events(visitor, session, lang, width, referrer, events: list[dict], agent: str = "") -> int:
    """agent is the browser's own name; it is only checked for known bots, never saved."""
    purge()
    if BOTS.search(agent or ""):
        events = events[:49] + [{"t": time.time(), "name": "is_bot"}]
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


def person(row_id: int) -> dict | None:
    """One saved record, for the owner's page."""
    cols = ("ts", "source", "role", "gender", "name", "birth_date", "birth_time", "certainty", "place", "region", "latitude", "longitude", "timezone")
    with _lock:
        row = _db().execute(f"SELECT {','.join(cols)} FROM people WHERE id=?", (row_id,)).fetchone()
    return dict(zip(cols, row)) if row else None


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


def set_ours(visitor: str, on: bool = True) -> None:
    """The owner's and the family's own devices, left out of every count."""
    with _lock:
        if on:
            _db().execute("INSERT OR REPLACE INTO ours(visitor,ts) VALUES (?,?)", (_cut(visitor, 40), time.time()))
        else:
            _db().execute("DELETE FROM ours WHERE visitor=?", (_cut(visitor, 40),))
        _db().commit()


def _listed(visitors) -> str:
    """Visitor ids as one SQL text value (a JSON list), quotes doubled so an id can never end it."""
    return "'" + json.dumps(sorted(visitors)).replace("'", "''") + "'"


def _sort_visitors(q, since: float) -> dict[str, set]:
    """Every visitor of the period as real, ours, bot, or glance (opened a page and did nothing)."""
    marks = ",".join(f"'{n}'" for n in PASSIVE)
    ours = {r[0] for r in q("SELECT visitor FROM ours")}
    out = {"real": set(), "ours": set(), "bot": set(), "glance": set()}
    seen = {}
    for v, did, bot in q(f"SELECT visitor, SUM(name NOT IN ({marks})), SUM(name='is_bot') FROM events "
                         "WHERE ts>=? AND visitor IS NOT NULL GROUP BY visitor", since):
        seen[v] = [bool(did), bool(bot), 0]
    for v, detail in q("SELECT visitor, detail FROM events WHERE name='page_time' AND ts>=? AND visitor IS NOT NULL", since):
        try:
            d = json.loads(detail or "{}")
        except ValueError:
            continue
        if v not in seen:
            continue                        # arrived between the two questions
        seen[v][2] += d.get("seconds") or 0
        seen[v][0] = seen[v][0] or (d.get("scrolled") or 0) > 0
    for v, (did, bot, secs) in seen.items():
        out["ours" if v in ours else "bot" if bot else "real" if did or secs >= STAYED else "glance"].add(v)
    return out


JOURNEYS, STEPS = 60, 250     # shown on the admin page: the latest visitors, and the steps of each


HOSTS = (("com.google.android.gm", "Email"), ("google.", "Google search"), ("bing.", "Bing search"), ("duckduckgo.", "DuckDuckGo search"), ("instagram.", "Instagram"),
         ("facebook.", "Facebook"), ("fb.", "Facebook"), ("whatsapp", "WhatsApp"), ("wa.me", "WhatsApp"), ("youtube.", "YouTube"),
         ("youtu.be", "YouTube"), ("t.co", "X (Twitter)"), ("twitter.", "X (Twitter)"), ("x.com", "X (Twitter)"), ("t.me", "Telegram"),
         ("telegram", "Telegram"), ("linkedin.", "LinkedIn"), ("chatgpt.", "ChatGPT"), ("mail.", "Email"))
TAGS = {"wa": "WhatsApp", "whatsapp": "WhatsApp", "share": "Shared by a friend", "ig": "Instagram", "instagram": "Instagram", "fb": "Facebook",
        "facebook": "Facebook", "telegram": "Telegram", "youtube": "YouTube", "yt": "YouTube", "twitter": "X (Twitter)", "x": "X (Twitter)",
        "linkedin": "LinkedIn", "snapchat": "Snapchat", "google": "Google search"}
DIRECT = "Typed the address, or a link in an app"
OWN = ("astrojothidam.in", "onrender.com", "localhost", "127.0.0.1")


def came_from(via, referrer) -> str | None:
    """Where a visit came from, in plain words; None when it only moved on from another page of this site."""
    if via:
        return TAGS.get(str(via).lower(), str(via))
    host = re.sub(r"^[a-z-]+://", "", (referrer or "").lower()).split("/")[0].split(":")[0]
    if not host:
        return DIRECT
    if any(host == o or host.endswith("." + o) for o in OWN):
        return None
    for part, name in HOSTS:
        if host.startswith(part) or "." + part in host:
            return name
    return host.removeprefix("www.")


def _sources(q, since: float, real: set) -> tuple[list, dict]:
    """How real people came here: (source, visits, people) rows, and the source of each visit."""
    came, who = {}, {}
    for v, s, detail, ref in q("SELECT visitor, session, detail, referrer FROM events WHERE name='page_view' AND ts>=? ORDER BY ts, id", since):
        if v not in real or not s:
            continue
        try:
            via = json.loads(detail or "{}").get("via")
        except (ValueError, AttributeError):
            via = None
        who[s] = v
        if name := came_from(via, ref):
            if came.get(s) in (None, DIRECT):
                came[s] = name
    count = {}
    for s, name in came.items():
        c = count.setdefault(name, [0, set()])
        c[0] += 1
        c[1].add(who[s])
    return sorted(((n, c[0], len(c[1])) for n, c in count.items()), key=lambda r: -r[1]), came


def _outside(label) -> bool:
    """An error of a script that an app put into the page (Facebook's browser does), not of this site."""
    return bool(re.search(r"@ (?!.*\.js:)\S*:\d+$", label or ""))


def _journeys(q, since: float, real: set) -> list[dict]:
    """What each real visitor did, step by step, the latest visitor first. No names or birth details:
    the events never hold them, and the saved details are not joined to a journey."""
    last = dict(q("SELECT visitor, MAX(ts) FROM events WHERE ts>=? AND visitor IS NOT NULL GROUP BY visitor", since))
    chosen = sorted((v for v in real if v in last), key=lambda v: -last[v])[:JOURNEYS]
    them, by = f"visitor IN (SELECT value FROM json_each({_listed(chosen)}))", {v: [] for v in chosen}
    trips = {v: {"lang": None, "width": None, "from": None, "visits": set()} for v in chosen}
    for v, ts, s, page, name, label, detail, lang, width, ref in q(
            f"SELECT visitor, ts, session, page, name, label, detail, lang, width, referrer FROM events WHERE ts>=? AND {them} ORDER BY ts, id", since):
        if name == "js_error" and _outside(label):
            continue
        by[v].append({"ts": ts, "page": page, "name": name, "label": label, "detail": detail, "session": s})
        t = trips[v]
        t["lang"], t["width"], t["from"] = lang or t["lang"], width or t["width"], t["from"] or ref
        t["visits"].add(s)
    for v, ts, s, text, topic, ok in q(f"SELECT visitor, ts, session, question, topic, understood FROM chat WHERE ts>=? AND {them}", since):
        by[v].append({"ts": ts, "page": "", "name": "asked", "label": text, "detail": None if ok else "not understood", "session": s})
    for v, ts, s, page, text, rating in q(f"SELECT visitor, ts, session, page, text, rating FROM feedback WHERE ts>=? AND {them}", since):
        by[v].append({"ts": ts, "page": page, "name": "said", "label": text or rating, "detail": None, "session": s})
    nets, ours = {}, set()                   # each visitor's latest network, and the networks of our own devices
    for v, net, mine in q("SELECT visitor, network, visitor IN (SELECT visitor FROM ours) FROM networks WHERE ts>=? ORDER BY ts", since):
        nets[v] = net
        if mine:
            ours.add(net)
    return [{**trips[v], "visitor": v, "network": nets.get(v), "near_us": nets.get(v) in ours, "visits": len(trips[v]["visits"]), "steps": sorted(by[v], key=lambda x: x["ts"])[-STEPS:]} for v in chosen]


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
    raw = lambda sql, *a: _db().execute(sql, a).fetchall()
    with _lock:
        kinds = _sort_visitors(raw, since)
        # every table below counts real people only: the visits of everyone else are left out
        only = f"FROM (SELECT * FROM events WHERE visitor IN (SELECT value FROM json_each({_listed(kinds['real'])})))"
        q = lambda sql, *a: raw(sql.replace("FROM events", only), *a)
        sources, came = _sources(raw, since, kinds["real"])
        return {
            "days": days,
            "sources": sources, "came": came,
            "visitors": len(kinds["real"]),
            "kinds": {k: len(v) for k, v in kinds.items()},
            "our_ids": [r[0] for r in raw("SELECT visitor FROM ours")],
            "journeys": _journeys(raw, since, kinds["real"]),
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
            "errors": [r for r in q("SELECT label, COUNT(*) FROM events WHERE name='js_error' AND ts>=? GROUP BY label "
                        "ORDER BY 2 DESC LIMIT 20", since) if not _outside(r[0])],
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
