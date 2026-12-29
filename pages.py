"""Each address as the server sends it, so a page reads right before any script runs.

The site is one page (web/index.html) with a <main class="view"> per screen. For each
address the server shows that screen's <main> and hides the rest, leaves one <h1> (the
other screens' headings become <h2 data-h1>; app.js turns them back when they are shown),
and writes today's panchangam and rasi palan into the HTML. The scripts then take over and
redraw the same places as before.
"""
from __future__ import annotations

import datetime as dt
import html
import re
from functools import lru_cache

import newyear
import rasi_palan
import today as today_panchangam

# the 12 rasi pages: /rasi-palan/<slug>; the order is the rasi number (0 = Mesham)
RASIS = [("mesham", "மேஷம்", "Mesham"), ("rishabam", "ரிஷபம்", "Rishabam"), ("mithunam", "மிதுனம்", "Mithunam"),
         ("kadagam", "கடகம்", "Kadagam"), ("simmam", "சிம்மம்", "Simmam"), ("kanni", "கன்னி", "Kanni"),
         ("thulam", "துலாம்", "Thulam"), ("viruchigam", "விருச்சிகம்", "Viruchigam"), ("dhanusu", "தனுசு", "Dhanusu"),
         ("magaram", "மகரம்", "Magaram"), ("kumbam", "கும்பம்", "Kumbam"), ("meenam", "மீனம்", "Meenam")]
SLUGS = {slug: i for i, (slug, _, _) in enumerate(RASIS)}

# the address's first part -> the <main id> it shows
VIEW = {"": "home", "jathagam": "start", "thirumana-porutham": "match", "rasi-porutham": "rasi",
        "rasi-palan": "palan", "ethirkala-palan": "calendar", "panchangam": "panchangam",
        "privacy": "privacy", "terms": "terms", newyear.PAGE: "newyear"}

RATING = {"good": "நல்லது", "mid": "சாதாரணம்", "hard": "கடினம்"}
AREAS = ["தொழில்", "பணம்", "குடும்பம்", "உடல்நலம்"]
MONTHS = ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்",
          "அக்டோபர்", "நவம்பர்", "டிசம்பர்"]
DAY_TA = {"Sunday": "ஞாயிற்றுக்கிழமை", "Monday": "திங்கட்கிழமை", "Tuesday": "செவ்வாய்க்கிழமை",
          "Wednesday": "புதன்கிழமை", "Thursday": "வியாழக்கிழமை", "Friday": "வெள்ளிக்கிழமை", "Saturday": "சனிக்கிழமை"}
e = html.escape


def today() -> dt.date:
    return dt.datetime.now(today_panchangam.IST).date()


def palan_year(day: dt.date) -> int:
    """The calendar year a rasi page reads: this year, or next year once December has come."""
    return day.year + 1 if day.month == 12 else day.year


def view_of(page: str, rest: str = "") -> str:
    if page == "jathagam" and rest.split("/")[0] == "kundli":
        return "kundli"
    return VIEW.get(page, "home")


def show(page_html: str, view: str) -> str:
    """Show one screen: unhide its <main>, hide the others and turn their <h1> into <h2 data-h1>."""
    def one(m: re.Match) -> str:
        tag, vid, body = re.sub(r" hidden(?=>)", "", m.group(1)), m.group(2), m.group(3)
        if vid != view:
            tag = tag[:-1] + " hidden>"
            body = body.replace("<h1", "<h2 data-h1").replace("</h1>", "</h2>")
        return tag + body + "</main>"
    return re.sub(r'(<main id="([\w-]+)"[^>]*>)(.*?)</main>', one, page_html, flags=re.S)


# ---------- today's panchangam (the same markup home.js draws, in Tamil) ----------

ICON = {   # as in home.js
    "rise": '<path d="M6 30H34M11 30a9 9 0 0 1 18 0" fill="#FBD084"/><path d="M20 6v8M15.5 10.5L20 6l4.5 4.5M6 22l3 1.5M34 22l-3 1.5"/>',
    "set": '<path d="M6 30H34M11 30a9 9 0 0 1 18 0" fill="#F6B07A"/><path d="M20 15V7M15.5 10.5L20 15l4.5-4.5M6 22l3 1.5M34 22l-3 1.5"/>',
    "moon": '<path d="M32.5 25.5A14 14 0 1 1 17 6.5A11.5 11.5 0 0 0 32.5 25.5z" fill="#FBD9A0"/>',
    "star": '<path d="M20 3Q21.5 18.5 37 20Q21.5 21.5 20 37Q18.5 21.5 3 20Q18.5 18.5 20 3z" fill="#FDE3C4"/>',
    "clock": '<circle cx="20" cy="20" r="15" fill="#E6F4D6"/><path d="M20 11v9l6 4"/>',
    "glass": '<path d="M10 7C10 15 16 17 18.5 20C16 23 10 25 10 33H30C30 25 24 23 21.5 20C24 17 30 15 30 7z" fill="#FFF3DC"/><path d="M7 6H33M7 34H33" stroke-width="3.5"/>',
}


