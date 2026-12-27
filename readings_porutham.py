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

SHORT = {"dina": ("Dina", "தினம்"), "gana": ("Gana", "கணம்"),
         "mahendra": ("Mahendra", "மகேந்திரம்"), "stree_deergha": ("Stree Deergha", "ஸ்திரீ தீர்க்கம்"),
         "yoni": ("Yoni", "யோனி"), "rasi": ("Rasi", "ராசி"),
         "rasi_adhipati": ("Rasi Adhipati", "ராசி அதிபதி"), "vasya": ("Vasya", "வசியம்"),
         "rajju": ("Rajju", "ரஜ்ஜு"), "vedha": ("Vedha", "வேதை")}
CRITICAL = ("rajju", "vedha")

# What a match or a miss means for each check. Checks without an entry fall back to "default".
NOTES = {
    "en": {
        ("rajju", True): "This is the most important check, and it is fine.",
        ("rajju", False): "This is the most important check and it does not match. Many families treat this seriously.",
        ("vedha", True): "This is also a key check, and nothing blocks it.",
        ("vedha", False): "This is a key check and it does not match. Many families treat this seriously.",
        ("gana", False): "Temperaments may differ. When the other checks are good, this is not usually treated as a big flaw.",
        ("mahendra", False): "This is a supporting check. A miss on this alone is not usually treated as a big flaw.",
        ("rasi_adhipati", False): "Enmity between the ruling planets can show a different outlook on life. Read it together with the other checks.",
        ("vasya", False): "This is a supporting check. A miss on this alone is not usually treated as a big flaw.",
        "default": "Read this together with the other checks.",
    },
    "ta": {
        ("rajju", True): "பொருத்தங்களிலேயே மிக முக்கியமானது இதுதான் — நல்ல செய்தி, இது உங்கள் இருவருக்கும் சரியாகப் பொருந்துகிறது.",
        ("rajju", False): "பொருத்தங்களிலேயே மிக முக்கியமானது இதுதான்; ஆனால் இது பொருந்தவில்லை. பெரும்பாலான குடும்பங்கள் ரஜ்ஜுவை மிகத் தீவிரமாகப் பார்ப்பார்கள்.",
        ("vedha", True): "இதுவும் முக்கியமான பொருத்தம் — இதில் உங்கள் இருவருக்கும் எந்தத் தடையும் இல்லை.",
        ("vedha", False): "இதுவும் முக்கியமான பொருத்தம்; ஆனால் இது பொருந்தவில்லை. பல குடும்பங்கள் வேதையைத் தீவிரமாகப் பார்ப்பார்கள்.",
        ("gana", False): "இருவரின் குணங்களிலும் கொஞ்சம் வேறுபாடு இருக்கலாம். மற்ற பொருத்தங்கள் நன்றாக இருந்தால் இதைப் பெரிதாக எடுக்க வேண்டியதில்லை.",
        ("mahendra", False): "இது ஒரு துணைப் பொருத்தம்தான். இது ஒன்று மட்டும் இல்லை என்பதற்காகக் கவலைப்பட வேண்டாம்; பொதுவாக இதைப் பெரிய குறையாகப் பார்ப்பதில்லை.",
        ("rasi_adhipati", False): "இரு ராசி அதிபதிகளும் பகை என்பதால், சில விஷயங்களில் இருவரின் எண்ணங்களும் வேறுபடலாம். மற்ற பொருத்தங்களுடன் சேர்த்தே இதைப் பாருங்கள்.",
        ("vasya", False): "இது ஒரு துணைப் பொருத்தம்தான்; இது மட்டும் இல்லாததைப் பெரிதாக எடுக்க வேண்டியதில்லை.",
        "default": "மற்ற பொருத்தங்களுடன் சேர்த்தே இதைப் பாருங்கள்.",
    },
}
HEADLINE = {
    "en": {"good": "Most probably a good match", "acceptable": "Acceptable, but not the best",
           "needs_review": "This match is not favourable", "incomplete": "We cannot say yes or no yet"},
    "ta": {"good": "பெரும்பாலும் உங்கள் ஜோடி நன்றாகப் பொருந்துகிறது!", "acceptable": "பொருந்துகிறது, ஆனால் சில குறைகள் உண்டு",
           "needs_review": "இந்தப் பொருத்தம் சரியாக அமையவில்லை", "incomplete": "இப்போதைக்கு ஆம், இல்லை என்று சொல்ல முடியவில்லை"},
}
GRADE = {
    "en": {"best": ("Best match", "The match is very good; the families can go ahead with the talks."),
           "fair": ("Fair match", "The match is good; the families can go ahead with the talks."),
           "acceptable": ("Acceptable match", "The families can go ahead with the talks; keep the checks that do not match in mind."),
           "not_acceptable": ("Not acceptable", "By the astrology texts, this match is not favourable."),
           "unknown": ("Cannot say yet", "We cannot say whether this marriage can proceed.")},
    "ta": {"best": ("மிகச் சிறந்த பொருத்தம்", "பொருத்தம் மிக நன்றாக இருக்கிறது; இந்தத் திருமணத்தைப் பேசலாம்."),
           "fair": ("நல்ல பொருத்தம்", "பொருத்தம் நன்றாக இருக்கிறது; இந்தத் திருமணத்தைப் பேசலாம்."),
           "acceptable": ("ஏற்கக்கூடிய பொருத்தம்", "பொருந்தாதவற்றைக் கவனத்தில் வைத்து, இந்தத் திருமணத்தைப் பேசலாம்."),
           "not_acceptable": ("பொருத்தம் இல்லை", "இந்தப் பொருத்தம் அமையவில்லை என்று ஜோதிட நூல்கள் சொல்கின்றன."),
           "unknown": ("இப்போது சொல்ல முடியாது", "இந்தத் திருமணத்தைத் தொடரலாமா என்று இப்போதைக்குச் சொல்ல முடியவில்லை.")},
}


