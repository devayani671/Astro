"""The owner's insights page (/admin): plain HTML tables, every value escaped
(visitors write the feedback text, so nothing from them is trusted)."""

import json
from datetime import datetime, timedelta, timezone
from html import escape

IST = timezone(timedelta(hours=5, minutes=30))

STYLE = """<style>
body{font:15px/1.5 system-ui,sans-serif;margin:0;background:#FFF7E8;color:#2A1810}
header{background:#6B0F1A;color:#F6D27A;padding:14px 24px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
header b{font-size:20px}header a{color:#FFE6A8}
main{max-width:1200px;margin:0 auto;padding:18px 20px 60px}
.kpis{display:flex;gap:14px;flex-wrap:wrap;margin:6px 0 18px}
.kpi{background:#fff;border:1px solid #EBCB8B;border-radius:12px;padding:12px 18px;min-width:150px}
.kpi b{display:block;font-size:28px;color:#6B0F1A}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:18px}
section{background:#fff;border:1px solid #EBCB8B;border-radius:12px;padding:12px 16px;overflow:auto}
h2{font-size:16px;margin:4px 0 10px;color:#6B0F1A}
table{border-collapse:collapse;width:100%;font-size:13.5px}
td,th{border-bottom:1px solid #F3E3C3;padding:6px 8px;text-align:left;vertical-align:top}
th{color:#7A5A45;font-weight:600}td.n{text-align:right;white-space:nowrap}
.wide{grid-column:1/-1}.muted{color:#7A5A45}
form.login{max-width:360px;margin:12vh auto;background:#fff;border:1px solid #EBCB8B;border-radius:14px;padding:24px}
input{width:100%;box-sizing:border-box;padding:10px;font-size:16px;margin:10px 0;border:1px solid #C9A96E;border-radius:8px}
td.pii{filter:blur(5px);user-select:none}body.pii-on td.pii{filter:none;user-select:auto}
#show-pii{width:auto;margin:0 4px 0 0}button.del{padding:4px 10px;font-size:13px}
header a.out{margin-left:auto}
.kpi small{display:block;color:#7A5A45}
#our-device,.link{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:0 0 14px}
main.simple{max-width:480px;margin:12vh auto;text-align:center}main.simple #our-device{display:block}
.net{border:1px solid #EBCB8B;border-radius:10px;padding:8px 12px;margin:10px 0;background:#FFFBF0}.net>b{color:#6B0F1A}
tr.row{cursor:pointer}tr.row:hover,tr.row:focus{background:#FFF7E8}tr.row td:first-child::before{content:"▸ ";color:#A4161A}tr.row[aria-expanded=true] td:first-child::before{content:"▾ "}
tr.more>td{background:#FFFBF0;padding:10px 16px}tr.more ul{margin:0;padding-left:18px}tr.more dt{font-weight:600;color:#6B0F1A}tr.more dd{margin:0 0 8px}
details.guess{background:#FFF1B8;border-left:4px solid #D99A00}.badge{display:inline-block;background:#D99A00;color:#2A1810;font-weight:600;font-size:12.5px;border-radius:10px;padding:1px 9px;margin-right:8px}.badge[hidden]{display:none}
.ours-btn{padding:6px 12px;font-size:13px;margin:0 4px 8px}
details.trip{border-bottom:1px solid #F3E3C3}details.trip summary{cursor:pointer;padding:10px 4px}
details.trip ol{list-style:none;margin:0 0 12px;padding:0 4px}details.trip li{display:flex;gap:12px;padding:3px 0;overflow-wrap:anywhere}
details.trip time{flex:0 0 74px;color:#7A5A45;font-variant-numeric:tabular-nums}details.trip li.visit{font-weight:600;color:#6B0F1A;margin-top:8px}
.warn{background:#FDECEA;border:1px solid #E8A39A;border-radius:10px;padding:10px 14px;color:#7A1410}
button{padding:10px 16px;border:0;border-radius:8px;background:#A4161A;color:#fff;font-size:15px;cursor:pointer}
</style>"""


def _doc(body: str) -> str:
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex"><title>AstroJothidam · Insights</title>{STYLE}</head><body>{body}</body></html>')


def off() -> str:
    return _doc('<main><h2>Insights are switched off</h2><p>Set the <code>ADMIN_KEY</code> environment variable '
                'on the server to a long secret, restart, and open /admin again.</p></main>')


