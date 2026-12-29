"""The New Year rasi palan section: /rasi-palan-2027 (all 12 rasis) and /rasi-palan-2027/<rasi>.

Nothing is predicted here. Every line comes from rasi_palan.reading() for the calendar year.
The month scores need 144 readings, too slow for a small server, so they are worked out once
and kept in rulebook/newyear_2027.json (python -m newyear writes it; a test checks it still
matches the engine). For another year: change YEAR, run python -m newyear, and change the
address in web/route.js, web/index.html and web/newyear.js.
"""
from __future__ import annotations

import datetime as dt
import html
import json
from functools import lru_cache
from pathlib import Path

import rasi_palan as rp
from newyear_words import CALL, CAREFUL, GREET, IN, LEAD, OPEN, PRAY, STEADY, TELL, TURN

YEAR = 2027
PAGE = f"rasi-palan-{YEAR}"
FILE = Path(__file__).parent / "rulebook" / f"newyear_{YEAR}.json"
RASIS = [("mesham", "மேஷம்", "Mesham"), ("rishabam", "ரிஷபம்", "Rishabam"), ("mithunam", "மிதுனம்", "Mithunam"),
         ("kadagam", "கடகம்", "Kadagam"), ("simmam", "சிம்மம்", "Simmam"), ("kanni", "கன்னி", "Kanni"),
         ("thulam", "துலாம்", "Thulam"), ("viruchigam", "விருச்சிகம்", "Viruchigam"), ("dhanusu", "தனுசு", "Dhanusu"),
         ("magaram", "மகரம்", "Magaram"), ("kumbam", "கும்பம்", "Kumbam"), ("meenam", "மீனம்", "Meenam")]
SLUGS = {slug: i for i, (slug, _, _) in enumerate(RASIS)}
MONTH_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
            "October", "November", "December"]
RATING = {"good": ("நல்லது", "Good"), "mid": ("சாதாரணம்", "Average"), "hard": ("கவனம் தேவை", "Take care")}   # calmer than "difficult"
AREAS = [("தொழில்", "Work"), ("பணம்", "Money"), ("குடும்பம்", "Family"), ("உடல்நலம்", "Health")]
STRONG = 4   # an area at this level (of 5) or above is called favourable
e = html.escape


@lru_cache(maxsize=12)
def year_reading(rasi: int) -> dict:
    return rp.reading(rasi, "year", dt.date(YEAR, 1, 1), "english")


def work_out() -> list[dict]:
    """Each rasi's year rating, area levels and 12 month scores, from the engine."""
    out = []
    for i in range(12):
        y = year_reading(i)
        out.append({"rating": y["rating"], "areas": [a["level"] for a in y["areas"]],
                    "months": [round(rp.reading(i, "month", dt.date(YEAR, m, 15), "english")["score"], 3)
                               for m in range(1, 13)]})
    return out


@lru_cache(maxsize=1)
def facts() -> list[dict]:
    return json.loads(FILE.read_text(encoding="utf-8"))


def best_months(rasi: int, n: int = 3) -> list[int]:
    s = facts()[rasi]["months"]
    return sorted(sorted(range(12), key=lambda m: -s[m])[:n])


def hard_months(rasi: int, n: int = 2) -> list[int]:
    s = facts()[rasi]["months"]
    return sorted(sorted(range(12), key=lambda m: s[m])[:n])


@lru_cache(maxsize=4)
def moves(planet: str) -> list[dict]:
    """Where a slow planet is during the year: [{sign, from, until}] with IST dates."""
    a, b, _ = rp.period_bounds("year", dt.date(YEAR, 1, 1), "english")
    out, jd, end = [], rp._jd(a), rp._jd(b)
    while jd < end:
        nxt = rp._change(planet, jd, end - jd)
        nxt = end if nxt is None or nxt > end else nxt
        out.append({"sign": rp._sign(planet, (jd + nxt) / 2), "from": rp._time(jd).astimezone(rp.IST).date(),
                    "until": rp._time(nxt).astimezone(rp.IST).date()})
        jd = nxt + 1e-4
    return out


