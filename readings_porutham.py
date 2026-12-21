"""The words for marriage matching, in English and Tamil.

The calculation is in engine/porutham.py. This file only turns its result into
sentences. All Tamil here is a draft that a Tamil speaker should review."""

from engine.constants import NAKSHATRAS, NAKSHATRAS_TA, PLANETS_TA, SIGNS, SIGNS_TA

TITLES = {
    "dina": ("Dina", "தினப் பொருத்தம்"),
    "gana": ("Gana", "கணப் பொருத்தம்"),
    "mahendra": ("Mahendra", "மகேந்திரப் பொருத்தம்"),
    "stree_deergha": ("Stree Deergha", "ஸ்திரீ தீர்க்கப் பொருத்தம்"),
    "yoni": ("Yoni", "யோனிப் பொருத்தம்"),
    "rasi": ("Rasi", "ராசிப் பொருத்தம்"),
    "rasi_adhipati": ("Rasi Adhipati", "ராசி அதிபதிப் பொருத்தம்"),
    "vasya": ("Vasya", "வசியப் பொருத்தம்"),
    "rajju": ("Rajju", "ரஜ்ஜுப் பொருத்தம்"),
    "vedha": ("Vedha", "வேதைப் பொருத்தம்"),
}

GANA = {"deva": ("Deva (gentle)", "தேவ (சாந்தம்)"),
        "manushya": ("Manushya (worldly)", "மனுஷ (உலகியல்)"),
        "rakshasa": ("Rakshasa (strong-willed)", "ராட்சச (வலிய மனம்)")}
YONI = {"horse": ("horse", "குதிரை"), "elephant": ("elephant", "யானை"),
        "sheep": ("sheep", "ஆடு"), "serpent": ("serpent", "பாம்பு"),
        "dog": ("dog", "நாய்"), "cat": ("cat", "பூனை"), "rat": ("rat", "எலி"),
        "cow": ("cow", "பசு"), "buffalo": ("buffalo", "எருமை"),
        "tiger": ("tiger", "புலி"), "deer": ("deer", "மான்"),
        "monkey": ("monkey", "குரங்கு"), "mongoose": ("mongoose", "கீரி"),
        "lion": ("lion", "சிங்கம்")}
RAJJU = {"feet": ("feet", "பாதம்"), "thigh": ("thigh", "தொடை"),
         "navel": ("navel", "தொப்புள்"), "neck": ("neck", "கழுத்து"),
         "head": ("head", "தலை")}