# why a "not acceptable" grade, put beside the score so a high count does not confuse
REASON = {
    "en": {"critical": "{names} {verb} match. {n} of 10 checks match, but {these} {count} most of all, so this match is not favourable.",
           "sevvai": "Only one of you has Sevvai dosham, so this match is not favourable.",
           "rahu_ketu": "Only one of you has Rahu-Ketu dosham, so this match is not favourable.",
           "low": "Only {n} of 10 checks match, so this match is not favourable."},
    "ta": {"critical": "{n}/10 பொருத்தங்கள் இருந்தாலும், மிக முக்கியமான {names} பொருந்தாததால் இந்தப் பொருத்தம் அமையவில்லை.",
           "sevvai": "உங்களில் ஒருவருக்கு மட்டும் செவ்வாய் தோஷம் இருப்பதால், இந்தப் பொருத்தம் அமையவில்லை.",
           "rahu_ketu": "உங்களில் ஒருவருக்கு மட்டும் ராகு-கேது தோஷம் இருப்பதால், இந்தப் பொருத்தம் சரியாக அமையவில்லை.",
           "low": "10-இல் {n} பொருத்தங்கள் மட்டுமே இருப்பதால், இந்தப் பொருத்தம் அமையவில்லை."},
}


def _reason(result: dict, items: list, lang: str) -> str:
    bad = [i["short"] for i in items if i["critical"] and i["ok"] is False]
    t, n = REASON[lang], result["matched"]
    if bad:
        two = len(bad) > 1
        return t["critical"].format(n=n, names=(" and " if lang == "en" else ", ").join(bad),
                                    verb="do not" if two else "does not", these="these" if two else "this",
                                    count="count" if two else "counts")
    if result["sevvai"]["outcome"] in ("bride_only", "groom_only"):
        return t["sevvai"]
    if result.get("rahu_ketu", {}).get("outcome") in ("bride_only", "groom_only"):
        return t["rahu_ketu"]
    return t["low"].format(n=n)


def _grade(verdict: str, matched: int) -> str:
    if verdict == "incomplete":
        return "unknown"
    if verdict == "needs_review":
        return "not_acceptable"
    if verdict == "acceptable":
        return "acceptable"
    return "best" if matched >= 8 else "fair"