def _ico(k: str) -> str:
    return f'<svg viewBox="0 0 40 40" aria-hidden="true">{ICON[k]}</svg>'

def _part(h: int) -> str:
    return "இரவு" if h < 4 else "காலை" if h < 12 else "பிற்பகல்" if h < 16 else "மாலை" if h < 19 else "இரவு"


def _hm(h: int, m: int) -> str:
    return f"{h % 12 or 12}:{m:02d}"


def _clock(iso: str) -> str:
    h, m = int(iso[11:13]), int(iso[14:16])
    return f"{_part(h)} {_hm(h, m)}"


def _span(a: str, b: str) -> str:
    (h1, m1), (h2, m2) = (map(int, a.split(":")), map(int, b.split(":")))
    return f"<i>{_part(h1)}</i> {_hm(h1, m1)} – {_hm(h2, m2)}"


def panchangam_html(c: dict) -> str:
    """Today's panchangam box, as home.js draws it for #av-day (Tamil; the script redraws it)."""
    y, m, d = int(c["date"][:4]), int(c["date"][5:7]) - 1, int(c["date"][8:])
    at = lambda iso: ("நாளை " if iso[:10] > c["date"] else "") + _clock(iso)

    def till(x: dict) -> str:
        if not x.get("ends"):
            return ""
        return f"{at(x['ends'])} வரை, பிறகு {e(x['next']['name_ta'])}" if x.get("next") else f"{at(x['ends'])} வரை"

    def item(k: str, label: str, name: str, more: str) -> str:
        return (f'<div class="pj-item"><span class="pj-ic {k}">{_ico(k)}</span><div><small>{label}</small><b>{e(name)}</b>'
                + (f"<em>{more}</em>" if more else "") + "</div></div>")
    good = "".join(f"<b>{_span(w['start'][11:16], w['end'][11:16])}</b>" for w in c.get("nalla_neram") or []) or "<b>—</b>"
    bad = "".join(f'<div><span class="pj-ic glass">{_ico("glass")}</span><small>{label}</small><b>{_span(*r.split("-"))}</b></div>'
                  for label, r in (("ராகு காலம்", c.get("rahu")), ("எமகண்டம்", c.get("ema")), ("குளிகை", c.get("kuligai"))) if r)
    return (f'<div class="pj-top"><div class="pj-badge" aria-hidden="true"><b>{c["tamil"]["day"]}</b><span>{e(c["tamil"]["month"])}</span></div>'
            f'<div class="pj-date"><b>{DAY_TA.get(c["vara"]["name"], e(c["vara"]["name_ta"]))}</b><span>{d} {MONTHS[m]} {y}</span></div>'
            f'<div class="pj-sun"><span>{_ico("rise")}<small>சூரிய உதயம்</small><b>{_clock(c["sunrise"])}</b></span>'
            f'<span>{_ico("set")}<small>சூரிய அஸ்தமனம்</small><b>{_clock(c["sunset"])}</b></span></div></div>'
            f'<div class="pj-row pj-two">{item("moon", "திதி", c["tithi"]["name_ta"], till(c["tithi"]))}'
            f'{item("star", "நட்சத்திரம்", c["star"]["name_ta"], till(c["star"]))}</div>'
            f'<div class="pj-row pj-good"><span class="pj-ic clock">{_ico("clock")}</span><small>நல்ல நேரம்</small><p>{good}</p></div>'
            f'<div class="pj-row pj-bad">{bad}</div>')


@lru_cache(maxsize=8)
def _card(day: dt.date) -> dict:
    return today_panchangam.card(day)


# ---------- rasi palan ----------

@lru_cache(maxsize=64)
def _reading(rasi: int, period: str, day: dt.date, year: str = "tamil") -> dict:
    return rasi_palan.reading(rasi, period, day, year)


def _links(now: int | None = None) -> str:
    more = f"/{newyear.PAGE}" + (f"/{RASIS[now][0]}" if now is not None else "")
    items = "".join(f'<a href="/rasi-palan/{slug}"' + (' aria-current="page"' if i == now else "")
                    + f">{ta}</a>" for i, (slug, ta, _) in enumerate(RASIS))
    return f'<p><a href="{more}">{newyear.YEAR} புத்தாண்டு ராசி பலன்</a></p><nav class="pl-all" aria-label="12 ராசிகள்"><h2>ஒவ்வொரு ராசிக்கும் தனிப் பக்கம்</h2><div>{items}</div></nav>'


def _reading_html(d: dict, details: bool = True) -> str:
    areas = "".join(f'<div class="pl-area"><div><h3>{AREAS[i]}</h3><p>{e(a["line"]["ta"])}</p></div></div>'
                    for i, a in enumerate(d["areas"]))
    tips = "".join(f'<div class="pl-tip{" care" if k == "care" else ""}"><b>{label}</b><p>{e(d[k]["ta"])}</p></div>'
                   for k, label in (("good", "உங்களுக்குச் சாதகமானது"), ("care", "கவனிக்க வேண்டியது")) if d[k]["ta"])
    return (f'<p class="pl-when">{e(d["label"]["ta"])} · {newyear.RATING[d["rating"]][0] if d["period"] == "year" else RATING[d["rating"]]}</p>'
            f'<ul>{"".join(f"<li>{e(x)}</li>" for x in d["summary"]["ta"])}</ul>'
            + (f'<div class="pl-areas">{areas}</div>' + (f'<div class="pl-tips">{tips}</div>' if tips else "") if details else ""))