def login(wrong: bool = False, locked: int = 0) -> str:
    note = (f'<p style="color:#A4161A">Too many wrong keys. Try again in {locked} minute{"s" if locked != 1 else ""}.</p>' if locked
            else '<p style="color:#A4161A">That key is not right.</p>' if wrong else "")
    return _doc(f'<form class="login" method="post" action="/admin"><h2>AstroJothidam insights</h2>{note}'
                '<label>Admin key<input type="password" name="key" autocomplete="current-password" autofocus></label>'
                '<button>Open</button></form>')


def _who(journeys: list[dict], fits) -> str:
    """The visits behind one row of a table: who did it and when, each a link to that visitor's steps."""
    found = []
    for n, j in enumerate(journeys, 1):
        times = [x["ts"] for x in j["steps"] if fits(x)]
        if times:
            when = datetime.fromtimestamp(times[-1], IST).strftime("%d %b, %I:%M %p")
            found.append(f'<li><a href="#visitor-{n}">Visitor {n}</a> · {when}' + (f" · {len(times)} times" if len(times) > 1 else "") + "</li>")
    if not found:
        return '<p class="muted">Not among the latest visits shown above. It may be an older visit, a bot or our own device.</p>'
    return f'<ul>{"".join(found)}</ul>'


def _on(day):
    return lambda x: datetime.fromtimestamp(x["ts"], IST).strftime("%Y-%m-%d") == day


def _table(head: list[str], rows, numeric=(), more=None) -> str:
    """more(row) gives the HTML shown when the owner opens that row."""
    if not rows:
        return '<p class="muted">Nothing yet.</p>'
    h = "".join(f"<th>{escape(x)}</th>" for x in head)
    body = ""
    for r in rows:
        tds = "".join(f'<td class="{"n" if i in numeric else ""}">{escape("" if v is None else str(v))}</td>' for i, v in enumerate(r))
        body += (f'<tr class="row" tabindex="0" aria-expanded="false">{tds}</tr><tr class="more" hidden><td colspan="{len(head)}">{more(r)}</td></tr>'
                 if more else f"<tr>{tds}</tr>")
    return f"<table><tr>{h}</tr>{body}</table>"


DOOR_NAMES = {"door_open": "Doors opened", "door_close": "Doors closed",
              "panchangam_share": "Shared on WhatsApp", "panchangam_save": "Image saved"}


def _doors(s: dict) -> str:
    got = {name: (times, people) for name, times, people in s["doors"]}
    rows = [(label, *got.get(name, (0, 0))) for name, label in DOOR_NAMES.items()]
    names = {label: name for name, label in DOOR_NAMES.items()}
    return _table(["Action", "Times", "Visitors"], rows, (1, 2), lambda r: _who(s["journeys"], lambda x: x["name"] == names[r[0]]))


def _people(rows) -> str:
    """Names and birth details are hidden until the owner chooses to show them; each row can be deleted."""
    if not rows:
        return '<p class="muted">Nothing yet.</p>'
    head = "".join(f"<th>{escape(x)}</th>" for x in
                   ["When", "From", "Role", "Gender", "Name", "Birth date", "Time", "Time sure?", "Place", ""])
    body = []
    for r in rows:
        row_id, cells = r[0], r[1:]
        tds = "".join(f'<td class="{"pii" if i in (4, 5, 6, 8) else ""}">{escape("" if v is None else str(v))}</td>'
                      for i, v in enumerate(cells))
        body.append(f'<tr class="row" tabindex="0" aria-expanded="false" data-person="{int(row_id)}">{tds}<td><form method="post" action="/admin/people/delete" '
                    f'data-confirm="Delete this person’s saved details?">'
                    f'<input type="hidden" name="id" value="{int(row_id)}"><button class="del">Delete</button></form></td></tr>'
                    '<tr class="more" hidden><td colspan="10" class="pii">Loading…</td></tr>')
    return ('<p class="muted"><label><input type="checkbox" id="show-pii"> '
            'Show names and birth details</label> · tap a row to see the place and jathagam · use Delete when someone asks to remove their data.</p>'
            f'<table id="people"><tr>{head}</tr>{"".join(body)}</table>')


PAGE_NAMES = {"home": "home page", "start": "jathagam form", "kundli": "jathagam result", "match": "marriage matching", "rasi": "rasi matching",
              "palan": "rasi palan", "newyear": "2027 rasi palan", "calendar": "future forecast", "panchangam": "panchangam",
              "privacy": "privacy page", "terms": "terms page"}