RAHU_KETU = {
    "en": {
        "none": "Neither of you has Rahu-Ketu dosham.",
        "balanced": "Both of you have Rahu-Ketu dosham, so the two cancel out.",
        "bride_only": "Only the bride has Rahu-Ketu dosham; this needs attention in the match.",
        "groom_only": "Only the groom has Rahu-Ketu dosham; this needs attention in the match.",
        "balanced_other": "One of you has Rahu-Ketu dosham and the other has Sevvai dosham, so the two even out.",
        "mild": "The Rahu-Ketu dosham here is only mild, not a big concern.",
        "unclear": "One birth time is not exact enough, so Rahu-Ketu dosham cannot be checked yet.",
    },
    "ta": {
        "none": "உங்கள் இருவருக்கும் ராகு-கேது தோஷம் இல்லை.",
        "balanced": "உங்கள் இருவருக்கும் ராகு-கேது தோஷம் இருப்பதால், இரண்டும் ஒன்றையொன்று சரிசெய்துவிடும்.",
        "bride_only": "மணமகளுக்கு மட்டும் ராகு-கேது தோஷம் இருக்கிறது; பொருத்தத்தில் இதைக் கவனிக்க வேண்டும்.",
        "groom_only": "மணமகனுக்கு மட்டும் ராகு-கேது தோஷம் இருக்கிறது; பொருத்தத்தில் இதைக் கவனிக்க வேண்டும்.",
        "balanced_other": "ஒருவருக்கு ராகு-கேது தோஷமும் மற்றவருக்குச் செவ்வாய் தோஷமும் இருப்பதால், இரண்டும் சமமாகிவிடும்.",
        "mild": "ராகு-கேது தோஷம் லேசாகவே இருக்கிறது; பெரிய குறை இல்லை.",
        "unclear": "ஒருவரின் பிறந்த நேரம் துல்லியமாக இல்லாததால், ராகு-கேது தோஷத்தை இப்போதைக்குச் சொல்ல முடியவில்லை.",
    },
}
RAHU_KETU_PERSON = {
    "en": {"present": "Has Rahu-Ketu dosham", "reduced": "Mild Rahu-Ketu dosham",
           "cancelled": "No Rahu-Ketu dosham (exception)", "none": "No Rahu-Ketu dosham",
           "unclear": "Needs exact birth time"},
    "ta": {"present": "ராகு-கேது தோஷம் இருக்கிறது", "reduced": "லேசான ராகு-கேது தோஷம்",
           "cancelled": "ராகு-கேது தோஷம் இல்லை (விதிவிலக்கு)", "none": "ராகு-கேது தோஷம் இல்லை",
           "unclear": "சரியான பிறந்த நேரம் தேவை"},
}
NO_DOSHAM = {"en": "Neither of you has Sevvai dosham or Rahu-Ketu dosham.",
             "ta": "உங்கள் இருவருக்கும் செவ்வாய் தோஷமோ ராகு-கேது தோஷமோ இல்லை."}
KALA_SARPA_PERSON = {
    "en": {"present": "Has Kala Sarpa dosham", "none": "No Kala Sarpa dosham", "unclear": "Needs exact birth time"},
    "ta": {"present": "கால சர்ப்ப தோஷம் இருக்கிறது", "none": "கால சர்ப்ப தோஷம் இல்லை",
           "unclear": "சரியான பிறந்த நேரம் தேவை"},
}
KALA_SARPA_NOTE = {
    "en": "Kala Sarpa dosham is not one of the 10 poruthams and does not change the result.",
    "ta": "கால சர்ப்ப தோஷம் 10 பொருத்தங்களில் சேராது; பொருத்த முடிவை இது மாற்றாது.",
}

