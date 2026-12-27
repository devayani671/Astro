"""More straight answers for the chat: things people are curious about.

  good_now  - "Is this a good time for me?"  The same timing rules as the Good
              Times page, for this month, plus the next good month.
  sade_sati - "When is my Sade Sati?"  Saturn's transit from the Moon sign
              (12th, 1st, 2nd = Sade Sati; 4th = Ardhashtama; 8th = Ashtama),
              effects from Phaladeepika ch. 26 (rulebook/gochara.json).
  career    - "Which career suits me?"  Phaladeepika ch. 5 sl. 1-9: the lord of
              the navamsa that the 10th lord sits in names the livelihood; the
              10th sign holding or seen by its own lord means earning at home.
  deity     - "Which god should I worship?"  The presiding deity and grain of the
              running dasha and bhukti lords (Phaladeepika ch. 2 sl. 27-28,
              rulebook/grahas.json).
Code decides, fixed words explain."""

import json
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

from engine import ephemeris
from engine.constants import SIGN_LORDS, SIGNS
from rulebook import timing

HERE = Path(__file__).parent
GRAHAS = json.loads((HERE / "rulebook" / "grahas.json").read_text(encoding="utf-8"))["planets"]
SATURN = json.loads((HERE / "rulebook" / "gochara.json").read_text(encoding="utf-8"))["effects"]["Saturn"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December"]
AREAS = [("career", "தொழில்", "career"), ("money", "பணம்", "money"), ("relationships", "திருமண வாழ்க்கை", "marriage"),
         ("home", "இல்லம்", "home"), ("learning", "கல்வி", "education")]


def _ta():
    import readings_ta
    return readings_ta


def _needs_time(lang):
    if lang == "ta":
        return {"answer": _ta().NEEDS_TIME, "why": None}
    import readings
    return {"answer": readings.NEEDS_TIME, "why": None}


def _ym(y, m, lang):
    return f"{_ta().MONTHS[m - 1]} {y}" if lang == "ta" else f"{MONTHS_EN[m - 1]} {y}"


def _span(a, b, lang):
    return _ym(*a, lang) if a == b else f"{_ym(*a, lang)} – {_ym(*b, lang)}"


# ------------------------------------------------------------ good now ----

def _overall(month):
    avg = sum(month["areas"][k]["score"] for k, _, _ in AREAS) / len(AREAS)
    return "good" if avg >= 2 else "slow" if avg < 0 else "steady"


def good_now(chart, certainty, now, lang):
    if certainty == "unknown" or "moon_nakshatra" in chart["birth_time"]["uncertain_facts"]:
        return _needs_time(lang)
    cal = timing.calendar(chart, now.date(), 12)
    if not cal["available"]:
        return _needs_time(lang)
    months = cal["months"]
    this = months[0]
    rating = _overall(this)
    good = [a for a in AREAS if this["areas"][a[0]]["rating"] == "good"]
    slow = [a for a in AREAS if this["areas"][a[0]]["rating"] == "slow"]
    nxt = next((m for m in months[1:] if _overall(m) == "good"), None)
    ym = lambda m: _ym(int(m["month"][:4]), int(m["month"][5:7]), lang)
    if lang == "ta":
        ta = _ta()
        head = {"good": "பெரும்பாலும் இந்த மாதம் உங்களுக்கு நல்ல காலம்.",
                "steady": "பெரும்பாலும் இந்த மாதம் உங்களுக்குச் சாதாரண காலம் — பெரிய ஏற்றமும் இல்லை, பெரிய இறக்கமும் இல்லை.",
                "slow": "பெரும்பாலும் இந்த மாதம் உங்களுக்குக் கொஞ்சம் கடினமான காலம். பயப்பட வேண்டாம்; நிதானமாகச் செல்லுங்கள்."}[rating]
        lines = [f"உங்கள் ஜாதகப்படி, {head}"]
        if good:
            lines.append("நன்றாக இருப்பவை: " + ", ".join(a[1] for a in good) + ".")
        if slow:
            lines.append("கவனம் தேவை: " + ", ".join(a[1] for a in slow) + ".")
        if this["main"]:
            lines.append(f"இப்போது நடப்பது: {ta._dasha_name(this['main'], this['antar'])}.")
        if rating != "good":
            lines.append(f"அடுத்த நல்ல மாதம்: {ym(nxt)}." if nxt else "அடுத்த 12 மாதங்களில் தனியாக நல்ல மாதம் என்று எதுவும் தெரியவில்லை; நிதானமாக முயற்சி செய்யுங்கள்.")
        lines.append("ஒவ்வொரு மாதத்தையும் 'எதிர்காலப் பலன்' பக்கத்தில் விரிவாகப் பாருங்கள்.")
        return {"answer": "\n".join(lines), "why": f"விம்சோத்தரி தசை புக்தி · குரு, சனி பெயர்ச்சி · {cal['library_version']}"}
    head = {"good": "this month is most probably a good time for you.",
            "steady": "this month is most probably an average time for you: no big rise, no big fall.",
            "slow": "this month is most probably a difficult time for you. No need to worry; just go slowly."}[rating]
    lines = [f"By your chart, {head}"]
    if good:
        lines.append("Going well: " + ", ".join(a[2] for a in good) + ".")
    if slow:
        lines.append("Needs care: " + ", ".join(a[2] for a in slow) + ".")
    if this["main"]:
        lines.append(f"Running period: {this['main']} – {this['antar']}.")
    if rating != "good":
        lines.append(f"Your next good month: {ym(nxt)}." if nxt else "No month in the next 12 stands out as good; keep going steadily.")
    lines.append("See every month on the Future Forecast page.")
    return {"answer": "\n".join(lines), "why": f"Vimshottari dasha · Jupiter and Saturn transits · {cal['library_version']}"}


# ----------------------------------------------------------- sade sati ----

@lru_cache(maxsize=1024)
def _saturn_sign(y, m):
    mid = datetime(y, m, 15, 12, tzinfo=timezone.utc)
    return int(ephemeris.planets(ephemeris.julian_day(mid))["Saturn"][0] // 30)


def _month_list(first, count):
    y, m = first.year, first.month
    for _ in range(count):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def saturn_periods(moon: int, now: datetime, back_years=3, ahead_years=32) -> list[dict]:
    """Runs of months by Saturn's place from the Moon sign: sade (12/1/2), ardha (4), ashtama (8)."""
    kind = {12: "sade", 1: "sade", 2: "sade", 4: "ardha", 8: "ashtama"}
    start = now - timedelta(days=round(365.25 * back_years))
    runs = []
    for y, m in _month_list(start, (back_years + ahead_years) * 12):
        n = (_saturn_sign(y, m) - moon) % 12 + 1
        k = kind.get(n)
        last = runs[-1] if runs else None
        if k and last and last["kind"] == k and _gap(last["end"], (y, m)) <= 10:
            last["end"] = (y, m)                        # a short step back (retrograde) does not break a run
        elif k:
            runs.append({"kind": k, "start": (y, m), "end": (y, m)})
    return runs


def _gap(a, b):
    return (b[0] - a[0]) * 12 + b[1] - a[1]


def sade_sati(chart, certainty, now, lang):
    if "moon_sign" in chart["birth_time"]["uncertain_facts"]:
        return _needs_time(lang)
    moon = SIGNS.index(chart["planets"]["Moon"]["sign"])
    runs = saturn_periods(moon, now)
    today = (now.year, now.month)
    current = next((r for r in runs if r["start"] <= today <= r["end"]), None)
    ahead = [r for r in runs if r["start"] > today]
    nxt = {k: next((r for r in ahead if r["kind"] == k), None) for k in ("sade", "ashtama", "ardha")}
    n_now = (_saturn_sign(*today) - moon) % 12 + 1
    names = {"ta": {"sade": "ஏழரைச் சனி", "ashtama": "அஷ்டமச் சனி", "ardha": "அர்த்தாஷ்டமச் சனி"},
             "en": {"sade": "Sade Sati", "ashtama": "Ashtama Sani", "ardha": "Ardhashtama Sani"}}[lang]
    lines = []
    if lang == "ta":
        ta = _ta()
        rasi = ta.SIGN[chart["planets"]["Moon"]["sign"]]
        if current:
            lead = "ஆம், இப்போது உங்களுக்கு" if current["kind"] == "sade" else "இப்போது ஏழரைச் சனி இல்லை; ஆனால் உங்களுக்கு"
            lines.append(f"உங்கள் ஜாதகப்படி, {lead} {names[current['kind']]} நடக்கிறது — "
                         f"{_span(current['start'], current['end'], lang)}.")
            if str(n_now) in SATURN:
                lines.append(f"இப்போது சனி உங்கள் ராசிக்கு {n_now}-ஆம் இடத்தில் ({SATURN[str(n_now)]['label']['ta']}): {SATURN[str(n_now)]['ta']}")
            lines.append(f"பயப்பட வேண்டாம்: இது {_ym(*current['end'], lang)} வாக்கில் முடியும்.")
        else:
            lines.append(f"உங்கள் ஜாதகப்படி, இப்போது உங்களுக்கு ஏழரைச் சனியோ அஷ்டமச் சனியோ இல்லை. "
                         f"சனி உங்கள் ராசிக்கு {n_now}-ஆம் இடத்தில் இருக்கிறார்.")
        for k in ("sade", "ashtama", "ardha"):
            r = nxt[k]
            if r and r is not current:
                lines.append(f"அடுத்த {names[k]}: {_span(r['start'], r['end'], lang)}.")
        g = GRAHAS["Saturn"]
        lines.append(f"சனியின் சிரமம் குறைய நீங்கள் செய்ய வேண்டிய பரிகாரம்: {g['deity']['ta']} வழிபாடு, {g['grain']['ta']} தானம்.")
        lines.append(f"உங்கள் ராசி {rasi}; சனியின் பெயர்ச்சியை அதிலிருந்து எண்ணிப் பார்த்தோம்.")
        return {"answer": "\n".join(lines), "why": "சனிப் பெயர்ச்சி, ராசியிலிருந்து · பலதீபிகை 26-ஆம் அத்தியாயம்"}
    if current:
        lead = "yes, you are in" if current["kind"] == "sade" else "no Sade Sati now, but you are in"
        lines.append(f"By your chart, {lead} {names[current['kind']]} now: {_span(current['start'], current['end'], lang)}.")
        if str(n_now) in SATURN:
            lines.append(f"Saturn is {n_now}{_th(n_now)} from your Moon sign ({SATURN[str(n_now)]['label']['en']}): {SATURN[str(n_now)]['en']}")
        lines.append(f"No need to fear: it ends around {_ym(*current['end'], lang)}.")
    else:
        lines.append(f"By your chart, you are not in Sade Sati or Ashtama Sani now. Saturn is {n_now}{_th(n_now)} from your Moon sign.")
    for k in ("sade", "ashtama", "ardha"):
        r = nxt[k]
        if r and r is not current:
            lines.append(f"Next {names[k]}: {_span(r['start'], r['end'], lang)}.")
    g = GRAHAS["Saturn"]
    lines.append(f"To ease Saturn, the texts advise worship of {g['deity']['en']} and giving {g['grain']['en']}.")
    lines.append(f"Counted from your Moon sign, {chart['planets']['Moon']['sign']}.")
    return {"answer": "\n".join(lines), "why": "Saturn transit from the Moon sign · Phaladeepika ch. 26"}


def _th(n):
    return "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


# -------------------------------------------------------------- career ----

# Phaladeepika ch. 5 sl. 2-8, said in today's words (the harsher old trades are left out)
WORK = {
    "Sun": ("அரசுப் பணி, பெரிய நிறுவனங்களில் அதிகாரப் பதவி, மருத்துவம், உலோகத் தொழில், தோட்டம்-பழ மரங்கள்",
            "government service or senior posts, medicine, metal work, orchards"),
    "Moon": ("விவசாயம், பால்-கால்நடை, நீர் சார்ந்த பொருட்கள் (முத்து, பவழம்), துணி வணிகம், பயணம் சார்ந்த பணிகள்",
             "farming, dairy and cattle, water products like pearls and coral, the cloth trade, travel work"),
    "Mars": ("நிலம்-கட்டுமானம், உலோகம், தங்கம், காவல்-ராணுவம், சமையல், துணிச்சல் தேவைப்படும் பணிகள்",
             "land and construction, metals and gold, police or army, cooking, work that needs courage"),
    "Mercury": ("எழுத்து, கணக்கு-அலுவலகப் பணி, கல்வி-ஆய்வு, ஜோதிடம், கவிதை-படைப்புத் துறைகள்",
                "writing, accounts and office work, study and research, astrology, creative writing"),
    "Jupiter": ("கற்பித்தல், ஆன்மிக-அறநெறிப் பணி, அரசின் ஆதரவு பெறும் பணிகள், நிதி-கடன் தொழில்",
                "teaching, spiritual or moral guidance, work backed by the state, finance and lending"),
    "Venus": ("இசை-நடனம், நகை-வெள்ளி, வாசனைப் பொருட்கள், பட்டு-துணி, பால் பொருட்கள், கலைத் துறைகள்",
              "music and dance, jewellery and silver, perfumes, silk, dairy products, the arts"),
    "Saturn": ("உழைப்பு சார்ந்த தொழில்கள், மரவேலை, சிற்பம், பணியாளர்களை வைத்து நடத்தும் தொழில், விவசாயப் பொருட்கள்",
               "hands-on trades, woodwork, sculpture, businesses run with many workers, farm produce"),
}
ASPECTS = {"Mars": (4, 7, 8), "Jupiter": (5, 7, 9), "Saturn": (3, 7, 10)}


def _sees(planet, from_sign, to_sign):
    n = (to_sign - from_sign) % 12 + 1
    return n in ASPECTS.get(planet, (7,))


def career(chart, certainty, now, lang):
    uncertain = chart["birth_time"]["uncertain_facts"]
    by_moon = "lagna" in uncertain
    if by_moon and "moon_sign" in uncertain:
        return _needs_time(lang)
    ref = SIGNS.index(chart["planets"]["Moon"]["sign"]) if by_moon else SIGNS.index(chart["lagna"]["sign"])
    tenth = (ref + 9) % 12
    lord = SIGN_LORDS[tenth]
    d9 = chart["planets"][lord].get("d9_sign")
    if not d9:
        return _needs_time(lang)
    nav_lord = SIGN_LORDS[SIGNS.index(d9)]
    lord_sign = SIGNS.index(chart["planets"][lord]["sign"])
    at_home = lord_sign == tenth or _sees(lord, lord_sign, tenth)
    inside = [p for p, d in chart["planets"].items() if SIGNS.index(d["sign"]) == tenth]
    if lang == "ta":
        ta = _ta()
        lines = [f"உங்கள் ஜாதகப்படி, உங்களுக்குப் பெரும்பாலும் நன்கு பொருந்தும் துறைகள் — {WORK[nav_lord][0]}."]
        lines.append(f"ஏன்? உங்கள் 10-ஆம் வீட்டு (தொழில் ஸ்தானம்) அதிபதி {ta.PLANET[lord]}, நவாம்சத்தில் {ta.SIGN[d9]} ராசியில் இருக்கிறார். "
                     f"அதன் அதிபதி {ta.PLANET[nav_lord]}. பலதீபிகை சொல்லும் விதிப்படி, {ta.PLANET[nav_lord]} காட்டும் தொழில்களே உங்களுக்கு முதன்மை.")
        if inside:
            lines.append(f"உங்கள் 10-ஆம் வீட்டில் {ta.planets_of(inside)} {'இருக்கின்றனர்' if len(inside) > 1 else 'இருக்கிறார்'}; "
                         "இவர்களின் துறைகளும் உங்களுக்குத் துணை நிற்கும்.")
        lines.append("பெரும்பாலும் சொந்த ஊரிலேயே சம்பாதிப்பீர்கள் என்று ஜாதகம் சொல்கிறது." if at_home
                     else "சொந்த ஊரை விட்டு வெளியே, அல்லது வெளிநாட்டில் சம்பாதிக்கும் வாய்ப்பு அதிகம் என்று ஜாதகம் சொல்கிறது.")
        if by_moon:
            lines.append("உங்கள் பிறந்த நேரம் உறுதியாக இல்லாததால், ராசியை லக்னமாக வைத்துக் கணித்திருக்கிறோம்.")
        lines.append("இவை உங்கள் ஜாதகம் காட்டும் வழிகள்; எதைத் தேர்ந்தெடுப்பது என்பதை உங்கள் விருப்பமும் திறமையும்தான் தீர்மானிக்க வேண்டும். வேலை கிடைக்கும் காலத்துக்கு 'எப்போது நல்ல வேலை கிடைக்கும்?' என்று கேளுங்கள்.")
        return {"answer": "\n".join(lines), "why": f"10-ஆம் வீட்டு அதிபதி {ta.PLANET[lord]} · நவாம்ச அதிபதி {ta.PLANET[nav_lord]} · பலதீபிகை 5-ஆம் அத்தியாயம்"}
    lines = [f"By your chart, the fields that most probably suit you best are {WORK[nav_lord][1]}."]
    lines.append(f"Why? The lord of your 10th house (career), {lord}, sits in {d9} in the navamsa, whose lord is {nav_lord}. "
                 f"By the rule in Phaladeepika, the work of {nav_lord} is your main line.")
    if inside:
        lines.append(f"{', '.join(inside)} {'sit' if len(inside) > 1 else 'sits'} in your 10th house, and their fields support you too.")
    lines.append("Your chart says you will most probably earn in your home town." if at_home
                 else "Your chart says you are likely to earn away from your home town, or abroad.")
    if by_moon:
        lines.append("Your birth time is not certain, so this is counted from your Moon sign.")
    lines.append("The texts point to these fields; pick the one that suits your interest and skill. For timing, ask 'When will I get a good job?'.")
    return {"answer": "\n".join(lines), "why": f"10th lord {lord} · navamsa lord {nav_lord} · Phaladeepika ch. 5"}


# --------------------------------------------------------------- deity ----

def deity(chart, certainty, now, lang):
    if certainty == "unknown" or "moon_nakshatra" in chart["birth_time"]["uncertain_facts"]:
        return _needs_time(lang)
    main, sub = timing._lords_at(chart, now)
    if not main:
        return _needs_time(lang)
    gm, gs = GRAHAS[main], GRAHAS[sub]
    if lang == "ta":
        ta = _ta()
        lines = [f"உங்கள் ஜாதகப்படி, இப்போது உங்களுக்கு {ta._dasha_name(main, sub)} நடக்கிறது. "
                 f"அதனால் {gm['deity']['ta']} வழிபாடு உங்களுக்கு மிகவும் உகந்தது."]
        if gs["deity"]["ta"] != gm["deity"]["ta"]:
            lines.append(f"புக்தி நாதன் {ta.PLANET[sub]}; அவருக்கு உரிய தெய்வம் {gs['deity']['ta']}. இவரையும் சேர்த்து வணங்கலாம்.")
        lines.append(f"தானம்: {gm['grain']['ta']}" + (f", {gs['grain']['ta']}" if gs["grain"]["ta"] != gm["grain"]["ta"] else "") + ".")
        lines.append("இவை பலதீபிகை சொல்லும் கிரகங்களின் அதிதேவதைகள். உங்கள் குலதெய்வ வழிபாட்டையும் விட வேண்டாம்.")
        return {"answer": "\n".join(lines), "why": f"தசா நாதன் {ta.PLANET[main]}, புக்தி நாதன் {ta.PLANET[sub]} · பலதீபிகை 2-ஆம் அத்தியாயம்"}
    lines = [f"By your chart, you are in the {main} – {sub} period, so worship of {gm['deity']['en']} suits you most now."]
    if gs["deity"]["en"] != gm["deity"]["en"]:
        lines.append(f"The sub-period lord is {sub}, whose deity is {gs['deity']['en']}; you can pray to both.")
    lines.append(f"Give: {gm['grain']['en']}" + (f", {gs['grain']['en']}" if gs["grain"]["en"] != gm["grain"]["en"] else "") + ".")
    lines.append("These are the presiding deities of the planets in Phaladeepika. Keep up your family deity's worship too.")
    return {"answer": "\n".join(lines), "why": f"dasha lord {main}, sub-period lord {sub} · Phaladeepika ch. 2"}


def lucky(chart, certainty, now, lang):
    """Lucky colour and direction for today, the same rule the Rasi Palan page uses: the planet
    helping your Moon sign most today (or, on a day none helps, the sign's own lord)."""
    if "moon_sign" in chart["birth_time"]["uncertain_facts"]:
        return _needs_time(lang)
    import rasi_palan
    sign = chart["planets"]["Moon"]["sign"]
    luck = rasi_palan.today_extras(SIGNS.index(sign), now.astimezone(rasi_palan.IST).date())["luck"]
    colour, direction, planet = luck["colour"], luck["direction"], luck["planet_name"]
    if lang == "ta":
        rasi = _ta().SIGN[sign]
        why = (f"இன்று உங்கள் {rasi} ராசிக்குத் துணை நிற்பவர் {planet['ta']}." if luck["basis"] == "transit"
               else f"இன்று தனியாகத் துணை நிற்கும் கிரகம் இல்லை; அதனால் உங்கள் ராசி அதிபதி {planet['ta']} வழியே பார்க்கிறோம்.")
        return {"answer": f"{why}\nஇன்றைய அதிர்ஷ்ட நிறம்: {colour['ta']}. அதிர்ஷ்டத் திசை: {direction['ta']}.\n"
                          "எண் கணிதம் ஜாதகத்திலிருந்து வேறுபட்டது, அதனால் அதிர்ஷ்ட எண் சொல்வதில்லை. "
                          "ஒவ்வொரு நாளுக்குமான நிறத்தை 'ராசி பலன்' பக்கத்தில் பாருங்கள்.", "why": f"{rasi} ராசி · {planet['ta']}"}
    why = (f"Today {planet['en']} is the planet helping your Moon sign, {sign}." if luck["basis"] == "transit"
           else f"No planet stands out for {sign} today, so we go by your sign's own lord, {planet['en']}.")
    return {"answer": f"{why}\nToday's lucky colour: {colour['en']}. Lucky direction: {direction['en']}.\n"
                      "Numerology is a separate system from your chart, so I don't give a lucky number. "
                      "See each day's colour on the Rasi Palan page.", "why": f"{sign} · {planet['en']}"}


INTENTS = {"goodnow": good_now, "sadesati": sade_sati, "careerfield": career, "deity": deity, "lucky": lucky}