FORMS = {"birth-form": "jathagam form", "match-form": "matching form"}
BOXES = {"name": "name", "gender": "gender", "date": "birth date", "time": "birth time", "place": "birth place", "certainty": "how sure the time is",
         "save-ok": "save-my-details", "m-save-ok": "save-our-details",
         "chat-input": "question"}
DID = {"jathagam_start": "Started the jathagam form", "jathagam_done": "Saw the jathagam result",
       "match_start": "Started the matching form", "match_done": "Saw the matching result",
       "match_share": "Shared the matching on WhatsApp", "panchangam_share": "Shared the panchangam on WhatsApp",
       "palan_share": "Shared the rasi palan on WhatsApp", "panchangam_save": "Saved the panchangam image",
       "door_open": "Opened the panchangam doors", "door_close": "Closed the panchangam doors"}


def _place(page: str) -> str:
    """"palan/simha" -> "rasi palan (simha)"."""
    view, _, rest = (page or "").partition("/")
    return PAGE_NAMES.get(view, view or "site") + (f" ({rest})" if rest else "")


def _box(name: str) -> str:
    """A form box in plain words; those of the matching form say whose they are ("m-bride-date")."""
    for who in ("bride", "groom"):
        if name.startswith(f"m-{who}-"):
            part = name[len(who) + 3:]
            return f"{who}’s {BOXES.get(part, part)}"
    return BOXES.get(name, name)


LEFT_OPEN = 600     # seconds: longer than this on one page is a page left open, not someone reading


def _span(seconds: float) -> str:
    seconds = int(seconds)
    return f"{seconds} sec" if seconds < 60 else f"{seconds // 60} min {seconds % 60} sec"


def _more(step: dict) -> dict:
    try:
        d = json.loads(step["detail"] or "{}")
    except ValueError:                         # cut short when it was saved, or plain words
        return {}
    return d if isinstance(d, dict) else {}


def _in_words(step: dict) -> str | None:
    """One step of a visit in plain words, not yet escaped; None for steps not worth a line."""
    name, label, d = step["name"], step["label"] or "", _more(step)
    if name == "is_bot":
        return None
    if name == "page_view":
        return f"Opened the {_place(label)}"
    if name == "page_time" and (d.get("seconds") or 0) > LEFT_OPEN:
        return f"Left the {_place(label)} open for a long time (counted as {LEFT_OPEN // 60} min), scrolled {d.get('scrolled') or 0}%"
    if name == "page_time":
        return f"Spent {_span(d.get('seconds') or 0)} on the {_place(label)}, scrolled {d.get('scrolled') or 0}%"
    if name == "click":
        return f"Tapped “{label}”"
    if name == "field":
        return f"{'Filled' if d.get('filled') else 'Cleared'} the {_box(label)} box"
    if name == "form_submit":
        return f"Sent the {FORMS.get(label, label)}"
    if name == "asked":
        return f"Asked: “{label}”" + (" (not understood)" if step["detail"] else "")
    if name == "said":
        return f"Feedback: “{label}”"
    if name == "js_error":
        return f"Met a script error: {label}"
    return DID.get(name) or f"{name.replace('_', ' ')} {label}".strip()