def _date(d: dt.date, en: bool) -> str:
    return f"{d.day} {MONTH_EN[d.month - 1]}" if en else f"{d.day} {rp.MONTH_TA[d.month - 1]}"


def _months(ms: list[int], en: bool) -> str:
    return ", ".join((MONTH_EN if en else rp.MONTH_TA)[m] for m in ms)


def _strong(rasi: int, en: bool) -> str:
    return ", ".join(AREAS[k][en] for k, level in enumerate(facts()[rasi]["areas"]) if level >= STRONG)


def _hero(title: str, text: str) -> str:
    return f'<header class="ny-hero"><div class="ny-in"><h1>{title}</h1><p>{text}</p></div></header>'


def _icon(i: int) -> str:
    return f'<span class="ny-ico" data-rasi-icon="{i}" aria-hidden="true"></span>'


def _own_chart(en: bool) -> str:
    title, text, cta = (("What about your own 2027?", "Rasi palan is general for everyone with that rasi. "
                         "Your own birth chart shows which months are good for you.", "See my 2027 by birth chart") if en else
                        ("உங்கள் 2027 எப்படி இருக்கும்?", "ராசி பலன் அந்த ராசிக்காரர்கள் எல்லோருக்கும் பொதுவானது. "
                         "உங்களுக்கு எந்த மாதங்கள் நல்லது என்பதை உங்கள் ஜாதகமே காட்டும்.", "என் ஜாதகப்படி பாருங்கள்"))
    return (f'<section class="ny-own"><div><h2>{title}</h2><p>{text}</p></div>'
            f'<a href="/ethirkala-palan">{cta} →</a></section>')


ASK = [(f"எனக்கு {YEAR} எப்படி இருக்கும்?", f"How will {YEAR} be for me?"), ("எனக்கு எப்போது திருமணம் நடக்கும்?", "When will I get married?"), ("எனக்கு எப்போது வேலை கிடைக்கும்?", "When will I get a job?"),
       ("எனக்கு எப்போது பணவரவு கூடும்?", "When will my money situation improve?"), ("எப்போது சொந்த வீடு வாங்கலாம்?", "When can I buy a house?")]


def _ask(en: bool) -> str:
    """The question box of the jathagam page, offered here: a tapped question is carried there (web/newyear.js)."""
    chips = "".join(f'<button type="button" data-ny-ask="{q[en]}">{q[en]}</button>' for q in ASK)
    title, text, cta = (("Ask anything about your own chart", "Pick a question. Your birth chart answers it with the months, free.", "Ask your own question") if en else
                        ("உங்கள் ஜாதகத்தைப் பற்றி எதுவும் கேளுங்கள்", "ஒரு கேள்வியைத் தொடுங்கள்; உங்கள் ஜாதகப்படி எந்த மாதம் என்று இலவசமாகச் சொல்கிறோம்.", "வேறு கேள்வி கேளுங்கள்"))
    return (f'<section class="ny-askbox"><h2>{title}</h2><p>{text}</p><div>{chips}'
            f'<button type="button" class="more" data-ny-ask="">{cta} →</button></div></section>')


def _moves_html(en: bool) -> str:
    names = rp.RASI_TA if not en else [r[2] for r in RASIS]
    rows = []
    for planet, ta, en_name in (("Jupiter", "குரு", "Jupiter (Guru)"), ("Saturn", "சனி", "Saturn (Sani)")):
        for a, b in zip(moves(planet), moves(planet)[1:]):
            rows.append((b["from"], f"{en_name}: {names[a['sign']]} → {names[b['sign']]}" if en
                         else f"{ta}: {names[a['sign']]} → {names[b['sign']]}"))
    rows.sort()
    items = "".join(f"<li><b>{_date(d, en)}</b><span>{t}</span></li>" for d, t in rows)
    title = "Planet moves in 2027" if en else "2027 குரு, சனி பெயர்ச்சி தேதிகள்"
    return f'<section class="ny-box"><h2>{title}</h2><ul class="ny-moves">{items}</ul></section>'