# meaning, then the sentence for a match and for a miss. {…} are filled in.
TEXT = {
    "en": {
        "dina": ("Everyday wellbeing and health of the couple.",
                 "Counting from the bride's star to the groom's gives {count}. Divided by 9 it leaves {rem}, one of the good remainders (2, 4, 6, 8, 0).",
                 "Counting from the bride's star to the groom's gives {count}. Divided by 9 it leaves {rem}, which is not one of the good remainders (2, 4, 6, 8, 0)."),
        "gana": ("Temperament: whether the two natures suit each other.",
                 "The bride's star is {bride} and the groom's is {groom}; these suit.",
                 "The bride's star is {bride} and the groom's is {groom}; these do not suit well."),
        "mahendra": ("Growth of the family and children.",
                     "The groom's star is number {count} counted from the bride's, one of 4, 7, 10, 13, 16, 19, 22, 25.",
                     "The groom's star is number {count} counted from the bride's, which is not one of 4, 7, 10, 13, 16, 19, 22, 25."),
        "stree_deergha": ("Lasting wellbeing and prosperity of the bride.",
                          "The groom's star is number {count} counted from the bride's, more than 13 away.",
                          "The groom's star is number {count} counted from the bride's, 13 or less away."),
        "yoni": ("Natural and physical harmony.",
                 "The bride's star animal is the {bride} and the groom's is the {groom}; they are not enemies.",
                 "The bride's star animal is the {bride} and the groom's is the {groom}; these are traditional enemies."),
        "rasi": ("Harmony of the families and the line of descent.",
                 "Counting from the bride's Moon sign to the groom's gives {count}, in the good range (7 to 12, except 8).",
                 "Counting from the bride's Moon sign to the groom's gives {count}, which is outside the good range (7 to 12, except 8)."),
        "rasi_adhipati": ("Friendship between the rulers of the two Moon signs.",
                          "The rulers are {bride} and {groom}: the same planet, or not enemies.",
                          "The rulers are {bride} and {groom}, which are enemies."),
        "vasya": ("Mutual attraction and influence.",
                  "{bride} and {groom}: one sign holds sway over the other.",
                  "{bride} and {groom}: neither sign holds sway over the other."),
        "rajju": ("The most serious check: it looks at a long married life.",
                  "The bride's star is in the {bride} rajju and the groom's in the {groom} rajju: different, which is good.",
                  "Both stars fall in the {bride} rajju, which tradition treats as a serious concern."),
        "vedha": ("Stars that are said to afflict each other.",
                  "The two stars are not an afflicting pair.",
                  "The two stars are an afflicting pair, which tradition treats as a serious concern."),
        "unknown": "Cannot be checked yet: one birth time is too uncertain to fix the Moon's {what}. Enter an exact time to complete this.",
    },
    "ta": {
        "dina": ("தம்பதியின் அன்றாட நலம், ஆரோக்கியம்.",
                 "மணமகள் நட்சத்திரத்திலிருந்து மணமகன் நட்சத்திரம் வரை எண்ணினால் {count}. 9-ஆல் வகுத்தால் மீதி {rem}; இது நல்ல மீதிகளில் (2, 4, 6, 8, 0) ஒன்று.",
                 "மணமகள் நட்சத்திரத்திலிருந்து மணமகன் நட்சத்திரம் வரை எண்ணினால் {count}. 9-ஆல் வகுத்தால் மீதி {rem}; இது நல்ல மீதிகளில் (2, 4, 6, 8, 0) ஒன்று அல்ல."),
        "gana": ("குணம்: இருவரின் இயல்பு பொருந்துகிறதா என்பது.",
                 "மணமகள் நட்சத்திரம் {bride}, மணமகன் நட்சத்திரம் {groom}; இவை பொருந்தும்.",
                 "மணமகள் நட்சத்திரம் {bride}, மணமகன் நட்சத்திரம் {groom}; இவை நன்றாகப் பொருந்தாது."),
        "mahendra": ("குடும்ப வளர்ச்சி, குழந்தைகள்.",
                     "மணமகள் நட்சத்திரத்திலிருந்து எண்ணினால் மணமகன் நட்சத்திரம் {count}-ஆவது; இது 4, 7, 10, 13, 16, 19, 22, 25 இல் ஒன்று.",
                     "மணமகள் நட்சத்திரத்திலிருந்து எண்ணினால் மணமகன் நட்சத்திரம் {count}-ஆவது; இது 4, 7, 10, 13, 16, 19, 22, 25 இல் ஒன்று அல்ல."),
        "stree_deergha": ("மணமகளின் நீடித்த நலம், செழிப்பு.",
                          "மணமகள் நட்சத்திரத்திலிருந்து எண்ணினால் மணமகன் நட்சத்திரம் {count}-ஆவது; 13-க்கு மேல்.",
                          "மணமகள் நட்சத்திரத்திலிருந்து எண்ணினால் மணமகன் நட்சத்திரம் {count}-ஆவது; 13 அல்லது அதற்குக் குறைவு."),
        "yoni": ("இயற்கையான, உடல் ரீதியான இணக்கம்.",
                 "மணமகள் நட்சத்திரத்தின் மிருகம் {bride}, மணமகனுடையது {groom}; இவை பகை அல்ல.",
                 "மணமகள் நட்சத்திரத்தின் மிருகம் {bride}, மணமகனுடையது {groom}; இவை மரபுப்படி பகைவை."),
        "rasi": ("குடும்பங்களின் இணக்கம், வம்ச வளர்ச்சி.",
                 "மணமகள் ராசியிலிருந்து மணமகன் ராசி வரை எண்ணினால் {count}; இது நல்ல வரம்பில் (7 முதல் 12, 8 தவிர) உள்ளது.",
                 "மணமகள் ராசியிலிருந்து மணமகன் ராசி வரை எண்ணினால் {count}; இது நல்ல வரம்புக்கு (7 முதல் 12, 8 தவிர) வெளியே உள்ளது."),
        "rasi_adhipati": ("இரு ராசிகளின் அதிபதிகளுக்கு இடையிலான நட்பு.",
                          "அதிபதிகள் {bride}, {groom}: ஒரே கிரகம், அல்லது பகை அல்ல.",
                          "அதிபதிகள் {bride}, {groom}; இவை பகைவை."),
        "vasya": ("பரஸ்பர ஈர்ப்பு, செல்வாக்கு.",
                  "{bride}, {groom}: ஒரு ராசி மற்றதை வசப்படுத்துகிறது.",
                  "{bride}, {groom}: எந்த ராசியும் மற்றதை வசப்படுத்தவில்லை."),
        "rajju": ("மிக முக்கியமான சோதனை: நீண்ட திருமண வாழ்வைப் பார்க்கிறது.",
                  "மணமகள் நட்சத்திரம் {bride} ரஜ்ஜுவிலும், மணமகன் நட்சத்திரம் {groom} ரஜ்ஜுவிலும் உள்ளன; வேறு வேறு, இது நல்லது.",
                  "இரு நட்சத்திரங்களும் {bride} ரஜ்ஜுவில் உள்ளன; மரபு இதை மிகக் கவனிக்க வேண்டிய விஷயமாகக் கருதுகிறது."),
        "vedha": ("ஒன்றையொன்று பாதிக்கும் என்று சொல்லப்படும் நட்சத்திரங்கள்.",
                  "இந்த இரு நட்சத்திரங்களும் பாதிக்கும் இணை அல்ல.",
                  "இந்த இரு நட்சத்திரங்களும் ஒன்றையொன்று பாதிக்கும் இணை; மரபு இதை மிகக் கவனிக்க வேண்டிய விஷயமாகக் கருதுகிறது."),
        "unknown": "இன்னும் சோதிக்க முடியாது: ஒரு பிறந்த நேரம் தெளிவற்றதாக இருப்பதால் சந்திரனின் {what} உறுதியாகத் தெரியவில்லை. சரியான நேரத்தை உள்ளிட்டால் முடியும்.",
    },
}
WHAT = {"en": {"star": "star", "sign": "sign"}, "ta": {"star": "நட்சத்திரம்", "sign": "ராசி"}}
NEEDS = {"dina": "star", "gana": "star", "mahendra": "star", "stree_deergha": "star",
         "yoni": "star", "rajju": "star", "vedha": "star", "rasi": "sign",
         "rasi_adhipati": "sign", "vasya": "sign"}