SEVVAI_PERSON = {
    "en": {"present": "Has Sevvai dosham", "reduced": "Mild Sevvai dosham",
           "cancelled": "No Sevvai dosham (exception)", "none": "No Sevvai dosham",
           "unclear": "Needs exact birth time"},
    "ta": {"present": "செவ்வாய் தோஷம் இருக்கிறது", "reduced": "லேசான செவ்வாய் தோஷம்",
           "cancelled": "செவ்வாய் தோஷம் இல்லை (விதிவிலக்கு)", "none": "செவ்வாய் தோஷம் இல்லை",
           "unclear": "சரியான பிறந்த நேரம் தேவை"},
}
SEVVAI_NOTE = {
    "en": "Each chart is checked with the usual exception rules; a dosham that an exception cancels is shown as no dosham.",
    "ta": "ஒவ்வொரு ஜாதகத்திலும் விதிவிலக்குகளையும் சேர்த்தே பார்த்திருக்கிறோம்; விதிவிலக்கால் நீங்கும் தோஷம் 'இல்லை' என்றே காட்டப்படுகிறது.",
}
SUMMARY = {
    "en": {"critical_ok": "Rajju and Vedha, the two most important checks, are fine.",
           "critical_bad": "{names} do not match, and these are the two most important checks.",
           "critical_unknown": "Rajju and Vedha, the two most important checks, cannot be checked yet.",
           "others_bad": "{names} do not match.", "others_ok": "All the other checks match.",
           "others_unknown": "{names} cannot be checked until the exact birth time is given.",
           "rest_ok": "The rest match.",
           "join": " and "},
    "ta": {"critical_ok": "மிக முக்கியமான ரஜ்ஜுவும் வேதையும் உங்கள் இருவருக்கும் நன்றாகப் பொருந்துகின்றன.",
           "critical_bad": "மிக முக்கியமான பொருத்தமான {names} பொருந்தவில்லை.",
           "critical_unknown": "மிக முக்கியமான ரஜ்ஜு, வேதையை இப்போதைக்குப் பார்க்க முடியவில்லை.",
           "others_bad": "{names} பொருந்தவில்லை.", "others_ok": "மற்ற எல்லாப் பொருத்தங்களும் பொருந்துகின்றன.",
           "others_unknown": "{names} — இவற்றைச் சரியான பிறந்த நேரம் கொடுத்தால்தான் பார்க்க முடியும்.",
           "rest_ok": "மீதமுள்ளவை பொருந்துகின்றன.",
           "join": ", "},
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
                 "The bride's star animal is the {bride} and the groom's is the {groom}; these two animals are enemies."),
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
                  "Both stars fall in the {bride} rajju, a serious concern in matching."),
        "vedha": ("Stars that are said to afflict each other.",
                  "The two stars are not an afflicting pair.",
                  "The two stars are an afflicting pair, which needs real care."),
        "unknown": "Cannot be checked yet: one birth time is too uncertain to fix the Moon's {what}. Enter an exact time to complete this.",
    },
    "ta": {
        "dina": ("தம்பதியின் அன்றாட வாழ்க்கையும் ஆரோக்கியமும் நன்றாக இருக்குமா என்பது.",
                 "மணமகள் நட்சத்திரத்திலிருந்து மணமகன் நட்சத்திரம் வரை எண்ணினால் {count}. 9-ஆல் வகுத்தால் மீதி {rem}; இது நல்ல மீதிகளில் (2, 4, 6, 8, 0) ஒன்று.",
                 "மணமகள் நட்சத்திரத்திலிருந்து மணமகன் நட்சத்திரம் வரை எண்ணினால் {count}. 9-ஆல் வகுத்தால் மீதி {rem}; இது நல்ல மீதிகளில் (2, 4, 6, 8, 0) ஒன்று அல்ல."),
        "gana": ("இருவரின் குணமும் இயல்பும் ஒத்துப்போகுமா என்பது.",
                 "மணமகள் {bride} கணம், மணமகன் {groom} கணம் — இருவரின் குணங்களும் ஒத்துப்போகும்.",
                 "மணமகள் {bride} கணம், மணமகன் {groom} கணம் — இருவரின் குணங்களும் அவ்வளவாக ஒத்துப்போகாது."),
        "mahendra": ("குடும்பம் பெருகுமா, குழந்தைப் பேறு எப்படி என்பது.",
                     "மணமகள் நட்சத்திரத்திலிருந்து எண்ணினால் மணமகன் நட்சத்திரம் {count}-ஆவது; இது 4, 7, 10, 13, 16, 19, 22, 25 இல் ஒன்று.",
                     "மணமகள் நட்சத்திரத்திலிருந்து எண்ணினால் மணமகன் நட்சத்திரம் {count}-ஆவது; இது 4, 7, 10, 13, 16, 19, 22, 25 இல் ஒன்று அல்ல."),
        "stree_deergha": ("மணமகள் நீண்ட காலம் நலமாகவும் செழிப்பாகவும் வாழ்வாரா என்பது.",
                          "மணமகள் நட்சத்திரத்திலிருந்து எண்ணினால் மணமகன் நட்சத்திரம் {count}-ஆவது; 13-க்கு மேல்.",
                          "மணமகள் நட்சத்திரத்திலிருந்து எண்ணினால் மணமகன் நட்சத்திரம் {count}-ஆவது; 13 அல்லது அதற்குக் குறைவு."),
        "yoni": ("இருவருக்கும் இடையிலான இயல்பான, தாம்பத்திய இணக்கம்.",
                 "மணமகள் நட்சத்திரத்தின் யோனி {bride}, மணமகனுடையது {groom} — இவை ஒன்றுக்கொன்று பகை அல்ல.",
                 "மணமகள் நட்சத்திரத்தின் யோனி {bride}, மணமகனுடையது {groom} — இவை ஒன்றுக்கொன்று பகை."),
        "rasi": ("இரு குடும்பங்களும் ஒத்துப்போகுமா, வம்சம் தழைக்குமா என்பது.",
                 "மணமகள் ராசியிலிருந்து மணமகன் ராசி வரை எண்ணினால் {count}; இது நல்ல வரம்பில் (7 முதல் 12, 8 தவிர) உள்ளது.",
                 "மணமகள் ராசியிலிருந்து மணமகன் ராசி வரை எண்ணினால் {count}; இது நல்ல வரம்புக்கு (7 முதல் 12, 8 தவிர) வெளியே உள்ளது."),
        "rasi_adhipati": ("இருவரின் ராசி அதிபதிகளும் நண்பர்களா என்பது.",
                          "ராசி அதிபதிகள் {bride}, {groom} — ஒரே கிரகம், அல்லது ஒருவருக்கொருவர் பகை இல்லை.",
                          "ராசி அதிபதிகள் {bride}, {groom} — இவர்கள் ஒருவருக்கொருவர் பகை."),
        "vasya": ("இருவருக்கும் இடையே ஈர்ப்பும் அன்பும் இருக்குமா என்பது.",
                  "{bride}, {groom} — ஒரு ராசி மற்றதை வசப்படுத்தும்; பெரும்பாலும் ஈர்ப்பு நன்றாக இருக்கும்.",
                  "{bride}, {groom} — இந்த இரு ராசிகளுக்கும் இடையே வசியம் இல்லை."),
        "rajju": ("பொருத்தங்களிலேயே மிக முக்கியமானது: திருமண வாழ்க்கை நீண்டு நிலைக்குமா என்பதைப் பார்ப்பது.",
                  "மணமகள் நட்சத்திரம் {bride} ரஜ்ஜு, மணமகன் நட்சத்திரம் {groom} ரஜ்ஜு — இரண்டும் வேறு வேறு. இது நல்லது.",
                  "இருவரின் நட்சத்திரங்களும் ஒரே {bride} ரஜ்ஜுவில் இருக்கின்றன. இது மிகவும் கவனிக்க வேண்டிய குறை."),
        "vedha": ("இருவரின் நட்சத்திரங்களும் ஒன்றையொன்று பாதிக்கும் ஜோடியா என்பது.",
                  "உங்கள் இருவரின் நட்சத்திரங்களும் ஒன்றையொன்று பாதிக்கும் ஜோடி அல்ல.",
                  "உங்கள் இருவரின் நட்சத்திரங்களும் ஒன்றையொன்று பாதிக்கும் (வேதை) ஜோடி. இதைக் கவனமாகப் பார்க்க வேண்டும்."),
        "unknown": "இப்போதைக்குப் பார்க்க முடியவில்லை: ஒருவரின் பிறந்த நேரம் தெளிவாக இல்லாததால், அவரது {what} உறுதியாகத் தெரியவில்லை. சரியான நேரத்தைக் கொடுத்தால் பார்த்துவிடலாம்.",
    },
}
WHAT = {"en": {"star": "star", "sign": "sign"}, "ta": {"star": "நட்சத்திரம்", "sign": "ராசி"}}
NEEDS = {"dina": "star", "gana": "star", "mahendra": "star", "stree_deergha": "star",
         "yoni": "star", "rajju": "star", "vedha": "star", "rasi": "sign",
         "rasi_adhipati": "sign", "vasya": "sign"}

