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
        "note": "Families and traditions "
                "differ (some also count the 1st house, or give different reliefs), so "
                "please confirm with an astrologer. The other person's chart matters "
                "too, so this belongs with marriage matching.",
    },
    "ta": {
        "title": "செவ்வாய் தோஷம்",
        "labels": {"present": "இருக்கிறது", "reduced": "இருக்கிறது; குறைக்கும் அமைப்புகளும் உண்டு",
                   "none": "இல்லை", "unclear": "முழுமையாகச் சரிபார்க்க முடியவில்லை"},
        "from": {"lagna": "லக்னத்திலிருந்து", "moon": "சந்திரனிலிருந்து", "venus": "சுக்கிரனிலிருந்து"},
        "from_and": {"lagna": "லக்னத்திலிருந்தும்", "moon": "சந்திரனிலிருந்தும்", "venus": "சுக்கிரனிலிருந்தும்"},
        "present": "உங்கள் {refs} எண்ணினால், செவ்வாய் தோஷ வீட்டில் (2, 4, 7, 8, "
                   "12-ஆம் வீடு) இருக்கிறார். வழக்கமான விதிப்படி இதுதான் செவ்வாய் தோஷம். "
                   "இது திருமண வாழ்க்கையில் கருத்து வேறுபாடுகளைத் தரலாம் என்று ஜோதிட நூல்கள் சொல்கின்றன. "
                   "ஆனால் பயப்பட வேண்டாம் — பொருத்தம் பார்க்கும்போது வாழ்க்கைத் துணையின் ஜாதகத்துடன் "
                   "சேர்த்துப் பார்த்தாலே போதும். இது உங்களைப் பற்றிய தீர்ப்பு அல்ல; தெரிந்துகொள்ள வேண்டிய ஒரு குறிப்பு மட்டுமே.",
        "reduced_add": " நல்ல செய்தி — இந்தத் தோஷத்தைக் குறைக்கும் அமைப்புகளும் உங்கள் ஜாதகத்தில் இருக்கின்றன; அவை கீழே.",
        "none": "உங்கள் லக்னம், சந்திரன், சுக்கிரன் — எதிலிருந்து எண்ணினாலும் செவ்வாய் 2, 4, 7, 8, 12-ஆம் "
                "வீடுகளில் இல்லை. அதனால் உங்களுக்குச் செவ்வாய் தோஷம் இல்லை.",
        "unclear": "உங்கள் லக்னத்தையும் சந்திர ராசியையும் உறுதியாகச் சொல்லுமளவுக்கு உங்கள் பிறந்த நேரம் "
                   "துல்லியமாக இல்லை; அதனால் சுக்கிரனிலிருந்து மட்டுமே செவ்வாய் தோஷத்தைப் பார்க்க முடிந்தது. "
                   "அங்கிருந்து பார்த்தால் செவ்வாய் தோஷ வீட்டில் இல்லை; ஆனால் இது முழுமையான பார்வை அல்ல. "
                   "உறுதியாகத் தெரிந்துகொள்ள, உங்கள் சரியான பிறந்த நேரத்தைக் கொடுங்கள்.",
        "fact": "{ref} எண்ணினால்: செவ்வாய் {n}-ஆம் வீட்டில்",
        "dosham_house": " (தோஷ வீடு)",
        "reliefs": {
            "strong_mars": "செவ்வாய் சொந்த வீட்டிலோ உச்சத்திலோ இருக்கிறார்; இது தோஷத்தைக் குறைக்கும் என்று ஜோதிட நூல்கள் சொல்கின்றன",
            "with_jupiter": "குரு செவ்வாயுடன் சேர்ந்திருக்கிறார்",
            "jupiter_looks": "குரு செவ்வாயைப் பார்க்கிறார்",
            "with_moon": "சந்திரன் செவ்வாயுடன் சேர்ந்திருக்கிறார்"},
        "note": "செவ்வாய் தோஷ விதிகள் ஊருக்கு ஊர், குடும்பத்துக்குக் குடும்பம் சற்று மாறும் (சிலர் "
                "1-ஆம் வீட்டையும் சேர்த்துப் பார்ப்பார்கள்; தோஷம் குறையும் விதிகளும் வேறுபடும்). "
                "உங்கள் குடும்ப ஜோதிடரிடமும் ஒருமுறை கேட்டுக்கொள்ளுங்கள். வாழ்க்கைத் துணையின் ஜாதகமும் "
                "முக்கியம் — அதனால் இதைத் திருமணப் பொருத்தத்துடன் சேர்த்தே பார்க்க வேண்டும்.",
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
        if lang == "en":
            refs = _join(names, "and")
        else:   # one: லக்னத்திலிருந்து; more: லக்னத்திலிருந்தும் சுக்கிரனிலிருந்தும்
            refs = names[0] if len(names) == 1 else " ".join(t["from_and"][r] for r in d["flagged"])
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
        "ruchaka": "உங்கள் ஜாதகத்தில் செவ்வாய் கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. துணிச்சல், தலைமைப் பண்பு, உடல் வலிமை — இவை உங்களுக்கு இயல்பாகவே அமையும் என்று ஜோதிட நூல்கள் சொல்கின்றன.",
        "bhadra": "உங்கள் ஜாதகத்தில் புதன் கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. கூர்மையான புத்தி, நல்ல பேச்சுத் திறன், வியாபாரத் திறமை உங்களுக்கு அமையும் என்று ஜோதிட நூல்கள் சொல்கின்றன.",
        "hamsa": "உங்கள் ஜாதகத்தில் குரு கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. ஞானம், நல்ல குணம், மற்றவர்களின் மரியாதை உங்களுக்குக் கிடைக்கும் என்று ஜோதிட நூல்கள் சொல்கின்றன.",
        "malavya": "உங்கள் ஜாதகத்தில் சுக்கிரன் கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. வசதியான வாழ்க்கை, ரசனை, கலை ஆர்வம், குடும்ப மகிழ்ச்சி உங்களுக்கு அமையும் என்று ஜோதிட நூல்கள் சொல்கின்றன.",
        "sasa": "உங்கள் ஜாதகத்தில் சனி கேந்திரத்தில் பலமாக அமர்ந்திருக்கிறார். இது பஞ்ச மஹாபுருஷ யோகங்களில் ஒன்று. ஒழுக்கம், அதிகாரம், உழைப்பால் கிடைக்கும் நிலையான உயர்வு உங்களுக்கு உண்டு என்று ஜோதிட நூல்கள் சொல்கின்றன.",
        "gajakesari": "உங்கள் சந்திரனிலிருந்து கேந்திரத்தில் குரு இருக்கிறார் — இதுதான் புகழ்பெற்ற கஜகேசரி யோகம். நல்ல பெயர், ஞானம், மற்றவர்களின் ஆதரவு உங்களுக்குக் கிடைக்கும் என்று ஜோதிட நூல்கள் சொல்கின்றன.",
        "budhaditya": "உங்கள் ஜாதகத்தில் சூரியனும் புதனும் சேர்ந்திருக்கிறார்கள். கூர்மையான அறிவும், பேச்சால் மற்றவர்களைக் கவரும் திறனும் உங்களுக்கு உண்டு என்று ஜோதிட நூல்கள் சொல்கின்றன.",
        "chandra_mangala": "உங்கள் ஜாதகத்தில் சந்திரனும் செவ்வாயும் சேர்ந்திருக்கிறார்கள். சம்பாதிப்பதில் ஆர்வமும், முயற்சியில் உற்சாகமும் உங்களுக்கு இருக்கும் என்று ஜோதிட நூல்கள் சொல்கின்றன.",
        "yogakaraka": "உங்கள் லக்னத்துக்கு ஒரே கிரகம் கேந்திரத்துக்கும் திரிகோணத்துக்கும் அதிபதியாக இருக்கிறார். இவர்தான் உங்கள் யோககாரகன் — உங்களுக்குத் தனிப்பட்ட முறையில் நன்மை செய்யும் கிரகம்.",
        "raja": "கேந்திராதிபதியும் திரிகோணாதிபதியும் உங்கள் ஜாதகத்தில் இணைந்திருக்கிறார்கள் — இது ராஜ யோகம். வாழ்க்கையில் நல்ல நிலை, அங்கீகாரம், உயர்வு கிடைக்கும் என்று ஜோதிட நூல்கள் சொல்கின்றன.",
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
                    "strength. These are the ones in your chart. They describe tendencies; "
                    "they do not promise results.",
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