VERDICT = {
    "en": {
        "good": ("Good match", "{n} of 10 Poruthams match, and the two serious ones (Rajju and Vedha) are fine."),
        "acceptable": ("Acceptable match", "{n} of 10 Poruthams match, and Rajju and Vedha are fine. Many families accept this; ask your astrologer about the ones that did not match."),
        "needs_review": ("Needs an astrologer's review", "{n} of 10 Poruthams match, but a check that matters most did not pass, or too few matched. Please show this to your astrologer before deciding."),
        "incomplete": ("Cannot be completed yet", "{n} of 10 Poruthams match so far. Some checks need an exact birth time to fix the Moon's star or sign."),
    },
    "ta": {
        "good": ("நல்ல பொருத்தம்", "10 பொருத்தங்களில் {n} பொருந்துகின்றன; மிக முக்கியமான இரண்டும் (ரஜ்ஜு, வேதை) சரியாக உள்ளன."),
        "acceptable": ("ஏற்கத்தக்க பொருத்தம்", "10 பொருத்தங்களில் {n} பொருந்துகின்றன; ரஜ்ஜு, வேதை சரியாக உள்ளன. பல குடும்பங்கள் இதை ஏற்கின்றன; பொருந்தாதவை பற்றி உங்கள் ஜோதிடரிடம் கேளுங்கள்."),
        "needs_review": ("ஜோதிடர் பார்க்க வேண்டும்", "10 பொருத்தங்களில் {n} பொருந்துகின்றன; ஆனால் மிக முக்கியமான ஒன்று பொருந்தவில்லை, அல்லது போதுமான அளவு பொருந்தவில்லை. முடிவெடுக்கும் முன் உங்கள் ஜோதிடரிடம் காட்டுங்கள்."),
        "incomplete": ("இன்னும் முடிக்க முடியவில்லை", "இதுவரை 10 பொருத்தங்களில் {n} பொருந்துகின்றன. சில சோதனைகளுக்குச் சந்திரனின் நட்சத்திரம் அல்லது ராசியை உறுதிசெய்ய சரியான பிறந்த நேரம் தேவை."),
    },
}