VERDICT = {
    "en": {
        "good": ("Good match: the families can talk", "{n} of 10 Poruthams match, and the two most important ones, Rajju and Vedha, are fine."),
        "acceptable": ("Acceptable: can go ahead, but check the misses", "{n} of 10 Poruthams match, and Rajju and Vedha are fine. Many families accept this."),
        "needs_review": ("Not advised on these poruthams", "{n} of 10 Poruthams match. Either too few match, or one of the two most important ones (Rajju or Vedha) does not. By the astrology texts, this match is not favourable."),
        "incomplete": ("Cannot say yet", "{n} of 10 Poruthams match so far. The rest cannot be checked because one birth time is not exact enough to know the Moon's star or sign. Enter the exact birth time to finish."),
    },
    "ta": {
        "good": ("நல்ல பொருத்தம் — பேசலாம்", "10 பொருத்தங்களில் {n} உங்கள் இருவருக்கும் பொருந்துகின்றன. மிக முக்கியமான ரஜ்ஜுவும் வேதையும் சரியாக இருக்கின்றன."),
        "acceptable": ("ஏற்கலாம் — சில குறைகளைப் பாருங்கள்", "10 பொருத்தங்களில் {n} உங்கள் இருவருக்கும் பொருந்துகின்றன; ரஜ்ஜுவும் வேதையும் சரியாக இருக்கின்றன. பல குடும்பங்கள் இப்படிப்பட்ட பொருத்தத்தை ஏற்றுக்கொள்வார்கள்."),
        "needs_review": ("இந்தப் பொருத்தங்களின்படி சரியாக அமையவில்லை", "10 பொருத்தங்களில் {n} மட்டுமே பொருந்துகின்றன. போதுமான பொருத்தங்கள் இல்லை, அல்லது மிக முக்கியமான ரஜ்ஜு, வேதையில் ஒன்று பொருந்தவில்லை. அதனால் இந்தப் பொருத்தம் அமையவில்லை என்று ஜோதிட நூல்கள் சொல்கின்றன."),
        "incomplete": ("இப்போது சொல்ல முடியாது", "இதுவரை பார்த்ததில் 10 பொருத்தங்களில் {n} பொருந்துகின்றன. மீதியைப் பார்க்க முடியவில்லை — ஒருவரின் பிறந்த நேரம் அவரது நட்சத்திரத்தையோ ராசியையோ உறுதியாகச் சொல்லுமளவுக்குத் துல்லியமாக இல்லை. சரியான நேரத்தைக் கொடுத்தால் முழுமையாகப் பார்த்துவிடலாம்."),
    },
}