def _sani_html(en: bool) -> str:
    """Who has Sade Sati (Saturn in the 12th, 1st or 2nd) and Ashtama Sani (8th), period by period."""
    names = [r[2] if en else r[1] for r in RASIS]
    link = lambda i: f'<a href="/{PAGE}/{RASIS[i][0]}">{names[i]}</a>'
    rows = ""
    for s in moves("Saturn"):
        last = s["until"] - dt.timedelta(days=1)
        when = f"{_date(s['from'], en)} – {_date(last, en)}"
        seven = ", ".join(link((s["sign"] + k) % 12) for k in (-1, 0, 1))
        eight = link((s["sign"] - 7) % 12)
        rows += f"<tr><th scope=row>{when}</th><td>{seven}</td><td>{eight}</td></tr>"
    head = ("Period", "Sade Sati", "Ashtama Sani") if en else ("காலம்", "ஏழரைச் சனி", "அஷ்டமச் சனி")
    title = "Who has Sade Sati in 2027?" if en else "2027-இல் ஏழரைச் சனி யாருக்கு?"
    return (f'<section class="ny-box"><h2>{title}</h2><table><thead><tr>'
            + "".join(f"<th scope=col>{h}</th>" for h in head) + f"</tr></thead><tbody>{rows}</tbody></table></section>")


def _tone(f: dict) -> str:
    return "mid" if f["blocked"] else "good" if f["good"] else "care"


def _day(iso: str) -> dt.date:
    return dt.datetime.fromisoformat(iso).date()


FIRST, END = dt.date(YEAR, 1, 1), dt.date(YEAR + 1, 1, 1)


def periods(rasi: int) -> list[dict]:
    """The year cut at the Guru and Sani moves, with the life areas that go well and those that need
    care: [{from, until, tone, good, care}]. A stretch under 30 days joins the next one, and each
    planet counts for the days it really stands there. Neighbours that read the same are joined."""
    fs = year_reading(rasi)["factors"]      # Rahu and Ketu stay put but still count, as in the area scores
    cuts = [FIRST]
    for c in sorted({_day(f["from"]) for f in fs if FIRST < _day(f["from"]) < END}) + [END]:
        if c == END or (c - cuts[-1]).days >= 30:
            cuts.append(c)
    out: list[dict] = []
    for a, b in zip(cuts, cuts[1:]):
        net = dict.fromkeys(rp.AREAS, 0.0)
        for f in fs:
            days = (min(b, _day(f["until"]) if f["until"] else END) - max(a, _day(f["from"]))).days
            for area in f["areas"] if days > 0 else ():
                net[area] += {"good": 1, "mid": 0, "care": -1}[_tone(f)] * f["weight"] * days / (b - a).days
        good, care = [k for k in net if net[k] >= 1], [k for k in net if net[k] <= -1]
        tone = "both" if good and care else "good" if good else "care" if care else "mid"
        if out and (out[-1]["good"], out[-1]["care"]) == (good, care):
            out[-1]["until"] = b
        else:
            out.append({"from": a, "until": b, "tone": tone, "good": good, "care": care})
    return out


TONE = {"good": ("சாதகமான காலம்", "Favourable"), "both": ("கலந்த பலன்", "Mixed"),
        "care": ("நிதானம் தேவை", "Go steady"), "mid": ("சாதாரணம்", "Average")}


