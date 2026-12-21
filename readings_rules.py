"""Plain-language text for Sevvai dosham, yogas and the birth panchangam.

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

DOSHAM = {
    "en": {
        "title": "Sevvai dosham (Mars)",
        "labels": {"present": "Present", "reduced": "Present, with reductions",
                   "none": "Not found", "unclear": "Cannot be fully checked"},
        "from": {"lagna": "your lagna", "moon": "your Moon", "venus": "Venus"},
        "present": "Mars is in a dosham house (2nd, 4th, 7th, 8th or 12th) counted from "
                   "{refs}. By the usual rule this is Sevvai dosham. Traditional books say "
                   "it can cause friction in marriage, so it is checked in marriage "
                   "matching against the other person's chart. It is a point to "
                   "understand, not a verdict on you.",
        "reduced_add": " Some traditional reductions apply, listed below.",
        "none": "Mars is not in the 2nd, 4th, 7th, 8th or 12th house from your lagna, "
                "Moon or Venus, so Sevvai dosham is not found by this rule.",
        "unclear": "Your birth time is not exact enough to fix the lagna and Moon sign, so "
                   "Sevvai dosham could only be checked from Venus. Mars is not in a dosham "
                   "house from Venus, but this is not the full check. Add an exact birth "
                   "time to find out for certain.",
        "fact": "From {ref}: Mars is in house {n}",
        "dosham_house": " (a dosham house)",
        "reliefs": {
            "strong_mars": "Mars is in its own or an exalted sign, which tradition says reduces the dosham",
            "with_jupiter": "Jupiter is in the same sign as Mars",
            "jupiter_looks": "Jupiter looks at Mars",
            "with_moon": "The Moon is in the same sign as Mars"},
        "note": "An astrologer has not checked this rule yet. Families and traditions "
                "differ (some also count the 1st house, or give different reliefs), so "
                "please confirm with an astrologer. The other person's chart matters "
                "too, so this belongs with marriage matching.",
    },
    "ta": {
        "title": "செவ்வாய் தோஷம்",
        "labels": {"present": "உள்ளது", "reduced": "உள்ளது; குறைக்கும் காரணிகள் உண்டு",
                   "none": "இல்லை", "unclear": "முழுமையாகச் சரிபார்க்க முடியவில்லை"},
        "from": {"lagna": "லக்னம்", "moon": "சந்திரன்", "venus": "சுக்கிரன்"},
        "present": "செவ்வாய் {refs} ஆகியவற்றிலிருந்து எண்ணினால் தோஷ வீடுகளில் (2, 4, 7, 8, "
                   "12-ஆம் வீடு) உள்ளது. வழக்கமான விதிப்படி இது செவ்வாய் தோஷம் எனப்படும். "
                   "இது திருமணத்தில் முரண்பாட்டை உண்டாக்கலாம் என்று மரபு நூல்கள் சொல்கின்றன; எனவே திருமணப் "
                   "பொருத்தத்தில் மற்றவரின் ஜாதகத்துடன் சேர்த்துப் பார்க்கப்படும். இது புரிந்துகொள்ள "
                   "வேண்டிய ஒரு குறிப்பே, உங்கள் மீதான தீர்ப்பு அல்ல.",
        "reduced_add": " சில பாரம்பரியக் குறைப்புக் காரணிகள் பொருந்துகின்றன; அவை கீழே.",
        "none": "செவ்வாய் உங்கள் லக்னம், சந்திரன், சுக்கிரனிலிருந்து 2, 4, 7, 8, 12-ஆம் "
                "வீடுகளில் இல்லை; எனவே இந்த விதிப்படி செவ்வாய் தோஷம் இல்லை.",
        "unclear": "உங்கள் பிறந்த நேரம் லக்னத்தையும் சந்திர ராசியையும் உறுதி செய்யுமளவுக்குச் "
                   "சரியாக இல்லை; அதனால் செவ்வாய் தோஷத்தை சுக்கிரனிலிருந்து மட்டுமே பார்க்க முடிந்தது. "
                   "அங்கே செவ்வாய் தோஷ வீட்டில் இல்லை; ஆனால் இது முழுச் சரிபார்ப்பு அல்ல. "
                   "உறுதியாகத் தெரிய சரியான பிறந்த நேரத்தைச் சேர்க்கவும்.",
        "fact": "{ref} எண்ணினால்: செவ்வாய் {n}-ஆம் வீட்டில்",
        "dosham_house": " (தோஷ வீடு)",
        "reliefs": {
            "strong_mars": "செவ்வாய் சொந்த வீட்டிலோ உச்சத்திலோ உள்ளது; மரபு நூல்கள் இதைத் தோஷத்தைக் குறைக்கும் என்கிறது",
            "with_jupiter": "குரு செவ்வாயுடன் ஒரே ராசியில் உள்ளது",
            "jupiter_looks": "குரு செவ்வாயைப் பார்க்கிறது",
            "with_moon": "சந்திரன் செவ்வாயுடன் ஒரே ராசியில் உள்ளது"},
        "note": "இந்த விதியை ஜோதிடர் இன்னும் சரிபார்க்கவில்லை. மரபுகளுக்கும் குடும்பங்களுக்கும் ஏற்ப விதிகள் மாறும் (சிலர் "
                "1-ஆம் வீட்டையும் சேர்ப்பர்; குறைப்புக் காரணிகளும் வேறுபடும்). ஜோதிடரிடம் "
                "உறுதிசெய்யுங்கள். மற்றவரின் ஜாதகமும் முக்கியம்; எனவே இது திருமணப் "
                "பொருத்தத்துடன் சேர்த்துப் பார்க்கப்பட வேண்டும்.",
    },
}
REF_FROM_TA = {"lagna": "லக்னத்திலிருந்து", "moon": "சந்திரனிலிருந்து", "venus": "சுக்கிரனிலிருந்து"}
REF_FROM_EN = {"lagna": "your lagna", "moon": "your Moon", "venus": "Venus"}


def dosham(chart: dict, lang: str) -> dict:
    d = chart["doshas"]["sevvai"]
    t = DOSHAM[lang]
    order = [r for r in ("lagna", "moon", "venus") if r in d["houses"]]
    if d["status"] in ("present", "reduced"):
        names = [t["from"][r] for r in d["flagged"]]
        refs = _join(names, "and") if lang == "en" else ", ".join(names)
        text = t["present"].format(refs=refs)
        if d["status"] == "reduced":
            text += t["reduced_add"]
    else:
        text = t[d["status"]]
    facts = []
    for r in order:
        ref = REF_FROM_EN[r] if lang == "en" else REF_FROM_TA[r]
        line = t["fact"].format(ref=ref, n=d["houses"][r])
        facts.append(line + (t["dosham_house"] if r in d["flagged"] else ""))
    return {"status": d["status"], "label": t["labels"][d["status"]], "title": t["title"],
            "text": text, "facts": facts,
            "reliefs": [t["reliefs"][r] for r in d["reliefs"]], "note": t["note"]}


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
        "ruchaka": "Mars is strong in a kendra. Traditional books link this with courage, leadership and physical stamina.",
        "bhadra": "Mercury is strong in a kendra. Traditional books link this with sharp intelligence, speech and business skill.",
        "hamsa": "Jupiter is strong in a kendra. Traditional books link this with wisdom, good character and respect from others.",
        "malavya": "Venus is strong in a kendra. Traditional books link this with comfort, refinement, the arts and family happiness.",
        "sasa": "Saturn is strong in a kendra. Traditional books link this with discipline, authority and a steady rise through hard work.",
        "gajakesari": "Jupiter stands in a kendra from the Moon. Traditional books link this with a good name, wisdom and support from others.",
        "budhaditya": "The Sun and Mercury are together. Traditional books link this with a sharp mind and skill in communication.",
        "chandra_mangala": "The Moon and Mars are together. Traditional books link this with drive to earn and a taste for enterprise.",
        "yogakaraka": "One planet rules both a kendra and a trikona house for your lagna. Tradition treats it as an especially helpful planet for you.",
        "raja": "A kendra lord and a trikona lord are together. Traditional books link this with rising status and recognition.",
    },
    "ta": {
        "ruchaka": "செவ்வாய் வலுவாகக் கேந்திரத்தில் உள்ளது. மரபு நூல்கள் இதைத் துணிவு, தலைமைப் பண்பு, உடல் வலிமை என்பதுடன் தொடர்புபடுத்துகின்றன.",
        "bhadra": "புதன் வலுவாகக் கேந்திரத்தில் உள்ளது. மரபு நூல்கள் இதைக் கூர்மையான அறிவு, பேச்சுத் திறன், வணிகத் திறன் என்பதுடன் தொடர்புபடுத்துகின்றன.",
        "hamsa": "குரு வலுவாகக் கேந்திரத்தில் உள்ளது. மரபு நூல்கள் இதை ஞானம், நல்ல குணம், பிறரின் மதிப்பு என்பதுடன் தொடர்புபடுத்துகின்றன.",
        "malavya": "சுக்கிரன் வலுவாகக் கேந்திரத்தில் உள்ளது. மரபு நூல்கள் இதை வசதி, நயம், கலைகள், குடும்ப மகிழ்ச்சி என்பதுடன் தொடர்புபடுத்துகின்றன.",
        "sasa": "சனி வலுவாகக் கேந்திரத்தில் உள்ளது. மரபு நூல்கள் இதை ஒழுக்கம், அதிகாரம், உழைப்பால் நிலையான உயர்வு என்பதுடன் தொடர்புபடுத்துகின்றன.",
        "gajakesari": "சந்திரனிலிருந்து கேந்திரத்தில் குரு உள்ளது. மரபு நூல்கள் இதை நல்ல பெயர், ஞானம், பிறரின் ஆதரவு என்பதுடன் தொடர்புபடுத்துகின்றன.",
        "budhaditya": "சூரியனும் புதனும் ஒன்றாக உள்ளன. மரபு நூல்கள் இதைக் கூர்மையான மனம், தொடர்புத் திறன் என்பதுடன் தொடர்புபடுத்துகின்றன.",
        "chandra_mangala": "சந்திரனும் செவ்வாயும் ஒன்றாக உள்ளன. மரபு நூல்கள் இதைச் சம்பாதிக்கும் ஆர்வம், முயற்சியில் விருப்பம் என்பதுடன் தொடர்புபடுத்துகின்றன.",
        "yogakaraka": "உங்கள் லக்னத்துக்கு ஒரு கிரகமே கேந்திர வீட்டுக்கும் திரிகோண வீட்டுக்கும் அதிபதி. உங்களுக்குக் குறிப்பாக உதவும் கிரகம் என்று மரபு கருதுகிறது.",
        "raja": "கேந்திர அதிபதியும் திரிகோண அதிபதியும் ஒன்றாக உள்ளனர். மரபு நூல்கள் இதை நிலை, அங்கீகாரம் உயர்வு என்பதுடன் தொடர்புபடுத்துகின்றன.",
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
        return (f"{p(y['planet'])} {DIGNITY_WORD['ta'][y['dignity']]} ராசியில் உள்ளது; "
                f"வீடு {y['house']} (கேந்திரம்)")
    if key == "gajakesari":
        return (f"Jupiter is in the {_nth(y['house_from_moon'])} place from the Moon (a kendra) "
                "and is not weak" if lang == "en" else
                f"குரு சந்திரனிலிருந்து {y['house_from_moon']}-ஆம் இடத்தில் (கேந்திரம்) உள்ளது; பலவீனமாக இல்லை")
    if key == "budhaditya":
        return (f"Sun and Mercury are both in {y['sign']} ({y['gap']}° apart)" if lang == "en"
                else f"சூரியனும் புதனும் {s(y['sign'])} ராசியில் உள்ளன ({y['gap']}° இடைவெளி)")
    if key == "chandra_mangala":
        return (f"Moon and Mars are both in {y['sign']}" if lang == "en"
                else f"சந்திரனும் செவ்வாயும் {s(y['sign'])} ராசியில் உள்ளன")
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
            f"{s(y['sign'])} ராசியில் ஒன்றாக உள்ளனர்")


YOGAS = {
    "en": {"title": "Yogas (special combinations)",
           "intro": "A yoga is a combination of planets that traditional books count as a "
                    "strength. These are the ones in your chart. They describe tendencies; "
                    "they do not promise results.",
           "none": "None of the yogas we check were found in your chart. We only check a "
                   "few well-known ones, so this does not mean your chart is weak.",
           "skipped": "Not checked, because they need a more exact birth time: {names}",
           "note": "These are rules for a few well-known yogas. An astrologer has not checked them yet."},
    "ta": {"title": "யோகங்கள் (சிறப்பு அமைப்புகள்)",
           "intro": "யோகம் என்பது கிரகங்கள் சேரும் ஒரு அமைப்பு; மரபு நூல்கள் இதை ஒரு பலமாகப் படிக்கிறது. "
                    "உங்கள் ஜாதகத்தில் உள்ளவை கீழே. மரபு போக்குகளையே கூறுகிறது; பலன்களை "
                    "உறுதியளிக்காது.",
           "none": "நாங்கள் சரிபார்க்கும் யோகங்களில் எதுவும் உங்கள் ஜாதகத்தில் இல்லை. நாங்கள் சில "
                   "பிரபல யோகங்களை மட்டுமே சரிபார்க்கிறோம்; எனவே உங்கள் ஜாதகம் பலவீனம் என்று பொருள் அல்ல.",
           "skipped": "பிறந்த நேரம் இன்னும் துல்லியமாக வேண்டியதால் சரிபார்க்கப்படாதவை: {names}",
           "note": "சில பிரபல யோகங்களுக்கான விதிகள் இவை; ஜோதிடர் இன்னும் சரிபார்க்கவில்லை."},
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
    "ta": {"title": "பிறப்பு பஞ்சாங்கம்",
           "intro": "உங்கள் பிறந்த நேரத்துக்கான பாரம்பரியப் பஞ்சாங்கத்தின் ஐந்து உறுப்புகள்.",
           "labels": {"vara": "வாரம்", "tithi": "திதி", "nakshatra": "நட்சத்திரம்",
                      "yoga": "யோகம்", "karana": "கரணம்"},
           "paksha": {"shukla": "வளர்பிறை", "krishna": "தேய்பிறை"},
           "could": "{options} ஆக இருக்கலாம்", "or": " அல்லது ",
           "pada": "{n}-ஆம் பாதம்",
           "unknown": "பிறந்த நேரம் தெரியாததால் இது நண்பகலுக்குக் கணக்கிடப்பட்டது; மாறலாம்.",
           "note": "சூரிய உதயத்தில் வாரம் மாறும்; எனவே உதயத்துக்கு முன் பிறந்தால் முந்தைய நாளின் வாரம்."},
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

def chat_dosham(rules: dict, lang: str) -> dict:
    d = rules["dosham"]
    lines = [f"{d['title']}: {d['label']}. {d['text']}", *d["facts"]]
    lines += [f"+ {r}" for r in d["reliefs"]]
    lines.append(d["note"])
    return {"answer": "\n".join(lines),
            "why": "Mars counted from lagna, Moon and Venus" if lang == "en"
            else "லக்னம், சந்திரன், சுக்கிரனிலிருந்து செவ்வாய்"}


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
    return {"dosham": dosham(chart, lang), "yogas": yogas(chart, lang),
            "panchangam": panchangam(chart, certainty, lang)}
