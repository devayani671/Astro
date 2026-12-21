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
        ("rajju", False): "This is the most important check and it does not match. Many families treat this seriously. Talk to your astrologer before going ahead.",
        ("vedha", True): "This is also a key check, and nothing blocks it.",
        ("vedha", False): "This is a key check and it does not match. Many families treat this seriously. Talk to your astrologer before going ahead.",
        ("gana", False): "Temperaments may differ. Some astrologers accept this when the other checks are good. Ask your astrologer.",
        ("mahendra", False): "This is a supporting check. A miss on this alone is not usually treated as a big flaw.",
        ("rasi_adhipati", False): "Enmity between the ruling planets can show a different outlook on life. Read it together with the other checks.",
        ("vasya", False): "This is a supporting check. A miss on this alone is not usually treated as a big flaw.",
        "default": "Ask your astrologer how much weight to give this.",
    },
    "ta": {
        ("rajju", True): "இது மிக முக்கியமான பொருத்தம்; இது சரியாக உள்ளது.",
        ("rajju", False): "இது மிக முக்கியமான பொருத்தம்; இது பொருந்தவில்லை. பல குடும்பங்கள் இதைத் தீவிரமாகக் கருதுகின்றன. முடிவெடுக்கும் முன் உங்கள் ஜோதிடரிடம் பேசுங்கள்.",
        ("vedha", True): "இதுவும் முக்கியப் பொருத்தம்; தடையில்லை.",
        ("vedha", False): "இதுவும் முக்கியப் பொருத்தம்; இது பொருந்தவில்லை. பல குடும்பங்கள் இதைத் தீவிரமாகக் கருதுகின்றன. முடிவெடுக்கும் முன் உங்கள் ஜோதிடரிடம் பேசுங்கள்.",
        ("gana", False): "குணங்களில் வேறுபாடு இருக்கலாம். மற்ற பொருத்தங்கள் நன்றாக இருந்தால் சில ஜோதிடர்கள் இதை ஏற்பர். உங்கள் ஜோதிடரிடம் கேளுங்கள்.",
        ("mahendra", False): "இது துணைப் பொருத்தம். பொதுவாக இது ஒன்று மட்டும் இல்லாததைப் பெரிய குறையாகக் கருதுவதில்லை.",
        ("rasi_adhipati", False): "கிரகங்களின் பகை மனப்போக்கில் வேறுபாட்டைக் காட்டலாம். மற்ற பொருத்தங்களுடன் சேர்த்துப் பார்க்கவும்.",
        ("vasya", False): "இது துணைப் பொருத்தம்; தனியாக இது இல்லாததைப் பெரிதாக எடுப்பதில்லை.",
        "default": "இதற்கு எவ்வளவு முக்கியத்துவம் தருவது என்று உங்கள் ஜோதிடரிடம் கேளுங்கள்.",
    },
}
HEADLINE = {
    "en": {"good": "Yes, this match is advised", "acceptable": "Acceptable, but not the best",
           "needs_review": "No, this match is not advised", "incomplete": "We cannot say yes or no yet"},
    "ta": {"good": "ஆம், இந்தத் திருமணப் பொருத்தம் பரிந்துரைக்கத்தக்கது", "acceptable": "ஏற்கலாம், ஆனால் சிறந்தது அல்ல",
           "needs_review": "இல்லை, இந்தப் பொருத்தம் பரிந்துரைக்கப்படவில்லை", "incomplete": "ஆம் அல்லது இல்லை என்று இன்னும் சொல்ல முடியாது"},
}
GRADE = {
    "en": {"best": ("Best match", "This marriage can proceed."),
           "fair": ("Fair match", "This marriage can proceed."),
           "acceptable": ("Acceptable match", "This marriage can proceed, after your astrologer checks the misses."),
           "not_acceptable": ("Not acceptable", "This marriage should not proceed on these poruthams."),
           "unknown": ("Cannot say yet", "We cannot say whether this marriage can proceed.")},
    "ta": {"best": ("மிகச் சிறந்த பொருத்தம்", "இந்தத் திருமணத்தைத் தொடரலாம்."),
           "fair": ("நடுத்தர நல்ல பொருத்தம்", "இந்தத் திருமணத்தைத் தொடரலாம்."),
           "acceptable": ("ஏற்கத்தக்க பொருத்தம்", "ஜோதிடர் குறைகளைச் சரிபார்த்த பிறகு இந்தத் திருமணத்தைத் தொடரலாம்."),
           "not_acceptable": ("ஏற்கத்தக்கதல்ல", "இந்தப் பொருத்தங்களின்படி இந்தத் திருமணத்தைத் தொடரக்கூடாது."),
           "unknown": ("இன்னும் சொல்ல முடியாது", "இந்தத் திருமணத்தைத் தொடரலாமா என்று இன்னும் சொல்ல முடியாது.")},
}


