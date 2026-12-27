"""Rasi palan: what the planets' transits mean for each Moon sign, for a day,
a week, a month or a year.

Code decides, from rulebook/gochara.json (Phaladeepika ch. 26):
  * each planet's house counted from the rasi, and when it changes;
  * whether that house is good for the planet;
  * vedha: a good transit is blocked while another planet sits in its paired house;
  * dignity: a planet in its own or exaltation sign does no harm from a bad
    house, and one in its fall gives no good from a good house.
Positions are sidereal (Lahiri), as in the rest of the site; dates of sign
changes can differ by a few days from Vakya panchangams.
"""

from __future__ import annotations

import datetime as dt
import json
from functools import lru_cache
from pathlib import Path

import swisseph as swe

from engine import ephemeris

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
RULES = json.loads((Path(__file__).parent / "rulebook" / "gochara.json").read_text(encoding="utf-8"))
GRAHAS = json.loads((Path(__file__).parent / "rulebook" / "grahas.json").read_text(encoding="utf-8"))
PLANETS = ["Moon", "Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
BODY = {"Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS, "Mercury": swe.MERCURY,
        "Jupiter": swe.JUPITER, "Venus": swe.VENUS, "Saturn": swe.SATURN}
NAME_TA = {"Sun": "சூரியன்", "Moon": "சந்திரன்", "Mars": "செவ்வாய்", "Mercury": "புதன்", "Jupiter": "குரு",
           "Venus": "சுக்கிரன்", "Saturn": "சனி", "Rahu": "ராகு", "Ketu": "கேது"}
RASI_TA = ["மேஷம்", "ரிஷபம்", "மிதுனம்", "கடகம்", "சிம்மம்", "கன்னி", "துலாம்", "விருச்சிகம்", "தனுசு", "மகரம்", "கும்பம்", "மீனம்"]
RASI_EN = ["Mesha", "Rishabha", "Mithuna", "Kataka", "Simha", "Kanni", "Thula", "Viruchika", "Dhanus", "Makara", "Kumbha", "Meena"]
MONTH_TA = ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"]
AREAS = ["work", "money", "family", "health"]

# How much each planet counts in each kind of period. The Moon changes sign every
# two or three days, so it rules a single day; Saturn, Jupiter, Rahu and Ketu set a year.
WEIGHT = {
    "day":   {"Moon": 4, "Sun": 1, "Mars": 1, "Mercury": 1, "Venus": 1, "Jupiter": 2, "Saturn": 2, "Rahu": 1, "Ketu": 1},
    "week":  {"Moon": 1, "Sun": 2, "Mars": 2, "Mercury": 1.5, "Venus": 1.5, "Jupiter": 2, "Saturn": 2, "Rahu": 1, "Ketu": 1},
    "month": {"Sun": 2, "Mars": 2, "Mercury": 1, "Venus": 1, "Jupiter": 2.5, "Saturn": 2.5, "Rahu": 1, "Ketu": 1},
    "year":  {"Jupiter": 4, "Saturn": 4, "Rahu": 2, "Ketu": 2},
}


# ---------- positions ----------

@lru_cache(maxsize=200_000)
def _sign(planet: str, jd: float) -> int:
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_MOSEPH | swe.FLG_SIDEREAL
    if planet in ("Rahu", "Ketu"):
        lon = swe.calc_ut(jd, swe.MEAN_NODE, flags)[0][0]
        if planet == "Ketu":
            lon += 180
    else:
        lon = swe.calc_ut(jd, BODY[planet], flags)[0][0]
    return int((lon % 360) // 30)


def _jd(t: dt.datetime) -> float:
    return ephemeris.julian_day(t)


def _time(jd: float) -> dt.datetime:
    y, m, d, h = swe.revjul(jd)
    return (dt.datetime(y, m, d, tzinfo=dt.timezone.utc) + dt.timedelta(hours=h)).astimezone(IST).replace(second=0, microsecond=0)


def _step(planet: str) -> float:
    return 1 / 12 if planet == "Moon" else 0.5


def _change(planet: str, jd: float, limit_days: float) -> float | None:
    """First moment after jd when the planet changes sign (to the minute), or None."""
    start, step, t = _sign(planet, jd), _step(planet), jd
    while t - jd < limit_days:
        nxt = t + step
        if _sign(planet, nxt) != start:
            lo, hi = t, nxt
            while hi - lo > 1 / 1440:
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if _sign(planet, mid) == start else (lo, mid)
            return hi
        t = nxt
    return None


def _segments(planet: str, a: float, b: float) -> list[dict]:
    """The planet's signs between a and b, each with its start and end (the end
    may run past b: it is when the planet really leaves the sign)."""
    out, t = [], a
    look = 1200 if planet in ("Saturn", "Rahu", "Ketu") else 500 if planet == "Jupiter" else 120
    while t < b:
        end = _change(planet, t, look)
        out.append({"sign": _sign(planet, t + 1e-6), "start": t, "end": end})
        if end is None:
            break
        t = end + 1e-6
    return out


# ---------- judging one moment ----------

def _house(sign: int, rasi: int) -> int:
    return (sign - rasi) % 12 + 1


def _effect(planet: str, house: int) -> dict:
    e = RULES["effects"][planet]
    if planet == "Ketu":
        return e["good" if house in RULES["good"]["Ketu"] else "bad"]
    return e[str(house)]


def judge(rasi: int, jd: float, movers: set[str] | None = None) -> list[dict]:
    """Every planet's standing for this rasi at one moment. `movers` limits which
    planets may block (vedha); by default all of them may."""
    signs = {p: _sign(p, jd) for p in PLANETS}
    houses = {p: _house(s, rasi) for p, s in signs.items()}
    out = []
    for p in PLANETS:
        h, good = houses[p], houses[p] in RULES["good"][p]
        why = None
        v = RULES["vedha"].get(p)
        if good and v and str(h) in v["pairs"]:
            blockers = [q for q in PLANETS if q != p and q not in v["except"] and (movers is None or q in movers) and houses[q] == v["pairs"][str(h)]]
            if blockers:
                why = {"kind": "vedha", "by": blockers, "house": v["pairs"][str(h)]}
        dig = RULES["dignity"]
        if p in dig["exalted"]:
            if not good and (signs[p] == dig["exalted"][p] or signs[p] in dig["own"][p]):
                why = {"kind": "dignity", "exalted": signs[p] == dig["exalted"][p]}
            if good and signs[p] == (dig["exalted"][p] + 6) % 12:
                why = {"kind": "fall"}
        out.append({"planet": p, "sign": signs[p], "house": h, "good": good, "blocked": why})
    return out


def _score(j: dict) -> int:
    if j["blocked"]:
        return 0
    return 1 if j["good"] else -1


# ---------- periods ----------

# The 60 Tamil years, from Prabhava (Chithirai 1987) round to Akshaya.
YEAR_NAMES = [tuple(x.split("/")) for x in (
    "பிரபவ/Prabhava|விபவ/Vibhava|சுக்ல/Shukla|பிரமோதூத/Pramodhoota|பிரஜோற்பத்தி/Prajothpatti|ஆங்கீரச/Angirasa|ஸ்ரீமுக/Srimukha|பவ/Bhava|யுவ/Yuva|தாது/Dhathu|"
    "ஈஸ்வர/Eeswara|வெகுதானிய/Vehudhanya|பிரமாதி/Pramathi|விக்கிரம/Vikrama|விஷு/Vishu|சித்திரபானு/Chitrabhanu|சுபானு/Subhanu|தாரண/Dharana|பார்த்திப/Parthiba|விய/Viya|"
    "சர்வசித்து/Sarvajith|சர்வதாரி/Sarvadhari|விரோதி/Virodhi|விக்ருதி/Vikruthi|கர/Kara|நந்தன/Nandhana|விஜய/Vijaya|ஜய/Jaya|மன்மத/Manmatha|துன்முகி/Dhunmuki|"
    "ஹேவிளம்பி/Hevilambi|விளம்பி/Vilambi|விகாரி/Vikari|சார்வரி/Sarvari|பிலவ/Plava|சுபகிருது/Subakrith|சோபகிருது/Sobakrith|குரோதி/Krodhi|விசுவாவசு/Visuvasu|பராபவ/Parabhava|"
    "பிலவங்க/Plavanga|கீலக/Keelaka|சௌமிய/Saumya|சாதாரண/Sadharana|விரோதகிருது/Virodhikrithu|பரிதாபி/Paridhabi|பிரமாதீச/Pramadhisa|ஆனந்த/Aanandha|ராட்சச/Rakshasa|நள/Nala|"
    "பிங்கள/Pingala|காளயுக்தி/Kalayukthi|சித்தார்த்தி/Siddharthi|ரௌத்திரி/Raudhri|துன்மதி/Dhunmathi|துந்துபி/Dhundhubhi|ருத்ரோத்காரி/Rudhrodhgari|ரக்தாட்சி/Raktakshi|குரோதன/Krodhana|அட்சய/Akshaya"
).split("|")]


@lru_cache(maxsize=64)
def tamil_new_year(year: int) -> dt.date:
    """Chithirai 1 of `year`: the first day the Sun is in sidereal Mesham at sunset (18:00 IST),
    the same rule the home page uses for Tamil dates."""
    sign = lambda d: int(ephemeris.planets(ephemeris.julian_day(dt.datetime(d.year, d.month, d.day, 18, tzinfo=IST)))["Sun"][0] // 30)
    d = dt.date(year, 4, 8)
    while sign(d) != 0:
        d += dt.timedelta(days=1)
    return d

def period_bounds(period: str, today: dt.date, year: str = "tamil") -> tuple[dt.datetime, dt.datetime, dict]:
    """Start and end (IST) of the period that contains `today`, and its label.
    For a year, `year` picks the Tamil year (Chithirai to Panguni) or the calendar year (January to December)."""
    if period == "day":
        a = dt.datetime(today.year, today.month, today.day, 6, tzinfo=IST)
        return a, a + dt.timedelta(days=1), {"ta": _date_ta(today), "en": f"{today.day} {today.strftime('%B %Y')}"}
    if period == "week":                         # Sunday to Saturday, as Tamil weekly palans run
        first = today - dt.timedelta(days=(today.weekday() + 1) % 7)
        a = dt.datetime(first.year, first.month, first.day, 6, tzinfo=IST)
        last = first + dt.timedelta(days=6)
        return a, a + dt.timedelta(days=7), {"ta": f"{_date_ta(first)} – {_date_ta(last)}",
                                              "en": f"{first.day} {first.strftime('%b')} – {last.day} {last.strftime('%b %Y')}"}
    if period == "month":
        first = today.replace(day=1)
        nxt = (first + dt.timedelta(days=32)).replace(day=1)
        a = dt.datetime(first.year, first.month, 1, tzinfo=IST)
        return a, dt.datetime(nxt.year, nxt.month, 1, tzinfo=IST), {"ta": f"{MONTH_TA[first.month - 1]} {first.year}", "en": first.strftime("%B %Y")}
    if period == "year" and year == "english":   # the calendar year: 1 January to 31 December
        y = today.year
        return (dt.datetime(y, 1, 1, tzinfo=IST), dt.datetime(y + 1, 1, 1, tzinfo=IST),
                {"ta": f"{y} ஆங்கில வருடம் · 1 ஜனவரி – 31 டிசம்பர் {y}", "en": f"{y} · 1 January – 31 December {y}"})
    if period == "year":                         # the Tamil year: Chithirai 1 (Sun enters Mesham) to the next one
        y = today.year if today >= tamil_new_year(today.year) else today.year - 1
        first, nxt = tamil_new_year(y), tamil_new_year(y + 1)
        last = nxt - dt.timedelta(days=1)
        ta, en = YEAR_NAMES[(y - 1987) % 60]
        return (dt.datetime(first.year, first.month, first.day, 6, tzinfo=IST), dt.datetime(nxt.year, nxt.month, nxt.day, 6, tzinfo=IST),
                {"ta": f"{ta} வருடம் · {_date_ta(first)} – {_date_ta(last)}",
                 "en": f"{en} year · {first.day} {first.strftime('%b %Y')} – {last.day} {last.strftime('%b %Y')}"})
    raise ValueError("period must be day, week, month or year")


def _date_ta(d: dt.date) -> str:
    return f"{d.day} {MONTH_TA[d.month - 1]} {d.year}"


def _when(jd: float | None, period: str, lang: str) -> str:
    if jd is None:
        return ""
    t = _time(jd)
    # the clock time matters only for a change within the next few days
    if period in ("day", "week") and jd - _jd(dt.datetime.now(IST)) < 10:
        h = t.hour % 12 or 12
        today = dt.datetime.now(IST).date()
        if lang == "ta":
            part = "காலை" if t.hour < 12 else "பிற்பகல்" if t.hour < 16 else "மாலை" if t.hour < 19 else "இரவு"
            day = "இன்று" if t.date() == today else "நாளை" if t.date() == today + dt.timedelta(days=1) else f"{t.day} {MONTH_TA[t.month - 1]}"
            return f"{day} {part} {h}:{t.minute:02d}"
        clock = f"{h}:{t.minute:02d} {'am' if t.hour < 12 else 'pm'}"
        if t.date() in (today, today + dt.timedelta(days=1)):
            return f"{clock} {'today' if t.date() == today else 'tomorrow'}"
        return f"{t.day} {t.strftime('%b')} {clock}"
    return _date_ta(t.date()) if lang == "ta" else f"{t.day} {t.strftime('%B %Y')}"


# ---------- the reading ----------

def _ord(n: int, lang: str) -> str:
    if lang == "ta":
        return f"{n}-ஆம் இடம்"
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix} house"


def _place(house: int, to: bool = False) -> str:
    """'உங்கள் ராசிக்கு 5-ஆம் இடத்தில்' / '…இடத்துக்கு'; the 1st is the birth rasi itself (ஜென்ம ராசி)."""
    if house == 1:
        return "உங்கள் ஜென்ம ராசிக்கு" if to else "உங்கள் ஜென்ம ராசியிலேயே"
    return f"உங்கள் ராசிக்கு {house}-ஆம் {'இடத்துக்கு' if to else 'இடத்தில்'}"


def _pname(p: str, lang: str) -> str:
    if lang == "ta":
        return NAME_TA[p]
    return {"Sun": "the Sun", "Moon": "the Moon"}.get(p, p)


def _cap(t: str) -> str:
    return t[:1].upper() + t[1:]


def _label(p: str, house: int, lang: str) -> str | None:
    return _effect(p, house).get("label", {}).get(lang)


WHOLE = {"day": ("இன்று முழுவதும்", "all day"), "week": ("இந்த வாரம் முழுவதும்", "all this week"),
         "month": ("இந்த மாதம் முழுவதும்", "all this month"), "year": ("இந்த ஆண்டு முழுவதும்", "all this year")}
REST = {"day": ("இன்று நள்ளிரவு வரை", "for the rest of the day"), "week": ("இந்த வாரம் முடியும் வரை", "for the rest of this week"),
        "month": ("இந்த மாதம் முடியும் வரை", "for the rest of this month"), "year": ("இந்த ஆண்டு முடியும் வரை", "for the rest of this year")}


def _stay(p: str, seg: dict, house: int, period: str, lang: str, first: bool = True) -> str:
    """Where the planet is and for how long, as a sentence. Only dates inside the
    period are named: a stay that runs past its end is "all this week" and so on."""
    P, end = _pname(p, lang), _when(seg["end"], period, lang) if seg.get("end") else ""
    if first and not seg.get("current", True):
        first = False                       # it moves in later in the period
    # there from the start of the period, or moved in earlier and still there
    whole = (WHOLE if seg.get("began", True) else REST)[period][0 if lang == "ta" else 1]
    # a slower planet staying past the period: name the month it leaves, not "all day"
    if not end and p != "Moon" and seg.get("until"):
        u = _time(seg["until"])
        whole = f"{MONTH_TA[u.month - 1]} {u.year} வரை" if lang == "ta" else f"until {u.strftime('%B')} {u.year}"
    if lang == "ta":
        if first:
            t = f"{end + ' வரை ' if end else whole + ' '}{P} {_place(house)} இருக்கிறார்."
        else:
            start = _when(seg["start"], period, lang)
            t = (f"{start} முதல் {end} வரை {P} {_place(house)} இருப்பார்." if end
                 else f"{start} முதல் {P} {_place(house, True)}ப் பெயர்ச்சியாகிறார்.")
    else:
        if first:
            t = f"{_cap(P)} is in your {_ord(house, 'en')} {'until ' + end if end else whole}."
        else:
            t = f"From {_when(seg['start'], period, lang)}, {P} moves to your {_ord(house, 'en')}{' until ' + end if end else ''}."
    lab = _label(p, house, lang)
    if lab:
        t = t + (f" இதுதான் {lab}." if lang == "ta" else f" This is {lab} for you.")
    return t


def _text(p: str, house: int, lang: str, area: str | None = None) -> str:
    """What the transit brings: for one life area when the rulebook has a line for it."""
    e = _effect(p, house)
    return e.get("by_area", {}).get(area, e)[lang]


def _verdict(p: str, j: dict, lang: str, area: str | None = None) -> str:
    """Good or hard spell, then what it brings, then anything softening or holding it back."""
    b, P, e = j["blocked"], _pname(p, lang), _text(p, j["house"], lang, area)
    ta = lang == "ta"
    if b and b["kind"] == "vedha":
        names = ", ".join(_pname(q, lang) for q in b["by"])
        if ta:
            return (f"பொதுவாக இது நல்ல இடம்தான். {e} ஆனால் {names} {_place(b['house'])} இருந்து இதைத் {'தடுக்கின்றனர்' if len(b['by']) > 1 else 'தடுக்கிறார்'} (வேதை). "
                    "அதனால் இந்த நன்மை பெரும்பாலும் உங்களுக்கு முழுமையாகக் கிடைக்காது.")
        hold = "holds" if len(b["by"]) == 1 else "hold"
        return f"Normally this is a good place for you. {e} But {names} in your {_ord(b['house'], 'en')} {hold} it back (vedha), so you may get only part of it."
    if b and b["kind"] == "dignity":
        where = ("உச்ச" if b.get("exalted") else "சொந்த") if ta else ("its sign of exaltation" if b.get("exalted") else "its own sign")
        return (f"பொதுவாக இது சிரமமான இடம்தான். {e} ஆனால் {P} தன் {where} வீட்டில் பலமாக இருப்பதால், பெரும்பாலும் உங்களுக்குப் பெரிய பாதிப்பு இருக்காது." if ta
                else f"Normally this is a hard place. {e} But {P} is strong in {where}, so it most probably won't hurt you much.")
    if b:
        return (f"பொதுவாக இது நல்ல இடம்தான். {e} ஆனால் {P} நீச வீட்டில் பலமிழந்து இருப்பதால், இந்த நன்மை பெரும்பாலும் உங்களுக்குக் குறைவாகவே கிடைக்கும்." if ta
                else f"Normally this is a good place for you. {e} But {P} is weak in its sign of fall, so you may get less of it.")
    if j["good"]:
        return f"நல்ல செய்தி — இது உங்களுக்குச் சாதகமான அமைப்பு. {e}" if ta else f"This works in your favour. {e}"
    return f"இந்த அமைப்பு உங்களுக்குச் சாதகமாக இல்லை; கொஞ்சம் கவனமாக இருங்கள். {e}" if ta else f"This is not in your favour right now. {e}"


def _short(p: str, house: int, lang: str) -> str:
    """Planet and house only, for a card after the summary has given the dates."""
    return f"{_pname(p, lang)} ({house}-ஆம் இடம்):" if lang == "ta" else f"{_cap(_pname(p, lang))} ({_ord(house, 'en')}):"


def _say(p: str, seg: dict, j: dict, period: str, lang: str, first: bool = True, area: str | None = None) -> str:
    return f"{_stay(p, seg, j['house'], period, lang, first)} {_verdict(p, j, lang, area)}"


def _ok(x: dict) -> bool:
    return x["good"] and not x["blocked"]


AREA_NAME = {"work": ("தொழில்", "work"), "money": ("பண", "money"), "family": ("குடும்ப", "family"), "health": ("உடல்நல", "health")}


def _untouched(area: str, lang: str) -> str:
    return (f"இது உங்கள் {AREA_NAME[area][0]} விஷயங்களில் பெரிய மாற்றம் எதையும் கொண்டுவராது." if lang == "ta"
            else f"It won't change much in your {AREA_NAME[area][1]} matters.")


def _then(p: str, cur: dict, nxt: dict, period: str, lang: str, area: str | None = None) -> str:
    """The next change for an area: where the planet goes and whether things get better or harder."""
    when, h, e = _when(nxt["seg"]["start"], period, lang), nxt["house"], _text(p, nxt["house"], lang, area)
    lab = _label(p, h, lang)
    lab = f" ({lab})" if lab else ""
    touched = area is None or area in cur["areas"]
    if area and area not in nxt["areas"]:
        move = (f"{when} முதல் {_pname(p, lang)} {_place(h, True)}ப் பெயர்ச்சியாகிறார்{lab}." if lang == "ta"
                else f"From {when}, {_pname(p, lang)} moves to your {_ord(h, 'en')}{lab}.")
        if not touched:
            return ""
        return (f"{move} அதன் பிறகு உங்கள் {AREA_NAME[area][0]} விஷயங்களில் இதன் தாக்கம் குறையும்." if lang == "ta"
                else f"{move} After that it weighs less on your {AREA_NAME[area][1]} matters.")
    if not touched:
        cur = None      # nothing to compare with for this area: just say how it will be
    if lang == "ta":
        move = f"{when} முதல் {_pname(p, lang)} {_place(h, True)}ப் பெயர்ச்சியாகிறார்{lab}."
        if cur and _ok(nxt) and not _ok(cur):
            return f"{move} அப்போது பெரும்பாலும் உங்கள் நிலைமை நல்லபடியாக மாறும். {e}"
        if cur and _ok(cur) and not _ok(nxt):
            return f"{move} அப்போது பெரும்பாலும் உங்களுக்குச் சிரமங்கள் சற்றுக் கூடும். {e}"
        return f"{move} {_verdict(p, nxt['j'], lang, area)}"
    move = f"From {when}, {_pname(p, lang)} moves to your {_ord(h, 'en')}{lab}."
    if cur and _ok(nxt) and not _ok(cur):
        return f"{move} Then things most probably get better for you. {e}"
    if cur and _ok(cur) and not _ok(nxt):
        return f"{move} Then things most probably get harder for you. {e}"
    return f"{move} {_verdict(p, nxt['j'], lang, area)}"


def _level(ratio: float) -> int:
    return 1 if ratio < -0.5 else 2 if ratio < -0.15 else 3 if ratio < 0.15 else 4 if ratio < 0.5 else 5


def reading(rasi: int, period: str, today: dt.date | None = None, year: str = "tamil") -> dict:
    today = today or dt.datetime.now(IST).date()
    start, end, label = period_bounds(period, today, year)
    a, b = _jd(start), _jd(end)
    w = WEIGHT[period]
    now = _jd(dt.datetime.now(IST)) if today == dt.datetime.now(IST).date() else a

    # sample the period: every 3 hours for a day, twice a day for a week, daily for a month, weekly for a year
    gap = {"day": 1 / 8, "week": 0.5, "month": 1, "year": 7}[period]
    samples, t = [], a + gap / 2
    while t < b:
        samples.append(t)
        t += gap

    area_sum = {k: 0.0 for k in AREAS}
    area_max = {k: 0.0 for k in AREAS}
    total = top = 0.0
    for s in samples:
        for j in judge(rasi, s):
            p = j["planet"]
            if p not in w:
                continue
            sc = _score(j) * w[p]
            total += sc
            top += w[p]
            for ar in _effect(p, j["house"])["areas"]:
                area_sum[ar] += sc
                area_max[ar] += w[p]
    ratio = total / top if top else 0
    rating = "good" if ratio > 0.15 else "hard" if ratio < -0.15 else "mid"

    # the planets that matter for this period, sign by sign
    lead = sorted(w, key=lambda p: -w[p])
    segs = {p: _segments(p, a, b) for p in lead}
    # a blocker named in the text must last: in a month or a year the Moon passes in two days
    movers = set(w) if period == "day" else set(w) - {"Moon"}
    factors = []
    for p in lead:
        for seg in segs[p]:
            full = seg
            seg = dict(seg, end=seg["end"] if seg["end"] is not None and seg["end"] <= b else None, until=full["end"],
                       began=seg["start"] <= a + 1e-6, current=seg["start"] <= max(a, now) + 1e-6)
            mid = max(seg["start"], a) + (min(seg["end"] or b, b) - max(seg["start"], a)) / 2
            j = next(x for x in judge(rasi, mid, movers) if x["planet"] == p)
            factors.append({"planet": p, "house": j["house"], "good": j["good"], "blocked": j["blocked"],
                            "from": _time(seg["start"]).isoformat(timespec="minutes"),
                            "until": _time(full["end"]).isoformat(timespec="minutes") if full["end"] else None,
                            "weight": w[p], "seg": seg, "j": j,
                            "areas": _effect(p, j["house"])["areas"]})

    def text(lang: str) -> dict:
        told = []                      # factors already described in full

        def summary_lines() -> list[str]:
            out = []
            if period == "day":
                moon = [x for x in factors if x["planet"] == "Moon"]
                f = next((x for x in moon if (x["seg"]["end"] or 1e12) > max(now, a)), moon[0])   # where it is now
                out.append(_say("Moon", f["seg"], f["j"], period, lang))
                told.append(f)
            if period == "week":
                ch = [x for x in factors if x["planet"] == "Moon" and x["house"] == 8]
                if ch:
                    spans = "; ".join(f"{_when(max(x['seg']['start'], a), 'week', lang)} – {_when(x['seg']['end'] or b, 'week', lang)}" for x in ch)
                    out.append(f"இந்த வாரம் {spans} உங்களுக்குச் சந்திராஷ்டமம். அந்த நேரத்தில் முக்கியமான முடிவுகளை எடுக்காமல் தள்ளிப் போடுங்கள்." if lang == "ta"
                               else f"Your Chandrashtama this week: {spans}. Hold off on big decisions during that time.")
            live = lambda x: (x["seg"]["end"] or 1e12) > now      # already over: leave it out
            for p in (["Sun", "Mars"] if period in ("week", "month") else []):
                for x in [x for x in factors if x["planet"] == p and live(x)]:
                    out.append(_say(p, x["seg"], x["j"], period, lang))
                    told.append(x)
            for p in ("Saturn", "Jupiter") + (("Rahu",) if period == "year" else ()):
                xs = [x for x in factors if x["planet"] == p and live(x)]
                for i, x in enumerate(xs):
                    out.append(_say(p, x["seg"], x["j"], period, lang, first=i == 0))
                    told.append(x)
            return out

        def area_line(ar: str) -> str:
            cands = [x for x in factors if ar in x["areas"] and not (period != "day" and x["planet"] == "Moon")]
            if not cands:
                return ""
            # the heaviest planet touching this area (ties: the one touching it longest),
            # read where it stands now, then when that changes
            span = lambda x: min(x["seg"]["end"] or b, b) - max(x["seg"]["start"], a)
            rank = lambda p: (w[p], sum(span(x) for x in cands if x["planet"] == p))
            planet = max({x["planet"] for x in cands}, key=rank)
            same = [x for x in factors if x["planet"] == planet]
            here = max(now, a)
            i = next((k for k, x in enumerate(same) if (x["seg"]["end"] or 1e12) > here), 0)
            cur = same[i]
            # the summary above already says where the planet is and for how long
            stated = any(f is cur for f in told)
            stay = _short(planet, cur["house"], lang) if stated else _stay(planet, cur["seg"], cur["house"], period, lang)
            if ar in cur["areas"]:
                line = f"{stay} {_verdict(planet, cur['j'], lang, ar)}"
            else:
                line = f"{stay} {_untouched(ar, lang)}"
            told.append(cur)
            nxt = same[i + 1] if i + 1 < len(same) else None
            if nxt:
                line = f"{line} {_then(planet, cur, nxt, period, lang, area=ar)}".rstrip()
            return line

        lines = summary_lines()
        goods = [x for x in factors if x["good"] and not x["blocked"]]
        bads = [x for x in factors if not x["good"] and not x["blocked"]]
        pick = lambda xs: max(xs, key=lambda x: x["weight"]) if xs else None
        g, bd = pick(goods), pick(bads)
        return {
            "summary": lines,
            "areas": {ar: area_line(ar) for ar in AREAS},
            "good": _effect(g["planet"], g["house"])[lang] if g else "",
            "care": _effect(bd["planet"], bd["house"])[lang] if bd else "",
        }

    ta, en = text("ta"), text("en")
    areas = [{"key": ar, "level": _level(area_sum[ar] / area_max[ar]) if area_max[ar] else 3,
              "line": {"ta": ta["areas"][ar], "en": en["areas"][ar]}} for ar in AREAS]
    return {
        "rasi": rasi, "rasi_name": {"ta": RASI_TA[rasi], "en": RASI_EN[rasi]},
        "period": period, "label": label,
        "start": start.isoformat(), "end": end.isoformat(),
        "rating": rating, "score": round(ratio, 3),
        "summary": {"ta": ta["summary"], "en": en["summary"]},
        "areas": areas,
        "good": {"ta": ta["good"], "en": en["good"]},
        "care": {"ta": ta["care"], "en": en["care"]},
        "today": today_extras(rasi, today) if period == "day" else period_extras(rasi, period, samples, now),
        "factors": [{k: v for k, v in f.items() if k not in ("seg", "j")} for f in factors],
        "source": RULES["source"],
    }


# ---------- today's luck and remedy ----------

RASI_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]

def today_extras(rasi: int, day: dt.date) -> dict:
    """The planet helping this rasi most today gives the lucky colour and direction
    (Phaladeepika ch. 2); the one troubling it most is the one to propitiate, by
    worshipping its deity and giving its grain (ch. 2 sl. 27-28, ch. 26 sl. 49)."""
    a = _jd(dt.datetime(day.year, day.month, day.day, 6, tzinfo=IST))
    return period_extras(rasi, "day", [a + (k + 0.5) / 8 for k in range(8)], _jd(dt.datetime.now(IST)))


def period_extras(rasi: int, period: str, samples: list[float], now: float) -> dict:
    """Luck and remedy for a whole period: the same rule as for a day, weighed with
    that period's planets (the Moon only counts for a day: it changes sign every 2-3 days)."""
    w = {p: v for p, v in WEIGHT[period].items() if period == "day" or p != "Moon"}
    movers = None if period == "day" else set(w)          # in longer periods the Moon cannot block (vedha) either
    score = {p: 0.0 for p in w}
    seen = {p: [] for p in w}
    for t in samples:
        for j in judge(rasi, t, movers):
            if j["planet"] in w:
                score[j["planet"]] += _score(j) * w[j["planet"]]
                seen[j["planet"]].append((t, j))
    # the house it is in while it helps (or troubles), nearest to now: a planet can change house in the period

    def where(p: str, sign: int) -> dict:
        match = [x for x in seen[p] if _score(x[1]) == sign] or seen[p]
        return min(match, key=lambda x: abs(x[0] - now))[1]
    best = max(score, key=score.get)
    worst = min(score, key=score.get)
    out = {"source": "Phaladeepika ch. 2 sl. 8-16, 27-28; ch. 26 sl. 49", "luck": None, "remedy": None}
    if score[best] > 0:
        g, h = GRAHAS["planets"][best], where(best, 1)["house"]
        out["luck"] = {"basis": "transit", "planet": best, "planet_name": {"ta": NAME_TA[best], "en": best}, "house": h,
                       "colour": g["colour"], "direction": g["direction"]}
    else:                                                 # no planet helps today: fall back on the rasi's own lord
        lord = RASI_LORD[rasi]
        g = GRAHAS["planets"][lord]
        out["luck"] = {"basis": "lord", "planet": lord, "planet_name": {"ta": NAME_TA[lord], "en": lord}, "house": None,
                       "colour": g["colour"], "direction": g["direction"]}
    if score[worst] < 0:
        g, h = GRAHAS["planets"][worst], where(worst, -1)["house"]
        out["remedy"] = {"planet": worst, "planet_name": {"ta": NAME_TA[worst], "en": worst}, "house": h,
                         "label": _effect(worst, h).get("label"), "deity": g["deity"], "grain": g["grain"]}
    return out

