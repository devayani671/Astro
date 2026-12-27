"""Plain-language text for the doshas (Sevvai, Rahu-Ketu, Kala Sarpa), yogas
and the birth panchangam.

The engine decides what is true; this module only chooses fixed sentences, in
English or Tamil. The wording is a first draft and must be reviewed by an
astrologer (and, for Tamil, a native speaker) before real users rely on it.
"""

from engine.constants import NAKSHATRAS, NAKSHATRAS_TA, PLANETS_TA, SIGNS, SIGNS_TA
from engine.yogas import MAHAPURUSHA

SIGN_TA = dict(zip(SIGNS, SIGNS_TA))
STAR_TA = dict(zip(NAKSHATRAS, NAKSHATRAS_TA))


def _nth(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _join(items: list[str], word: str) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" {word} " + items[-1]


# ---------------------------------------------------------------- dosham ----
# Spoken the way an astrologer talks to the person: what is in the chart, what it
# means for them, and why (the exception) when a dosham does not apply.

LABELS = {
    "en": {"present": "Present", "reduced": "Mild", "cancelled": "Not present (exception)",
           "none": "Not present", "unclear": "Needs exact birth time"},
    "ta": {"present": "இருக்கிறது", "reduced": "லேசான தோஷம்", "cancelled": "இல்லை (விதிவிலக்கு)",
           "none": "இல்லை", "unclear": "சரியான பிறந்த நேரம் தேவை"},
}
FROM = {"en": {"lagna": "your lagna", "moon": "your Moon", "venus": "Venus"},
        "ta": {"lagna": "லக்னத்திலிருந்து", "moon": "சந்திரனிலிருந்து", "venus": "சுக்கிரனிலிருந்து"}}
FROM_AND = {"lagna": "லக்னத்திலிருந்தும்", "moon": "சந்திரனிலிருந்தும்", "venus": "சுக்கிரனிலிருந்தும்"}
NODE_WITH = {"Rahu": "ராகுவுடன்", "Ketu": "கேதுவுடன்"}
NODE_AT = {"Rahu": "ராகுவைப்", "Ketu": "கேதுவைப்"}
MATCH_NOTE = {"en": "In marriage matching, this is weighed together with your partner's chart.",
              "ta": "திருமணப் பொருத்தம் பார்க்கும்போது இதை வாழ்க்கைத் துணையின் ஜாதகத்தோடு சேர்த்துப் பார்ப்போம்."}

DOSHAM = {
    "en": {
        "title": "Sevvai dosham (Mars)",
        "present": "Counted from {refs}, Mars sits in a dosham house (2nd, 4th, 7th, 8th or 12th), and none "
                   "of the exceptions apply. So you do have Sevvai dosham. It mainly touches married life: "
                   "there may be arguments or delays. If your partner also has this dosham, the two balance "
                   "each other, so there is no need to fear it.",
        "reduced": "Only when counted from Venus does Mars sit in a dosham house; from your lagna and your "
                   "Moon it is clear. So this is a mild Sevvai dosham and need not worry you much.",
        "cancelled": "Counted from {ref}, Mars is in the {n} house, a place that usually gives Sevvai dosham. "
                     "But in your chart {reasons}. That is an exception, so you do not have Sevvai dosham.",
        "none": "Counted from your lagna, Moon or Venus, Mars is not in the 2nd, 4th, 7th, 8th or 12th house. "
                "You do not have Sevvai dosham.",
        "none_uncertain": "Your exact birth time is not known, but at any time in that range Sevvai dosham "
                          "does not apply to you.",
        "unclear": "Whether you have Sevvai dosham depends on your exact birth time: at some times in your "
                   "range it applies and at others it does not. Give your exact birth time and we can say for sure.",
        "fact": "From {ref}: Mars is in house {n}",
        "dosham_house": " (a dosham house)",
        "exception_house": " (an exception position)",
        "reasons": {
            "lagna": "Mars is a yogakaraka, a good planet, for {lagna} lagna",
            "mars_sign": "Mars is in {sign}",
            "with_jupiter": "Jupiter is with Mars", "with_moon": "the Moon is with Mars",
            "with_mercury": "Mercury is with Mars", "with_sun": "the Sun is with Mars",
            "jupiter_looks": "Jupiter looks at Mars", "mercury_looks": "Mercury looks at Mars",
            "sun_looks": "the Sun looks at Mars",
            "lord_strong": "{lord}, the lord of the sign Mars is in, sits strong in the {n} house",
            "house_sign": "Mars is in {sign} in that {n} house"},
        "and": ", and ",
    },
    "ta": {
        "title": "செவ்வாய் தோஷம்",
        "present": "உங்கள் {refs} எண்ணினால், செவ்வாய் தோஷ வீட்டில் (2, 4, 7, 8, 12) இருக்கிறார்; எந்த "
                   "விதிவிலக்கும் பொருந்தவில்லை. ஆகவே உங்களுக்குச் செவ்வாய் தோஷம் இருக்கிறது. இது முக்கியமாகத் "
                   "திருமண வாழ்க்கையைத் தொடும் — கருத்து வேறுபாடோ தாமதமோ வரலாம். வாழ்க்கைத் துணைக்கும் இதே "
                   "தோஷம் இருந்தால் இரண்டும் சமமாகிவிடும்; அதனால் பயப்பட வேண்டாம்.",
        "reduced": "சுக்கிரனிலிருந்து எண்ணும்போது மட்டுமே செவ்வாய் தோஷ வீட்டில் இருக்கிறார்; லக்னத்திலிருந்தும் "
                   "சந்திரனிலிருந்தும் தோஷம் இல்லை. ஆகவே இது லேசான செவ்வாய் தோஷம்தான் — பெரிதாகக் கவலைப்பட வேண்டாம்.",
        "cancelled": "உங்கள் {ref} எண்ணினால் செவ்வாய் {n}-ஆம் வீட்டில் இருக்கிறார்; பொதுவாக இது செவ்வாய் தோஷம் "
                     "தரும் இடம். ஆனால் உங்கள் ஜாதகத்தில் {reasons}. இது விதிவிலக்கான அமைப்பு; ஆகவே உங்களுக்குச் "
                     "செவ்வாய் தோஷம் இல்லை.",
        "none": "லக்னம், சந்திரன், சுக்கிரன் — எதிலிருந்து எண்ணினாலும் உங்கள் ஜாதகத்தில் செவ்வாய் 2, 4, 7, 8, "
                "12-ஆம் வீடுகளில் இல்லை. உங்களுக்குச் செவ்வாய் தோஷம் இல்லை.",
        "none_uncertain": "உங்கள் சரியான பிறந்த நேரம் தெரியாவிட்டாலும், அந்த நேர இடைவெளியில் எப்போது "
                          "பிறந்திருந்தாலும் உங்களுக்குச் செவ்வாய் தோஷம் இல்லை.",
        "unclear": "உங்களுக்குச் செவ்வாய் தோஷம் உண்டா என்பது உங்கள் சரியான பிறந்த நேரத்தைப் பொறுத்தது — அந்த "
                   "நேர இடைவெளியில் சில நேரங்களில் தோஷம் வரும், சில நேரங்களில் வராது. சரியான நேரத்தைக் "
                   "கொடுத்தால் உறுதியாகச் சொல்லிவிடலாம்.",
        "fact": "{ref} எண்ணினால்: செவ்வாய் {n}-ஆம் வீட்டில்",
        "dosham_house": " (தோஷ வீடு)",
        "exception_house": " (விதிவிலக்கான இடம்)",
        "reasons": {
            "lagna": "{lagna} லக்னத்துக்குச் செவ்வாய் யோககாரகன்",
            "mars_sign": "செவ்வாய் {sign} ராசியில் இருக்கிறார்",
            "with_jupiter": "குரு செவ்வாயுடன் சேர்ந்திருக்கிறார்", "with_moon": "சந்திரன் செவ்வாயுடன் சேர்ந்திருக்கிறார்",
            "with_mercury": "புதன் செவ்வாயுடன் சேர்ந்திருக்கிறார்", "with_sun": "சூரியன் செவ்வாயுடன் சேர்ந்திருக்கிறார்",
            "jupiter_looks": "குரு செவ்வாயைப் பார்க்கிறார்", "mercury_looks": "புதன் செவ்வாயைப் பார்க்கிறார்",
            "sun_looks": "சூரியன் செவ்வாயைப் பார்க்கிறார்",
            "lord_strong": "செவ்வாய் இருக்கும் ராசியின் அதிபதி {lord} {n}-ஆம் வீட்டில் வலுவாக இருக்கிறார்",
            "house_sign": "அந்த {n}-ஆம் வீடு {sign} ராசி"},
        "and": "; மேலும் ",
    },
}

REF_FROM_TA = {"lagna": "லக்னத்திலிருந்து", "moon": "சந்திரனிலிருந்து", "venus": "சுக்கிரனிலிருந்து"}
REF_FROM_EN = {"lagna": "your lagna", "moon": "your Moon", "venus": "Venus"}


def _planet(p: str, lang: str) -> str:
    return p if lang == "en" else PLANETS_TA[p]


# the sign name as it reads before ராசி / லக்னம்: "ரிஷப ராசியில்", "சிம்ம லக்னத்துக்கு"
SIGN_STEM_TA = dict(zip(SIGNS, ["மேஷ", "ரிஷப", "மிதுன", "கடக", "சிம்ம", "கன்னி", "துலா", "விருச்சிக",
                                "தனுசு", "மகர", "கும்ப", "மீன"]))


def _sign_name(s: str, lang: str) -> str:
    return s if lang == "en" else SIGN_TA[s]


def _sign_stem(s: str, lang: str) -> str:
    return s if lang == "en" else SIGN_STEM_TA[s]


def _house(n: int, lang: str) -> str:
    return _nth(n) if lang == "en" else str(n)


def _refs(names: list[str], lang: str) -> str:
    if lang == "en":
        return _join([FROM["en"][r] for r in names], "and")
    return FROM["ta"][names[0]] if len(names) == 1 else " ".join(FROM_AND[r] for r in names)


def _facts(d: dict, t: dict, lang: str, key: str = "flagged") -> list[str]:
    out = []
    for r in [r for r in ("lagna", "moon", "venus") if r in d["houses"] and r not in d.get("not_checked", [])]:
        ref = REF_FROM_EN[r] if lang == "en" else REF_FROM_TA[r]
        tag = (t["exception_house"] if r in d.get("house_sign", []) else
               t["dosham_house"] if r in d.get("in_house", d["flagged"]) else "")
        out.append(t["fact"].format(ref=ref, n=d["houses"][r]) + tag)
    return out


def _box(d: dict, t: dict, text: str, facts: list, lang: str, reliefs=()) -> dict:
    return {"status": d["status"], "label": LABELS[lang][d["status"]], "title": t["title"],
            "text": text, "facts": facts, "reliefs": list(reliefs), "note": MATCH_NOTE[lang],
            "shown": d["status"] in ("present", "reduced", "unclear")}


# planets with Mars, or looking at Mars, said together in one clause
WITH = {"with_jupiter": "Jupiter", "with_moon": "Moon", "with_mercury": "Mercury", "with_sun": "Sun"}
LOOKS = {"jupiter_looks": "Jupiter", "mercury_looks": "Mercury", "sun_looks": "Sun"}
UM_TA = {"Jupiter": "குருவும்", "Moon": "சந்திரனும்", "Mercury": "புதனும்", "Sun": "சூரியனும்"}
GROUP = {"en": {"with": ("{a} is with Mars", "{a} are with Mars"), "looks": ("{a} looks at Mars", "{a} look at Mars")},
         "ta": {"with": ("{a} செவ்வாயுடன் சேர்ந்திருக்கிறார்", "{a} செவ்வாயுடன் சேர்ந்திருக்கிறார்கள்"),
                "looks": ("{a} செவ்வாயைப் பார்க்கிறார்", "{a} செவ்வாயைப் பார்க்கிறார்கள்")}}


def _names(planets: list[str], lang: str) -> str:
    if lang == "en":
        return _join([("the " if p in ("Sun", "Moon") else "") + p for p in planets], "and")
    return _planet(planets[0], lang) if len(planets) == 1 else " ".join(UM_TA[p] for p in planets)


def _mars_reasons(d: dict, t: dict, chart: dict, lang: str) -> list[str]:
    out, done = [], set()
    for c in d["cancels"]:
        group = WITH if c in WITH else LOOKS if c in LOOKS else None
        if group is None:
            out.append(t["reasons"][c].format(lagna=_sign_stem(chart["lagna"]["sign"], lang),
                                              sign=_sign_stem(chart["planets"]["Mars"]["sign"], lang),
                                              lord=_planet(d["lord"], lang), n=_house(d["lord_house"], lang)))
        elif id(group) not in done:
            done.add(id(group))
            planets = [group[k] for k in d["cancels"] if k in group]
            one, many = GROUP[lang]["with" if group is WITH else "looks"]
            text = (one if len(planets) == 1 else many).format(a=_names(planets, lang))
            out.append(text)
    return out


def dosham(chart: dict, lang: str) -> dict:
    d = chart["doshas"]["sevvai"]
    t = DOSHAM[lang]
    status = d["status"]
    if status == "present":
        text = t["present"].format(refs=_refs(d["flagged"], lang))
    elif status in ("cancelled", "none") and d["not_checked"]:
        text = t["none_uncertain"]
    elif status == "cancelled":
        mars = chart["planets"]["Mars"]["sign"]
        if d["candidates"]:        # a dosham house that an exception rule cancels
            ref = d["candidates"][0]
            reasons = _mars_reasons(d, t, chart, lang)
        else:                      # every dosham house is itself an exception position
            ref = d["house_sign"][0]
            reasons = [t["reasons"]["house_sign"].format(sign=_sign_stem(mars, lang), n=_house(d["houses"][ref], lang))]
        text = t["cancelled"].format(ref=FROM[lang][ref], n=_house(d["houses"][ref], lang),
                                     reasons=t["and"].join(reasons[:2]))
    else:
        text = t[status]
    return _box(d, t, text, _facts(d, t, lang) if status != "unclear" else [], lang)


RAHU_KETU = {
    "en": {
        "title": "Rahu-Ketu dosham (Sarpa dosham)",
        "present": "From your lagna, Rahu is in the {r} house and Ketu in the {k}. So you have Rahu-Ketu "
                   "dosham, also called Sarpa or Naga dosham. Marriage may come a little late, or the "
                   "couple may need more effort to understand each other. If your partner has the same "
                   "dosham, or Sevvai dosham, the two balance out.",
        "reduced_add": " But {reason}, so it is a mild dosham and need not worry you much.",
        "cancelled": "From your lagna, Rahu is in the {r} house and Ketu in the {k}, a placing that usually "
                     "gives Rahu-Ketu dosham. But {reason}. With Jupiter's blessing on the nodes, you do "
                     "not have this dosham.",
        "none": "From your lagna, Rahu and Ketu are not in the 1st, 2nd, 7th or 8th house. You do not have "
                "Rahu-Ketu dosham.",
        "none_uncertain": "Your exact birth time is not known, but at any time in that range Rahu-Ketu "
                          "dosham does not apply to you.",
        "unclear": "Whether you have Rahu-Ketu dosham depends on your exact birth time, because it is "
                   "counted from the lagna. Give your exact birth time and we can say for sure.",
        "fact": "From your lagna: Rahu in house {r}, Ketu in house {k}",
        "reasons": {"with_jupiter": "Jupiter is with {node}", "jupiter_looks": "Jupiter looks at {node}",
                    "with_benefic": "{planet} is with {node}",
                    "benefic_sign": "{node} is in {sign}, the sign of a gentle planet"},
    },
    "ta": {
        "title": "ராகு-கேது தோஷம் (சர்ப்ப தோஷம்)",
        "present": "உங்கள் லக்னத்திலிருந்து ராகு {r}-ஆம் வீட்டிலும், கேது {k}-ஆம் வீட்டிலும் இருக்கிறார்கள். "
                   "ஆகவே உங்களுக்கு ராகு-கேது தோஷம் இருக்கிறது; இதைச் சர்ப்ப தோஷம், நாக தோஷம் என்றும் சொல்வார்கள். "
                   "திருமணம் சற்றுத் தாமதமாகலாம்; கணவன்-மனைவி இடையே புரிதலுக்குக் கொஞ்சம் கூடுதல் முயற்சி "
                   "தேவைப்படலாம். துணைக்கும் இதே தோஷமோ செவ்வாய் தோஷமோ இருந்தால் இரண்டும் சமமாகிவிடும்.",
        "reduced_add": " ஆனால் {reason}; அதனால் இதன் வீரியம் குறைவு — பெரிதாகக் கவலைப்பட வேண்டாம்.",
        "cancelled": "உங்கள் லக்னத்திலிருந்து ராகு {r}-ஆம் வீட்டிலும், கேது {k}-ஆம் வீட்டிலும் இருக்கிறார்கள்; "
                     "பொதுவாக இது ராகு-கேது தோஷம் தரும் அமைப்பு. ஆனால் {reason}. 'குரு பார்க்கக் கோடி நன்மை' — "
                     "ஆகவே உங்களுக்கு இந்தத் தோஷம் இல்லை.",
        "none": "உங்கள் லக்னத்திலிருந்து ராகுவும் கேதுவும் 1, 2, 7, 8-ஆம் வீடுகளில் இல்லை. உங்களுக்கு "
                "ராகு-கேது தோஷம் இல்லை.",
        "none_uncertain": "உங்கள் சரியான பிறந்த நேரம் தெரியாவிட்டாலும், அந்த நேர இடைவெளியில் எப்போது "
                          "பிறந்திருந்தாலும் உங்களுக்கு ராகு-கேது தோஷம் இல்லை.",
        "unclear": "ராகு-கேது தோஷம் லக்னத்திலிருந்து பார்க்கப்படுவதால், அது உங்களுக்கு உண்டா என்பது உங்கள் "
                   "சரியான பிறந்த நேரத்தைப் பொறுத்தது. சரியான நேரத்தைக் கொடுத்தால் உறுதியாகச் சொல்லிவிடலாம்.",
        "fact": "லக்னத்திலிருந்து எண்ணினால்: ராகு {r}-ஆம் வீட்டில், கேது {k}-ஆம் வீட்டில்",
        "reasons": {"with_jupiter": "குரு {node_with} சேர்ந்திருக்கிறார்", "jupiter_looks": "குரு {node_at} பார்க்கிறார்",
                    "with_benefic": "{planet} {node_with} சேர்ந்திருக்கிறார்",
                    "benefic_sign": "{node} சுபக் கிரகத்தின் வீடான {stem} ராசியில் இருக்கிறார்"},
    },
}


def rahu_ketu(chart: dict, lang: str) -> dict:
    d = chart["doshas"]["rahu_ketu"]
    t = RAHU_KETU[lang]
    status, h = d["status"], d["houses"]["lagna"]
    sign = {n: _sign_name(chart["planets"][n]["sign"], lang) for n in ("Rahu", "Ketu")}
    where = {n: chart["planets"][n]["sign"] for n in ("Rahu", "Ketu")}
    jup = chart["planets"]["Jupiter"]["sign"]

    def reason(key: str) -> str:
        if key == "with_jupiter":
            node = next(n for n in where if where[n] == jup)
        elif key == "jupiter_looks":
            node = next(n for n in where
                        if (SIGNS.index(where[n]) - SIGNS.index(jup)) % 12 in (4, 6, 8))
        elif key == "with_benefic":
            planet, node = next((p, n) for p in ("Venus", "Mercury") for n in where
                                if chart["planets"][p]["sign"] == where[n])
            return t["reasons"][key].format(planet=_planet(planet, lang), node=_planet(node, lang),
                                            node_with=NODE_WITH[node])
        else:
            node = next(n for n in where if where[n] in ("Sagittarius", "Pisces", "Taurus", "Libra", "Gemini", "Virgo"))
            return t["reasons"][key].format(node=_planet(node, lang), sign=sign[node],
                                            stem=_sign_stem(where[node], lang))
        return t["reasons"][key].format(node=_planet(node, lang), node_with=NODE_WITH[node], node_at=NODE_AT[node])

    r, k = _house(h["rahu"], lang), _house(h["ketu"], lang)
    if status in ("present", "reduced"):
        text = t["present"].format(r=r, k=k)
        if status == "reduced":
            text += t["reduced_add"].format(reason=reason(d["reliefs"][0]))
    elif status in ("cancelled", "none") and d["not_checked"]:
        text = t["none_uncertain"]
    elif status == "cancelled":
        text = t["cancelled"].format(r=r, k=k, reason=reason(d["cancels"][0]))
    else:
        text = t[status]
    facts = [t["fact"].format(r=h["rahu"], k=h["ketu"])] if not d["not_checked"] else []
    return _box(d, t, text, facts, lang)


KALA_SARPA_NAMES = {
    "en": {"anantha": "Anantha", "kulika": "Kulika", "vasuki": "Vasuki", "sankhapala": "Sankhapala",
           "padma": "Padma", "mahapadma": "Mahapadma", "takshaka": "Takshaka", "karkotaka": "Karkotaka",
           "sankhachooda": "Sankhachooda", "ghataka": "Ghataka", "vishadhara": "Vishadhara",
           "sheshanaga": "Sheshanaga"},
    "ta": {"anantha": "அனந்த", "kulika": "குளிக", "vasuki": "வாசுகி", "sankhapala": "சங்கபால",
           "padma": "பத்ம", "mahapadma": "மகாபத்ம", "takshaka": "தக்ஷக", "karkotaka": "கார்க்கோடக",
           "sankhachooda": "சங்கசூட", "ghataka": "காதக", "vishadhara": "விஷதர", "sheshanaga": "சேஷநாக"},
}

KALA_SARPA = {
    "en": {
        "title": "Kala Sarpa dosham",
        "side": {"rahu_to_ketu": "from Rahu round to Ketu", "ketu_to_rahu": "from Ketu round to Rahu"},
        "present": "All seven planets, from the Sun to Saturn, are held on one side of Rahu and Ketu "
                   "({side}). That is Kala Sarpa dosham{kind}. Life may move in ups and downs, and the "
                   "fruit of your effort may come a little late, but as the years go on things most "
                   "probably settle well.",
        "kind": " of the {name} kind, as Rahu is in your {n} house",
        "none": "The planets are not all held between Rahu and Ketu: {names} {verb} on the other side. "
                "You do not have Kala Sarpa dosham.",
        "unclear": "Your Moon was close to Rahu or Ketu, and without the exact birth time it could fall on "
                   "either side of them. Give your exact birth time and we can say for sure whether you "
                   "have Kala Sarpa dosham.",
        "fact": "Rahu: {r} · Ketu: {k}",
        "note": "Kala Sarpa is not one of the 10 poruthams; it is about the chart as a whole.",
    },
    "ta": {
        "title": "கால சர்ப்ப தோஷம்",
        "side": {"rahu_to_ketu": "ராகுவிலிருந்து கேது வரை", "ketu_to_rahu": "கேதுவிலிருந்து ராகு வரை"},
        "present": "சூரியன் முதல் சனி வரை ஏழு கிரகங்களும் ராகு-கேதுவுக்கு இடையில், ஒரே பக்கத்தில் ({side}) "
                   "அடங்கியிருக்கின்றன. இதுதான் கால சர்ப்ப தோஷம்{kind}. வாழ்க்கையில் ஏற்ற இறக்கங்கள் வரலாம்; "
                   "உழைப்புக்கான பலன் சற்றுத் தாமதமாகக் கிடைக்கலாம். ஆனால் வயது ஏற ஏற பெரும்பாலும் "
                   "நிலைமை சீராகும்.",
        "kind": " — ராகு உங்கள் {n}-ஆம் வீட்டில் இருப்பதால் இது '{name} கால சர்ப்பம்' வகை",
        "none": "எல்லாக் கிரகங்களும் ராகு-கேதுவுக்கு இடையில் அடங்கவில்லை — {names} மறுபக்கத்தில் {verb}. "
                "உங்களுக்குக் கால சர்ப்ப தோஷம் இல்லை.",
        "unclear": "உங்கள் சந்திரன் ராகு அல்லது கேதுவுக்கு மிக அருகில் இருக்கிறார்; சரியான பிறந்த நேரம் "
                   "இல்லாமல் அவர் எந்தப் பக்கம் என்று சொல்ல முடியவில்லை. சரியான நேரத்தைக் கொடுத்தால், "
                   "கால சர்ப்ப தோஷம் உண்டா என்று உறுதியாகச் சொல்லிவிடலாம்.",
        "fact": "ராகு: {r} · கேது: {k}",
        "note": "கால சர்ப்ப தோஷம் 10 பொருத்தங்களில் சேராது; இது ஜாதகத்தின் பொதுவான அமைப்பைப் பற்றியது.",
    },
}


def kala_sarpa(chart: dict, lang: str) -> dict:
    d = chart["doshas"]["kala_sarpa"]
    t = KALA_SARPA[lang]
    if d["status"] == "present":
        kind = ""
        if d.get("type"):
            n = (SIGNS.index(chart["planets"]["Rahu"]["sign"]) - SIGNS.index(chart["lagna"]["sign"])) % 12 + 1
            kind = t["kind"].format(name=KALA_SARPA_NAMES[lang][d["type"]], n=_house(n, lang))
        text = t["present"].format(side=t["side"][d["side"]], kind=kind)
    elif d["status"] == "none":
        names = [_planet(p, lang) for p in d["outside"]]
        one = len(names) == 1
        text = t["none"].format(names=_join(names, "and") if lang == "en" else ", ".join(names),
                                verb=("is" if one else "are") if lang == "en"
                                else ("இருக்கிறார்" if one else "இருக்கிறார்கள்"))
    else:
        text = t["unclear"]
    sign = lambda p: _sign_name(chart["planets"][p]["sign"], lang)
    box = _box(d, t, text, [t["fact"].format(r=sign("Rahu"), k=sign("Ketu"))], lang)
    box["note"] = t["note"]
    return box


# ----------------------------------------------------------------- yogas ----

YOGA_NAMES = {
    "ruchaka": ("Ruchaka yoga", "ருசக யோகம்"), "bhadra": ("Bhadra yoga", "பத்ர யோகம்"),
    "hamsa": ("Hamsa yoga", "ஹம்ச யோகம்"), "malavya": ("Malavya yoga", "மாளவ்ய யோகம்"),
    "sasa": ("Sasa yoga", "சச யோகம்"), "gajakesari": ("Gajakesari yoga", "கஜகேசரி யோகம்"),
    "budhaditya": ("Budhaditya yoga", "புத ஆதித்ய யோகம்"),
    "chandra_mangala": ("Chandra-Mangala yoga", "சந்திர மங்கள யோகம்"),
    "yogakaraka": ("Yogakaraka planet", "யோககாரகன்"), "raja": ("Raja yoga", "ராஜ யோகம்"),
}
YOGA_MEANING = {
    "en": {
        "ruchaka": "Mars is strong in a kendra. It gives you courage, leadership and physical stamina.",
        "bhadra": "Mercury is strong in a kendra. You most probably have a sharp mind, a way with words and a head for business.",
        "hamsa": "Jupiter is strong in a kendra. It brings wisdom, good character and the respect of others.",
        "malavya": "Venus is strong in a kendra. Expect comfort, refinement, a love of the arts and a happy family life.",
        "sasa": "Saturn is strong in a kendra. Discipline, authority and a steady rise through hard work are yours.",
        "gajakesari": "Jupiter stands in a kendra from the Moon. This brings a good name, wisdom and support from the people around you.",
        "budhaditya": "The Sun and Mercury are together. You most probably have a sharp mind and a gift for words.",
        "chandra_mangala": "The Moon and Mars are together. You have the drive to earn and a taste for enterprise.",
        "yogakaraka": "One planet rules both a kendra and a trikona house for your lagna. It is an especially helpful planet for you.",
        "raja": "A kendra lord and a trikona lord are together. This most probably lifts your status and brings recognition.",
    },
    "ta": {
        "ruchaka": "உங்கள் ஜாதகத்தில் செவ்வாய் கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. துணிச்சல், தலைமைப் பண்பு, உடல் வலிமை — இவை உங்களுக்கு இயல்பாகவே அமையும்.",
        "bhadra": "உங்கள் ஜாதகத்தில் புதன் கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. கூர்மையான புத்தி, நல்ல பேச்சுத் திறன், வியாபாரத் திறமை — இவை பெரும்பாலும் உங்களிடம் இருக்கும்.",
        "hamsa": "உங்கள் ஜாதகத்தில் குரு கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. ஞானம், நல்ல குணம், மற்றவர்களின் மரியாதை — இவை உங்களுக்குக் கிடைக்கும்.",
        "malavya": "உங்கள் ஜாதகத்தில் சுக்கிரன் கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. வசதியான வாழ்க்கை, ரசனை, கலை ஆர்வம், குடும்ப மகிழ்ச்சி — இவை உங்களுக்கு அமையும்.",
        "sasa": "உங்கள் ஜாதகத்தில் சனி கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. ஒழுக்கமும் அதிகாரமும், உழைப்பால் வரும் நிலையான உயர்வும் உங்களுக்கு உண்டு.",
        "gajakesari": "உங்கள் சந்திரனிலிருந்து கேந்திரத்தில் குரு இருக்கிறார் — இதுதான் புகழ்பெற்ற கஜகேசரி யோகம். நல்ல பெயர், ஞானம், சுற்றியிருப்பவர்களின் ஆதரவு — இவை பெரும்பாலும் உங்களுக்குக் கிடைக்கும்.",
        "budhaditya": "உங்கள் ஜாதகத்தில் சூரியனும் புதனும் சேர்ந்திருக்கிறார்கள். கூர்மையான அறிவும், பேச்சால் மற்றவர்களைக் கவரும் திறனும் உங்களுக்கு உண்டு.",
        "chandra_mangala": "உங்கள் ஜாதகத்தில் சந்திரனும் செவ்வாயும் சேர்ந்திருக்கிறார்கள். சம்பாதிப்பதில் ஆர்வமும், முயற்சியில் உற்சாகமும் உங்களிடம் இருக்கும்.",
        "yogakaraka": "உங்கள் லக்னத்துக்கு ஒரே கிரகம் கேந்திரத்துக்கும் திரிகோணத்துக்கும் அதிபதியாக இருக்கிறார். இவர்தான் உங்கள் யோககாரகன் — உங்களுக்குத் தனிப்பட்ட முறையில் நன்மை செய்யும் கிரகம்.",
        "raja": "கேந்திராதிபதியும் திரிகோணாதிபதியும் உங்கள் ஜாதகத்தில் இணைந்திருக்கிறார்கள் — இது ராஜ யோகம். வாழ்க்கையில் நல்ல நிலை, அங்கீகாரம், உயர்வு — இவை பெரும்பாலும் உங்களைத் தேடி வரும்.",
    },
}
DIGNITY_WORD = {"en": {"own": "its own sign", "exalted": "its exalted sign",
                       "moolatrikona": "its moolatrikona sign"},
                "ta": {"own": "சொந்த", "exalted": "உச்ச", "moolatrikona": "மூலத்திரிகோண"}}
PLANET_EN = {p: p for p in PLANETS_TA}


def _why(y: dict, lang: str) -> str:
    key = y["key"]
    p = (lambda x: x) if lang == "en" else (lambda x: PLANETS_TA[x])
    s = (lambda x: x) if lang == "en" else (lambda x: SIGN_TA[x])
    if key in MAHAPURUSHA:
        if lang == "en":
            return (f"{y['planet']} is in {DIGNITY_WORD['en'][y['dignity']]} and in house "
                    f"{y['house']}, a kendra (1, 4, 7 or 10)")
        return (f"{p(y['planet'])} {DIGNITY_WORD['ta'][y['dignity']]} ராசியில் இருக்கிறார்; "
                f"வீடு {y['house']} (கேந்திரம்)")
    if key == "gajakesari":
        return (f"Jupiter is in the {_nth(y['house_from_moon'])} place from the Moon (a kendra) "
                "and is not weak" if lang == "en" else
                f"குரு சந்திரனிலிருந்து {y['house_from_moon']}-ஆம் இடத்தில் (கேந்திரம்) இருக்கிறார்; பலவீனமாக இல்லை")
    if key == "budhaditya":
        return (f"Sun and Mercury are both in {y['sign']} ({y['gap']}° apart)" if lang == "en"
                else f"சூரியனும் புதனும் {s(y['sign'])} ராசியில் இருக்கிறார்கள் ({y['gap']}° இடைவெளி)")
    if key == "chandra_mangala":
        return (f"Moon and Mars are both in {y['sign']}" if lang == "en"
                else f"சந்திரனும் செவ்வாயும் {s(y['sign'])} ராசியில் இருக்கிறார்கள்")
    if key == "yogakaraka":
        k, t = y["houses"]
        return (f"{y['planet']} rules both the {_nth(k)} house (kendra) and the {_nth(t)} "
                "house (trikona) for your lagna" if lang == "en" else
                f"{p(y['planet'])} உங்கள் லக்னத்துக்கு {k}-ஆம் வீட்டிற்கும் (கேந்திரம்) "
                f"{t}-ஆம் வீட்டிற்கும் (திரிகோணம்) அதிபதி")
    a, b = y["planets"]
    k, t = y["houses"]
    return (f"{a} (lord of house {k}) and {b} (lord of house {t}) are together in {y['sign']}"
            if lang == "en" else
            f"{p(a)} ({k}-ஆம் வீட்டு அதிபதி), {p(b)} ({t}-ஆம் வீட்டு அதிபதி) ஆகிய இருவரும் "
            f"{s(y['sign'])} ராசியில் சேர்ந்திருக்கிறார்கள்")


YOGAS = {
    "en": {"title": "Yogas (special combinations)",
           "intro": "A yoga is a combination of planets that traditional books count as a "
                    "strength. These are the ones in your chart.",
           "none": "None of the yogas we check were found in your chart. We only check a "
                   "few well-known ones, so this does not mean your chart is weak.",
           "skipped": "Not checked, because they need a more exact birth time: {names}",
           "note": "These are rules for a few well-known yogas."},
    "ta": {"title": "யோகங்கள் (சிறப்பு அமைப்புகள்)",
           "intro": "கிரகங்கள் ஒரு சிறப்பான முறையில் அமைவதைத்தான் யோகம் என்கிறோம்; ஜாதகத்துக்கு இது ஒரு பலம். "
                    "உங்கள் ஜாதகத்தில் இருக்கும் யோகங்கள் கீழே. யோகம் நல்ல வாய்ப்புகளைக் காட்டும்; "
                    "அவற்றைப் பயன்படுத்திக்கொள்வது உங்கள் முயற்சியில்தான் இருக்கிறது.",
           "none": "நாங்கள் பார்க்கும் யோகங்களில் எதுவும் உங்கள் ஜாதகத்தில் இல்லை. கவலைப்பட வேண்டாம் — நாங்கள் "
                   "சில பிரபலமான யோகங்களை மட்டுமே பார்க்கிறோம்; அதனால் உங்கள் ஜாதகம் பலவீனமானது என்று அர்த்தம் இல்லை.",
           "skipped": "உங்கள் பிறந்த நேரம் இன்னும் துல்லியமாகத் தெரிந்தால் இவற்றையும் பார்க்கலாம்: {names}",
           "note": "இங்கே பிரபலமான சில யோகங்களை மட்டுமே பார்த்திருக்கிறோம்."},
}


def yogas(chart: dict, lang: str) -> dict:
    t = YOGAS[lang]
    idx = 0 if lang == "en" else 1
    y = chart["yogas"]
    items = [{"key": f["key"], "name": YOGA_NAMES[f["key"]][idx],
              "meaning": YOGA_MEANING[lang][f["key"]], "why": _why(f, lang)}
             for f in y["found"]]
    skipped = ", ".join(YOGA_NAMES[k][idx] for k in y["not_checked"])
    return {"title": t["title"], "intro": t["intro"], "items": items,
            "none": "" if items else t["none"],
            "skipped": t["skipped"].format(names=skipped) if skipped else "",
            "note": t["note"]}


# ------------------------------------------------------------ panchangam ----

PANCHANGAM = {
    "en": {"title": "Birth panchangam",
           "intro": "The five parts of the traditional almanac for your birth moment.",
           "labels": {"vara": "Vara (weekday)", "tithi": "Tithi (lunar day)",
                      "nakshatra": "Nakshatra (birth star)", "yoga": "Yoga", "karana": "Karana"},
           "paksha": {"shukla": "Shukla paksha, waxing Moon", "krishna": "Krishna paksha, waning Moon"},
           "could": "could be {options}", "or": " or ",
           "pada": "part {n}",
           "unknown": "Birth time not known, so this is worked out for midday and may differ.",
           "note": "Vara changes at sunrise, so a birth before sunrise counts as the previous weekday."},
    "ta": {"title": "பிறந்த நாள் பஞ்சாங்கம்",
           "intro": "நீங்கள் பிறந்த நேரத்தின் பஞ்சாங்கம் — வாரம், திதி, நட்சத்திரம், யோகம், கரணம் என்ற ஐந்து அங்கங்கள்.",
           "labels": {"vara": "வாரம்", "tithi": "திதி", "nakshatra": "நட்சத்திரம்",
                      "yoga": "யோகம்", "karana": "கரணம்"},
           "paksha": {"shukla": "வளர்பிறை", "krishna": "தேய்பிறை"},
           "could": "{options} ஆக இருக்கலாம்", "or": " அல்லது ",
           "pada": "{n}-ஆம் பாதம்",
           "unknown": "உங்கள் பிறந்த நேரம் தெரியாததால், மதியம் 12 மணிக்குக் கணக்கிட்டிருக்கிறோம்; உண்மையான நேரத்தில் இது மாறலாம்.",
           "note": "பஞ்சாங்கப்படி நாள் சூரிய உதயத்தில்தான் மாறும்; அதனால் விடியும் முன் பிறந்திருந்தால் முந்தைய நாளின் கிழமைதான் உங்கள் வாரம்."},
}


def panchangam(chart: dict, certainty: str, lang: str) -> dict:
    t = PANCHANGAM[lang]
    pc = chart["panchangam"]
    idx = "name" if lang == "en" else "name_ta"
    unsure = pc["uncertain"]

    def maybe(key: str, value: str) -> tuple[str, str]:
        if key not in unsure:
            return value, ""
        options = t["or"].join(o[idx] for o in unsure[key])
        return value, t["could"].format(options=options)

    tithi = pc["tithi"]
    tithi_text = tithi[idx]
    if tithi["in_paksha"] != 15:
        tithi_text += f" ({t['paksha'][tithi['paksha']]})"
    moon = chart["planets"]["Moon"]["nakshatra"]
    star = moon["name"] if lang == "en" else STAR_TA[moon["name"]]
    star_text = f"{star} ({t['pada'].format(n=moon['pada'])})"
    nak_unsure = chart["birth_time"]["uncertain_facts"].get("moon_nakshatra")
    nak_note = ""
    if nak_unsure:
        names = [n if lang == "en" else STAR_TA[n] for n in nak_unsure]
        nak_note = t["could"].format(options=t["or"].join(names))

    rows = [("vara", *maybe("vara", pc["vara"][idx])),
            ("tithi", *maybe("tithi", tithi_text)),
            ("nakshatra", star_text, nak_note),
            ("yoga", *maybe("yoga", pc["yoga"][idx])),
            ("karana", *maybe("karana", pc["karana"][idx]))]
    return {"title": t["title"], "intro": t["intro"],
            "items": [{"key": k, "label": t["labels"][k], "value": v, "note": n}
                      for k, v, n in rows],
            "warning": t["unknown"] if certainty == "unknown" else "",
            "note": t["note"]}


# ------------------------------------------------------------ chat answers ----

WHY_DOSHAM = {
    "dosham": ("Mars counted from lagna, Moon and Venus", "லக்னம், சந்திரன், சுக்கிரனிலிருந்து செவ்வாய்"),
    "rahu_ketu": ("Rahu and Ketu counted from the lagna", "லக்னத்திலிருந்து ராகு, கேது"),
    "kala_sarpa": ("The seven planets against the Rahu-Ketu line", "ராகு-கேது கோட்டுக்கு ஏழு கிரகங்களின் நிலை"),
}


def chat_dosham(rules: dict, lang: str, which=None) -> dict:
    """The doshas asked about (all three when the question names none), one block each."""
    which = which or ("dosham", "rahu_ketu", "kala_sarpa")
    blocks = []
    for key in which:
        d = rules[key]
        lines = [f"{d['title']}: {d['label']}. {d['text']}", *d["facts"]]
        lines += [f"+ {r}" for r in d["reliefs"]]
        blocks.append("\n".join(lines))
    notes = list(dict.fromkeys(rules[k]["note"] for k in which if rules[k].get("shown")))
    return {"answer": "\n\n".join(blocks) + "".join("\n" + n for n in notes),
            "why": " · ".join(WHY_DOSHAM[k][0 if lang == "en" else 1] for k in which)}


def chat_yogas(rules: dict, lang: str) -> dict:
    y = rules["yogas"]
    lines = [f"{i['name']}: {i['meaning']} ({i['why']})" for i in y["items"]]
    if not lines:
        lines.append(y["none"])
    if y["skipped"]:
        lines.append(y["skipped"])
    lines.append(y["note"])
    return {"answer": "\n".join(lines),
            "why": "Yoga rules" if lang == "en" else "யோக விதிகள்"}


def chat_panchangam(rules: dict, lang: str) -> dict:
    p = rules["panchangam"]
    lines = [f"{i['label']}: {i['value']}" + (f" ({i['note']})" if i["note"] else "")
             for i in p["items"]]
    if p["warning"]:
        lines.append(p["warning"])
    return {"answer": "\n".join(lines),
            "why": "Sun and Moon positions at birth" if lang == "en"
            else "பிறக்கும்போது சூரியன், சந்திரன் நிலை"}


def describe(chart: dict, certainty: str, lang: str) -> dict:
    return {"dosham": dosham(chart, lang), "rahu_ketu": rahu_ketu(chart, lang),
            "kala_sarpa": kala_sarpa(chart, lang), "yogas": yogas(chart, lang),
            "panchangam": panchangam(chart, certainty, lang)}