SEVVAI = {
    "en": {
        "none": "Neither chart shows Sevvai dosham.",
        "balanced": "Both charts show Sevvai dosham (full or reduced). Tradition says the two balance each other.",
        "bride_only": "Only the bride's chart shows Sevvai dosham. Tradition asks for care here; please discuss it with your astrologer.",
        "groom_only": "Only the groom's chart shows Sevvai dosham. Tradition asks for care here; please discuss it with your astrologer.",
        "mild": "Sevvai dosham appears only in a reduced form, so it is a small concern.",
        "unclear": "Cannot be said yet: one birth time is too uncertain to check Sevvai dosham fully.",
    },
    "ta": {
        "none": "இரு ஜாதகங்களிலும் செவ்வாய் தோஷம் இல்லை.",
        "balanced": "இரு ஜாதகங்களிலும் செவ்வாய் தோஷம் உள்ளது (முழுமையாகவோ குறைந்தோ). மரபுப்படி இரண்டும் ஒன்றையொன்று சமன் செய்கின்றன.",
        "bride_only": "மணமகள் ஜாதகத்தில் மட்டும் செவ்வாய் தோஷம் உள்ளது. மரபு இங்கே கவனம் கேட்கிறது; ஜோதிடரிடம் பேசுங்கள்.",
        "groom_only": "மணமகன் ஜாதகத்தில் மட்டும் செவ்வாய் தோஷம் உள்ளது. மரபு இங்கே கவனம் கேட்கிறது; ஜோதிடரிடம் பேசுங்கள்.",
        "mild": "செவ்வாய் தோஷம் குறைந்த வடிவில் மட்டுமே உள்ளது; எனவே இது சிறிய கவலையே.",
        "unclear": "இன்னும் சொல்ல முடியாது: ஒரு பிறந்த நேரம் தெளிவற்றதாக இருப்பதால் செவ்வாய் தோஷத்தை முழுமையாகச் சோதிக்க முடியவில்லை.",
    },
}
STATUS = {
    "en": "Draft rules from the commonly taught Tamil method; schools differ on some of them and no astrologer has approved them yet. This is guidance, not a decision.",
    "ta": "பொதுவாகக் கற்பிக்கப்படும் தமிழ் முறையின் வரைவு விதிகள்; சிலவற்றில் பள்ளிகளுக்கிடையே வேறுபாடு உண்டு; எந்த ஜோதிடரும் இன்னும் ஒப்புதல் அளிக்கவில்லை. இது வழிகாட்டுதல் மட்டுமே, முடிவு அல்ல.",
}
ROLES = {"en": {"bride": "Bride", "groom": "Groom"}, "ta": {"bride": "மணமகள்", "groom": "மணமகன்"}}


def _star_name(index: int | None, lang: str) -> str:
    return "" if index is None else (NAKSHATRAS_TA if lang == "ta" else NAKSHATRAS)[index]


def _sign_name(index: int | None, lang: str) -> str:
    return "" if index is None else (SIGNS_TA if lang == "ta" else SIGNS)[index]


def _value(key: str, name: str, value, lang: str):
    i = 1 if lang == "ta" else 0
    if key in ("bride", "groom"):
        table = {"gana": GANA, "yoni": YONI, "rajju": RAJJU}.get(name)
        if table:
            return table[value][i]
        if name == "rasi_adhipati":
            return PLANETS_TA[value] if lang == "ta" else value
        if name == "vasya":
            return _sign_name(SIGNS.index(value), lang)
    return value


def _person(role: str, p: dict, name: str, lang: str) -> dict:
    options = p["star_options"] if p["star"] is None else []
    star = (_star_name(p["star"], lang) + f" · {p['pada']}" if p["star"] is not None
            else " / ".join(NAKSHATRAS_TA[NAKSHATRAS.index(n)] if lang == "ta" else n
                            for n in options if n in NAKSHATRAS) or "?")
    if p["sign"] is not None:
        sign = _sign_name(p["sign"], lang)
    else:
        sign = " / ".join(dict(zip(SIGNS, SIGNS_TA))[s] if lang == "ta" else s
                          for s in p["sign_options"]) or "?"
    return {"role": ROLES[lang][role], "name": name, "star": star, "sign": sign,
            "star_certain": p["star"] is not None, "sign_certain": p["sign"] is not None}


def render(result: dict, names: dict, lang: str) -> dict:
    texts, i = TEXT[lang], (1 if lang == "ta" else 0)
    items = []
    for item in result["poruthams"]:
        key, ok = item["key"], item["ok"]
        meaning, yes, no = texts[key]
        if ok is None:
            line = texts["unknown"].format(what=WHAT[lang][NEEDS[key]])
        else:
            values = {k: _value(k, key, v, lang) for k, v in item["values"].items()}
            line = (yes if ok else no).format(**values)
        items.append({"key": key, "title": TITLES[key][i], "title_alt": TITLES[key][1 - i],
                      "ok": ok, "meaning": meaning, "text": line})
    label, text = VERDICT[lang][result["verdict"]]
    return {
        "people": [_person("bride", result["bride"], names.get("bride", ""), lang),
                   _person("groom", result["groom"], names.get("groom", ""), lang)],
        "verdict": {"key": result["verdict"], "label": label,
                    "text": text.format(n=result["matched"])},
        "matched": result["matched"], "unknown": result["unknown"],
        "items": items,
        "sevvai": {"outcome": result["sevvai"]["outcome"],
                   "text": SEVVAI[lang][result["sevvai"]["outcome"]]},
        "status": STATUS[lang],
    }
