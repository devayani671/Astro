"""Answers to "when" questions: when will I marry, have a child, get a job...

Code decides, words explain. The rules are the common classical ones:
  1. An event comes in the sub-period (bhukti) of a planet tied to its house:
     the house lord, a planet sitting in the house, or the event's karaka.
     If the main period's lord is tied too, the window is stronger.
  2. Jupiter's transit picks the best months inside that window. For marriage
     this is the Tamil "guru balam" (Jupiter 2, 5, 7, 9 or 11 from the Moon sign);
     for the rest, Jupiter sitting in or looking at (5th, 7th, 9th aspect) the house.
Houses are counted from the lagna, or from the Moon sign when the birth time is
not sure. Only the next 15 years are searched, and only from a sensible age.
"""

from datetime import datetime, timedelta, timezone
from functools import lru_cache

from engine import ephemeris
from engine.constants import SIGN_LORDS, SIGNS

YEARS_AHEAD = 15

# event -> houses, karaka, youngest age searched
EVENTS = {
    "marriage": {"houses": [7], "karaka": "Venus", "age": 21, "max_age": 60},
    "children": {"houses": [5], "karaka": "Jupiter", "age": 22, "max_age": 45},
    "career": {"houses": [10], "karaka": "Saturn", "age": 18},
    "home": {"houses": [4], "karaka": "Mars", "age": 23},
    "money": {"houses": [2, 11], "karaka": "Jupiter", "age": 18},
    "travel": {"houses": [12, 9], "karaka": "Rahu", "age": 16},
    "vehicle": {"houses": [4], "karaka": "Venus", "age": 18},
    "business": {"houses": [7, 10], "karaka": "Mercury", "age": 21},
    "education": {"houses": [4, 5, 9], "karaka": "Mercury", "age": 15},
}
# What a window means, said plainly (classical texts time the event itself)
MEANS = {
    "children": {"ta": "இந்தக் காலம் குழந்தை பிறப்பதற்கானது (சந்தான பாக்கியம்). கருத்தரிப்பு பொதுவாக இதற்கு ஏறக்குறைய 9 மாதங்கள் முன்பு இருக்கும்.",
                 "en": "This window is for the child's arrival (santana bhagyam). Conception is usually about 9 months earlier."},
    "marriage": {"ta": "இந்தக் காலம் திருமணம் நடப்பதற்கானது. பேச்சுவார்த்தை, நிச்சயதார்த்தம் இதற்குச் சில மாதங்கள் முன்பே தொடங்கலாம்.",
                 "en": "This window is for the wedding itself. Talks and the engagement can begin a few months before."},
    "home": {"ta": "இந்தக் காலம் வீடு உங்கள் கைக்கு வருவதற்கானது — வாங்குவது, கட்டி முடிப்பது, குடிபுகுவது.",
             "en": "This window is for the house coming to you: buying, finishing the build, or moving in."},
    "career": {"ta": "இந்தக் காலத்தில் புதிய வேலை, பதவி உயர்வு அல்லது நல்ல மாற்றம் வரலாம்.",
               "en": "In this window a new job, a promotion or a good change can come."},
}
GURU_BALAM = {2, 5, 7, 9, 11}
JUPITER_LOOKS = {1, 5, 7, 9}

TA = {
    "vehicle": {"dat": "வாகனம் வாங்க", "fav": "வாகனம் வாங்கச் சாதகமான", "karaka": "வாகனங்களுக்குக் காரகர்",
                "done": "ஏற்கெனவே வாகனம் இருந்தால், இவற்றைப் புதிய வாகனம் அல்லது மாற்றத்துக்கான நேரமாகப் படியுங்கள்."},
    "business": {"dat": "சொந்தத் தொழில் தொடங்க", "fav": "சொந்தத் தொழில் தொடங்கச் சாதகமான", "karaka": "வணிகத்துக்குக் காரகர்",
                 "done": "ஏற்கெனவே தொழில் செய்தால், இவற்றை விரிவாக்கத்துக்கு உரிய நேரமாகப் படியுங்கள்."},
    "education": {"dat": "கல்விக்கு", "fav": "படிப்புக்கும் தேர்வுகளுக்கும் சாதகமான", "karaka": "கல்விக்குக் காரகர்",
                  "done": "படிப்பு முடிந்திருந்தால், இவற்றைப் புதிய திறன்களைக் கற்கும் நேரமாகப் படியுங்கள்."},
    "marriage": {"dat": "திருமணத்துக்கு", "fav": "திருமணத்துக்குச் சாதகமான", "karaka": "திருமணத்துக்குக் காரகர்",
                 "done": "ஏற்கெனவே திருமணம் ஆகியிருந்தால், இவற்றைக் குடும்ப வாழ்க்கைக்குச் சாதகமான நேரமாகப் படியுங்கள்."},
    "children": {"dat": "குழந்தைப் பேற்றுக்கு", "fav": "குழந்தைப் பேற்றுக்குச் சாதகமான", "karaka": "குழந்தைப் பேற்றுக்குக் காரகர்",
                 "done": "ஏற்கெனவே குழந்தை இருந்தால், இவற்றைப் பிள்ளைகளால் மகிழ்ச்சி தரும் நேரமாகப் படியுங்கள்."},
    "career": {"dat": "வேலைக்கும் பதவி உயர்வுக்கும்", "fav": "வேலைக்கும் பதவி உயர்வுக்கும் சாதகமான", "karaka": "தொழிலுக்குக் காரகர்",
               "done": "ஏற்கெனவே வேலையில் இருந்தால், இவற்றைப் பதவி உயர்வுக்கோ நல்ல மாற்றத்துக்கோ உரிய நேரமாகப் படியுங்கள்."},
    "home": {"dat": "சொந்த வீட்டுக்கு", "fav": "சொந்த வீடு வாங்கச் சாதகமான", "karaka": "வீடு, நிலம் ஆகியவற்றுக்குக் காரகர்",
             "done": "ஏற்கெனவே சொந்த வீடு இருந்தால், இவற்றைச் சொத்தும் வாகனமும் சேரும் நேரமாகப் படியுங்கள்."},
    "money": {"dat": "பண வரவுக்கு", "fav": "பண வரவுக்குச் சாதகமான", "karaka": "பணத்துக்குக் காரகர்", "done": ""},
    "travel": {"dat": "வெளிநாட்டுப் பயணத்துக்கு", "fav": "வெளிநாட்டுப் பயணத்துக்குச் சாதகமான", "karaka": "வெளிநாட்டுப் பயணத்துக்குக் காரகர்", "done": ""},
}
EN = {
    "vehicle": {"for": "buying a vehicle", "karaka": "the karaka of vehicles",
                "done": "If you already own one, read these as times for a new vehicle or an upgrade."},
    "business": {"for": "starting your own business", "karaka": "the karaka of trade",
                 "done": "If you already run a business, read these as times to grow it."},
    "education": {"for": "studies and exams", "karaka": "the karaka of learning",
                  "done": "If your studies are over, read these as good times to learn new skills."},
    "marriage": {"for": "marriage", "karaka": "the karaka (significator) of marriage",
                 "done": "If you are already married, read these as good times for family life."},
    "children": {"for": "children", "karaka": "the karaka of children",
                 "done": "If you already have children, read these as times of joy through them."},
    "career": {"for": "a job or a rise in career", "karaka": "the karaka of work",
               "done": "If you are already working, read these as times for a promotion or a good change."},
    "home": {"for": "your own house", "karaka": "the karaka of land and property",
             "done": "If you already own a house, read these as times when property or a vehicle comes in."},
    "money": {"for": "money coming in", "karaka": "the karaka of wealth", "done": ""},
    "travel": {"for": "travel abroad", "karaka": "the karaka of foreign lands", "done": ""},
}
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December"]