def _timeline(rasi: int, en: bool) -> str:
    """When: each period with its tag and one paragraph on what it brings."""
    items, used = "", {}

    def say(pool: list, key) -> str:       # the next wording not yet used on this page
        used[key] = used.get(key, -1) + 1
        return pool[(rasi + used[key]) % len(pool)][en]

    for p in periods(rasi):
        good, care = ([say(TELL[k][side], (k, side)) for k in p[side]] for side in ("good", "care"))
        text = [say(OPEN[p["tone"]], p["tone"])] + good + ([say(TURN, "turn")] if good and care else []) + care
        items += (f'<li class="{p["tone"]}" data-from="{p["from"]}" data-until="{p["until"]}"><h3>{_date(p["from"], en)} – '
                  f'{_date(p["until"] - dt.timedelta(days=1), en)}<em>{TONE[p["tone"]][en]}</em></h3><p>{" ".join(text)}</p></li>')
    return f'<section class="ny-box"><h2>{"2027 period by period" if en else "2027: எந்தக் காலம் எப்படி?"}</h2><ol class="ny-line">{items}</ol></section>'


def _life(f: dict, area: str, en: bool) -> str:
    """What this brings to one life area: plain words, no planet names, no fear."""
    if f["good"]:
        t = rp._text(f["planet"], f["house"], "en" if en else "ta", area)
        t = t.replace("Most probably, ", "").replace("பெரும்பாலும் ", "")      # said once for the whole page
        return e(t[:1].upper() + t[1:])
    return e(CAREFUL.get(f["planet"], {}).get(f["house"], {}).get(area, STEADY[area])[en])


def _area(rasi: int, n: int, en: bool) -> str:
    """One life area as a single statement that agrees with its verdict. A good year gives the good
    news; any other year opens with the matching LEAD line and adds advice, never a rosy line that
    would contradict the tag. The dates are in the timeline above."""
    key, level = rp.AREAS[n], facts()[rasi]["areas"][n]
    tag = "good" if level >= STRONG else "mid" if level == 3 else "hard"
    size: dict[tuple[bool, str], float] = {}
    for f in year_reading(rasi)["factors"]:
        if key in f["areas"]:
            a, b = max(_day(f["from"]), FIRST), min(_day(f["until"]) if f["until"] else END, END)
            line = (f["good"], _life(f, key, en))
            size[line] = size.get(line, 0) + (b - a).days * f["weight"] / (2 if f["blocked"] else 1)
    ranked = sorted(size, key=lambda x: -size[x])
    good, care = ([t for g, t in ranked if g is kind] for kind in (True, False))
    if len(good) > 1:       # Ketu's line is a general one: leave it out when there is better news
        ketu = {_life(f, key, en) for f in year_reading(rasi)["factors"] if f["planet"] == "Ketu" and f["good"]}
        good = [t for t in good if t not in ketu] or good
    ps, lead = periods(rasi), LEAD[key]
    if tag == "good":
        text = [lead["open"][en]] + good[:2] + [lead["but" if any(key in p["care"] for p in ps) else "good"][en]]
    elif tag == "mid":
        text = [lead["mid"][en]] + care[:1]
    else:
        text = [lead["some" if any(key in p["good"] for p in ps) else "hard"][en]] + care[:2]
    return f'<div class="ny-area {tag}"><h3>{AREAS[n][en]}<em class="{tag}">{RATING[tag][en]}</em></h3><p>{" ".join(text)}</p></div>'


def _in(areas: list[int], en: bool) -> str:
    """"Work and family", said as part of a sentence."""
    if en:
        names = [AREAS[k][1].lower() for k in areas]
        return " and ".join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)
    return " ".join(IN[k][len(areas) > 1] for k in areas)


def _greet(rasi: int, en: bool) -> str:
    """The first words of the palan, spoken to the reader."""
    pool, strong = GREET[facts()[rasi]["rating"]], [k for k, v in enumerate(facts()[rasi]["areas"]) if v >= STRONG]
    text = pool[rasi % len(pool)][en]
    if en:
        return f'<p class="ny-greet"><b>Dear {RASIS[rasi][2]} rasi friends,</b> {text}' + (f" You can expect good results in {_in(strong, en)}." if strong else "") + "</p>"
    return f'<p class="ny-greet"><b>{CALL[rasi]} ராசி அன்பர்களே,</b> {text}' + (f" குறிப்பாக {_in(strong, en)} நல்ல பலனை எதிர்பார்க்கலாம்." if strong else "") + "</p>"