def _grade(verdict: str, matched: int) -> str:
    if verdict == "incomplete":
        return "unknown"
    if verdict == "needs_review":
        return "not_acceptable"
    if verdict == "acceptable":
        return "acceptable"
    return "best" if matched >= 8 else "fair"


SEVVAI_PERSON = {
    "en": {"present": "Has Sevvai dosham", "reduced": "Has Sevvai dosham, in a weaker form",
           "none": "No Sevvai dosham", "unclear": "Cannot be checked fully"},
    "ta": {"present": "செவ்வாய் தோஷம் உள்ளது", "reduced": "செவ்வாய் தோஷம் உள்ளது; குறைந்த அளவில்",
           "none": "செவ்வாய் தோஷம் இல்லை", "unclear": "முழுமையாகச் சரிபார்க்க முடியவில்லை"},
}
SEVVAI_NOTE = {
    "en": "Dosham can be full or reduced. If a birth time is not exact, this result can change.",
    "ta": "தோஷம் முழுமையாகவோ குறைந்த அளவிலோ இருக்கலாம். பிறந்த நேரம் உறுதியில்லையெனில் இந்த முடிவும் மாறக்கூடும்.",
}
SUMMARY = {
    "en": {"critical_ok": "Rajju and Vedha, the two most important checks, are fine.",
           "critical_bad": "{names} do not match, and these are the two most important checks.",
           "critical_unknown": "Rajju and Vedha, the two most important checks, cannot be checked yet.",
           "others_bad": "{names} do not match.", "others_ok": "All the other checks match.",
           "ask": "Ask your astrologer for the final decision.", "join": " and "},
    "ta": {"critical_ok": "மிக முக்கியமான இரு பொருத்தங்களான ரஜ்ஜுவும் வேதையும் சரியாக உள்ளன.",
           "critical_bad": "{names} பொருந்தவில்லை; இவை மிக முக்கியமான இரு பொருத்தங்கள்.",
           "critical_unknown": "மிக முக்கியமான ரஜ்ஜு, வேதையை இன்னும் சோதிக்க முடியவில்லை.",
           "others_bad": "{names} பொருந்தவில்லை.", "others_ok": "மற்ற எல்லாப் பொருத்தங்களும் பொருந்துகின்றன.",
           "ask": "இறுதி முடிவுக்கு உங்கள் ஜோதிடரிடம் ஆலோசிக்கவும்.", "join": ", "},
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
        "good": ("Advised: good match", "{n} of 10 Poruthams match, and the two most important ones, Rajju and Vedha, are fine."),
        "acceptable": ("Acceptable: can go ahead, but check the misses", "{n} of 10 Poruthams match, and Rajju and Vedha are fine. Many families accept this. Ask your astrologer about the ones that do not match."),
        "needs_review": ("Not advised on these poruthams", "{n} of 10 Poruthams match. Either too few match, or one of the two most important ones (Rajju or Vedha) does not. On these poruthams alone, we do not advise this marriage. Do not decide on this result alone; ask your astrologer."),
        "incomplete": ("Cannot say yet", "{n} of 10 Poruthams match so far. The rest cannot be checked because one birth time is not exact enough to know the Moon's star or sign. Enter the exact birth time to finish."),
    },
    "ta": {
        "good": ("பரிந்துரைக்கலாம்: நல்ல பொருத்தம்", "10 பொருத்தங்களில் {n} பொருந்துகின்றன; மிக முக்கியமான இரண்டும் (ரஜ்ஜு, வேதை) சரியாக உள்ளன."),
        "acceptable": ("ஏற்கலாம்: குறைகளைச் சரிபார்க்கவும்", "10 பொருத்தங்களில் {n} பொருந்துகின்றன; ரஜ்ஜு, வேதை சரியாக உள்ளன. பல குடும்பங்கள் இதை ஏற்கின்றன. பொருந்தாதவை பற்றி உங்கள் ஜோதிடரிடம் கேளுங்கள்."),
        "needs_review": ("இந்தப் பொருத்தங்களின்படி பரிந்துரைக்கப்படவில்லை", "10 பொருத்தங்களில் {n} பொருந்துகின்றன. போதுமான அளவு பொருந்தவில்லை, அல்லது மிக முக்கியமான இரண்டில் (ரஜ்ஜு, வேதை) ஒன்று பொருந்தவில்லை. இந்தப் பொருத்தங்களின்படி இந்தத் திருமணத்தைப் பரிந்துரைக்க முடியாது. இதை மட்டும் வைத்துத் தீர்மானிக்காமல் உங்கள் ஜோதிடரிடம் கேளுங்கள்."),
        "incomplete": ("இன்னும் சொல்ல முடியாது", "இதுவரை 10 பொருத்தங்களில் {n} பொருந்துகின்றன. மற்றவற்றைச் சோதிக்க முடியவில்லை; ஏனெனில் ஒரு பிறந்த நேரம் சந்திரனின் நட்சத்திரம் அல்லது ராசியை அறியுமளவுக்குச் சரியாக இல்லை. சரியான நேரத்தை உள்ளிட்டால் முடிக்கலாம்."),
    },
}

