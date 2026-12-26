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
        ("rajju", True): "பொருத்தங்களிலேயே மிக முக்கியமானது இதுதான் — நல்ல செய்தி, இது உங்கள் இருவருக்கும் சரியாகப் பொருந்துகிறது.",
        ("rajju", False): "பொருத்தங்களிலேயே மிக முக்கியமானது இதுதான்; ஆனால் இது பொருந்தவில்லை. பெரும்பாலான குடும்பங்கள் ரஜ்ஜுவை மிகத் தீவிரமாகப் பார்ப்பார்கள். முடிவெடுக்கும் முன் உங்கள் குடும்ப ஜோதிடரிடம் ஒருமுறை கலந்து பேசுங்கள்.",
        ("vedha", True): "இதுவும் முக்கியமான பொருத்தம் — இதில் உங்கள் இருவருக்கும் எந்தத் தடையும் இல்லை.",
        ("vedha", False): "இதுவும் முக்கியமான பொருத்தம்; ஆனால் இது பொருந்தவில்லை. பல குடும்பங்கள் வேதையைத் தீவிரமாகப் பார்ப்பார்கள். முடிவெடுக்கும் முன் உங்கள் குடும்ப ஜோதிடரிடம் கலந்து பேசுங்கள்.",
        ("gana", False): "இருவரின் குணங்களிலும் கொஞ்சம் வேறுபாடு இருக்கலாம். மற்ற பொருத்தங்கள் நன்றாக இருந்தால் பல ஜோதிடர்கள் இதைப் பெரிதாக எடுக்க மாட்டார்கள். உங்கள் ஜோதிடரிடம் கேட்டுக்கொள்ளுங்கள்.",
        ("mahendra", False): "இது ஒரு துணைப் பொருத்தம்தான். இது ஒன்று மட்டும் இல்லை என்பதற்காகக் கவலைப்பட வேண்டாம்; பொதுவாக இதைப் பெரிய குறையாகப் பார்ப்பதில்லை.",
        ("rasi_adhipati", False): "இரு ராசி அதிபதிகளும் பகை என்பதால், சில விஷயங்களில் இருவரின் எண்ணங்களும் வேறுபடலாம். மற்ற பொருத்தங்களுடன் சேர்த்தே இதைப் பாருங்கள்.",
        ("vasya", False): "இது ஒரு துணைப் பொருத்தம்தான்; இது மட்டும் இல்லாததைப் பெரிதாக எடுக்க வேண்டியதில்லை.",
        "default": "இதற்கு எவ்வளவு முக்கியத்துவம் கொடுக்கலாம் என்று உங்கள் ஜோதிடரிடம் கேட்டுக்கொள்ளுங்கள்.",
    },
}
HEADLINE = {
    "en": {"good": "Yes, this match is advised", "acceptable": "Acceptable, but not the best",
           "needs_review": "No, this match is not advised", "incomplete": "We cannot say yes or no yet"},
    "ta": {"good": "ஆம், உங்கள் ஜோடி நன்றாகப் பொருந்துகிறது!", "acceptable": "பொருந்துகிறது, ஆனால் சில குறைகள் உண்டு",
           "needs_review": "இல்லை, இந்தப் பொருத்தம் சரியாக அமையவில்லை", "incomplete": "இப்போதைக்கு ஆம், இல்லை என்று சொல்ல முடியவில்லை"},
}
GRADE = {
    "en": {"best": ("Best match", "This marriage can proceed."),
           "fair": ("Fair match", "This marriage can proceed."),
           "acceptable": ("Acceptable match", "This marriage can proceed, after your astrologer checks the misses."),
           "not_acceptable": ("Not acceptable", "This marriage should not proceed on these poruthams."),
           "unknown": ("Cannot say yet", "We cannot say whether this marriage can proceed.")},
    "ta": {"best": ("மிகச் சிறந்த பொருத்தம்", "தாராளமாக இந்தத் திருமணத்தைப் பேசி முடிக்கலாம்."),
           "fair": ("நல்ல பொருத்தம்", "இந்தத் திருமணத்தைப் பேசி முடிக்கலாம்."),
           "acceptable": ("ஏற்கக்கூடிய பொருத்தம்", "பொருந்தாதவற்றை ஜோதிடரிடம் ஒருமுறை காட்டிவிட்டு, இந்தத் திருமணத்தைப் பேசலாம்."),
           "not_acceptable": ("பொருத்தம் இல்லை", "இந்தப் பொருத்தங்களின்படி, இந்தத் திருமணத்தைத் தொடர வேண்டாம் என்றே சொல்ல வேண்டியிருக்கிறது."),
           "unknown": ("இப்போது சொல்ல முடியாது", "இந்தத் திருமணத்தைத் தொடரலாமா என்று இப்போதைக்குச் சொல்ல முடியவில்லை.")},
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
    "ta": {"present": "செவ்வாய் தோஷம் இருக்கிறது", "reduced": "செவ்வாய் தோஷம் இருக்கிறது, ஆனால் வீரியம் குறைவு",
           "none": "செவ்வாய் தோஷம் இல்லை", "unclear": "முழுமையாகப் பார்க்க முடியவில்லை"},
}
SEVVAI_NOTE = {
    "en": "Dosham can be full or reduced. If a birth time is not exact, this result can change.",
    "ta": "தோஷம் முழு வீரியத்துடனோ, குறைந்த வீரியத்துடனோ இருக்கலாம். பிறந்த நேரம் உறுதியாகத் தெரியாவிட்டால் இந்த முடிவும் மாறலாம்.",
}
SUMMARY = {
    "en": {"critical_ok": "Rajju and Vedha, the two most important checks, are fine.",
           "critical_bad": "{names} do not match, and these are the two most important checks.",
           "critical_unknown": "Rajju and Vedha, the two most important checks, cannot be checked yet.",
           "others_bad": "{names} do not match.", "others_ok": "All the other checks match.",
           "ask": "Ask your astrologer for the final decision.", "join": " and "},
    "ta": {"critical_ok": "மிக முக்கியமான ரஜ்ஜுவும் வேதையும் உங்கள் இருவருக்கும் நன்றாகப் பொருந்துகின்றன.",
           "critical_bad": "மிக முக்கியமான பொருத்தமான {names} பொருந்தவில்லை.",
           "critical_unknown": "மிக முக்கியமான ரஜ்ஜு, வேதையை இப்போதைக்குப் பார்க்க முடியவில்லை.",
           "others_bad": "{names} பொருந்தவில்லை.", "others_ok": "மற்ற எல்லாப் பொருத்தங்களும் பொருந்துகின்றன.",
           "ask": "இறுதி முடிவை எடுக்கும் முன் உங்கள் குடும்ப ஜோதிடரிடமும் ஒருமுறை கலந்து பேசுங்கள்.", "join": ", "},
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
                 "மணமகள் நட்சத்திரத்தின் யோனி {bride}, மணமகனுடையது {groom} — மரபுப்படி இவை ஒன்றுக்கொன்று பகை."),
        "rasi": ("இரு குடும்பங்களும் ஒத்துப்போகுமா, வம்சம் தழைக்குமா என்பது.",
                 "மணமகள் ராசியிலிருந்து மணமகன் ராசி வரை எண்ணினால் {count}; இது நல்ல வரம்பில் (7 முதல் 12, 8 தவிர) உள்ளது.",
                 "மணமகள் ராசியிலிருந்து மணமகன் ராசி வரை எண்ணினால் {count}; இது நல்ல வரம்புக்கு (7 முதல் 12, 8 தவிர) வெளியே உள்ளது."),
        "rasi_adhipati": ("இருவரின் ராசி அதிபதிகளும் நண்பர்களா என்பது.",
                          "ராசி அதிபதிகள் {bride}, {groom} — ஒரே கிரகம், அல்லது ஒருவருக்கொருவர் பகை இல்லை.",
                          "ராசி அதிபதிகள் {bride}, {groom} — இவர்கள் ஒருவருக்கொருவர் பகை."),
        "vasya": ("இருவருக்கும் இடையே ஈர்ப்பும் அன்பும் இருக்குமா என்பது.",
                  "{bride}, {groom} — ஒரு ராசி மற்றதை வசப்படுத்தும்; ஈர்ப்பு நன்றாக இருக்கும்.",
                  "{bride}, {groom} — இந்த இரு ராசிகளுக்கும் இடையே வசியம் இல்லை."),
        "rajju": ("பொருத்தங்களிலேயே மிக முக்கியமானது: திருமண வாழ்க்கை நீண்டு நிலைக்குமா என்பதைப் பார்ப்பது.",
                  "மணமகள் நட்சத்திரம் {bride} ரஜ்ஜு, மணமகன் நட்சத்திரம் {groom} ரஜ்ஜு — இரண்டும் வேறு வேறு. இது நல்லது.",
                  "இருவரின் நட்சத்திரங்களும் ஒரே {bride} ரஜ்ஜுவில் இருக்கின்றன. மரபுப்படி இதை மிகவும் கவனமாகப் பார்க்க வேண்டும்."),
        "vedha": ("இருவரின் நட்சத்திரங்களும் ஒன்றையொன்று பாதிக்கும் ஜோடியா என்பது.",
                  "உங்கள் இருவரின் நட்சத்திரங்களும் ஒன்றையொன்று பாதிக்கும் ஜோடி அல்ல.",
                  "உங்கள் இருவரின் நட்சத்திரங்களும் ஒன்றையொன்று பாதிக்கும் (வேதை) ஜோடி. மரபுப்படி இதை மிகவும் கவனமாகப் பார்க்க வேண்டும்."),
        "unknown": "இப்போதைக்குப் பார்க்க முடியவில்லை: ஒருவரின் பிறந்த நேரம் தெளிவாக இல்லாததால், அவரது {what} உறுதியாகத் தெரியவில்லை. சரியான நேரத்தைக் கொடுத்தால் பார்த்துவிடலாம்.",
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
        "good": ("நல்ல பொருத்தம் — தாராளமாகப் பேசலாம்", "10 பொருத்தங்களில் {n} உங்கள் இருவருக்கும் பொருந்துகின்றன. மிக முக்கியமான ரஜ்ஜுவும் வேதையும் சரியாக இருக்கின்றன."),
        "acceptable": ("ஏற்கலாம் — சில குறைகளைப் பாருங்கள்", "10 பொருத்தங்களில் {n} உங்கள் இருவருக்கும் பொருந்துகின்றன; ரஜ்ஜுவும் வேதையும் சரியாக இருக்கின்றன. பல குடும்பங்கள் இப்படிப்பட்ட பொருத்தத்தை ஏற்றுக்கொள்வார்கள். பொருந்தாதவற்றைப் பற்றி உங்கள் ஜோதிடரிடம் ஒருமுறை கேட்டுக்கொள்ளுங்கள்."),
        "needs_review": ("இந்தப் பொருத்தங்களின்படி சரியாக அமையவில்லை", "10 பொருத்தங்களில் {n} மட்டுமே பொருந்துகின்றன. போதுமான பொருத்தங்கள் இல்லை, அல்லது மிக முக்கியமான ரஜ்ஜு, வேதையில் ஒன்று பொருந்தவில்லை. நேர்மையாகச் சொன்னால், இந்தப் பொருத்தங்களின்படி இந்தத் திருமணத்தைப் பரிந்துரைக்க முடியாது. இருந்தாலும் இதை மட்டும் வைத்து முடிவெடுக்காமல், உங்கள் ஜோதிடரிடம் முழு ஜாதகத்தையும் காட்டிக் கேளுங்கள்."),
        "incomplete": ("இப்போது சொல்ல முடியாது", "இதுவரை பார்த்ததில் 10 பொருத்தங்களில் {n} பொருந்துகின்றன. மீதியைப் பார்க்க முடியவில்லை — ஒருவரின் பிறந்த நேரம் அவரது நட்சத்திரத்தையோ ராசியையோ உறுதியாகச் சொல்லுமளவுக்குத் துல்லியமாக இல்லை. சரியான நேரத்தைக் கொடுத்தால் முழுமையாகப் பார்த்துவிடலாம்."),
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
        "balanced": "இருவர் ஜாதகத்திலும் செவ்வாய் தோஷம் இருக்கிறது. நல்ல செய்தி — மரபுப்படி தோஷத்துக்குத் தோஷம் சமமாகி, ஒன்றையொன்று சரிசெய்துவிடும்.",
        "bride_only": "மணமகள் ஜாதகத்தில் மட்டும் செவ்வாய் தோஷம் இருக்கிறது. திருமணப் பொருத்தத்தில் மரபு இதை முக்கியமான குறையாகப் பார்க்கிறது. உங்கள் ஜோதிடரிடம் கலந்து பேசுங்கள்.",
        "groom_only": "மணமகன் ஜாதகத்தில் மட்டும் செவ்வாய் தோஷம் இருக்கிறது. திருமணப் பொருத்தத்தில் மரபு இதை முக்கியமான குறையாகப் பார்க்கிறது. உங்கள் ஜோதிடரிடம் கலந்து பேசுங்கள்.",
        "mild": "செவ்வாய் தோஷம் இருந்தாலும் அதன் வீரியம் குறைவு; அதனால் பெரிதாகக் கவலைப்பட வேண்டாம்.",
        "unclear": "இப்போதைக்குச் சொல்ல முடியவில்லை: ஒருவரின் பிறந்த நேரம் துல்லியமாக இல்லாததால், செவ்வாய் தோஷத்தை முழுமையாகப் பார்க்க முடியவில்லை.",
    },
}
STATUS = {
    "en": "These are the commonly taught rules of the Tamil method. Schools differ on some of them. Use this as guidance, and ask your astrologer for the final decision.",
    "ta": "இவை தமிழ் முறையில் பொதுவாகப் பின்பற்றப்படும் பொருத்த விதிகள். சில விதிகள் ஊருக்கு ஊர், ஜோதிடருக்கு ஜோதிடர் சற்று மாறும். இதை ஒரு வழிகாட்டியாக எடுத்துக்கொள்ளுங்கள்; இறுதி முடிவை உங்கள் குடும்ப ஜோதிடரிடம் கேட்டு எடுங்கள்.",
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
