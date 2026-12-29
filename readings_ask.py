"""Answers for the everyday questions people really type in the question box: how a year, month
or day will be, when hard days ease, loans, love or arranged marriage, the partner, a job change,
health, temples, a gemstone, a planet's move, "tell me about myself" and so on.

find() says which of these a question is; reply() works the answer out from the chart. Life-event
dates still come from readings_when.py and the month scores from rulebook/timing.py, so every
answer agrees with the forecast page. The words are plain and never promise or frighten.
"""
import datetime as dt
import re

import chat_guard
import rasi_palan as rp
import readings_more as more
import readings_when as when
from readings_ask_words import HOW, MARRIED, NEW_YEAR, NEXT_MONTH, NEXT_YEAR, PATTERNS, THIS_MONTH, THIS_YEAR
from newyear_words import CAREFUL, PRAY, STEADY
from readings_more import AREAS, SIGNS, _sees, timing
from engine.constants import SIGN_LORDS

YEARS_ON = 10      # how far ahead "how will 20xx be" is answered

EVENT_OF = {"debt": "money", "govjob": "career", "abroadjob": "travel", "startbiz": "business", "rich": "money",
            "exam": "education", "remarry": "marriage", "delay": "marriage", "fame": "career", "buyhome": "home", "buycar": "vehicle"}


def _year(raw: str, now) -> int | None:
    """The year a question names: 2027, next year, this year (in December: the one about to begin), New Year."""
    m = re.search(r"(?<!\d)(20\d\d)(?!\d)", raw)
    if m:
        return int(m[1])
    if re.search(NEXT_YEAR, raw):
        return now.year + 1
    if re.search(NEW_YEAR, raw):
        return now.year + (now.month >= 10)
    return now.year if re.search(THIS_YEAR, raw) else None