def _verdict(rasi: int, en: bool) -> str:
    """The last words: when to begin things, what to look after, and a good wish."""
    months = _months(best_months(rasi), en)
    care = [k for k, v in enumerate(facts()[rasi]["areas"]) if v < 3]
    if en:
        t = [f"If you plan to start something important, choose {months}."] + ([f"Give a little extra care to {_in(care, en)}."] if care else []) \
            + ["Do your part with faith, and good things will follow."]
    else:
        t = [f"முக்கியமான காரியம் ஏதாவது தொடங்க நினைத்தால் {months} மாதங்களைத் தேர்ந்தெடுங்கள்."] \
            + ([f"{_in(care, en)} கொஞ்சம் கூடுதல் கவனம் வையுங்கள்."] if care else []) \
            + ["இறைவனை நம்பி உங்கள் கடமையைச் செய்யுங்கள்; நல்லதே நடக்கும்."]
    return f'<section class="ny-sum"><h2>{"2027 in short" if en else "மொத்தத்தில் 2027"}</h2><p>{" ".join(t)}</p></section>'


def to_pray(rasi: int) -> list[str]:
    """The planets to pray to: the one or two that ask for care longest this year (weighed as the engine weighs them)."""
    days: dict[str, float] = {}
    for f in year_reading(rasi)["factors"]:
        if _tone(f) == "care":
            a, b = max(_day(f["from"]), FIRST), min(_day(f["until"]) if f["until"] else END, END)
            days[f["planet"]] = days.get(f["planet"], 0) + (b - a).days * f["weight"]
    return sorted(days, key=lambda p: -days[p])[:2]


def _pariharam(rasi: int, en: bool) -> str:
    cards = ""
    for p in to_pray(rasi):
        name, pray, gift, temple, place = (x[en] for x in PRAY[p])
        rows = (("Worship", pray), ("Give", gift), ("Temple", f"<b>{temple}</b>, {place}")) if en else \
            (("வழிபாடு", pray), ("தானம்", gift), ("கோயில்", f"<b>{temple}</b>, {place}"))
        cards += f'<div class="ny-area"><h3>{name}</h3><dl>' + "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rows) + "</dl></div>"
    note = ("If the temple is far, your nearest temple is enough. A sincere prayer matters; there is no need to spend much." if en else
            "கோயில் தொலைவில் இருந்தால் அருகிலுள்ள கோயிலே போதும். மனதார வேண்டினாலே போதும்; அதிகம் செலவு செய்யத் தேவையில்லை.")
    return (f'<section class="ny-pari"><h2>{"Simple pariharam and temples to visit" if en else "எளிய பரிகாரமும் செல்ல வேண்டிய கோயிலும்"}</h2>'
            f'<div class="ny-areas">{cards}</div><p class="ny-note">{note}</p></section>')


SIDE = {"good": ("சாதகம்", "Good"), "care": ("கவனம்", "Take care"), "mid": ("நடுநிலை", "Neutral")}


def _why(rasi: int, en: bool) -> str:
    """The closed box for the curious: one small table per planet with dates, place and effect."""
    k, by = "en" if en else "ta", {}
    for f in year_reading(rasi)["factors"]:
        by.setdefault(f["planet"], []).append(f)
    cards = ""
    for planet, fs in by.items():
        rows = ""
        for f in sorted(fs, key=lambda f: f["from"]):
            a, b = max(_day(f["from"]), FIRST), min(_day(f["until"]) if f["until"] else END, END)
            when = ("All year" if en else "ஆண்டு முழுவதும்") if (a, b) == (FIRST, END) else f"{_date(a, en)} – {_date(b - dt.timedelta(days=1), en)}"
            label, tone = rp._label(planet, f["house"], k), _tone(f)
            place = f"House {f['house']}" if en else f"{f['house']}-ஆம் இடம்"
            rows += (f"<li><span>{when}</span><b>{place}{f'<small>{e(label)}</small>' if label else ''}</b>"
                     f'<em class="{tone}">{SIDE[tone][en]}</em></li>')
        cards += f"<div><h3>{PRAY[planet][0][en].split()[0]}</h3><ul>{rows}</ul></div>"
    head, text = (("Why? See the planet positions", "The palan comes from where each planet stands, counted from your rasi.") if en else
                  ("ஏன்? கிரக நிலைகளைப் பாருங்கள்", "உங்கள் ராசியிலிருந்து எண்ணும்போது ஒவ்வொரு கிரகமும் எந்த இடத்தில் இருக்கிறது என்பதை வைத்தே இந்தப் பலன்."))
    return f'<details class="ny-box ny-why"><summary>{head}</summary><p>{text}</p><div class="ny-why-in">{cards}</div></details>'