SEVVAI = {
    "en": {
        "none": "Neither of you has Sevvai dosham.",
        "balanced": "Both of you have Sevvai dosham, so one balances the other. No worry on this point.",
        "bride_only": "Only the bride has Sevvai dosham. In marriage matching this is a real concern.",
        "groom_only": "Only the groom has Sevvai dosham. In marriage matching this is a real concern.",
        "balanced_other": "One of you has Sevvai dosham and the other has Rahu-Ketu dosham, so the two even out.",
        "mild": "There is only a mild Sevvai dosham, a small point.",
        "unclear": "One birth time is not exact enough, so Sevvai dosham cannot be checked fully yet.",
    },
    "ta": {
        "none": "உங்கள் இருவருக்கும் செவ்வாய் தோஷம் இல்லை.",
        "balanced": "உங்கள் இருவருக்கும் செவ்வாய் தோஷம் இருக்கிறது; தோஷத்துக்குத் தோஷம் சமமாகிவிடும். இந்த விஷயத்தில் கவலை வேண்டாம்.",
        "bride_only": "மணமகளுக்கு மட்டும் செவ்வாய் தோஷம் இருக்கிறது. திருமணப் பொருத்தத்தில் இது ஒரு முக்கியமான குறை.",
        "groom_only": "மணமகனுக்கு மட்டும் செவ்வாய் தோஷம் இருக்கிறது. திருமணப் பொருத்தத்தில் இது ஒரு முக்கியமான குறை.",
        "balanced_other": "ஒருவருக்குச் செவ்வாய் தோஷமும் மற்றவருக்கு ராகு-கேது தோஷமும் இருப்பதால், இரண்டும் சமமாகிவிடும்.",
        "mild": "லேசான செவ்வாய் தோஷம் மட்டுமே இருக்கிறது; பெரிதாகக் கவலைப்பட வேண்டாம்.",
        "unclear": "ஒருவரின் பிறந்த நேரம் துல்லியமாக இல்லாததால், செவ்வாய் தோஷத்தை இப்போதைக்கு முழுமையாகப் பார்க்க முடியவில்லை.",
    },
}
STATUS = {
    "en": "These are the ten poruthams as the Tamil method checks them.",
    "ta": "இவை தமிழ் முறைப்படி பார்க்கப்படும் பத்துப் பொருத்தங்கள்.",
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


def _summary(items: list, sevvai_text: str, lang: str, rahu_ketu_text: str = "") -> str:
    """Two or three plain sentences: the two key checks, what missed, Sevvai, and who decides."""
    t = SUMMARY[lang]
    by = {i["key"]: i for i in items}
    critical = [by[k] for k in CRITICAL]
    if any(c["ok"] is None for c in critical):
        parts = [t["critical_unknown"]]
    elif all(c["ok"] for c in critical):
        parts = [t["critical_ok"]]
    else:
        parts = [t["critical_bad"].format(names=t["join"].join(c["short"] for c in critical if not c["ok"]))]
    def listed(names):
        return (", ".join(names[:-1]) + t["join"] + names[-1]) if len(names) > 1 and lang == "en" else ", ".join(names)
    rest = [i for i in items if not i["critical"]]
    others = [i["short"] for i in rest if i["ok"] is False]
    unknown = [i["short"] for i in rest if i["ok"] is None]
    if others:
        parts.append(t["others_bad"].format(names=listed(others)))
    if unknown:
        parts.append(t["others_unknown"].format(names=listed(unknown)))
    if not others and not unknown:
        parts.append(t["others_ok"])
    elif any(i["ok"] for i in rest):
        parts.append(t["rest_ok"])
    parts.append(sevvai_text)
    if rahu_ketu_text and rahu_ketu_text != sevvai_text:
        parts.append(rahu_ketu_text)
    return " ".join(parts)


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
        note = NOTES[lang].get((key, ok), "" if ok is not False else NOTES[lang]["default"]) if ok is not None else ""
        items.append({"key": key, "title": TITLES[key][i], "title_alt": TITLES[key][1 - i],
                      "short": SHORT[key][i], "ok": ok, "meaning": meaning, "text": line,
                      "note": note, "critical": key in CRITICAL})
    label, text = VERDICT[lang][result["verdict"]]
    sev = result["sevvai"]
    rk = result.get("rahu_ketu") or {"outcome": "none", "bride": "none", "groom": "none"}
    ks = result.get("kala_sarpa") or {"bride": "none", "groom": "none"}
    return {
        "people": [_person("bride", result["bride"], names.get("bride", ""), lang),
                   _person("groom", result["groom"], names.get("groom", ""), lang)],
        "verdict": {"key": result["verdict"], "label": label,
                    "text": text.format(n=result["matched"])},
        "matched": result["matched"], "unknown": result["unknown"],
        "grade": {"key": (g := _grade(result["verdict"], result["matched"])),
                  "label": GRADE[lang][g][0],
                  "proceed": _reason(result, items, lang) if g == "not_acceptable" else GRADE[lang][g][1]},
        "items": items,
        "headline": HEADLINE[lang][result["verdict"]],
        "summary": (_summary(items, NO_DOSHAM[lang], lang) if sev["outcome"] == rk["outcome"] == "none"
                    else _summary(items, SEVVAI[lang][sev["outcome"]], lang,
                                  "" if rk["outcome"] == "balanced_other" else RAHU_KETU[lang][rk["outcome"]])),
        "sevvai": {"outcome": sev["outcome"], "text": SEVVAI[lang][sev["outcome"]],
                   "bride": SEVVAI_PERSON[lang][sev["bride"]], "groom": SEVVAI_PERSON[lang][sev["groom"]],
                   "note": SEVVAI_NOTE[lang], "shown": sev["outcome"] != "none"},
        "rahu_ketu": {"outcome": rk["outcome"], "text": RAHU_KETU[lang][rk["outcome"]],
                      "bride": RAHU_KETU_PERSON[lang][rk["bride"]], "groom": RAHU_KETU_PERSON[lang][rk["groom"]],
                      "note": SEVVAI_NOTE[lang], "shown": rk["outcome"] != "none"},
        "kala_sarpa": {"bride": KALA_SARPA_PERSON[lang][ks["bride"]], "groom": KALA_SARPA_PERSON[lang][ks["groom"]],
                       "any": "present" in (ks["bride"], ks["groom"]), "note": KALA_SARPA_NOTE[lang],
                       "shown": ks["bride"] != "none" or ks["groom"] != "none"},
        "no_dosham": NO_DOSHAM[lang] if (sev["outcome"] == rk["outcome"] == "none"
                                         and ks["bride"] == ks["groom"] == "none") else "",
        "status": STATUS[lang],
    }