@lru_cache(maxsize=512)
def _jupiter_sign(year: int, month: int) -> int:
    mid = datetime(year, month, 15, 12, tzinfo=timezone.utc)
    return int(ephemeris.planets(ephemeris.julian_day(mid))["Jupiter"][0] // 30)


def _months(first: datetime, last: datetime):
    y, m = first.year, first.month
    while (y, m) <= (last.year, last.month):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def _ties(planet: str, ref: int, houses: list[int], karaka: str, natal: dict) -> list[tuple]:
    """How a planet is tied to the event: ("lord", n) / ("in", n) / ("karaka",)."""
    out = []
    for n in houses:
        if SIGN_LORDS[(ref + n - 1) % 12] == planet:
            out.append(("lord", n))
    for n in houses:
        if (natal[planet] - ref) % 12 + 1 == n:
            out.append(("in", n))
    if planet == karaka:
        out.append(("karaka",))
    return out


def windows(chart: dict, event: str, now: datetime, sample: bool = False) -> dict:
    """The coming windows for an event, nearest first. Pure facts, no words.
    sample: the chart is one guess at an unknown birth time, so count from the Moon."""
    spec = EVENTS[event]
    uncertain = chart["birth_time"]["uncertain_facts"]
    natal = {p: SIGNS.index(d["sign"]) for p, d in chart["planets"].items()}
    moon_known = sample or "moon_sign" not in uncertain
    by_moon = sample or "lagna" in uncertain
    ref = natal["Moon"] if by_moon else SIGNS.index(chart["lagna"]["sign"])
    birth = datetime.fromisoformat(chart["birth"]["utc_time"])
    earliest = birth.replace(year=birth.year + spec["age"]) if not (birth.month == 2 and birth.day == 29) \
        else birth + timedelta(days=round(365.25 * spec["age"]))
    start = max(now, earliest)
    stop = start + timedelta(days=round(365.25 * YEARS_AHEAD))
    too_old, cut_hit, latest = False, False, None
    if spec.get("max_age"):
        latest = birth + timedelta(days=round(365.25 * spec["max_age"]))
        too_old = latest <= now

    def jupiter_helps(y, m):
        j = _jupiter_sign(y, m)
        if event == "marriage" and moon_known:
            n = (j - natal["Moon"]) % 12 + 1
            return n in GURU_BALAM, n
        for h in spec["houses"]:
            if ((ref + h - 1) - j) % 12 + 1 in JUPITER_LOOKS:
                return True, h
        return False, None

    found = []
    for main in chart["dashas"]:
        for sub in main["antardashas"]:
            s, e = datetime.fromisoformat(sub["start"]), datetime.fromisoformat(sub["end"])
            if e <= start or s >= stop or (latest is not None and start >= latest):
                continue
            sub_ties = _ties(sub["lord"], ref, spec["houses"], spec["karaka"], natal)
            if not sub_ties:
                continue
            if latest is not None and e > latest:        # past the age limit: cut, and say so
                cut_hit = True
                if s >= latest:
                    continue
                e = latest
            main_ties = _ties(main["lord"], ref, spec["houses"], spec["karaka"], natal)
            s, e = max(s, start), min(e, stop)
            best, run, jn = None, None, None
            for y, m in _months(s, e - timedelta(seconds=1)):
                ok, n = jupiter_helps(y, m)
                if ok and run is None:
                    run, jn = [(y, m), (y, m)], n
                elif ok and run is not None and best is None:
                    run[1] = (y, m)
                elif not ok and run is not None and best is None:
                    best = run
            best = best or run
            score = 2 + (1 if main_ties and main["lord"] != sub["lord"] else 0) + (1 if best else 0)
            found.append({"start": s, "end": e, "main": main["lord"], "antar": sub["lord"],
                          "ties": sub_ties, "main_ties": main_ties if main["lord"] != sub["lord"] else [],
                          "best": best, "jupiter_n": jn, "score": score,
                          "strong": score >= 3, "now": s <= now < e})
    return {"event": event, "windows": found, "by_moon": by_moon, "moon_known": moon_known,
            "min_age": spec["age"], "too_young": earliest > now,
            "max_age": spec.get("max_age"), "too_old": too_old, "age_cut": cut_hit and not too_old, "houses": spec["houses"],
            "karaka": spec["karaka"], "lord": SIGN_LORDS[(ref + spec["houses"][0] - 1) % 12]}


# ------------------------------------------------------------------ words ----

def _dbl(word):
    """The doubled hard consonant (ka, cha, ta, pa) Tamil puts after a dative "-kku" before such a word."""
    return word[0] + "\u0bcd" if word and word[0] in "\u0b95\u0b9a\u0ba4\u0baa" else ""


def _ym_ta(y, m):
    import readings_ta
    return f"{readings_ta.MONTHS[m - 1]} {y}"


def _ym_en(y, m):
    return f"{MONTHS_EN[m - 1]} {y}"


def _range(a, b, fmt):
    return fmt(*a) if a == b else f"{fmt(*a)} – {fmt(*b)}"


def _span(w, fmt):
    last = w["end"] - timedelta(seconds=1)
    return _range((w["start"].year, w["start"].month), (last.year, last.month), fmt)


def _tie_ta(planet, tie, event):
    import readings_ta
    name = readings_ta.PLANET[planet]
    if tie[0] == "lord":
        return f"{name} உங்கள் {tie[1]}-ஆம் வீட்டின் அதிபதி"
    if tie[0] == "in":
        return f"{name} உங்கள் {tie[1]}-ஆம் வீட்டில் இருக்கிறார்"
    return f"{name} {TA[event]['karaka']}"


def _tie_en(planet, tie, event):
    if tie[0] == "lord":
        return f"{planet} rules your {tie[1]}{_th(tie[1])} house"
    if tie[0] == "in":
        return f"{planet} sits in your {tie[1]}{_th(tie[1])} house"
    return f"{planet} is {EN[event]['karaka']}"


def _th(n):
    return "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def _pick(found):
    """The window to lead with: the nearest one, unless a strong one is near."""
    if not found:
        return None, None
    first = found[0]
    stronger = next((w for w in found[1:4] if w["strong"]), None) if not first["strong"] else None
    return first, stronger


def answer(chart: dict, certainty: str, now: datetime, event: str, lang: str,
           day_charts=None) -> dict:
    """day_charts: when the birth time is not known, a function giving the chart
    at several times across the birth day; the answer then covers all of them."""
    uncertain = chart["birth_time"]["uncertain_facts"]
    if (certainty == "unknown" or "moon_nakshatra" in uncertain) and day_charts is not None:
        return day_answer(day_charts(), now, event, lang)
    if certainty == "unknown" or "moon_nakshatra" in uncertain:
        if lang == "ta":
            import readings_ta
            return {"answer": readings_ta.NEEDS_TIME, "why": None}
        import readings
        return {"answer": readings.NEEDS_TIME, "why": None}
    facts = windows(chart, event, now)
    found = facts["windows"]
    first, stronger = _pick(found)
    out = (_words_ta if lang == "ta" else _words_en)(facts, first, stronger, event)
    near = None if facts["too_young"] or facts["too_old"] else _forecast_line(chart, now, event, first, lang)
    if near:
        lines = out["answer"].split("\n")
        at = next((i for i, x in enumerate(lines) if x.startswith(("இவை ஜோதிட", "These are the favourable"))), len(lines))
        lines.insert(at, near)
        out["answer"] = "\n".join(lines)
    out["topic"] = f"when:{event}"
    return out


# the forecast page's area for each event, so the chat names the same good months
FORECAST_AREA = {"marriage": "relationships", "career": "career", "business": "career",
                 "money": "money", "home": "home", "vehicle": "home", "education": "learning"}
FORECAST_MONTHS = 24


def _forecast_line(chart, now, event, first, lang):
    """What the forecast page shows for the same topic over the next two years, so the
    chat and that page agree: its good months; when there are none and the dasha window
    is far off, the nearest fair (average) months; and a plain word when the window's best
    months fall inside those two years but the forecast page does not mark them good."""
    area = FORECAST_AREA.get(event)
    if area is None:
        return None
    from rulebook import timing
    try:
        cal = timing.calendar(chart, now.date(), FORECAST_MONTHS)
    except Exception:
        return None
    rating = {tuple(int(x) for x in m["month"].split("-")): m["areas"].get(area, {}).get("rating")
              for m in cal.get("months", [])}
    fmt = _ym_ta if lang == "ta" else _ym_en
    ta = lang == "ta"

    def spans(months):
        runs = []
        for ym in months:
            if runs and ym == (runs[-1][1][0] + runs[-1][1][1] // 12, runs[-1][1][1] % 12 + 1):
                runs[-1][1] = ym
            else:
                runs.append([ym, ym])
        return ", ".join(_range(a, b, fmt) for a, b in runs[:3])

    good = [ym for ym, r in rating.items() if r == "good"]
    fair = [ym for ym, r in rating.items() if r == "steady"]
    far = first is None or (first["start"] - now).days > 540
    lines = []
    if good:
        lines.append((f"அதற்கு முன்பே, எதிர்காலப் பலன் பக்கத்தின் மாதக் கணக்குப்படி இந்த விஷயத்துக்கு நல்ல மாதங்கள்: {spans(good)}."
                      if far else f"எதிர்காலப் பலன் பக்கத்தின் மாதக் கணக்குப்படி அடுத்த இரண்டு வருடங்களில் இதற்கு நல்ல மாதங்கள்: {spans(good)}.")
                     if ta else
                     (f"Nearer than that, the month-by-month forecast shows good months for this: {spans(good)}."
                      if far else f"Month by month, the forecast page shows these as good months for this in the next two years: {spans(good)}."))
    elif far and fair:
        lines.append(f"அதுவரை, எதிர்காலப் பலன் பக்கத்தின் மாதக் கணக்குப்படி இதற்கு அருகில் உள்ள சாதாரணமான (நல்லதும் இல்லை, கடினமும் இல்லை) மாதங்கள்: {spans(fair)}."
                     if ta else
                     f"Until then, the nearest fair months for this on the month-by-month forecast (neither good nor difficult) are: {spans(fair)}.")
    if first and first.get("best"):
        (y1, m1), (y2, m2) = first["best"]
        inside = [ym for ym in rating if (y1, m1) <= ym <= (y2, m2)]
        if inside and not any(rating[ym] == "good" for ym in inside):
            word = {"steady": ("சாதாரண", "average"), "slow": ("மெதுவான", "slow")}.get(rating[inside[0]], ("சாதாரண", "average"))
            best = _range(*first["best"], fmt)
            lines.append(f"எதிர்காலப் பலன் பக்கத்தில் {best} {word[0]} மாதங்களாகக் காட்டப்படும்: அந்தப் பக்கம் ஒவ்வொரு மாதத்தையும் தனியாக மதிப்பிடுகிறது; இந்தப் பதில் உங்கள் தசா–புக்தி காலத்தைப் பார்க்கிறது."
                         if ta else
                         f"On the forecast page, {best} shows as {word[1]} for this: that page scores each month on its own, while this answer looks at your dasha and bhukti period.")
    return "\n".join(lines) or None


# ------------------------------------------------- birth time not known ----
# The dasha dates hang on the Moon's exact place, and the Moon moves about one
# star a day. So with no birth time, the windows are worked out for times across
# the whole day: months that come up whatever the hour are given first; if there
# are none, the full spread is given, frankly, as a range.

def _month_set(found):
    out = set()
    for w in found:
        out.update(_months(w["start"], w["end"] - timedelta(seconds=1)))
    return out


def _runs(months):
    """Sorted (year, month) list -> runs of back-to-back months [(first, last), ...]."""
    runs = []
    for ym in sorted(months):
        if runs and (runs[-1][1][0] * 12 + runs[-1][1][1]) + 1 == ym[0] * 12 + ym[1]:
            runs[-1][1] = ym
        else:
            runs.append([ym, ym])
    return [tuple(r) for r in runs]


def day_spread(charts, now, event):
    """Facts for an unknown birth time: windows common to every time of day, and the spread."""
    every = [windows(c, event, now, sample=True) for c in charts]
    sets = [_month_set(f["windows"]) for f in every]
    common = _runs(set.intersection(*sets)) if sets else []
    firsts = [f["windows"][0] for f in every if f["windows"]]
    spread = None
    if firsts:
        a = min(w["start"] for w in firsts)
        b = max(w["end"] for w in firsts) - timedelta(seconds=1)
        spread = ((a.year, a.month), (b.year, b.month))
    f0 = every[0]
    return {"common": common, "spread": spread, "some_none": len(firsts) < len(every),
            "none": not firsts, "too_old": f0["too_old"], "too_young": f0["too_young"],
            "age_cut": f0["age_cut"], "min_age": f0["min_age"], "max_age": f0["max_age"],
            "now_running": any(a <= (now.year, now.month) <= b for a, b in common)}


def day_answer(charts, now, event, lang):
    d = day_spread(charts, now, event)
    ta = lang == "ta"
    fmt = _ym_ta if ta else _ym_en
    lines = []
    if d["too_old"]:
        return {"answer": _too_old(event, d, ta), "why": None, "topic": f"when:{event}"}
    if d["common"]:
        first = d["common"][0]
        if ta:
            lead = (f"பெரும்பாலும் இப்போதே உங்களுக்கு{_dbl(TA[event]['fav'])} {TA[event]['fav']} காலம் நடக்கிறது — {_range(*first, fmt)}."
                    if d["now_running"] else f"{TA[event]['fav']} காலம் பெரும்பாலும்: {_range(*first, fmt)}.")
            lines.append("உங்கள் ஜாதகப்படி, " + lead)
            lines.append("உங்கள் பிறந்த நேரம் தெரியாததால், அன்று எந்த நேரத்தில் பிறந்திருந்தாலும் பொருந்தும் காலத்தை மட்டுமே சொல்கிறோம்.")
        else:
            lead = (f"a good window for {EN[event]['for']} is most probably running right now: {_range(*first, fmt)}."
                    if d["now_running"] else f"your window for {EN[event]['for']} is most probably {_range(*first, fmt)}.")
            lines.append("By your chart, " + lead)
            lines.append("Your birth time is not known, so this is the window that holds whatever hour you were born that day.")
        if len(d["common"]) > 1:
            lines.append("அடுத்த காலங்கள்:" if ta else "Later windows:")
            lines += [f"• {_range(*r, fmt)}" for r in d["common"][1:4]]
    elif d["spread"]:
        span = _range(*d["spread"], fmt)
        if ta:
            lines.append(f"உங்கள் ஜாதகப்படி, உங்கள் {TA[event]['fav']} அடுத்த காலம் {span} — பெரும்பாலும் இந்த இடைவெளிக்குள் வரும்.")
            lines.append("பிறந்த நேரம் தெரியாததால் இதைச் சிறிய காலமாகச் சுருக்க முடியவில்லை: சந்திரன் ஒரு நாளில் ஏறக்குறைய ஒரு நட்சத்திரம் நகர்வதால், "
                         "தசை புக்தித் தேதிகள் பிறந்த நேரத்தைப் பொறுத்து மாறுகின்றன.")
        else:
            lines.append(f"By your chart, your next window for {EN[event]['for']} most probably falls within {span}.")
            lines.append("Without your birth time I cannot narrow it: the Moon moves about one star a day, "
                         "so the dasha dates shift with the hour you were born.")
    else:
        lines.append(f"அடுத்த {YEARS_AHEAD} வருடங்களில் {TA[event]['dat']} என்று தனியாகக் குறிக்கும் காலம் உங்கள் ஜாதகத்தில் தெரியவில்லை. இது 'நடக்காது' என்று அர்த்தமல்ல."
                     if ta else f"In the next {YEARS_AHEAD} years your chart shows no window marked out for {EN[event]['for']}. That does not mean it will not happen.")
    if not d["none"] and event in MEANS:
        lines.insert(1, MEANS[event]["ta" if ta else "en"])
    if d["too_young"]:
        lines.append(f"உங்கள் வயதைக் கருத்தில் கொண்டு, {d['min_age']} வயதுக்குப் பிறகு வரும் காலங்களை மட்டுமே பார்த்தோம்."
                     if ta else f"Given your age, only windows after age {d['min_age']} are shown.")
    if d["age_cut"]:
        lines.append(f"{d['max_age']} வயது வரையிலான காலங்களை மட்டுமே பார்த்தோம்." if ta
                     else f"Only windows up to age {d['max_age']} are looked at.")
    lines.append("பிறந்த நேரம் தெரிந்தால், இதை இன்னும் துல்லியமாக, சில மாதங்களுக்குள் சொல்ல முடியும்." if ta
                 else "With your birth time, this can be narrowed to a few months.")
    why = ("விம்சோத்தரி தசை புக்தி · பிறந்த நாள் முழுவதற்குமான கணக்கு · சந்திர லக்னம் · குருப் பெயர்ச்சி" if ta
           else "Vimshottari dasha · worked out across the whole birth day · counted from the Moon sign · Jupiter transit")
    return {"answer": "\n".join(lines), "why": why, "topic": f"when:{event}", "needs_time": True}


def _too_old(event, facts, ta):
    if event == "marriage":
        if ta:
            return (f"உண்மையைச் சொல்கிறேன்: திருமணக் காலத்தை {facts['max_age']} வயது வரை மட்டுமே கணிக்கிறோம்.\n"
                    "இந்த வயதில் 7-ஆம் வீட்டை வாழ்க்கைத் துணையுடனான உறவுக்கும் கூட்டாண்மைக்கும் பார்க்கிறோம். "
                    "இப்போதைய காலம் எப்படி என்று அறிய 'இப்போது எனக்கு நல்ல காலமா?' என்று கேளுங்கள்.")
        return (f"Honestly: marriage windows are worked out only up to age {facts['max_age']}.\n"
                "At this age, the texts read the 7th house for your bond with your partner and for partnerships. "
                "Ask \"Is this a good time for me?\" to see how things look now.")
    if ta:
        return (f"உண்மையைச் சொல்கிறேன்: குழந்தைப் பேற்றுக்கான காலத்தை {facts['max_age']} வயது வரை மட்டுமே கணிக்கிறோம்; "
                "உங்கள் வயதில் அந்தக் காலம் கடந்துவிட்டது.\n"
                "இதே 5-ஆம் வீட்டை வைத்தே பிள்ளைகளால் வரும் மகிழ்ச்சியையும் பேரக்குழந்தைகளையும் பார்க்கிறோம். "
                "அதைப் பற்றி அறிய 'இப்போது எனக்கு நல்ல காலமா?' என்று கேளுங்கள்.")
    return (f"Honestly: windows for a child are worked out only up to age {facts['max_age']}, and at your age that time has passed.\n"
            "The texts read the same 5th house for joy through your children and grandchildren. "
            "Ask \"Is this a good time for me?\" to see how things look now.")


# ------------------------------------------------------------- follow-ups ----
# After a "when" answer, the next question is often about that answer. The chat
# keeps the topic and answers the common follow-ups; for anything else it gives
# the window again, frankly, rather than guessing.

FOLLOW = [
    ("gender", r"\bboy\b|\bgirl\b|\bson\b|daughter|gender|\bsex\b|ஆண் குழந்தை|பெண் குழந்தை|மகனா|மகளா|ஆணா|பெண்ணா"),
    ("conceive", r"conceiv|concep|pregnan|கரு|கர்ப்ப"),
    ("exact", r"exact|which month|what month|which date|what date|precise|எந்த மாத|தேதி|சரியான"),
    ("next", r"\bnext\b|\bafter\b|another|other|miss|அடுத்த|பிறகு|தவறினால்|வேறு"),
    ("why", r"\bwhy\b|reason|how do you know|ஏன்|காரணம்|எப்படிச் சொல்"),
    ("sure", r"sure|guarantee|certain|definitely|100|will it really|உறுதி|நிச்சயம்|கட்டாயம்"),
]


def follow_up(chart, certainty, now, topic, question, lang, day_charts=None) -> dict | None:
    import re
    if not topic or not topic.startswith("when:"):
        return None
    event = topic[5:]
    if event not in EVENTS:
        return None
    uncertain = chart["birth_time"]["uncertain_facts"]
    if certainty == "unknown" or "moon_nakshatra" in uncertain:
        return None if day_charts is None else _day_follow_up(day_charts(), now, event, question, lang, topic)
    kind = next((k for k, pat in FOLLOW if re.search(pat, question)), "other")
    facts = windows(chart, event, now)
    found = facts["windows"]
    fmt = _ym_ta if lang == "ta" else _ym_en
    ta = lang == "ta"
    if not found:
        text = (f"உங்கள் ஜாதகத்தில் அடுத்த {YEARS_AHEAD} வருடங்களில் {TA[event]['dat']} என்று தனியாகக் குறிக்கும் காலம் இல்லை; அதனால் இதற்கு மேல் துல்லியமாகச் சொல்ல முடியாது."
                if ta else f"No window for {EN[event]['for']} shows in the next {YEARS_AHEAD} years, so I cannot narrow it further.")
        return {"answer": text, "why": None, "topic": topic}
    w = found[0]
    best = _range(*w["best"], fmt) if w["best"] else None
    span = _span(w, fmt)
    if kind == "conceive" and event == "children":
        s, e = w["start"] - timedelta(days=270), w["end"] - timedelta(days=270)
        c_span = _range((s.year, s.month), (e.year, e.month), fmt)
        if ta:
            lines = [f"நல்ல கேள்வி. உங்கள் ஜாதகம் காட்டும் குழந்தை பிறக்கும் காலம்: {span}."]
            lines.append(f"அப்படியென்றால் கருத்தரிப்பு ஏறக்குறைய {c_span} காலத்தில் இருக்கலாம் (பிறப்புக்கு சுமார் 9 மாதங்கள் முன்பு).")
            if best:
                lines.append(f"மிகச் சிறந்த பிறப்புக் காலம் {best}; அதற்கேற்ற கருத்தரிப்பு அதற்கு 9 மாதங்கள் முன்பு.")
            lines.append("உடல்நலம் சார்ந்த முடிவுகளுக்கு மருத்துவரின் ஆலோசனையைப் பின்பற்றுங்கள்.")
        else:
            lines = [f"Good question. Your chart times the child's arrival: {span}."]
            lines.append(f"So conception would be roughly {c_span} (about 9 months before the birth).")
            if best:
                lines.append(f"The best birth months are {best}; conception about 9 months before that.")
            lines.append("For health decisions, follow your doctor's advice.")
    elif kind == "gender":
        lines = (["உண்மையைச் சொல்கிறேன்: குழந்தை ஆணா பெண்ணா என்று நான் சொல்வதில்லை. ஜாதகத்தால் இதை நம்பகமாகச் சொல்ல முடியாது; "
                  "இந்தியாவில் கருவின் பாலினத்தைக் கண்டறிவது சட்டப்படி குற்றமும் கூட.",
                  f"உங்கள் ஜாதகம் காட்டுவது குழந்தைப் பேற்றுக்கான காலம்: {span}. எந்தக் குழந்தையும் வரம்தான்."]
                 if ta else ["Honestly, I do not say whether a child will be a boy or a girl. A chart cannot tell it reliably, "
                             "and in India finding out a baby's sex is against the law.",
                             f"What your chart shows is the window for a child: {span}. Every child is a blessing."])
    elif kind == "exact":
        if ta:
            lines = [f"ஜாதகத்தால் ஒரு குறிப்பிட்ட தேதியைச் சொல்ல முடியாது; காலத்தைத்தான் சொல்ல முடியும்."]
            lines.append(f"உங்கள் காலம் பெரும்பாலும் {span}." + (f" அதில் மிக வலுவான மாதங்கள்: {best} (குருவின் ஆதரவு சேரும் நேரம்)." if best else " இதற்குள் குருவின் தனி ஆதரவு உள்ள மாதம் இல்லை; காலம் முழுவதும் ஒரே அளவில் சாதகம்."))
            lines.append("அந்த மாதங்களுக்குள் நல்ல நாள் பார்க்க, பஞ்சாங்கம் பக்கத்தைப் பயன்படுத்துங்கள்.")
        else:
            lines = ["A chart cannot give an exact date, only a window."]
            lines.append(f"Your window is most probably {span}." + (f" The strongest months in it: {best}, when Jupiter adds support." if best else " No month in it has Jupiter's extra support, so it is evenly favourable."))
            lines.append("To pick a good day inside those months, use the Panchangam page.")
    elif kind == "next":
        rest = found[1:4]
        if ta:
            lines = [f"இந்தக் காலம் ({span}) தவறினால், அடுத்த வாய்ப்புகள்:"] if rest else [f"{span} காலத்துக்குப் பிறகு, அடுத்த {YEARS_AHEAD} வருடங்களுக்குள் வேறு காலம் தெரியவில்லை."]
            lines += [f"• {_span(x, fmt)} · {'வலுவான காலம்' if x['strong'] else 'நல்ல வாய்ப்பு'}" for x in rest]
        else:
            lines = [f"If this window ({span}) passes, the next chances are:"] if rest else [f"After {span}, no other window shows within {YEARS_AHEAD} years."]
            lines += [f"• {_span(x, fmt)} · {'strong' if x['strong'] else 'possible'}" for x in rest]
    elif kind == "why":
        out = answer(chart, certainty, now, event, lang)
        why_line = next((l for l in out["answer"].split("\n") if l.startswith(("ஏன்?", "Why?"))), "")
        lines = [why_line or ("காரணம்: தசா புக்தியும் குருப் பெயர்ச்சியும்." if ta else "Reason: the dasha periods and Jupiter's transit.")]
        lines.append("விதி: ஒரு விஷயம், அதன் வீட்டு அதிபதி, அந்த வீட்டில் இருக்கும் கிரகம் அல்லது அதன் காரகர் — இவர்களின் புக்தியில்தான் பெரும்பாலும் நடக்கும். குரு பார்க்கும் மாதங்கள் மிகச் சிறந்தவை."
                     if ta else "The rule: an event comes in the sub-period of its house lord, a planet in that house, or its karaka. Months when Jupiter supports are the best.")
    elif kind == "sure":
        lines = ([f"உங்கள் ஜாதகம் மிக வலுவாகக் காட்டும் {'வலுவான' if w['strong'] else 'நல்ல'} காலம் இது: {span}.",
                  "உங்கள் ஜாதகத்தில் இதற்குரிய காலம் இதுதான்; பெரும்பாலும் இந்தக் காலத்தில் நடக்கும். இந்தக் காலத்தில் முழு முயற்சியுடன் செயல்படுங்கள்."]
                 if ta else [f"Your chart most strongly points to a {'strong' if w['strong'] else 'good'} window: {span}.",
                             "In your chart this is the time for it, so it will most probably happen in these months. Put your full effort in during them."])
    else:
        lines = ([f"உங்கள் ஜாதகம் காட்டும் காலம்: {span}." + (f" அதில் சிறந்த மாதங்கள்: {best}." if best else "")]
                 if ta else [f"The window your chart shows is {span}." + (f" Best months: {best}." if best else "")])
    return {"answer": "\n".join(lines), "why": None, "topic": topic}


def _day_follow_up(charts, now, event, question, lang, topic):
    import re
    kind = next((k for k, pat in FOLLOW if re.search(pat, question)), "other")
    ta = lang == "ta"
    fmt = _ym_ta if ta else _ym_en
    d = day_spread(charts, now, event)
    if kind == "gender" or d["too_old"] or d["none"]:
        return None if kind == "gender" else day_answer(charts, now, event, lang)
    a, b = d["common"][0] if d["common"] else d["spread"]
    if kind == "conceive" and event == "children":
        def back(ym):
            t = datetime(ym[0], ym[1], 15) - timedelta(days=270)
            return (t.year, t.month)
        text = ([f"நல்ல கேள்வி. உங்கள் ஜாதகம் காட்டும் குழந்தை பிறக்கும் காலம்: {_range(a, b, fmt)}.",
                 f"அப்படியென்றால் கருத்தரிப்பு ஏறக்குறைய {_range(back(a), back(b), fmt)} காலத்தில் இருக்கலாம் (பிறப்புக்கு சுமார் 9 மாதங்கள் முன்பு).",
                 "உடல்நலம் சார்ந்த முடிவுகளுக்கு மருத்துவரின் ஆலோசனையைப் பின்பற்றுங்கள்."] if ta else
                [f"Good question. Your chart times the child's arrival: {_range(a, b, fmt)}.",
                 f"So conception would be roughly {_range(back(a), back(b), fmt)} (about 9 months before the birth).",
                 "For health decisions, follow your doctor's advice."])
    else:
        text = ([f"உங்கள் பிறந்த நேரம் தெரியாததால், இதற்கு மேல் துல்லியமாகச் சொல்ல முடியாது. உங்கள் காலம்: {_range(a, b, fmt)}.",
                 "பிறந்த நேரத்தைக் கொடுத்தால், சரியான மாதங்களையும் காரணத்தையும் சொல்ல முடியும்."] if ta else
                [f"Without your birth time I cannot be more exact than this. Your window: {_range(a, b, fmt)}.",
                 "Give your birth time and I can name the best months and the reason."])
    return {"answer": "\n".join(text), "why": None, "topic": topic, "needs_time": True}


def _words_ta(facts, first, stronger, event):
    import readings_ta
    t, fmt = TA[event], _ym_ta
    lines = []
    if facts["too_old"]:
        return {"answer": _too_old(event, facts, True), "why": None}
    if first is None:
        lines.append(f"அடுத்த {YEARS_AHEAD} வருடங்களில் {t['dat']} என்று தனியாகக் குறிக்கும் "
                     "காலம் எதுவும் உங்கள் ஜாதகத்தில் தெரியவில்லை. இது 'நடக்காது' என்று அர்த்தமல்ல; நல்ல நாள் பார்த்து முயற்சி செய்யலாம்.")
    else:
        dasha = readings_ta._dasha_name(first["main"], first["antar"])
        if first["now"]:
            lines.append(f"உங்கள் ஜாதகப்படி, பெரும்பாலும் இப்போதே உங்களுக்கு{_dbl(t['fav'])} {t['fav']} காலம் நடக்கிறது — "
                         f"{_span(first, fmt)} ({dasha}).")
        else:
            lines.append(f"உங்கள் ஜாதகப்படி, {t['fav']} அடுத்த காலம் பெரும்பாலும் "
                         f"{_span(first, fmt)} ({dasha}).")
        if first["best"]:
            lines.append(f"அதிலும் {_range(*first['best'], fmt)} மிகச் சிறந்தது; அப்போது குருவின் ஆதரவும் சேர்கிறது.")
        why = [_tie_ta(first["antar"], x, event) for x in first["ties"]]
        why += [_tie_ta(first["main"], x, event) for x in first["main_ties"]]
        if first["best"]:
            n = first["jupiter_n"]
            why.append(f"அந்த மாதங்களில் குரு உங்கள் ராசிக்கு {n}-ஆம் இடத்தில் இருப்பார் (குரு பலம்)"
                       if event == "marriage" and facts["moon_known"]
                       else f"அந்த மாதங்களில் குரு உங்கள் {n}-ஆம் வீட்டைப் பார்க்கிறார்")
        lines.append("ஏன்? " + "; ".join(why) + ".")
        if stronger:
            lines.append(f"இதைவிட வலுவான காலம்: {_span(stronger, fmt)} "
                         f"({readings_ta._dasha_name(stronger['main'], stronger['antar'])}).")
        rest = facts["windows"][:4]
        if len(rest) > 1:
            lines.append("உங்கள் ஜாதகத்தில் தெரியும் காலங்கள்:")
            lines += [f"• {_span(w, fmt)} · {readings_ta._dasha_name(w['main'], w['antar'])} · "
                      f"{'வலுவான காலம்' if w['strong'] else 'நல்ல வாய்ப்பு'}" for w in rest]
    if facts["too_young"]:
        lines.append(f"உங்கள் வயதைக் கருத்தில் கொண்டு, {facts['min_age']} வயதுக்குப் பிறகு வரும் காலங்களை மட்டுமே பார்த்தோம்.")
    if facts["age_cut"]:
        lines.append(f"{facts['max_age']} வயது வரையிலான காலங்களை மட்டுமே பார்த்தோம்.")
    if facts["by_moon"]:
        lines.append("உங்கள் பிறந்த நேரம் உறுதியாக இல்லாததால், சந்திரன் இருக்கும் ராசியை லக்னமாக வைத்துக் கணித்திருக்கிறோம்.")
    lines.append("இவைதான் உங்களுக்குச் சாதகமான காலங்கள். இந்தக் காலங்களில் முழு முயற்சியுடன் செயல்படுங்கள்.")
    if first is not None and event in MEANS:
        lines.insert(1, MEANS[event]["ta"])
    if t["done"] and first is not None:
        lines.append(t["done"])
    houses = ", ".join(f"{n}-ஆம்" for n in facts["houses"])
    lord = readings_ta.PLANET[facts["lord"]]
    return {"answer": "\n".join(lines),
            "why": f"விம்சோத்தரி தசை புக்தி · {houses} வீடு, அதிபதி {lord}, காரகர் "
                   f"{readings_ta.PLANET[facts['karaka']]} · குருப் பெயர்ச்சி"}


def _words_en(facts, first, stronger, event):
    t, fmt = EN[event], _ym_en
    lines = []
    if facts["too_old"]:
        return {"answer": _too_old(event, facts, False), "why": None}
    if first is None:
        lines.append(f"In the next {YEARS_AHEAD} years your chart shows no window marked out for "
                     f"{t['for']}. That does not mean it will not happen; pick a good day and go ahead.")
    else:
        dasha = f"{first['main']} – {first['antar']}"
        if first["now"]:
            lines.append(f"By your chart, a good window for {t['for']} is most probably running right now: "
                         f"{_span(first, fmt)} ({dasha} period).")
        else:
            lines.append(f"By your chart, your next good window for {t['for']} is most probably "
                         f"{_span(first, fmt)} ({dasha} period).")
        if first["best"]:
            lines.append(f"The best of it is {_range(*first['best'], fmt)}, when Jupiter adds its support.")
        why = [_tie_en(first["antar"], x, event) for x in first["ties"]]
        why += [_tie_en(first["main"], x, event) for x in first["main_ties"]]
        if first["best"]:
            n = first["jupiter_n"]
            why.append(f"in those months Jupiter is {n}{_th(n)} from your Moon sign (guru balam)"
                       if event == "marriage" and facts["moon_known"]
                       else f"in those months Jupiter looks at your {n}{_th(n)} house")
        lines.append("Why? " + "; ".join(why) + ".")
        if stronger:
            lines.append(f"A stronger window: {_span(stronger, fmt)} ({stronger['main']} – {stronger['antar']} period).")
        rest = facts["windows"][:4]
        if len(rest) > 1:
            lines.append("The windows in your chart:")
            lines += [f"• {_span(w, fmt)} · {w['main']} – {w['antar']} · "
                      f"{'strong' if w['strong'] else 'possible'}" for w in rest]
    if facts["too_young"]:
        lines.append(f"Given your age, only windows after age {facts['min_age']} are shown.")
    if facts["age_cut"]:
        lines.append(f"Only windows up to age {facts['max_age']} are looked at.")
    if facts["by_moon"]:
        lines.append("Your birth time is not certain, so houses are counted from your Moon sign.")
    lines.append("These are your favourable times. "
                 "Put your full effort in during these months.")
    if first is not None and event in MEANS:
        lines.insert(1, MEANS[event]["en"])
    if t["done"] and first is not None:
        lines.append(t["done"])
    houses = ", ".join(f"{n}{_th(n)}" for n in facts["houses"])
    return {"answer": "\n".join(lines),
            "why": f"Vimshottari dasha · {houses} house, lord {facts['lord']}, karaka {facts['karaka']} · Jupiter transit"}