def _trips(journeys: list[dict], came: dict, my_network: str | None = None) -> str:
    if not journeys:
        return '<p class="muted">Nothing yet.</p>'
    clock = lambda ts, how: datetime.fromtimestamp(ts, IST).strftime(how)
    groups: dict = {}                          # visitors on one network together, the latest group first
    for n, j in enumerate(journeys, 1):
        steps = j["steps"]
        spent = sum(min(_more(x).get("seconds") or 0, LEFT_OPEN) for x in steps if x["name"] == "page_time")
        taps = sum(x["name"] == "click" for x in steps)
        head = [clock(steps[-1]["ts"], "%d %b, %I:%M %p"), "phone" if (j["width"] or 0) < 700 else "tablet or computer",
                {"ta": "Tamil", "en": "English"}.get(j["lang"], j["lang"] or ""), next((came[x["session"]] for x in steps if x["session"] in came), ""),
                f"{_span(spent)} on the site", f"{taps} tap{'' if taps == 1 else 's'}", f"{j['visits']} visit{'' if j['visits'] == 1 else 's'}"]
        rows, visit = [], object()
        for x in steps:
            words = _in_words(x)
            if words is None:
                continue
            if x["session"] != visit:
                visit = x["session"]
                rows.append(f'<li class="visit">Visit on {clock(x["ts"], "%d %b %Y")}{escape(" · came from: " + came[visit] if visit in came else "")}</li>')
            rows.append(f'<li><time>{clock(x["ts"], "%H:%M:%S")}</time><span>{escape(words)}</span></li>')
        # who this probably is: a guess for the owner, shown on a yellow line (admin.js adds "this browser")
        guess = ("Probably Claude or a test tool" if any(_more(x).get("auto") for x in steps)
                 else "Probably you or family: same network as you" if j.get("near_us") or (my_network and j.get("network") == my_network) else "")
        badge = f'<span class="badge"{"" if guess else " hidden"}>{escape(guess)}</span>'
        mine = f'<button type="button" class="ours-btn" data-visitor="{escape(j["visitor"])}">This is us, don’t count</button>'
        groups.setdefault(j.get("network") or f"alone {n}", []).append(f'<details class="trip{" guess" if guess else ""}" id="visitor-{n}" data-visitor="{escape(j["visitor"])}"><summary>{badge}<b>Visitor {n}</b> · {escape(" · ".join(h for h in head if h))}</summary>{mine}<ol>{"".join(rows)}</ol></details>')
    out = ["".join(g) if len(g) == 1 else f'<div class="net"><b>Same network · {len(g)} devices</b>{"".join(g)}</div>' for g in groups.values()]
    return ('<p class="muted">Latest visitor first, real people only. Tap a line to see each step (India time). It shows which boxes were filled, '
            'not what was typed. Names and birth details are never joined to a visit. Devices on one network may be one family or office, '
            'but strangers using the same mobile company can share one too. '
            'A yellow line is probably you, family or Claude: open it and press “This is us” to stop counting it.</p>' + "".join(out))


def our_device(code: str) -> str:
    """The private family link: one tap and this phone is no longer counted."""
    return _doc(f'<main class="simple"><h2>AstroJothidam</h2><div id="our-device" data-code="{escape(code)}">'
                '<p>Tap the button so that visits from this device are not counted.<br>'
                'இந்தச் சாதனத்திலிருந்து வரும் வருகைகளை எண்ணாமல் இருக்க, கீழே உள்ள பொத்தானைத் தொடுங்கள்.</p>'
                '<button>Don’t count this device / எண்ண வேண்டாம்</button></div></main><script src="/admin.js"></script>')


def _ours(s: dict) -> str:
    link = (f'<p class="link"><span>Family phones: send them this private link, they tap once.</span>'
            f'<button id="copy-link" data-link="{escape(s["family"])}">Copy the family link</button></p>') if s.get("family") else ""
    return f'<div id="our-device" data-ours="{escape(json.dumps(s["our_ids"]))}"><span></span><button></button></div>{link}'