def palan_html(day: dt.date, rasi: int | None) -> str:
    """The rasi palan page: all 12 rasis for the day, or one rasi's day and year."""
    if rasi is None:
        rows = "".join(
            f'<li><a href="/rasi-palan/{slug}"><b>{ta}</b></a> · {RATING[d["rating"]]}: {e(d["summary"]["ta"][0])}</li>'
            for (slug, ta, _), d in ((r, _reading(i, "day", day)) for i, r in enumerate(RASIS)))
        return (f'<div class="pl-ssr"><header class="pl-hero"><div class="pl-in"><h1>ராசி பலன்</h1>'
                f'<p>இன்று, இந்த வாரம், இந்த மாதம், இந்த ஆண்டு உங்களுக்கு எப்படி இருக்கும் என்று பாருங்கள்</p></div></header>'
                f'<div class="pl-in"><section><h2>12 ராசிகளுக்கும் இன்றைய பலன்</h2><ul>{rows}</ul></section>'
                f'{_links()}</div></div>')
    _, ta, _ = RASIS[rasi]
    year = palan_year(day)
    return (f'<div class="pl-ssr"><header class="pl-hero"><div class="pl-in"><h1>{ta} ராசி பலன்</h1>'
            f'<p>{ta} ராசிக்கு இன்றைய பலனும் {year} ஆண்டுப் பலனும், கிரகங்களின் இன்றைய நிலைப்படி</p></div></header>'
            f'<div class="pl-in"><section><h2>இன்றைய பலன்</h2>{_reading_html(_reading(rasi, "day", day))}</section>'
            f'<section><h2>{year} ராசி பலன்</h2>{_reading_html(_reading(rasi, "year", dt.date(year, 1, 1), "english"), details=False)}</section>'
            f'{_links(rasi)}</div></div>')


# ---------- titles for the rasi pages ----------

def rasi_meta(rasi: int, day: dt.date) -> tuple[str, str]:
    _, ta, en = RASIS[rasi]
    year = palan_year(day)
    return (f"{ta} ராசி பலன் · இன்று, {year} · {en} Rasi Palan | AstroJothidam",
            f"{ta} ராசிக்கு இன்றைய ராசி பலனும் {year} ஆண்டுப் பலனும் — தொழில், பணம், குடும்பம், உடல்நலம், "
            f"கிரகப் பெயர்ச்சிப்படி காரணத்துடன். {en} rasi palan for today and {year}.")


def with_email(page_html: str, email: str) -> str:
    """The site's contact email in the footer, privacy and terms pages (CONTACT_EMAIL on the server)."""
    if not email:
        return page_html
    a = f'<a href="mailto:{e(email)}">{e(email)}</a>'
    return (page_html.replace('<p id="pv-email" hidden>மின்னஞ்சல்: <a href=""></a></p>', f'<p id="pv-email">மின்னஞ்சல்: {a}</p>')
            .replace('<p class="tm-email" hidden>மின்னஞ்சல்: <a href=""></a></p>', f'<p class="tm-email">மின்னஞ்சல்: {a}</p>')
            .replace('<div class="ft-contact" hidden><span data-t="contact">தொடர்புக்கு</span><a href=""></a></div>',
                     f'<div class="ft-contact"><span data-t="contact">தொடர்புக்கு</span>{a}</div>'))


def fill(page_html: str, page: str, rest: str, day: dt.date | None = None) -> str:
    """Show the address's screen and write today's panchangam and rasi palan into it."""
    day = day or today()
    view = view_of(page, rest)
    out = show(page_html, view)
    if view == "home":
        out = out.replace('<div class="pj" id="av-day" aria-live="polite"></div>',
                          f'<div class="pj" id="av-day" aria-live="polite">{panchangam_html(_card(day))}</div>', 1)
    if view == "panchangam":
        out = out.replace('<div id="pj-body"><p class="note" data-t="loading">சற்றுப் பொறுங்கள்…</p></div>',
                          f'<div id="pj-body"><div class="pj pj-ssr">{panchangam_html(_card(day))}</div></div>', 1)
    if view == "newyear":
        slug = rest.split("/")[0]
        slug = slug if slug in newyear.SLUGS else ""
        out = out.replace('<div id="newyear-body"></div>', f'<div id="newyear-body" data-key="{slug}|ta">{newyear.body(slug)}</div>', 1)
    if view == "palan":
        sub = rest.split("/")[0]
        when = day
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", sub):
            try:
                when = dt.date.fromisoformat(sub)
            except ValueError:
                pass
            if not 1900 <= when.year <= 2099:
                when = day
        out = out.replace('<div id="palan-body"></div>', f'<div id="palan-body">{palan_html(when, SLUGS.get(sub))}</div>', 1)
    return out