def _picker(rasi: int, en: bool) -> str:
    """All 12 rasis in the top band, so another rasi is one tap away."""
    links = "".join(f'<a href="/{PAGE}/{s}"' + (' aria-current="page"' if n == rasi else "") + f">{b if en else a}</a>"
                    for n, (s, a, b) in enumerate(RASIS))
    return f'<nav class="ny-in ny-top" aria-label="{"Choose a rasi" if en else "ராசியைத் தேர்ந்தெடுங்கள்"}">{links}</nav>'


def _hub(en: bool) -> str:
    cards = ""
    for i, (slug, ta, en_name) in enumerate(RASIS):
        strong = _strong(i, en)
        cards += (f'<a class="ny-card" href="/{PAGE}/{slug}">{_icon(i)}<div><h3>{en_name if en else ta}</h3>'
                  f'<p>{"The year" if en else "இந்த ஆண்டு"}: <b>{RATING[facts()[i]["rating"]][en]}</b></p>'
                  + (f'<p>{"Favourable" if en else "சாதகமானது"}: <b>{strong}</b></p>' if strong else "")
                  + f'<p>{"Better months" if en else "நன்றாக இருக்கும் மாதங்கள்"}: <b>{_months(best_months(i), en)}</b></p></div></a>')
    title = "New Year Rasi Palan 2027" if en else "2027 புத்தாண்டு ராசி பலன்"
    text = ("How will 2027 be for you? See the good months and the times to take care" if en else
            "2027 உங்களுக்கு எப்படி இருக்கும்? நல்ல மாதங்களையும் கவனமாக இருக்க வேண்டிய காலத்தையும் பாருங்கள்")
    pick = "Choose your rasi" if en else "உங்கள் ராசியைத் தேர்ந்தெடுங்கள்"
    rel = ("“Better months” compares a rasi’s months with each other." if en else
           "“நன்றாக இருக்கும் மாதங்கள்” என்பது அந்த ராசியின் மற்ற மாதங்களோடு ஒப்பிட்டுச் சொல்வது.")
    ask, make = (("Don’t know your rasi?", "Find it free from your birth details") if en else
                 ("உங்கள் ராசி தெரியாதா?", "பிறந்த விவரம் கொடுத்து இலவசமாக அறியுங்கள்"))
    return (_hero(title, text) + f'<div class="ny-in"><h2 class="ny-pick">{pick}</h2><div class="ny-cards">{cards}</div>'
            f'<p class="ny-note">{rel}</p><p class="ny-ask">{ask} <a href="/jathagam">{make} →</a></p>{_ask(en)}'
            f'<div class="ny-two">{_moves_html(en)}{_sani_html(en)}</div>{_own_chart(en)}</div>')


