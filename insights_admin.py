"""The owner's insights page (/admin): plain HTML tables, every value escaped
(visitors write the feedback text, so nothing from them is trusted)."""

from html import escape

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


def _table(head: list[str], rows, numeric=()) -> str:
    if not rows:
        return '<p class="muted">Nothing yet.</p>'
    h = "".join(f"<th>{escape(x)}</th>" for x in head)
    body = "".join("<tr>" + "".join(f'<td class="{"n" if i in numeric else ""}">{escape("" if v is None else str(v))}</td>'
                                    for i, v in enumerate(r)) + "</tr>" for r in rows)
    return f"<table><tr>{h}</tr>{body}</table>"


DOOR_NAMES = {"door_open": "Doors opened", "door_close": "Doors closed",
              "panchangam_share": "Shared on WhatsApp", "panchangam_save": "Image saved"}


def _doors(s: dict) -> str:
    got = {name: (times, people) for name, times, people in s["doors"]}
    rows = [(label, *got.get(name, (0, 0))) for name, label in DOOR_NAMES.items()]
    return _table(["Action", "Times", "Visitors"], rows, (1, 2))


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
        body.append(f'<tr>{tds}<td><form method="post" action="/admin/people/delete" '
                    f'onsubmit="return confirm(\'Delete this person\\\'s saved details?\')">'
                    f'<input type="hidden" name="id" value="{int(row_id)}"><button class="del">Delete</button></form></td></tr>')
    return ('<p class="muted"><label><input type="checkbox" id="show-pii" onchange="document.body.classList.toggle(\'pii-on\', this.checked)"> '
            'Show names and birth details</label> · use Delete when someone asks to remove their data.</p>'
            f'<table id="people"><tr>{head}</tr>{"".join(body)}</table>')


def page(s: dict) -> str:
    ratings = dict(s["ratings"])
    up, down = ratings.get("up", 0), ratings.get("down", 0)
    kpi = lambda label, value: f'<div class="kpi"><b>{escape(str(value))}</b>{escape(label)}</div>'
    ranges = " · ".join(f'<a href="/admin?days={d}">{d} day{"s" if d > 1 else ""}</a>' for d in (1, 7, 30, 90, 365))
    exports = '<a href="/admin/export/all.zip"><b>everything (zip)</b></a> · ' + " · ".join(
        f'<a href="/admin/export/{t}.csv">{t}.csv</a>' for t in ("events", "chat", "feedback", "people"))
    warn = ('<p class="warn"><b>Storage is temporary on this server.</b> Everything on this page is wiped at the next deploy. '
            'Download <a href="/admin/export/all.zip">everything (zip)</a> before you push, or set '
            'TURSO_DATABASE_URL and TURSO_AUTH_TOKEN on Render (see README.md).</p>') if s.get("temporary") else ""
    sec = lambda title, inner, wide=False: f'<section class="{"wide" if wide else ""}"><h2>{escape(title)}</h2>{inner}</section>'
    return _doc(
        f'<header><b>AstroJothidam · Insights</b><span>Last {s["days"]} day{"s" if s["days"] > 1 else ""} · show: {ranges}</span><span>Download: {exports}</span><a href="/admin/logout" class="out">Log out</a></header><main>'
        '<div class="kpis">' + kpi("visitors", s["visitors"]) + kpi("visits (sessions)", s["sessions"])
        + kpi("chat answers 👍", up) + kpi("chat answers 👎", down) + kpi("details saved (with consent)", s["people_count"])
        + '</div>' + warn + '<div class="grid">'
        + sec(f"Suggestions from visitors ({len(s['suggestions'])})", _table(["When", "Suggestion", "Page", "Language"], s["suggestions"]), True)
        + sec("Each day (India time): what is working", _table(
            ["Day", "Visitors", "Jathagam started", "Jathagam finished", "Matching started", "Matching finished",
             "WhatsApp shares", "Came back within 7 days"], s["daily"], (1, 2, 3, 4, 5, 6, 7))
              + '<p class="muted">Started: began typing or sent the form. Finished: saw the result. Shares: matching, '
                'panchangam and rasi palan WhatsApp buttons. Came back: of that day\'s visitors, how many visited again '
                'in the next 7 days (recent days can still grow). Visitors whose browser asks not to be tracked are not counted.</p>', True)
        + sec("Visitors per day (India time)", _table(["Day", "Visitors", "Events"], s["per_day"], (1, 2)))
        + sec("Pages viewed", _table(["Page", "Views", "Visitors"], s["pages"], (1, 2)))
        + sec("Panchangam doors", _doors(s), False)
        + sec("Doors per day (India time)", _table(["Day", "Opened", "Closed"], s["doors_daily"], (1, 2)))
        + sec("Chat questions it did not understand (fix these first)", _table(["Question", "Times"], s["not_understood"], (1,)), True)
        + sec("Most asked chat questions", _table(["Question", "Answered as", "Times"], s["questions"], (2,)), True)
        + sec("Chat answer ratings", _table(["When", "Kind", "Rating", "Note", "Question", "Page"], s["feedback"]), True)
        + sec("Saved details (visitor ticked the consent box)", _people(s["people"]), True)
        + sec("Most clicked", _table(["Page", "What", "Clicks"], s["clicks"], (2,)), True)
        + sec("All event types", _table(["Event", "Count"], s["events"], (1,)))
        + sec("Script errors seen by visitors", _table(["Error", "Times"], s["errors"], (1,)))
        + '</div><p class="muted">Names and birth details are saved only when the visitor ticks the consent box, and are deleted when they press "Forget my details". Keep them private. A visitor is a random id made in their browser.</p></main>')