SEVVAI = {
    "en": {
        "none": "Neither chart has Sevvai dosham.",
        "balanced": "Both charts have Sevvai dosham (full or reduced). Tradition says the two balance each other.",
        "bride_only": "Only the bride's chart has Sevvai dosham. Tradition treats this as a real concern in marriage matching. Please talk to your astrologer.",
        "groom_only": "Only the groom's chart has Sevvai dosham. Tradition treats this as a real concern in marriage matching. Please talk to your astrologer.",
        "mild": "Sevvai dosham appears only in a weaker form, so it is a small concern.",
        "unclear": "Cannot say yet: one birth time is not exact enough to check Sevvai dosham fully.",
    },
    "ta": {
        "none": "இரு ஜாதகங்களிலும் செவ்வாய் தோஷம் இல்லை.",
        "balanced": "இரு ஜாதகங்களிலும் செவ்வாய் தோஷம் உள்ளது (முழுமையாகவோ குறைந்தோ). மரபுப்படி இரண்டும் ஒன்றையொன்று சமன் செய்கின்றன.",
        "bride_only": "மணமகள் ஜாதகத்தில் மட்டும் செவ்வாய் தோஷம் உள்ளது. திருமணப் பொருத்தத்தில் மரபு இதை உண்மையான கவலையாகக் கருதுகிறது. ஜோதிடரிடம் பேசுங்கள்.",
        "groom_only": "மணமகன் ஜாதகத்தில் மட்டும் செவ்வாய் தோஷம் உள்ளது. திருமணப் பொருத்தத்தில் மரபு இதை உண்மையான கவலையாகக் கருதுகிறது. ஜோதிடரிடம் பேசுங்கள்.",
        "mild": "செவ்வாய் தோஷம் குறைந்த வடிவில் மட்டுமே உள்ளது; எனவே இது சிறிய கவலையே.",
        "unclear": "இன்னும் சொல்ல முடியாது: ஒரு பிறந்த நேரம் சரியாக இல்லாததால் செவ்வாய் தோஷத்தை முழுமையாகச் சோதிக்க முடியவில்லை.",
    },
}
STATUS = {
    "en": "These are the commonly taught rules of the Tamil method. Schools differ on some of them, and no astrologer has approved them yet. Use this as guidance, not as a final decision.",
    "ta": "இவை தமிழ் முறையில் பொதுவாகக் கற்பிக்கப்படும் விதிகள். சிலவற்றில் பள்ளிகளுக்கிடையே வேறுபாடு உண்டு; எந்த ஜோதிடரும் இன்னும் ஒப்புதல் அளிக்கவில்லை. இதை வழிகாட்டுதலாகக் கொள்ளுங்கள், இறுதி முடிவாக அல்ல.",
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


def _summary(items: list, sevvai_text: str, lang: str) -> str:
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
    others = [i["short"] for i in items if i["ok"] is False and not i["critical"]]
    listed = (", ".join(others[:-1]) + t["join"] + others[-1]) if len(others) > 1 and lang == "en" else ", ".join(others)
    parts.append(t["others_bad"].format(names=listed) if others else t["others_ok"])
    parts += [sevvai_text, t["ask"]]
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
    return {
        "people": [_person("bride", result["bride"], names.get("bride", ""), lang),
                   _person("groom", result["groom"], names.get("groom", ""), lang)],
        "verdict": {"key": result["verdict"], "label": label,
                    "text": text.format(n=result["matched"])},
        "matched": result["matched"], "unknown": result["unknown"],
        "grade": {"key": (g := _grade(result["verdict"], result["matched"])),
                  "label": GRADE[lang][g][0], "proceed": GRADE[lang][g][1]},
        "items": items,
        "headline": HEADLINE[lang][result["verdict"]],
        "summary": _summary(items, SEVVAI[lang][sev["outcome"]], lang),
        "sevvai": {"outcome": sev["outcome"], "text": SEVVAI[lang][sev["outcome"]],
                   "bride": SEVVAI_PERSON[lang][sev["bride"]], "groom": SEVVAI_PERSON[lang][sev["groom"]],
                   "note": SEVVAI_NOTE[lang]},
        "status": STATUS[lang],
    }