def page(s: dict) -> str:
    ratings = dict(s["ratings"])
    up, down = ratings.get("up", 0), ratings.get("down", 0)
    kpi = lambda label, value, note="": f'<div class="kpi"><b>{escape(str(value))}</b>{escape(label)}<small>{escape(note)}</small></div>'
    kinds = s["kinds"]
    who = lambda fits: _who(s["journeys"], fits)
    day = lambda r: who(_on(r[0]))
    asked = lambda r: who(lambda x: x["name"] == "asked" and (x["label"] or "").lower() == (r[0] or "").lower())
    said = lambda *at: lambda r: who(lambda x: x["name"] == "said" and x["label"] == next((r[i] for i in at if r[i]), None))
    ranges = " · ".join(f'<a href="/admin?days={d}">{d} day{"s" if d > 1 else ""}</a>' for d in (1, 7, 30, 90, 365))
    exports = '<a href="/admin/export/all.zip"><b>everything (zip)</b></a> · ' + " · ".join(
        f'<a href="/admin/export/{t}.csv">{t}.csv</a>' for t in ("events", "chat", "feedback", "people"))
    warn = ('<p class="warn"><b>Storage is temporary on this server.</b> Everything on this page is wiped at the next deploy. '
            'Download <a href="/admin/export/all.zip">everything (zip)</a> before you push, or set '
            'TURSO_DATABASE_URL and TURSO_AUTH_TOKEN on Render (see README.md).</p>') if s.get("temporary") else ""
    sec = lambda title, inner, wide=False: f'<section class="{"wide" if wide else ""}"><h2>{escape(title)}</h2>{inner}</section>'
    return _doc(
        f'<header><b>AstroJothidam · Insights</b><span>Last {s["days"]} day{"s" if s["days"] > 1 else ""} · show: {ranges}</span><span>Download: {exports}</span><a href="/admin/logout" class="out">Log out</a></header><main>'
        '<div class="kpis">' + kpi("real people", kinds["real"], "tapped, scrolled, typed or stayed 30 seconds") + kpi("their visits", s["sessions"])
        + kpi("only opened a page", kinds["glance"], "left without doing anything") + kpi("bots", kinds["bot"]) + kpi("our devices", kinds["ours"])
        + kpi("chat answers 👍", up) + kpi("chat answers 👎", down) + kpi("details saved", s["people_count"])
        + '</div>' + warn + _ours(s) + '<div class="grid">'
        + sec("How people came here", _table(["From", "Visits", "People"], s["sources"], (1, 2), lambda r: who(lambda x: s["came"].get(x["session"]) == r[0]))
              + '<p class="muted">WhatsApp and many apps do not say where a link was opened, so those visits can show as “Typed the address, or a link in an app”. '
                'To be sure, put a tagged link where you share: <b>astrojothidam.in/?s=instagram</b> in the Instagram bio, <b>?s=facebook</b>, '
                '<b>?s=youtube</b>, <b>?s=wa</b>. The WhatsApp buttons on the site already add it.</p>', True)
        + sec("What each visitor did", _trips(s["journeys"], s["came"], s.get("my_network")), True)
        + sec(f"Suggestions from visitors ({len(s['suggestions'])})", _table(["When", "Suggestion", "Page", "Language"], s["suggestions"], (), said(1)), True)
        + sec("Each day (India time): what is working", _table(
            ["Day", "Visitors", "Jathagam started", "Jathagam finished", "Matching started", "Matching finished",
             "WhatsApp shares", "Came back within 7 days"], s["daily"], (1, 2, 3, 4, 5, 6, 7), day)
              + '<p class="muted">Started: began typing or sent the form. Finished: saw the result. Shares: matching, '
                'panchangam and rasi palan WhatsApp buttons. Came back: of that day\'s visitors, how many visited again '
                'in the next 7 days (recent days can still grow). Visitors whose browser asks not to be tracked are not counted. All tables of visits count real people only.</p>', True)
        + sec("Visitors per day (India time)", _table(["Day", "Visitors", "Events"], s["per_day"], (1, 2), day))
        + sec("Pages viewed", _table(["Page", "Views", "Visitors"], s["pages"], (1, 2), lambda r: who(lambda x: x["name"] == "page_view" and x["page"] == r[0])))
        + sec("Panchangam doors", _doors(s), False)
        + sec("Doors per day (India time)", _table(["Day", "Opened", "Closed"], s["doors_daily"], (1, 2), lambda r: who(lambda x: x["name"] in ("door_open", "door_close") and _on(r[0])(x))))
        + sec("Chat questions it did not understand (fix these first)", _table(["Question", "Times"], s["not_understood"], (1,), asked), True)
        + sec("Most asked chat questions", _table(["Question", "Answered as", "Times"], s["questions"], (2,), asked), True)
        + sec("Chat answer ratings", _table(["When", "Kind", "Rating", "Note", "Question", "Page"], s["feedback"], (), said(3, 2)), True)
        + sec("Saved details (the box was ticked)", _people(s["people"]), True)
        + sec("Most clicked", _table(["Page", "What", "Clicks"], s["clicks"], (2,), lambda r: who(lambda x: x["name"] == "click" and (x["page"], x["label"]) == (r[0], r[1]))), True)
        + sec("All event types", _table(["Event", "Count"], s["events"], (1,), lambda r: who(lambda x: x["name"] == r[0])))
        + sec("Script errors seen by visitors", _table(["Error", "Times"], s["errors"], (1,), lambda r: who(lambda x: x["name"] == "js_error" and x["label"] == r[0])))
        + '</div><p class="muted">Names and birth details are saved only when the box on the form is ticked (it starts ticked), and are deleted when they press "Delete my saved details" on the privacy page. Keep them private. A visitor is a random id made in their browser.</p></main><script src="/admin.js"></script>')