def _rasi(i: int, en: bool) -> str:
    slug, ta, en_name = RASIS[i]
    name = en_name if en else ta
    title = f"{name} Rasi Palan 2027" if en else f"{name} ராசி பலன் 2027"
    text = (f"How 2027 looks for {name}: work, money, family and health" if en else
            f"{name} ராசிக்கு 2027 எப்படி இருக்கும்: தொழில், பணம், குடும்பம், உடல்நலம்")
    boxes = [("The year" if en else "இந்த ஆண்டு", RATING[facts()[i]["rating"]][en], "")]
    if _strong(i, en):
        boxes.append(("Favourable" if en else "சாதகமானது", _strong(i, en), " good"))
    boxes += [("Better months" if en else "நன்றாக இருக்கும் மாதங்கள்", _months(best_months(i), en), " good"),
              ("Go slow in" if en else "நிதானம் தேவைப்படும் மாதங்கள்", _months(hard_months(i), en), " care")]
    facts_html = "".join(f'<div class="ny-fact{c}"><small>{a}</small><b>{b}</b></div>' for a, b, c in boxes)
    areas = "".join(_area(i, n, en) for n in range(4))
    soft = "What most probably happens, taking the whole year together." if en else "ஆண்டு முழுவதையும் சேர்த்துப் பார்த்தால் பெரும்பாலும் இப்படி இருக்கும்."
    others = "".join(f'<a href="/{PAGE}/{s}"' + (' aria-current="page"' if n == i else "") + f">{b if en else a}</a>"
                     for n, (s, a, b) in enumerate(RASIS))
    return (_hero(f"{_icon(i)}<span>{title}</span>", text).replace("</header>", _picker(i, en) + "</header>")
            + f'<div class="ny-in"><div class="ny-facts">{facts_html}</div>'
            f'{_greet(i, en)}{_timeline(i, en)}{_ask(en)}'
            f'<h2 class="ny-pick">{"Work, money, family, health" if en else "தொழில், பணம், குடும்பம், உடல்நலம்"}</h2><p class="ny-intro">{soft}</p>'
            f'<div class="ny-areas">{areas}</div>{_verdict(i, en)}{_pariharam(i, en)}{_why(i, en)}'
            f'<button type="button" class="ny-wa" data-ny-share="{slug}">{"Share on WhatsApp" if en else "WhatsApp-இல் பகிருங்கள்"}</button>'
            + _own_chart(en) +
            f'<nav class="ny-all" aria-label="{"12 rasis" if en else "12 ராசிகள்"}"><h2>{"Other rasis in 2027" if en else "மற்ற ராசிகளுக்கு 2027"}</h2><div>{others}</div>'
            f'<a class="ny-back" href="/{PAGE}">← {"All 12 rasis" if en else "12 ராசிகளும்"}</a></nav></div>')


@lru_cache(maxsize=26)
def body(slug: str = "", lang: str = "ta") -> str:
    """The section's HTML: the 12-rasi page for an empty or unknown slug, else that rasi's page."""
    en = lang == "en"
    return _rasi(SLUGS[slug], en) if slug in SLUGS else _hub(en)


def meta(slug: str = "") -> tuple[str, str]:
    if slug in SLUGS:
        _, ta, en = RASIS[SLUGS[slug]]
        return (f"{ta} ராசி பலன் {YEAR} · {en} Rasi Palan {YEAR} | AstroJothidam",
                f"{ta} ராசிக்கு {YEAR} புத்தாண்டு பலன்: தொழில், பணம், குடும்பம், உடல்நலம், நல்ல மாதங்கள், "
                f"குரு, சனி பெயர்ச்சி, காரணத்துடன். {en} New Year rasi palan {YEAR}.")
    return (f"{YEAR} புத்தாண்டு ராசி பலன் · 12 ராசிகள் · New Year Rasi Palan {YEAR} | AstroJothidam",
            f"12 ராசிகளுக்கும் {YEAR} புத்தாண்டு ராசி பலன்: நல்ல மாதங்கள், குரு, சனி பெயர்ச்சி தேதிகள், "
            f"ஏழரைச் சனி யாருக்கு, காரணத்துடன். Tamil New Year rasi palan {YEAR} for all 12 rasis.")


if __name__ == "__main__":
    FILE.write_text(json.dumps(work_out(), indent=1) + "\n", encoding="utf-8")
    print("written", FILE)