def _month(raw: str, now) -> dt.date | None:
    if re.search(NEXT_MONTH, raw):
        return dt.date(now.year + now.month // 12, now.month % 12 + 1, 1)
    if re.search(THIS_MONTH, raw):
        return dt.date(now.year, now.month, 1)
    names = [(k + 1, w) for k, w in enumerate(rp.MONTH_TA)] + [(k + 1, w.casefold()) for k, w in enumerate(more.MONTHS_EN)]
    for k, w in names:
        if re.search(rf"(?<![\w\u0b80-\u0bff]){w}", raw) and (w not in ("may", "march", "மே") or re.search(rf"(?<![\w\u0b80-\u0bff]){w} (?:20\d\d|month|மாத)|\b(?:in|this|next) {w}\b", raw)):
            y = _year(raw, now) or now.year + (k < now.month)
            return dt.date(y, k, 1)
    return None


def find(raw: str, now, topic: str | None) -> tuple | None:
    """(kind, detail) when the question is one of these; None leaves it to the other answers."""
    if MARRIED.search(raw) and not re.search(r"\bwhen\b|எப்போ", raw):
        return ("married", None)
    hit = next((name for name, p in PATTERNS if p.search(raw)), None)
    how, year, month = re.search(HOW, raw), _year(raw, now), _month(raw, now)
    if hit in ("life", "better") and topic:      # "when will my money problems end": the topic's own answer
        return None
    if hit in (None, "life", "better") and not topic and not chat_guard.off_topic(raw):
        if re.search(r"இன்று|இன்னைக்கு|இன்றைய|\b(?:today|inn?ai?kk?i|indru)\b", raw):
            return ("day", 0)
        if re.search(r"நாளை|\b(?:tomorrow|naa?lai\w*)\b", raw):
            return ("day", 1)
        if re.search(r"இந்த வார|\bthis week\b|\bintha vaa?ram\b", raw):
            return ("week", None)
        if month and (how or re.search(r"\bwhat\b|என்ன", raw)):
            return ("month", month)
        bare = re.sub(r"20\d\d|[^\w\u0b80-\u0bff]|எனக்கு|\b(?:me|my|for|en|enak?ku|la|year)\b", "", raw) == ""
        if year and (how or bare or re.search(r"\bwhat\b|என்ன", raw)):
            return ("year", year)
    return (hit, None) if hit else None


# ------------------------------------------------------------- helpers ----

def _t(ta: bool, tamil, english):
    return tamil if ta else english


def _runs(months, ta, with_year=True):
    """'ஏப்ரல் – ஜூன், செப்டம்பர்' from [(year, month), ...]."""
    if with_year:
        fmt = when._ym_ta if ta else when._ym_en
    else:
        fmt = lambda y, m: (rp.MONTH_TA if ta else more.MONTHS_EN)[m - 1]
    return ", ".join(fmt(*a) if a == b else f"{fmt(*a)} – {fmt(*b)}" for a, b in when._runs(months))


def _ym(m):
    return int(m["month"][:4]), int(m["month"][5:7])


def _calendar(x, start: dt.date, months: int) -> list[dict] | None:
    if x["certainty"] == "unknown":
        return None
    cal = timing.calendar(x["chart"], start, months)
    return cal["months"] if cal["available"] else None


def _area(ta, key):
    return next(a[1] if ta else a[2] for a in AREAS if a[0] == key)


def _rasi(x) -> int | None:
    return None if "moon_sign" in x["chart"]["birth_time"]["uncertain_facts"] else SIGNS.index(x["chart"]["planets"]["Moon"]["sign"])


def _needs(x):
    return {**more._needs_time(x["lang"]), "needs_time": True}


def _say(lines, why=None, **extra):
    return {"answer": "\n".join(l for l in lines if l), "why": why, **extra}


def _why(ta):
    return _t(ta, "விம்சோத்தரி தசை புக்தி · குரு, சனி பெயர்ச்சி", "Vimshottari dasha · Jupiter and Saturn transits")


def _event(x, event, *before):
    """The dated answer for a life event, with a line or two of its own first."""
    r = when.answer(x["chart"], x["certainty"], x["now"], event, x["lang"], x["day_charts"])
    return {**r, "answer": "\n".join([b for b in before if b] + [r["answer"]])}


def _best(x, area: str, count: int = 12):
    """(good months, or the fairest ones when none is good; True when they are good) for one area, or overall."""
    ms = _calendar(x, x["now"].date(), count)
    if ms is None:
        return None
    rate = (lambda m: more._overall(m)) if area == "all" else (lambda m: m["areas"][area]["rating"])
    good = [_ym(m) for m in ms if rate(m) == "good"]
    return (good, "good") if good else ([_ym(m) for m in ms if rate(m) == "steady"], "steady")


def _best_line(x, area, count=12):
    """'Good months for this in the next year: ...' said honestly when there are none."""
    ta, got = x["ta"], _best(x, area, count)
    if got is None:
        return ""
    months, kind = got
    span = _t(ta, "அடுத்த ஒரு வருடத்தில்" if count == 12 else "அடுத்த மூன்று வருடங்களில்", "in the next year" if count == 12 else "in the next three years")
    if not months:
        return _t(ta, f"{span} இதற்கென்று தனியாக நல்ல மாதம் தெரியவில்லை; அவசரப்படாமல் நிதானமாகச் செல்லுங்கள்.",
                  f"No month stands out for this {span}; take it slowly, without haste.")
    if kind == "good":
        return _t(ta, f"{span} இதற்கு நல்ல மாதங்கள்: {_runs(months[:18], ta)}.", f"Good months for this {span}: {_runs(months[:18], ta)}.")
    if len(months) >= count - 1:
        return _t(ta, f"{span} இதற்குப் பெரிய ஏற்றமும் இல்லை, இறக்கமும் இல்லை; எல்லா மாதங்களும் சாதாரணமாகவே இருக்கின்றன.",
                  f"There is no big rise or fall for this {span}; every month is about average.")
    return _t(ta, f"{span} இதற்குச் சாதாரணமான மாதங்கள்: {_runs(months[:18], ta)}. மற்ற மாதங்களில் கொஞ்சம் கூடுதல் பொறுமை தேவை.",
              f"The fair months for this {span}: {_runs(months[:18], ta)}. The other months ask for a little more patience.")


# --------------------------------------------------- a year, month, day ----

CHANCES = [("marriage", "relationships", "திருமணம்", "marriage"), ("career", "career", "வேலை", "work"), ("money", "money", "பணவரவு", "money"),
           ("home", "home", "சொந்த வீடு", "a house"), ("travel", None, "வெளிநாடு", "going abroad")]


def year(x, y):
    ta, now, lead = x["ta"], x["now"], ""
    if y == now.year and now.month == 12:
        lead, y = _t(ta, f"{y} முடியப் போகிறது; அதனால் {y + 1} எப்படி என்று சொல்கிறேன்.", f"{y} is almost over, so here is {y + 1}."), y + 1
    if y < now.year or y > now.year + YEARS_ON:
        return _say([_t(ta, f"{now.year} முதல் {now.year + YEARS_ON} வரை உள்ள ஆண்டுகளுக்குப் பலன் சொல்கிறேன். '{now.year + 1} எனக்கு எப்படி இருக்கும்?' என்று கேளுங்கள்.",
                        f"I can read the years {now.year} to {now.year + YEARS_ON}. Ask me 'How will {now.year + 1} be for me?'")])
    first = now.month if y == now.year else 1
    ms = _calendar(x, dt.date(y, first, 1), 13 - first)
    if ms is None:
        return _year_by_rasi(x, y, lead)
    good = [_ym(m) for m in ms if more._overall(m) == "good"]
    slow = [_ym(m) for m in ms if more._overall(m) == "slow"]
    if len(good) >= max(4, len(slow)):
        head = _t(ta, "பெரும்பாலும் நல்ல ஆண்டு", "most probably a good year for you")
    elif len(slow) > len(ms) / 2:
        head = _t(ta, "கொஞ்சம் பொறுமை தேவைப்படும் ஆண்டு. பயப்பட ஒன்றுமில்லை; திட்டமிட்டுச் செய்தால் சமாளிக்கலாம்",
                  "a year that asks for a little patience. There is nothing to fear; with a plan you will manage")
    else:
        head = _t(ta, "பெரும்பாலும் ஏற்றமும் இறக்கமும் கலந்த ஆண்டு", "most probably a year of ups and downs together")
    lines = [lead, _t(ta, f"உங்கள் ஜாதகப்படி, {y} உங்களுக்கு{when._dbl(head)} {head}.", f"By your chart, {y} is {head}.")]
    top = good
    if not good and len(ms) >= 6 and len(slow) < len(ms):
        score = lambda m: sum(m["areas"][k]["score"] for k, _, _ in AREAS)
        top = sorted(_ym(m) for m in sorted((m for m in ms if _ym(m) not in slow), key=lambda m: -score(m))[:3])
    if top:
        lines.append(_t(ta, f"{'நன்றாக இருக்கும்' if good else 'மற்றவற்றைவிடச் சாதகமான'} மாதங்கள்: {_runs(top, ta, False)}. முக்கியமான காரியங்களை இந்த மாதங்களில் தொடங்குங்கள்.",
                        f"Your {'good' if good else 'better'} months: {_runs(top, ta, False)}. Start important things in these."))
    if slow and len(slow) < len(ms):
        lines.append(_t(ta, f"நிதானமாகச் செல்ல வேண்டிய மாதங்கள்: {_runs(slow, ta, False)}.", f"Months to go slowly: {_runs(slow, ta, False)}."))
    steady, care = [], []
    for key, a_ta, a_en in AREAS:
        r = [(m["areas"][key]["rating"], _ym(m)) for m in ms]
        g, name = [ym for k, ym in r if k == "good"], a_ta if ta else a_en
        if g:
            text = _t(ta, "ஆண்டு முழுவதும் சாதகம்", "favourable all year") if len(g) == len(ms) else _t(ta, f"நல்ல மாதங்கள் {_runs(g, ta, False)}", f"good months {_runs(g, ta, False)}")
            lines.append(f"• {name[:1].upper() + name[1:]}: {text}")
        elif sum(k == "slow" for k, _ in r) > len(ms) / 2:
            care.append((key, name))
        else:
            steady.append((key, name))
    chances, open_areas = [], set()
    for event, key, e_ta, e_en in CHANCES:
        if key in [k for k, _ in care]:
            continue
        f = when.windows(x["chart"], event, now)
        got = sorted({ym for w in f["windows"] if w["strong"] for ym in when._months(w["start"], w["end"] - dt.timedelta(seconds=1)) if ym[0] == y})
        if got and not f["too_old"]:
            open_areas.add(key)
            chances.append(f"{e_ta if ta else e_en} ({_t(ta, 'ஆண்டு முழுவதும்', 'all year') if len(got) == 12 else _runs(got, ta, False)})")
    if chances:
        lines.append(_t(ta, f"இந்த ஆண்டில் வாய்ப்பு அதிகமுள்ளவை: {', '.join(chances)}.", f"Where this year holds the best chances: {', '.join(chances)}."))
    steady = [n for k, n in steady if k not in open_areas]
    if steady:
        lines.append(_t(ta, f"சாதாரணமாக இருப்பவை: {', '.join(steady)}.", f"About average: {', '.join(steady)}."))
    if care:
        lines.append(_t(ta, f"கூடுதல் கவனம் தேவைப்படுபவை: {', '.join(n for _, n in care)}.", f"Needs a little extra care: {', '.join(n for _, n in care)}."))
    lines.append(_t(ta, "ஒரு விஷயத்தைப் பற்றி மட்டும் தெரிய வேண்டுமா? 'எனக்கு எப்போது வேலை கிடைக்கும்?' என்பது போலக் கேளுங்கள்.",
                    "Want one thing in detail? Ask me, for example, 'When will I get a job?'"))
    return _say(lines, _why(ta))


def _year_by_rasi(x, y, lead):
    """No exact birth time: the year by Moon sign, the same reading as the New Year page."""
    import newyear
    ta, rasi = x["ta"], _rasi(x)
    if rasi is None or y != newyear.YEAR:
        return _needs(x)
    f = newyear.facts()[rasi]
    head = {"good": ("பெரும்பாலும் நல்ல ஆண்டு", "most probably a good year"),
            "mid": ("பெரும்பாலும் ஏற்றமும் இறக்கமும் கலந்த ஆண்டு", "most probably a year of ups and downs together"),
            "hard": ("கொஞ்சம் பொறுமை தேவைப்படும் ஆண்டு; பயப்பட ஒன்றுமில்லை", "a year that asks for a little patience; there is nothing to fear")}[f["rating"]]
    name, strong = (rp.RASI_TA if ta else rp.RASI_EN)[rasi], newyear._strong(rasi, not ta)
    return _say([lead, _t(ta, f"உங்கள் {name} ராசிக்கு {y} {head[0]}.", f"For your Moon sign, {name}, {y} is {head[1]}."),
                 _t(ta, f"நன்றாக இருக்கும் மாதங்கள்: {newyear._months(newyear.best_months(rasi), False)}.",
                    f"Your better months: {newyear._months(newyear.best_months(rasi), True)}."),
                 strong and _t(ta, f"சாதகமானவை: {strong}.", f"Going well: {strong}."),
                 _t(ta, "பிறந்த நேரம் தெரியாததால் இது ராசியை மட்டும் வைத்துச் சொன்ன பொதுவான பலன். நேரம் தெரிந்தால் உங்கள் ஜாதகப்படி மாதம் மாதமாகச் சொல்கிறேன்.",
                    "Your birth time is not known, so this is the general reading for your Moon sign. With the time I can tell you month by month from your own chart.")],
                _t(ta, f"{name} ராசி · குரு, சனி, ராகு, கேது நிலை", f"{name} · Jupiter, Saturn, Rahu and Ketu"), needs_time=True)


def month(x, first):
    now, ta = x["now"], x["ta"]
    if (first.year, first.month) == (now.year, now.month):
        return more.good_now(x["chart"], x["certainty"], now, x["lang"])
    if first < now.date() or first.year > now.year + YEARS_ON:
        return year(x, first.year)
    ms = _calendar(x, first, 1)
    if ms is None:
        return _needs(x)
    m, name = ms[0], more._ym(first.year, first.month, x["lang"])
    head = {"good": ("பெரும்பாலும் நல்ல மாதம்", "most probably a good month for you"),
            "steady": ("பெரும்பாலும் சாதாரணமான மாதம்; பெரிய ஏற்றமும் இல்லை, இறக்கமும் இல்லை", "most probably an average month for you: no big rise, no big fall"),
            "slow": ("கொஞ்சம் பொறுமை தேவைப்படும் மாதம்; நிதானமாகச் செல்லுங்கள்", "a month that asks for a little patience; go slowly")}[more._overall(m)]
    pick = lambda r: ", ".join(a[1] if ta else a[2] for a in AREAS if m["areas"][a[0]]["rating"] == r)
    return _say([_t(ta, f"உங்கள் ஜாதகப்படி, {name} உங்களுக்கு{when._dbl(head[0])} {head[0]}.", f"By your chart, {name} is {head[1]}."),
                 pick("good") and _t(ta, f"நன்றாக இருப்பவை: {pick('good')}.", f"Going well: {pick('good')}."),
                 pick("slow") and _t(ta, f"கவனம் தேவை: {pick('slow')}.", f"Needs care: {pick('slow')}."),
                 _t(ta, "மற்ற மாதங்களை 'எதிர்காலப் பலன்' பக்கத்தில் பாருங்கள்.", "See the other months on the Future Forecast page.")], _why(ta))


def day(x, offset, period="day"):
    ta, rasi = x["ta"], _rasi(x)
    if rasi is None:
        return _needs(x)
    d = x["now"].astimezone(rp.IST).date() + dt.timedelta(days=offset)
    r = rp.reading(rasi, period, d)
    name = _t(ta, "இந்த வாரம்" if period == "week" else "நாளை" if offset else "இன்று",
              "this week" if period == "week" else "tomorrow" if offset else "today")
    head = {"good": ("பெரும்பாலும் நன்றாக இருக்கும்", "most probably good for you"), "mid": ("பெரும்பாலும் சாதாரணமாக இருக்கும்", "most probably average for you"),
            "hard": ("கொஞ்சம் நிதானமாகச் செல்லுங்கள்; அவசர முடிவுகளைத் தவிருங்கள்", "one to take slowly; avoid rushed decisions")}[r["rating"]]
    names = {"work": ("தொழில்", "work"), "money": ("பணம்", "money"), "family": ("குடும்பம்", "family"), "health": ("உடல்நலம்", "health")}
    pick = lambda ok: ", ".join(names[a["key"]][not ta] for a in r["areas"] if ok(a["level"]))
    good, care = pick(lambda v: v >= 4), pick(lambda v: v <= 2)
    lines = [_t(ta, f"உங்கள் {rp.RASI_TA[rasi]} ராசிக்கு {name} {head[0]}.", f"For your Moon sign, {rp.RASI_EN[rasi]}, {name} is {head[1]}."),
             good and _t(ta, f"நன்றாக இருப்பவை: {good}.", f"Going well: {good}."), care and _t(ta, f"கவனம் தேவை: {care}.", f"Needs care: {care}.")]
    if period == "day":
        luck = rp.today_extras(rasi, d)["luck"]
        lines.append(_t(ta, f"அதிர்ஷ்ட நிறம்: {luck['colour']['ta']}. திசை: {luck['direction']['ta']}.", f"Lucky colour: {luck['colour']['en']}. Direction: {luck['direction']['en']}."))
    lines.append(_t(ta, "முழுப் பலனை 'ராசி பலன்' பக்கத்தில் பாருங்கள்.", "The full reading is on the Rasi Palan page."))
    return _say(lines, _t(ta, f"{rp.RASI_TA[rasi]} ராசி · இன்றைய கிரக நிலை", f"{rp.RASI_EN[rasi]} · current planet positions"))


# ------------------------------------------------- hard days and relief ----

RELIEF = {
    "better": ("", ""),
    "peace": ("மன அமைதியை 4-ஆம் வீட்டை வைத்துப் பார்க்கிறோம்.", "Peace of mind is read from the 4th house."),
    "court": ("வழக்கில் யார் வெல்வார் என்று ஜாதகத்தை வைத்துச் சொல்ல மாட்டேன்; அதில் உங்கள் வழக்கறிஞர் சொல்வதைப் பின்பற்றுங்கள். உங்களுக்குக் காலம் எப்போது கைகொடுக்கும் என்பதைச் சொல்கிறேன்.",
              "I won't say from a chart who wins a case; go by your lawyer on that. What I can tell you is when the time is on your side."),
    "enemy": ("யார் எதிரி என்று ஜாதகம் காட்டாது. வீண் வாக்குவாதத்தைத் தவிர்த்து உங்கள் வேலையில் கவனம் வையுங்கள்; தொல்லை தானாகவே குறையும்.",
              "A chart does not show who is against you. Stay out of needless arguments and keep to your work; the trouble most probably fades."),
}


def relief(x, kind):
    ta, now = x["ta"], x["now"]
    ms = _calendar(x, now.date(), 36)
    if ms is None:
        r = _needs(x)
        return {**r, "answer": "\n".join(l for l in (RELIEF[kind][not ta], r["answer"]) if l)}
    rate = (lambda m: m["areas"]["home"]["rating"]) if kind == "peace" else more._overall
    lines, here = [RELIEF[kind][not ta]], rate(ms[0])
    good = [_ym(m) for m in ms if rate(m) == "good"]
    fair = [_ym(m) for m in ms if rate(m) == "steady"]
    if here == "good":
        run = when._runs(good)[0]
        lines.append(_t(ta, f"உங்கள் ஜாதகப்படி, உங்களுக்கு நல்ல காலம் பெரும்பாலும் இப்போதே நடக்கிறது: {when._range(*run, when._ym_ta)}.",
                        f"By your chart, your good time is most probably running already: {when._range(*run, when._ym_en)}."))
    elif here == "slow" and fair and not (good and good[0] < fair[0]):
        lines.append(_t(ta, f"உங்கள் ஜாதகப்படி, இப்போதைய சுமை பெரும்பாலும் {when._ym_ta(*fair[0])} முதல் குறையும். அதன்பிறகு காலம் சாதாரணமாக, சமாளிக்கக்கூடியதாக இருக்கும்.",
                        f"By your chart, the present load most probably eases from {when._ym_en(*fair[0])}. After that the time is average and manageable."))
    elif here == "slow" and good:
        lines.append(_t(ta, f"உங்கள் ஜாதகப்படி, நிலைமை பெரும்பாலும் {when._ym_ta(*good[0])} முதல் நன்றாக மாறும்.", f"By your chart, things most probably turn good from {when._ym_en(*good[0])}."))
    elif here == "steady":
        lines.append(_t(ta, "உங்கள் ஜாதகப்படி, இப்போது பெரும்பாலும் சாதாரணமான காலம்: பெரிய ஏற்றமும் இல்லை, பெரிய இறக்கமும் இல்லை. சீரான முயற்சியே முன்னேற்றம் தரும்.",
                        "By your chart, this is most probably an average time: no big rise, no big fall. Steady effort is what moves you forward."))
    else:
        lines.append(_t(ta, "உங்கள் ஜாதகப்படி, இது கொஞ்சம் நீண்ட பொறுமை தேவைப்படும் காலம். ஆனால் இதுவும் கடந்துபோகும்; சின்னச் சின்ன இலக்குகளாக வைத்து முன்னேறுங்கள்.",
                        "By your chart, this stretch asks for longer patience. It does pass; set small goals and move ahead one at a time."))
    if good:
        lines.append(_t(ta, f"அடுத்த மூன்று வருடங்களில் உங்களுக்கு நல்ல மாதங்கள்: {', '.join(when._range(*r, when._ym_ta) for r in when._runs(good)[:4])}.",
                        f"Your good months in the next three years: {', '.join(when._range(*r, when._ym_en) for r in when._runs(good)[:4])}."))
    lines.append(_t(ta, "மனதுக்குத் துணையாக எந்தத் தெய்வத்தை வணங்கலாம் என்று கேளுங்கள்; அதையும் சொல்கிறேன்.", "Ask me which god to worship now, and I will tell you that too."))
    return _say(lines, _why(ta))


# ------------------------------------------------------------ marriage ----

SPOUSE = {   # the sign on the 7th house, as the partner's nature
    "Aries": ("துணிச்சலும் சுறுசுறுப்பும் உள்ளவர்; மனதில் பட்டதை நேராகச் சொல்பவர்", "bold and active, someone who speaks plainly"),
    "Taurus": ("அமைதியும் பொறுமையும் உள்ளவர்; குடும்பத்தின் வசதியில் அக்கறை காட்டுபவர்", "calm and patient, caring about the family's comfort"),
    "Gemini": ("கலகலப்பாகப் பேசுபவர்; அறிவும் நகைச்சுவையும் உள்ளவர்", "talkative and bright, with a sense of humour"),
    "Cancer": ("அன்பும் அக்கறையும் நிறைந்தவர்; குடும்பத்தோடு நெருக்கமாக இருப்பவர்", "loving and caring, close to family"),
    "Leo": ("தன்னம்பிக்கையும் தலைமைக் குணமும் உள்ளவர்; மரியாதையை எதிர்பார்ப்பவர்", "confident, a natural leader who values respect"),
    "Virgo": ("எதையும் ஒழுங்காகச் செய்பவர்; பொறுப்பும் கவனமும் உள்ளவர்", "neat, responsible and careful"),
    "Libra": ("இனிமையாகப் பழகுபவர்; அழகையும் சமாதானத்தையும் விரும்புபவர்", "pleasant, fond of beauty and peace"),
    "Scorpio": ("ஆழமான அன்பும் மன உறுதியும் உள்ளவர்; மனதில் உள்ளதைச் சட்டென்று வெளியே சொல்லாதவர்", "deep in love and strong-willed, slow to say what is in the mind"),
    "Sagittarius": ("நேர்மையும் நல்ல எண்ணமும் உள்ளவர்; பயணத்தையும் கற்றலையும் விரும்புபவர்", "honest and good-hearted, fond of travel and learning"),
    "Capricorn": ("உழைப்பாளி; பொறுப்பை உணர்ந்து திட்டமிட்டு நடப்பவர்", "hard-working, responsible and a planner"),
    "Aquarius": ("சுதந்திரமாகச் சிந்திப்பவர்; நண்பரைப் போலப் பழகுபவர்", "an independent thinker who is like a friend"),
    "Pisces": ("மென்மையான மனமும் இரக்கமும் உள்ளவர்; பக்தியும் கற்பனையும் நிறைந்தவர்", "gentle and kind, devout and imaginative"),
}


def _signs(chart):
    return {p: SIGNS.index(d["sign"]) for p, d in chart["planets"].items()}


def spouse(x):
    ta, c = x["ta"], x["c"]
    if not c.houses_known:
        return _needs(x)
    h = c.house(7)
    lines = [_t(ta, f"உங்கள் ஜாதகப்படி, உங்கள் வாழ்க்கைத் துணை பெரும்பாலும் {SPOUSE[h['sign']][0]}.", f"By your chart, your life partner is most probably {SPOUSE[h['sign']][1]}."),
             _t(ta, "இது பொதுவான குணம்தான்; ஒருவரை நேரில் பழகிப் பார்த்துத்தான் புரிந்துகொள்ள முடியும்.", "This is a general nature; you come to know a person only by being with them."),
             _t(ta, "ஒருவரைப் பார்த்து வைத்திருந்தால், 'திருமணப் பொருத்தம்' பக்கத்தில் இருவர் ஜாதகத்தையும் பொருத்திப் பாருங்கள்.",
                "If you have someone in mind, match both charts on the Marriage Match page.")]
    p = _t(ta, "7-ஆம் வீடு " + x["out"].SIGN[h["sign"]], f"7th house {h['sign']}") if ta else f"7th house {h['sign']}"
    return _say(lines, p)


def love(x):
    ta, c = x["ta"], x["c"]
    if not c.houses_known:
        return _needs(x)
    s, chart = _signs(x["chart"]), x["chart"]
    five, seven = c.house(5), c.house(7)
    a, b = five["lord"], seven["lord"]
    sa, sb = s[a], s[b]
    signs = []
    if sa == sb or (_sees(a, sa, sb) and _sees(b, sb, sa)):
        signs.append(("காதலைக் குறிக்கும் 5-ஆம் வீட்டு அதிபதியும் திருமணத்தைக் குறிக்கும் 7-ஆம் வீட்டு அதிபதியும் இணைகின்றனர்", "the lords of the 5th house (love) and the 7th house (marriage) are linked"))
    elif chart["planets"][a]["house"] == 7 or chart["planets"][b]["house"] == 5:
        signs.append(("காதலைக் குறிக்கும் 5-ஆம் வீடும் திருமணத்தைக் குறிக்கும் 7-ஆம் வீடும் ஒன்றோடொன்று தொடர்பில் இருக்கின்றன", "the 5th house (love) and the 7th house (marriage) are connected"))
    if s["Venus"] == s["Mars"]:
        signs.append(("சுக்கிரனும் செவ்வாயும் ஒரே ராசியில் இருக்கின்றனர்", "Venus and Mars are in the same sign"))
    if chart["planets"]["Rahu"]["house"] in (5, 7):
        signs.append((f"ராகு உங்கள் {chart['planets']['Rahu']['house']}-ஆம் வீட்டில் இருக்கிறார்", f"Rahu is in your {chart['planets']['Rahu']['house']}th house"))
    if signs:
        lines = [_t(ta, "உங்கள் ஜாதகத்தில் காதல் திருமணத்துக்கு வாய்ப்பு இருக்கிறது.", "Your chart does show a chance of a love marriage."),
                 _t(ta, "ஏன்? " + "; ".join(t[0] for t in signs) + ".", "Why? " + "; ".join(t[1] for t in signs)[:1].upper() + "; ".join(t[1] for t in signs)[1:] + ".")]
    else:
        lines = [_t(ta, "உங்கள் ஜாதகத்தில் பெற்றோர் பார்த்து வைக்கும் திருமணத்துக்கே வாய்ப்பு அதிகம்.", "Your chart leans more towards an arranged marriage."),
                 _t(ta, "ஏன்? காதலைக் குறிக்கும் 5-ஆம் வீடும் திருமணத்தைக் குறிக்கும் 7-ஆம் வீடும் நேரடியாக இணையவில்லை. காதலே கைகூடாது என்று இதற்குப் பொருள் இல்லை.",
                    "Why? The 5th house (love) and the 7th house (marriage) are not directly linked. That does not mean love cannot work out.")]
    lines.append(_t(ta, "எந்த வழியாக இருந்தாலும், இருவரின் மனப் பொருத்தமும் குடும்பத்தின் ஆதரவும்தான் முக்கியம். தேதி தெரிய 'எனக்கு எப்போது திருமணம் நடக்கும்?' என்று கேளுங்கள்.",
                    "Either way, understanding between the two of you and the family's support matter most. For dates, ask 'When will I get married?'"))
    return _say(lines, _t(ta, "5-ஆம், 7-ஆம் வீட்டு அதிபதிகள் · சுக்கிரன், செவ்வாய், ராகு", "Lords of the 5th and 7th houses · Venus, Mars, Rahu"))


def delay(x):
    ta, c = x["ta"], x["c"]
    before = []
    if c.houses_known:
        s, h = _signs(x["chart"]), c.house(7)
        seventh = SIGNS.index(h["sign"])
        found = []
        if "Saturn" in h["inside"]:
            found.append(("சனி உங்கள் 7-ஆம் வீட்டில் இருக்கிறார்", "Saturn is in your 7th house"))
        elif _sees("Saturn", s["Saturn"], seventh):
            found.append(("சனி உங்கள் 7-ஆம் வீட்டைப் பார்க்கிறார்", "Saturn looks at your 7th house"))
        found += [(f"{ta_name} உங்கள் 7-ஆம் வீட்டில் இருக்கிறார்", f"{p} is in your 7th house")
                  for p, ta_name in (("Rahu", "ராகு"), ("Ketu", "கேது")) if p in h["inside"]]
        if h["lord_at"]["house"] in (6, 8, 12):
            n = h["lord_at"]["house"]
            found.append((f"7-ஆம் வீட்டு அதிபதி {rp.NAME_TA[h['lord']]} உங்கள் {n}-ஆம் வீட்டில் இருக்கிறார்", f"the 7th lord {h['lord']} sits in your {n}th house"))
        en = "; ".join(f[1] for f in found)
        before = ([_t(ta, "உங்கள் ஜாதகத்தில் திருமணம் கொஞ்சம் தாமதமாக நடக்கும் அமைப்பு இருக்கிறது: " + "; ".join(f[0] for f in found) + ". இது தாமதம்தான், தடை அல்ல.",
                      f"Your chart does show marriage coming a little late: {en}. It means later, not never.")] if found else
                  [_t(ta, "உங்கள் ஜாதகத்தில் திருமணத்தைத் தாமதப்படுத்தும் பெரிய அமைப்பு எதுவும் தெரியவில்லை; உரிய காலம் வர வேண்டும், அவ்வளவுதான்.",
                      "Your chart shows nothing big that delays marriage; it is only a matter of the right time.")])
    return _event(x, "marriage", *before)


def married(x):
    ta = x["ta"]
    r = x["out"].topic(x["c"], "marriage", [7], False)
    line = _best_line(x, "relationships")
    return {**r, "answer": "\n".join(l for l in [r["answer"], line, _t(ta, "மனம் விட்டுப் பேசுவதும் விட்டுக்கொடுப்பதும் எந்தக் குடும்பத்தையும் வலுவாக்கும்.",
                                                                          "Talking openly and giving way to each other make any marriage stronger.")] if l)}


def divorce(x):
    ta = x["ta"]
    return _say([_t(ta, "ஒரு திருமணம் பிரியும் என்று ஜாதகத்தை வைத்து நான் சொல்ல மாட்டேன்; அது உங்கள் இருவரின் முடிவு. கஷ்டமான காலம் இருந்தால், குடும்பத்தில் நம்பிக்கையான ஒருவரிடமோ குடும்ப நல ஆலோசகரிடமோ பேசுங்கள்.",
                    "I won't say from a chart that a marriage will break; that is for the two of you to decide. If things are hard, talk to someone you trust in the family or to a family counsellor."),
                 _t(ta, "வீட்டில் உங்களுக்குப் பாதுகாப்பு இல்லை என்றால் பெண்கள் உதவி எண் 181-ஐ அழையுங்கள்.", "If you are not safe at home, call the women's helpline on 181."),
                 _best_line(x, "relationships")], None)


# ------------------------------------------------------- work and money ----

def jobchange(x):
    r = _event(x, "career", _t(x["ta"], "வேலை மாற்றத்துக்கும் தொழில் காலத்தையே பார்க்கிறோம்.", "For a job change, we look at your career periods."))
    return {**r, "answer": r["answer"] + "\n" + _t(x["ta"], "புதிய வேலை உறுதியாகக் கையில் கிடைத்த பிறகே இப்போதைய வேலையை விடுங்கள்.",
                                                   "Leave your present job only after the new one is firmly in hand.")}


def govjob(x):
    ta, c = x["ta"], x["c"]
    if not c.houses_known:
        return _event(x, "career")
    s, h = _signs(x["chart"]), c.house(10)
    tenth, lord = SIGNS.index(h["sign"]), h["lord"]
    ties = lord == "Sun" or "Sun" in h["inside"] or _sees("Sun", s["Sun"], tenth) or s["Sun"] == s[lord]
    first = (_t(ta, "அரசுப் பணிக்குச் சூரியனின் துணை வேண்டும். உங்கள் ஜாதகத்தில் சூரியன் தொழில் வீட்டோடு தொடர்பில் இருக்கிறார்; அதனால் அரசு வேலைக்கு வாய்ப்பு இருக்கிறது. தேர்வுக்கு நன்றாகத் தயாராகுங்கள்.",
                "Government work needs the Sun's support. In your chart the Sun is tied to your house of work, so there is a chance. Prepare well for the exam.") if ties else
             _t(ta, "அரசுப் பணிக்குச் சூரியனின் துணை வேண்டும். உங்கள் ஜாதகத்தில் சூரியன் தொழில் வீட்டோடு நேரடித் தொடர்பில் இல்லை; அதனால் கூடுதல் முயற்சி தேவைப்படும். தனியார் வேலைக்கும் சேர்த்தே முயற்சி செய்யுங்கள்.",
                "Government work needs the Sun's support. In your chart the Sun is not directly tied to your house of work, so it takes extra effort. Try for private jobs alongside."))
    return _event(x, "career", first)


LEAD = {
    "debt": ("பணவரவு கூடும் காலத்தில்தான் கடனும் குறையும். அதனால் பணம் சேரும் காலத்தைப் பார்க்கிறோம்.", "Loans come down when more money comes in, so we look at your money periods."),
    "abroadjob": ("வெளிநாட்டு வேலைக்கு, வெளிநாடு செல்லும் காலத்தைப் பார்க்கிறோம்.", "For work abroad, we look at your periods for going abroad."),
    "rich": ("திடீரென்று பணக்காரர் ஆவதை ஜாதகம் சொல்லாது; பணம் சேரும் காலங்களைத்தான் காட்டும். அந்தக் காலங்களில் சேமித்தால் நிலையான வசதி வரும்.",
             "A chart does not promise sudden riches; it shows when money gathers. Save in those periods and lasting comfort follows."),
    "remarry": ("இரண்டாம் திருமணத்துக்கும் திருமணத்துக்குச் சாதகமான காலங்களையே பார்க்கிறோம்.", "For a second marriage too, we look at the periods that favour marriage."),
    "exam": ("தேர்வு முடிவு உங்கள் உழைப்பைப் பொறுத்தது. படிப்புக்கு எந்தக் காலம் துணை நிற்கும் என்பதைச் சொல்கிறேன்.",
             "A result depends on your own work. I can tell you which periods support your studies."),
    "fame": ("புகழையும் பொது வாழ்க்கையையும் 10-ஆம் வீட்டை வைத்துப் பார்க்கிறோம். சினிமா, அரசியல் போன்ற துறைகளில் திறமையும் தொடர்ந்த முயற்சியும் முக்கியம்; காலம் எப்போது கைகொடுக்கும் என்று சொல்கிறேன்.",
             "Fame and public life are read from the 10th house. In fields like cinema or politics, skill and steady effort matter most; here is when the time supports you."),
}
LEAD["startbiz"] = LEAD["buyhome"] = LEAD["buycar"] = ("", "")


def debt(x):
    r = _event(x, "money", LEAD["debt"][not x["ta"]])
    return {**r, "answer": r["answer"] + "\n" + _t(x["ta"], "அதுவரை புதிய கடன் வாங்காமல், வட்டி அதிகமுள்ள கடனை முதலில் அடையுங்கள்.",
                                                   "Until then, take no new loans and clear the one with the highest interest first.")}


def invest(x):
    ta = x["ta"]
    return _say([_t(ta, "எதில் முதலீடு செய்வது, எப்போது வாங்குவது என்று ஜாதகத்தை வைத்து நான் சொல்வதில்லை; அதில் பணத்தை இழக்கும் ஆபத்து இருக்கிறது. முதலீட்டுக்குப் பதிவு பெற்ற நிதி ஆலோசகரிடம் கேளுங்கள்.",
                    "I don't tell anyone from a chart what to invest in or when to buy; you can lose money that way. For investments, ask a registered financial adviser."),
                 _t(ta, "உங்கள் பணவரவு எப்போது கூடும் என்று தெரிய 'எனக்கு எப்போது பணவரவு கூடும்?' என்று கேளுங்கள்.", "To know when more money comes in, ask 'When will my money situation improve?'")])


def sellhome(x):
    ta = x["ta"]
    line = _best_line(x, "home")
    return _event(x, "home") if not line else _say([
        _t(ta, "வீடு, நிலம் விற்பதை 4-ஆம் வீட்டை வைத்துப் பார்க்கிறோம்.", "Selling a house or land is read from the 4th house."), line,
        _t(ta, "விற்கும் முன் பத்திரங்களைச் சரிபார்த்து, சந்தை விலையை விசாரித்துக்கொள்ளுங்கள்.", "Before you sell, check the papers and find out the market price.")], _why(ta))


# -------------------------------------------------------------- health ----

def health(x):
    ta, rasi = x["ta"], _rasi(x)
    if rasi is None:
        return _needs(x)
    today, lines = x["now"].astimezone(rp.IST).date(), []
    levels = []
    for k in range(12):
        n = today.month - 1 + k
        d = dt.date(today.year + n // 12, n % 12 + 1, 15)
        levels.append(((d.year, d.month), next(a["level"] for a in rp.reading(rasi, "month", d)["areas"] if a["key"] == "health")))
    now_level = levels[0][1]
    lines.append(_t(ta, "இந்த மாதம் உங்கள் உடல்நலம் " + ("பெரும்பாலும் நன்றாக இருக்கும்." if now_level >= 4 else "பெரும்பாலும் சாதாரணமாக இருக்கும்." if now_level == 3 else "கொஞ்சம் கூடுதல் கவனம் கேட்கிறது; பயப்பட ஒன்றுமில்லை."),
                    "This month your health is " + ("most probably good." if now_level >= 4 else "most probably steady." if now_level == 3 else "asking for a little extra care; there is nothing to fear.")))
    good, care = [ym for ym, v in levels if v >= 4], [ym for ym, v in levels if v <= 2]
    if good:
        lines.append(_t(ta, f"அடுத்த 12 மாதங்களில் நன்றாக இருக்கும் மாதங்கள்: {_runs(good, ta)}.", f"Better months in the next 12: {_runs(good, ta)}."))
    if care and len(care) < 12:
        lines.append(_t(ta, f"கூடுதல் கவனம் தேவைப்படும் மாதங்கள்: {_runs(care, ta)}.", f"Months to take extra care: {_runs(care, ta)}."))
    lines.append(_t(ta, "நேரத்துக்குச் சாப்பாடு, நல்ல தூக்கம், தினமும் கொஞ்சம் நடை — இவை எந்தக் காலத்திலும் துணை நிற்கும். உடலில் ஏதாவது தொந்தரவு இருந்தால் மருத்துவரைப் பாருங்கள்.",
                    "Meals on time, good sleep and a daily walk help in any period. If something troubles you, see a doctor."))
    return _say(lines, _t(ta, f"{rp.RASI_TA[rasi]} ராசி · மாதக் கிரக நிலை", f"{rp.RASI_EN[rasi]} · planet positions month by month"))


# ------------------------------------------------------ prayer and gems ----

TEMPLES = {**{p: (PRAY[p][3], PRAY[p][4]) for p in PRAY},
           "Sun": (("சூரியனார் கோயில்", "Suryanar Temple"), ("கும்பகோணம் அருகில்", "near Kumbakonam")),
           "Moon": (("கைலாசநாதர் கோயில், திங்களூர்", "Kailasanathar Temple, Thingalur"), ("திருவையாறு அருகில்", "near Thiruvaiyaru")),
           "Mars": (("வைத்தியநாத சுவாமி கோயில், வைத்தீஸ்வரன் கோயில்", "Vaidyanatha Swamy Temple, Vaitheeswaran Koil"), ("மயிலாடுதுறை மாவட்டம்", "Mayiladuthurai district")),
           "Mercury": (("சுவேதாரண்யேஸ்வரர் கோயில், திருவெண்காடு", "Swetharanyeswarar Temple, Thiruvenkadu"), ("மயிலாடுதுறை மாவட்டம்", "Mayiladuthurai district")),
           "Venus": (("அக்னீஸ்வரர் கோயில், கஞ்சனூர்", "Agneeswarar Temple, Kanjanur"), ("கும்பகோணம் அருகில்", "near Kumbakonam"))}
GEMS = {"Sun": ("மாணிக்கம்", "ruby"), "Moon": ("முத்து", "pearl"), "Mars": ("பவளம்", "red coral"), "Mercury": ("மரகதம்", "emerald"),
        "Jupiter": ("புஷ்பராகம்", "yellow sapphire"), "Venus": ("வைரம்", "diamond"), "Saturn": ("நீலம்", "blue sapphire")}


def temple(x):
    ta = x["ta"]
    main = sub = None
    if x["c"].dasha_known:
        main, sub = timing._lords_at(x["chart"], x["now"])
    if not main:
        return _needs(x)
    name = lambda p: rp.NAME_TA[p] if ta else p
    lines = [_t(ta, f"உங்களுக்கு இப்போது {x['out']._dasha_name(main, sub)} நடக்கிறது. அதற்கு ஏற்ற கோயில்:" if ta else "",
                f"You are now in the {main} – {sub} period. The temple{'s' if main != sub else ''} for it:")]
    for p in dict.fromkeys((main, sub)):
        t, place = TEMPLES[p]
        lines.append(f"• {name(p)}: {t[not ta]} ({place[not ta]})")
    lines.append(_t(ta, "தொலைவில் இருந்தால் அருகிலுள்ள கோயிலில் நவக்கிரகங்களை வழிபட்டாலே போதும். உங்கள் குலதெய்வக் கோயிலுக்கும் வருடம் ஒரு முறை போய் வாருங்கள்.",
                    "If it is far, praying to the Navagrahas at a temple near you is enough. Visit your family deity's temple once a year too."))
    return _say(lines, _t(ta, "நடப்பு தசை, புக்தி நாதர்களின் நவக்கிரகத் தலங்கள்", "Navagraha temples of your running period lords"))


def gem(x):
    ta, c = x["ta"], x["c"]
    if not c.houses_known:
        return _needs(x)
    lord = SIGN_LORDS[SIGNS.index(x["chart"]["lagna"]["sign"])]
    return _say([_t(ta, f"உங்கள் லக்னாதிபதி {rp.NAME_TA[lord]}; அவருக்கு உரிய கல் {GEMS[lord][0]}. பொதுவாக லக்னாதிபதியின் கல்லே ஒருவருக்கு ஏற்றது என்று சொல்வார்கள்.",
                    f"Your lagna lord is {lord}, and the stone for that planet is {GEMS[lord][1]}. By custom, the lagna lord's stone is the one that suits a person."),
                 _t(ta, "கல் அணிவது கட்டாயம் இல்லை. கடன் வாங்கியோ அதிக விலை கொடுத்தோ வாங்க வேண்டாம்; மனதார வழிபடுவதே போதும்.",
                    "Wearing a stone is not a must. Don't borrow or overpay for one; a sincere prayer is enough.")],
                _t(ta, f"லக்னாதிபதி {rp.NAME_TA[lord]}", f"Lagna lord {lord}"))


# -------------------------------------------------------- planet moves ----

def move(x):
    ta, rasi, raw = x["ta"], _rasi(x), x["raw"]
    if rasi is None:
        return _needs(x)
    asked = [p for p, pat in (("Jupiter", r"குரு|\bguru\b|jupiter"), ("Saturn", r"சனி|\bsani\b|saturn"), ("Rahu", r"ராகு|raa?[hg]u"), ("Ketu", r"கேது|kea?thu|ketu"))
             if re.search(pat, raw)] or ["Jupiter", "Saturn"]
    a, lines = rp._jd(x["now"]), []
    for p in asked[:2]:
        segs, jd, last = [], a, None
        while len(segs) < 2 or (segs[-1]["days"] < 45 and len(segs) < 4):
            nxt = rp._change(p, jd, 1200)
            if nxt is None:
                break
            segs.append({"sign": rp._sign(p, (jd + nxt) / 2), "from": jd, "to": nxt, "days": nxt - jd})
            jd = nxt + 1e-3
        for k, s in enumerate(segs[:3]):
            house = rp._house(s["sign"], rasi)
            good = house in rp.RULES["good"][p]
            sign, end = (rp.RASI_TA if ta else rp.RASI_EN)[s["sign"]], rp._time(s["to"]).date()
            start = rp._time(s["from"]).date()
            fmt = (lambda d: rp._date_ta(d)) if ta else (lambda d: f"{d.day} {more.MONTHS_EN[d.month - 1]} {d.year}")
            if good:
                text = rp._text(p, house, x["lang"])
            else:
                own = CAREFUL.get(p, {}).get(house, {})
                text = " ".join(t[not ta] for t in list(own.values())[:2]) or STEADY["health"][not ta]
            text = "" if k and text == last else text      # the same advice is not said twice
            last = text or last
            tag = _t(ta, "சாதகமான காலம்" if good else "கொஞ்சம் கவனம் தேவை", "a favourable time" if good else "take a little care")
            name = rp.NAME_TA[p] if ta else p
            lines.append(_t(ta, f"{name}: இப்போது {sign} ராசியில், {fmt(end)} வரை — {tag}. {text}" if k == 0 else f"• {fmt(start)} முதல் {sign} ராசியில் — {tag}. {text}",
                            f"{name}: now in {sign} until {fmt(end)}: {tag}. {text}" if k == 0 else f"• From {fmt(start)} in {sign}: {tag}. {text}"))
    name = (rp.RASI_TA if ta else rp.RASI_EN)[rasi]
    lines = [l.rstrip() for l in lines]
    return _say([_t(ta, f"உங்கள் {name} ராசிக்கு:", f"For your Moon sign, {name}:")] + lines, _t(ta, f"{name} ராசி · திருக்கணித முறை", f"{name} · Thirukanitha positions"))


# -------------------------------------------------------- the whole life ----

def me(x):
    keep = [x["c"].sections.get(k) for k in ("lagna", "moon")]
    text = [s["text"] for s in keep if s]
    return _say(text, " · ".join(s["why"] for s in keep if s)) if text else _needs(x)


def life(x):
    ta, c = x["ta"], x["c"]
    if not c.life["available"]:
        return _needs(x)
    names = lambda level: ", ".join(_area(ta, a["key"]) for a in c.life["areas"] if a["level"] == level)
    strong, mixed, hard = names("strong"), names("mixed"), names("patience")
    lines = [_t(ta, "உங்கள் ஜாதகம் சொல்வது இதுதான்:", "Here is what your chart says:"),
             strong and _t(ta, f"• உங்கள் பலம்: {strong}. இவற்றில் உங்கள் முயற்சிக்குப் பலன் பெரும்பாலும் எளிதாகக் கிடைக்கும்.", f"• Your strong side: {strong}. Effort here most probably pays off easily."),
             mixed and _t(ta, f"• ஏற்றமும் இறக்கமும் கலந்தவை: {mixed}. சரியான காலத்தில் முயன்றால் நன்றாக அமையும்.", f"• Mixed: {mixed}. These work out well when you try at the right time."),
             hard and _t(ta, f"• கூடுதல் உழைப்பு தேவைப்படுபவை: {hard}. தாமதமானாலும், பொறுமையாக இருந்தால் முன்னேறலாம்.", f"• Needs more effort: {hard}. It may come late, but patience takes you ahead.")]
    if c.dasha_known:
        s = c.sections.get("dasha")
        lines.append(s and s["title"] + ".")
        lines.append(_best_line(x, "all", 36).replace("இதற்கு நல்ல", "உங்களுக்கு நல்ல").replace("இதற்குச் சாதாரண", "உங்களுக்குச் சாதாரண").replace(" for this", " for you"))
    lines.append(_t(ta, "எந்த ஜாதகமும் முழுக்க நல்லதும் இல்லை, கெட்டதும் இல்லை; எந்தக் காலத்தில் எதில் முயற்சி செய்வது என்பதே முக்கியம்.",
                    "No chart is all good or all bad; what matters is what you try for, and when."))
    return _say(lines, _t(ta, "வீட்டு அதிபதிகளின் பலம் · தசை புக்தி · குரு, சனி பெயர்ச்சி", "Strength of the house lords · dasha · Jupiter and Saturn transits"))


def relative(x):
    ta = x["ta"]
    return _say([_t(ta, "இது உங்கள் ஜாதகம்; உங்கள் குடும்பத்தில் ஒருவருக்கான பதிலை அவருடைய ஜாதகத்திலிருந்துதான் சரியாகச் சொல்ல முடியும்.",
                    "This is your own chart; for someone in your family, the right answer comes only from that person's chart."),
                 _t(ta, "மேலே பிறந்த விவரங்களை மாற்றி, அவருடைய பிறந்த தேதி, நேரம், ஊரைக் கொடுத்து இதே கேள்வியைக் கேளுங்கள்; தேதியுடன் சொல்கிறேன்.",
                    "Make a new jathagam with their birth date, time and place, ask the same question there, and I will answer with dates.")])


def name_change(x):
    ta = x["ta"]
    return _say([_t(ta, "பெயர் எண் கணிதம் ஜாதகத்திலிருந்து வேறுபட்டது; அதனால் பெயரை மாற்றச் சொல்லி நான் சொல்வதில்லை. உங்கள் பெயரால் உங்களுக்குக் கெடுதல் வராது.",
                    "Name numerology is separate from your birth chart, so I don't advise changing a name. Your name does you no harm."),
                 _t(ta, "குழந்தைக்குப் பெயர் வைக்க, பிறந்த நட்சத்திரத்தின் எழுத்தை வைப்பது நம் வழக்கம்.", "For a baby, our custom is to use the letter of the birth star.")])


def good_day(x):
    ta = x["ta"]
    got = _best(x, "all")
    return _say([_t(ta, "நல்ல நாளும் நேரமும் பார்க்க 'பஞ்சாங்கம்' பக்கத்தைத் திறந்து பாருங்கள்; அங்கே ஒவ்வொரு நாளுக்கும் நல்ல நேரம், ராகு காலம், எமகண்டம் இருக்கின்றன.",
                    "To pick a good day and time, open the Panchangam page; it has the good hours, Rahu Kalam and Yamagandam for every day."),
                 got and got[0] and _t(ta, f"அடுத்த ஒரு வருடத்தில் உங்கள் ஜாதகப்படி {'நல்ல' if got[1] == 'good' else 'சாதாரணமான'} மாதங்கள்: {_runs(got[0], ta)}.",
                                       f"The {'good' if got[1] == 'good' else 'fair'} months for your chart in the next year: {_runs(got[0], ta)}.")], _why(ta) if got else None)


def friends(x):
    ta, c = x["ta"], x["c"]
    if not c.houses_known:
        return _needs(x)
    h = c.house(11)
    well = [p for p in h["inside"] if p in ("Jupiter", "Venus", "Mercury", "Moon")]
    return _say([_t(ta, "நண்பர்களை 11-ஆம் வீட்டை வைத்துப் பார்க்கிறோம்.", "Friends are read from the 11th house."),
                 (_t(ta, "உங்கள் ஜாதகத்தில் அங்கே நல்ல கிரகம் இருக்கிறது; நல்ல நண்பர்களும் அவர்களால் உதவியும் பெரும்பாலும் கிடைக்கும்.", "A kind planet sits there in your chart, so good friends and their help most probably come to you.") if well else
                  _t(ta, "உங்களுக்கு நெருங்கிய நண்பர்கள் குறைவாக இருக்கலாம்; ஆனால் இருப்பவர்கள் நீண்ட காலம் துணை நிற்பார்கள். பணம் கொடுக்கல் வாங்கலை நட்போடு கலக்காதீர்கள்.",
                     "Your close friends may be few, but they most probably stay for long. Keep money dealings out of friendship."))],
                _t(ta, "11-ஆம் வீடு", "11th house"))


def bond(x):
    """Parents and family: the 4th house for the mother and home, the 9th for the father."""
    import readings
    ta, c = x["ta"], x["c"]
    if not c.houses_known:
        return _needs(x)
    n = 9 if re.search(r"அப்பா|தந்தை|மாமனார்|father", x["raw"]) else 4
    score = readings._house_codes(x["chart"], n)[0]
    return _say([(_t(ta, "உங்கள் ஜாதகப்படி, இந்த உறவு பெரும்பாலும் உங்களுக்குப் பலமாக இருக்கும்; அவர்களின் ஆதரவு கிடைக்கும்.", "By your chart, this bond is most probably a strength for you, and their support comes to you.") if score > 0 else
                  _t(ta, "உங்கள் ஜாதகப்படி, இந்த உறவில் சில நேரம் கருத்து வேறுபாடு வரலாம்; பாசம் குறையாது. பொறுமையாகக் கேட்டுப் பேசினால் சரியாகும்.",
                     "By your chart, opinions may differ in this bond at times, though the love stays. Listening and talking patiently sets it right.")),
                 _t(ta, "வாரம் ஒரு முறையாவது அவர்களுடன் நேரம் ஒதுக்கிப் பேசுங்கள்.", "Set aside time to talk with them at least once a week.")], _t(ta, f"{n}-ஆம் வீடு", f"{n}th house"))


def fallback(x):
    """Not understood: say so, and still give what the chart shows now."""
    ta = x["ta"]
    now = more.good_now(x["chart"], x["certainty"], x["now"], x["lang"])
    if now["why"] is None:
        return None
    return {**now, "answer": _t(ta, "இந்தக் கேள்வியை என்னால் சரியாகப் புரிந்துகொள்ள முடியவில்லை. ஆனால் இப்போது உங்கள் ஜாதகம் சொல்வது இது:",
                                "Sorry, I could not quite follow that. But this is what your chart shows now:") + "\n" + now["answer"] + "\n"
            + _t(ta, "திருமணம், வேலை, பணம், கடன், வீடு, குழந்தை, உடல்நலம், வெளிநாடு, கோயில் — எதைப் பற்றியும் ஒரே வரியில் கேளுங்கள்.",
                 "Ask me in one line about marriage, work, money, loans, a house, children, health, going abroad or temples.")}


REPLIES = {"spouse": spouse, "love": love, "delay": delay, "married": married, "divorce": divorce, "jobchange": jobchange, "govjob": govjob,
           "debt": debt, "invest": invest, "sellhome": sellhome, "health": health, "temple": temple, "gem": gem, "move": move, "me": me,
           "life": life, "relative": relative, "name": name_change, "goodday": good_day, "friends": friends, "bond": bond}


def reply(found: tuple, chart, certainty, now, lang, c, out, day_charts, raw) -> dict:
    kind, detail = found
    x = {"chart": chart, "certainty": certainty, "now": now, "lang": lang, "ta": lang == "ta", "c": c, "out": out, "day_charts": day_charts, "raw": raw}
    if kind == "year":
        r = year(x, detail)
    elif kind == "month":
        r = month(x, detail)
    elif kind in ("day", "week"):
        r = day(x, detail or 0, kind)
    elif kind in RELIEF:
        r = relief(x, kind)
    elif kind == "colour":
        r = more.lucky(chart, certainty, now, lang)
    elif kind in REPLIES:
        r = REPLIES[kind](x)
    else:
        r = _event(x, EVENT_OF[kind], LEAD[kind][lang != "ta"])
    r.setdefault("topic", "lucky" if kind == "colour" else kind)
    return r


def in_year(chart, certainty, now, event: str, y: int, lang: str) -> str | None:
    """'Will it happen in 2027?': the straight answer for that year, before the full one."""
    ta = lang == "ta"
    if certainty == "unknown" or "moon_nakshatra" in chart["birth_time"]["uncertain_facts"] or not now.year <= y <= now.year + YEARS_ON:
        return None
    f = when.windows(chart, event, now)
    if f["too_old"]:
        return None
    months = sorted({ym for w in f["windows"] for ym in when._months(w["start"], w["end"] - dt.timedelta(seconds=1)) if ym[0] == y})
    if months:
        span = _runs(months, ta, False)
        return _t(ta, f"{y}-இல் வாய்ப்பு இருக்கிறது: பெரும்பாலும் {span if len(months) < 12 else 'ஆண்டு முழுவதும்'}.",
                  f"Yes, {y} does hold a chance: most probably {span if len(months) < 12 else 'all through the year'}.")
    return _t(ta, f"{y}-இல் இதற்கான வலுவான காலம் உங்கள் ஜாதகத்தில் தெரியவில்லை; முயற்சியைத் தொடருங்கள்.", f"Your chart shows no strong period for this in {y}; keep trying all the same.")
