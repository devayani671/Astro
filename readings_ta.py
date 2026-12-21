"""Tamil wording for the plain-language readings and the chart helper.

Same rules and same facts as readings.py: the chart decides WHICH sentences
appear, and every sentence is fixed text. The Tamil is a first draft written
without a native reviewer. It must be read by a Tamil speaker, ideally the
astrologer, before real users see it.

Planet and sign names are never bent with grammar endings (no "-இல்" added to
a name), so sentences are built as "name: fact" or put the name before a fixed
word. This keeps the text correct without a Tamil grammar engine.
"""

import re
import rulebook
from datetime import datetime

import readings as en
import readings_rules
from engine.constants import DASHA_YEARS, NAKSHATRAS, NAKSHATRAS_TA, PLANETS_TA, SIGNS, SIGNS_TA

SIGN = dict(zip(SIGNS, SIGNS_TA))
STAR = dict(zip(NAKSHATRAS, NAKSHATRAS_TA))
PLANET = {k: v for k, v in PLANETS_TA.items() if k != "Lagna"}
# The form of a planet's name used in front of "தசை" (period).
STEM = {"Sun": "சூரிய", "Moon": "சந்திர", "Mars": "செவ்வாய்", "Mercury": "புத",
        "Jupiter": "குரு", "Venus": "சுக்கிர", "Saturn": "சனி", "Rahu": "ராகு",
        "Ketu": "கேது"}
MONTHS = ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை",
          "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"]


def day(iso: str) -> str:
    return f"{iso[8:10]} {MONTHS[int(iso[5:7]) - 1]} {iso[:4]}"


def houses_of(ns: list[int]) -> str:
    return ", ".join(f"{n}-ஆம்" for n in ns) + (" வீட்டை" if len(ns) == 1 else " வீடுகளை")


def planets_of(items: list[str]) -> str:
    return ", ".join(PLANET[p] for p in items)


LAGNA = {
    "Aries": "துணிவும் நேரடித்தன்மையும் உடையவர்கள்; முன்னின்று தொடங்க விரும்புவார்கள்.",
    "Taurus": "நிதானமும் பொறுமையும் நடைமுறைச் சிந்தனையும் உடையவர்கள்; வசதி, விசுவாசம், பாதுகாப்பை மதிப்பார்கள்.",
    "Gemini": "ஆர்வமும் பேச்சுத் திறனும் மாறிக்கொள்ளும் தன்மையும் உடையவர்கள்; விரைவாகக் கற்பார்கள்.",
    "Cancer": "அக்கறையும் மென்மையும் காக்கும் குணமும் உடையவர்கள்; வீடும் குடும்பமும் மிக முக்கியம்.",
    "Leo": "தன்னம்பிக்கையும் அன்பும் தன்மானமும் உடையவர்கள்; மரியாதையை விரும்பி தாராளமாகக் கொடுப்பார்கள்.",
    "Virgo": "கவனமும் ஆராயும் திறனும் உதவும் குணமும் உடையவர்கள்; நுட்பங்களைக் கவனிப்பார்கள்.",
    "Libra": "நடுநிலை, மென்மை, பழகும் தன்மை உடையவர்கள்; பிறருடன் சமநிலையையும் இணக்கத்தையும் நாடுவார்கள்.",
    "Scorpio": "தீவிரமும் உறுதியும் மறைவான இயல்பும் உடையவர்கள்; ஆழமாக உணர்வார்கள், எளிதில் விட மாட்டார்கள்.",
    "Sagittarius": "நம்பிக்கையும் நேர்மையும் சுதந்திர விருப்பமும் உடையவர்கள்; கற்றல், பயணத்தில் ஈடுபாடு உண்டு.",
    "Capricorn": "ஒழுக்கமும் பொறுப்பும் பொறுமையும் உடையவர்கள்; மெதுவாக, ஆனால் உறுதியாகக் கட்டி எழுப்புவார்கள்.",
    "Aquarius": "சுதந்திரமும் சிந்தனையும் தனித்தன்மையும் உடையவர்கள்; கருத்துகள், நியாயத்தில் அக்கறை கொள்வார்கள்.",
    "Pisces": "மென்மையும் கற்பனையும் இரக்கமும் உடையவர்கள்; மனநிலைகளை உணர்வார்கள், அமைதியான நேரம் தேவைப்படும்.",
}

MOON = {
    "Aries": "விரைவாக எதிர்வினை ஆற்றும், உற்சாகமான, சுறுசுறுப்பான மனம்",
    "Taurus": "அமைதியான, நிலையான, வசதியை விரும்பும் மனம்",
    "Gemini": "அமைதியற்ற, ஆர்வமுள்ள, அதிகம் பேசும் மனம்",
    "Cancer": "மென்மையான, அக்கறையுள்ள, வீட்டின் மீது பற்றுள்ள மனம்",
    "Leo": "தன்மானமுள்ள, அன்பான, பாராட்டை விரும்பும் மனம்",
    "Virgo": "சிந்தனையுள்ள, கவனமான, சிறு விஷயங்களுக்கும் கவலைப்படும் மனம்",
    "Libra": "அமைதியான, நியாயமான, கூட்டத்தில் மகிழும் மனம்",
    "Scorpio": "ஆழமான, தீவிரமான, மன்னிக்கவும் மறக்கவும் தாமதிக்கும் மனம்",
    "Sagittarius": "நம்பிக்கையான, மகிழ்ச்சியான, புதியன காண விரும்பும் மனம்",
    "Capricorn": "தீவிரமான, அமைதியான, இலக்கு நோக்கிய மனம்",
    "Aquarius": "பற்றற்ற, நட்பான, சுதந்திரமாகச் சிந்திக்கும் மனம்",
    "Pisces": "உணர்வுமிக்க, கனவு காணும், இரக்கமுள்ள மனம்",
}

PLANETS = {
    "Sun": "தன்னம்பிக்கை, அதிகாரம், உயிர்ச்சக்தி",
    "Moon": "மனம், உணர்வுகள், வீட்டு அமைதி",
    "Mars": "ஆற்றல், துணிவு, முயற்சி",
    "Mercury": "சிந்தனை, பேச்சு, கல்வி, வணிகம்",
    "Jupiter": "ஞானம், வளர்ச்சி, நல்வாய்ப்பு",
    "Venus": "உறவுகள், வசதி, கலைகள்",
    "Saturn": "ஒழுக்கம், உழைப்பு, பொறுமை",
    "Rahu": "லட்சியம், வழக்கத்துக்கு மாறிய பாதைகள், அமைதியின்மை",
    "Ketu": "பற்றின்மை, உள்நோக்கித் தேடல், விட்டுவிடுதல்",
}

HOUSES = {
    1: "நீங்கள், உடல், ஆளுமை",
    2: "குடும்பம், பேச்சு, சேமிப்பு",
    3: "துணிவு, முயற்சி, திறமை, சகோதரர்",
    4: "வீடு, தாய், சொத்து, மன அமைதி",
    5: "கல்வி, படைப்பாற்றல், குழந்தைகள்",
    6: "அன்றாட வேலை, உடல்நலப் பழக்கங்கள், கடன், போட்டி",
    7: "திருமணம், நெருங்கிய கூட்டுறவு",
    8: "திடீர் மாற்றங்கள், மறைந்தவை, ஆராய்ச்சி",
    9: "அதிர்ஷ்டம், ஆசிரியர், தந்தை, உயர்கல்வி",
    10: "தொழில், அந்தஸ்து, பொது வாழ்க்கை",
    11: "லாபம், நண்பர்கள், நீண்டகால இலக்குகள்",
    12: "செலவு, வெளிநாடு, ஓய்வு, விட்டுவிடுதல்",
}

DASHA = {
    "Ketu": "பற்றின்மையும் உள்நோக்கித் திரும்புதலும். பழையன விலகும்; ஆன்மிக, தனிப்பட்ட ஆர்வங்கள் வளரும்.",
    "Venus": "உறவுகள், வசதி, பணம், கலைகள். பலருக்கு மகிழ்ச்சியும் குடும்பத்தின் மீது கவனமும் கூடும்.",
    "Sun": "தொழில், அங்கீகாரம், தன்னம்பிக்கை. பொறுப்புகளும் அதிகாரத் தொடர்புகளும் முன்வரும்.",
    "Moon": "உணர்வுகள், வீடு, குடும்பம். மனம் அதிக உணர்வுடன் இருக்கும்; பிறரைக் கவனித்தல் ஒரு முக்கிய அம்சம்.",
    "Mars": "ஆற்றல், செயல், லட்சியம். முயற்சிக்கும் துணிவுக்கும் உரிய காலம்; கோபம், அவசரம் குறித்துக் கவனம் தேவை.",
    "Rahu": "லட்சியமும் மாற்றமும். புதிய அல்லது வழக்கத்துக்கு மாறிய பாதைகள், பயணம், பெரிய இலக்குகள் வரலாம்; கூடவே அமைதியின்மையும்.",
    "Jupiter": "கல்வி, வளர்ச்சி, நல்ல ஆலோசனை. கல்வி, கற்பித்தல், குடும்பம், விவேகமான முடிவுகளுக்கு ஆதரவான காலம்.",
    "Saturn": "கடின உழைப்பும் பொறுப்பும். முன்னேற்றம் மெதுவாக, ஆனால் நிலையாக இருக்கும்; பொறுமையும் ஒழுக்கமும் பலன் தரும்.",
    "Mercury": "படிப்பு, தொடர்பு, வணிகம். திறன்கள் கற்க, எழுத, வணிகம் செய்ய, தொடர்புகள் உருவாக்க நல்ல காலம்.",
}

DIGNITY = {
    "exalted": "உச்சம் பெற்றுள்ளது; இதன் பலன்கள் எளிதாக வரும்",
    "moolatrikona": "மூலத்திரிகோணத்தில் மிக வலுவாக உள்ளது; இதன் பலன்கள் நம்பகமாக இருக்கும்",
    "own": "ஆட்சி பெற்றுள்ளது (சொந்த வீடு); வசதியாகவும் நிலையாகவும் இருக்கும்",
    "debilitated": "நீசம் பெற்றுள்ளது; இதன் பலன்களுக்கு கூடுதல் முயற்சி தேவைப்படலாம்",
}
DIGNITY_SHORT = {"exalted": "உச்சம்", "moolatrikona": "மூலத்திரிகோணம்", "own": "ஆட்சி",
                 "debilitated": "நீசம்"}
STRENGTH = {"exalted": "உச்சத்தில் உள்ளது (மிக வலுவான நிலை)",
            "moolatrikona": "மிக வலுவான நிலையில் உள்ளது",
            "own": "சொந்த வீட்டில் (ஆட்சி) உள்ளது",
            "debilitated": "பலவீனமான நிலையில் (நீசம்) உள்ளது"}

CAPTIONS = {
    "charts": "இவை நீங்கள் பிறந்த நேரத்து வானத்தின் படம். ஒவ்வொரு கட்டமும் ஒரு ராசி; சுருக்கப் பெயர்கள் கிரகங்கள். இடப்பக்கம் ராசிக் கட்டம், வலப்பக்கம் நவாம்சம் (திருமணம், உள் வலிமைக்குப் பார்க்கப்படுவது).",
    "planets": "நீங்கள் பிறந்தபோது ஒவ்வொரு கிரகமும் இருந்த இடம்: ராசி, சரியான பாகை, நட்சத்திரம், வீடு. வீடு, அந்தக் கிரகம் வாழ்க்கையின் எந்தப் பகுதியைத் தொடுகிறது என்பதைக் காட்டும்.",
    "dasha": "தசை என்பது ஒரு கிரகம் ஆளும் நீண்ட வாழ்க்கைக் காலம்; ஒவ்வொன்றிலும் சிறு புக்திகள் உண்டு. அந்தக் கிரகத்தின் இயல்புகளை அந்த ஆண்டுகளில் மரபு படிக்கிறது.",
}

# (English key used by the question matcher, Tamil term, meaning)
GLOSSARY = [
    ("Kundli", "ஜாதகம்", "நீங்கள் பிறந்த நேரத்திலும் இடத்திலும் சூரியன், சந்திரன், கிரகங்கள் இருந்த இடங்களின் வரைபடம்."),
    ("Lagna", "லக்னம்", "நீங்கள் பிறந்தபோது கிழக்கு அடிவானத்தில் உதித்த ராசி. ஜாதகம் இதிலிருந்தே தொடங்குகிறது; 12 வீடுகளும் இதனால் அமைகின்றன."),
    ("Rasi", "ராசி", "இராசி மண்டலத்தின் ஒரு பிரிவு. தமிழ் மரபில் உங்கள் சந்திரன் இருக்கும் ராசியே உங்கள் ராசி."),
    ("Nakshatra", "நட்சத்திரம்", "27 நட்சத்திரங்களில் ஒன்று; பிறக்கும்போது சந்திரன் இருந்த இடத்தால் தீர்மானிக்கப்படும். ஒவ்வொன்றிலும் 4 பாதங்கள் உண்டு."),
    ("House", "வீடு (பாவம்)", "வாழ்க்கையின் 12 பகுதிகளில் ஒன்று (தொழில், குடும்பம், திருமணம் போல). ஒவ்வொரு வீடும் ஜாதகத்தின் ஒரு ராசி."),
    ("Navamsa (D9)", "நவாம்சம் (D9)", "ஒவ்வொரு ராசியையும் 9 ஆகப் பிரித்து உருவாக்கும் இரண்டாவது கட்டம். திருமணத்துக்கும் கிரகத்தின் உண்மையான வலிமையைப் பார்க்கவும் மரபு இதைப் பயன்படுத்துகிறது."),
    ("Dasamsa (D10)", "தசாம்சம் (D10)", "ஒவ்வொரு ராசியையும் 10 ஆகப் பிரித்து உருவாக்கும் மூன்றாவது கட்டம்; தொழிலுக்குப் பயன்படும்."),
    ("Dasha", "தசை", "உங்கள் வாழ்க்கையில் ஒரு கிரகத்தின் காலம். இங்கு பயன்படுத்தும் விம்சோத்தரி முறை, பிறந்த நட்சத்திரத்திலிருந்து தொடங்குகிறது."),
    ("Antardasha", "புக்தி (அந்தர்தசை)", "தசைக்குள் வரும் சிறிய உட்காலம்; அதுவும் ஒரு கிரகத்தால் ஆளப்படும்."),
    ("Retrograde", "வக்ரம்", "பூமியிலிருந்து பார்க்கும்போது பின்னோக்கிச் செல்வது போலத் தோன்றும் கிரகம். இதன் பலன்கள் உள்ளார்ந்து உணரப்படும் என்று மரபு கூறுகிறது."),
    ("Exalted / own sign", "உச்சம் / ஆட்சி", "ஒரு கிரகம் வலிமையாக அல்லது வசதியாகக் கருதப்படும் நிலைகள். பலவீனமான நிலை நீசம் எனப்படும்."),
    ("Rahu and Ketu", "ராகு, கேது", "சந்திரனின் பாதை சூரியனின் பாதையைக் கடக்கும் இரு புள்ளிகள். இவை பௌதிகக் கோள்கள் அல்ல; ஆனால் மரபு இவற்றைக் கிரகங்களாகவே கருதுகிறது."),
]

AREA_TITLES = {
    "career": ("தொழில்", "Career and work"),
    "money": ("பணம், சேமிப்பு", "Money and savings"),
    "relationships": ("திருமணம், உறவுகள்", "Marriage and relationships"),
    "home": ("இல்லம், குடும்பம்", "Home and family"),
    "learning": ("கல்வி, குழந்தைகள்", "Education and children"),
}
SHORT_AREA = {"career": "தொழில்", "money": "பணம்", "relationships": "திருமணம்",
              "home": "இல்லம்", "learning": "கல்வி"}
LABELS = {"strong": "சாதகம்", "mixed": "கலவை", "patience": "கடினம்"}
LABEL_TEXT = {
    "strong": "உங்கள் ஜாதகம் இந்தத் துறைக்கு நன்கு ஆதரவு தருகிறது. பெரும்பாலான அடையாளங்கள் உங்களுக்குச் சாதகமாக உள்ளன.",
    "mixed": "இந்தத் துறையில் உங்கள் ஜாதகம் கலவையாக உள்ளது: சில அடையாளங்கள் உதவுகின்றன, சில எதிராக உள்ளன.",
    "patience": "இந்தத் துறையில் உங்கள் ஜாதகம் சாதகமாக இல்லை. உங்களுக்கு உதவுவதை விட எதிரான அடையாளங்கள் அதிகம்; எனவே கூடுதல் முயற்சியும் தாமதமும் இருக்கலாம். இது உங்கள் ஜாதகம் காட்டும் போக்கு, மாறாத முடிவு அல்ல.",
}
RULES_NOTE = ("இது எப்படிக் கணிக்கப்பட்டது: வீட்டு அதிபதியின் வலிமை, அது அமர்ந்த வீடு, அந்த "
              "வீட்டிலுள்ள கிரகங்கள், குருவின் பார்வை, நடப்பு காலம். இந்த விதிகளை ஜோதிடர் "
              "இன்னும் சரிபார்க்கவில்லை.")
STATUS = "இந்த உரையை ஜோதிடர் இன்னும் சரிபார்க்கவில்லை."
LIFE_STATUS = ("இந்த முடிவுகள் பாரம்பரிய விதிகளிலிருந்து வருகின்றன; அவற்றை ஜோதிடர் இன்னும் "
               "சரிபார்க்கவில்லை. உங்கள் ஜாதகம் எதைக் காட்டுகிறது என்பதையே இவை சொல்கின்றன; "
               "என்ன நடக்கும் என்று உறுதியாகச் சொல்லவில்லை.")
LIFE_NEEDS_TIME = ("இந்தப் பகுதிக்குப் பிறந்த நேரம் தேவை, ஏனெனில் இது உங்கள் லக்னத்தைச் "
                   "சார்ந்தது. திரும்பிச் சென்று நேரத்தை உள்ளிடுங்கள்; தோராயமாகத் "
                   "தெரிந்தால் ± 15 நிமிடம் என்பதைத் தேர்ந்தெடுங்கள்.")


def _dasha_name(main: str, sub: str) -> str:
    return f"{STEM[main]} தசை – {PLANET[sub]} புக்தி"


def _fact(mark: str, kind: str, d: tuple) -> str:
    if kind == "strength":
        lord, n, dignity = d
        return f"{n}-ஆம் வீட்டு அதிபதி {PLANET[lord]} {STRENGTH[dignity]}"
    if kind == "lord_sits":
        lord, n, h = d
        tail = "இது நல்ல இடம்" if mark == "+" else "இது கடினமான இடம்"
        return f"{n}-ஆம் வீட்டு அதிபதி {PLANET[lord]} {h}-ஆம் வீட்டில் இருக்கிறது; {tail}"
    if kind == "inside":
        names, n = d
        return (f"{n}-ஆம் வீட்டில் {planets_of(names)} இருப்பது இந்தத் துறைக்கு உதவுகிறது" if mark == "+"
                else f"{n}-ஆம் வீட்டில் {planets_of(names)} இருப்பது இந்தத் துறைக்கு எதிராக உள்ளது")
    return f"குரு {d[0]}-ஆம் வீட்டைப் பார்க்கிறது; இது உதவியும் பாதுகாப்பும் தருகிறது"


def _clause(label: str, code: tuple[str, int]) -> str:
    kind, n = code
    return (f"{label} உங்கள் {n}-ஆம் வீட்டை ஆள்கிறது" if kind == "rules"
            else f"{label} உங்கள் {n}-ஆம் வீட்டில் அமர்ந்திருக்கிறது")


def life_areas(chart: dict, certainty: str, now: datetime) -> dict:
    facts = chart["birth_time"]["uncertain_facts"]
    if certainty == "unknown" or "lagna" in facts:
        return {"available": False, "areas": [], "headline": "", "status": "",
                "note": LIFE_NEEDS_TIME}
    period = en._period(chart, now) if "moon_nakshatra" not in facts else None
    areas = []
    for key, _title, houses in en.AREAS:
        score, codes = 0, []
        for n in houses:
            s, c = en._house_codes(chart, n)
            score, codes = score + s, codes + c
        average = score / len(houses)
        level = "strong" if average >= 2 else "mixed" if average >= 0 else "patience"
        view = rulebook.area_view(chart, key, "ta")
        if view:
            level = view["level"]
        about = (f"இந்தத் துறை உங்கள் {houses_of(houses)}ப் பார்க்கிறது "
                 f"({'; '.join(HOUSES[n] for n in houses)}).")
        spot, now_text, next_text = 0, "", ""
        if period:
            main, sub = period
            r_main = en._reason_code(chart, main["lord"], houses)
            r_sub = en._reason_code(chart, sub["lord"], houses)
            spot = (r_main is not None) + (r_sub is not None)
            m_label, s_label = f"{STEM[main['lord']]} தசை", f"{PLANET[sub['lord']]} புக்தி"
            if spot == 2:
                now_text = (f"இப்போது {_clause(m_label, r_main)}, {_clause(s_label, r_sub)}. "
                            "எனவே இந்தத் துறை மிகவும் முன்னிலையில் உள்ளது.")
            elif spot == 1:
                clause = _clause(m_label, r_main) if r_main else _clause(s_label, r_sub)
                now_text = f"இப்போது {clause}; எனவே இந்தத் துறை முன்னிலையில் உள்ளது."
            else:
                now_text = "உங்கள் தற்போதைய காலம் இந்தத் துறையை முன்னிலைப்படுத்தவில்லை."
            subs = main["antardashas"]
            i = subs.index(sub)
            if i + 1 < len(subs):
                nxt = subs[i + 1]
                r_next = en._reason_code(chart, nxt["lord"], houses)
                if r_next:
                    next_text = (f"{day(nxt['start'])} முதல் "
                                 f"{_clause(PLANET[nxt['lord']] + ' புக்தி', r_next)}; "
                                 "எனவே இந்தத் துறை முன்னிலைக்கு வரும்.")
        title, title_en = AREA_TITLES[key]
        areas.append({
            "key": key, "title": title, "title_en": title_en, "level": level,
            "label": LABELS[level], "spotlight": spot, "about": about,
            "text": " ".join(t for t in (LABEL_TEXT[level], now_text, next_text) if t),
            "factors": (view["factors"] if view else
                        [{"mark": m, "text": _fact(m, k, d)} for m, k, d in codes]),
            "themes": view["themes"] if view else [],
            "rules": view["note"] if view else RULES_NOTE})

    if period:
        main, sub = period
        front = [SHORT_AREA[a["key"]] for a in
                 sorted(areas, key=lambda a: -a["spotlight"]) if a["spotlight"]]
        headline = (f"நீங்கள் இப்போது <b>{_dasha_name(main['lord'], sub['lord'])}</b>யில் "
                    f"இருக்கிறீர்கள் ({day(sub['end'])} வரை). ")
        headline += (f"உங்கள் ஜாதகப்படி இது <b>{', '.join(front)}</b> ஆகியவற்றை முன்னிலைப்படுத்துகிறது."
                     if front else "இந்தக் காலத்தில் ஒரு துறை மட்டும் தனித்து நிற்கவில்லை.")
    else:
        headline = ("உங்கள் பிறந்த நேரம் எந்தக் காலம் நடக்கிறது என்று சொல்லுமளவுக்குச் சரியாக "
                    "இல்லை; ஆனால் கீழே உள்ள ஒவ்வொரு துறைக்கும் ஜாதக ஆதரவு பொருந்தும்.")
    return {"available": True, "areas": areas, "headline": headline, "note": "",
            "status": LIFE_STATUS}


def explain(chart: dict, certainty: str, now: datetime) -> dict:
    known = certainty != "unknown"
    facts = chart["birth_time"]["uncertain_facts"]
    sections = []

    if known and "lagna" not in facts:
        sign = chart["lagna"]["sign"]
        lord = en.SIGN_LORDS[SIGNS.index(sign)]
        sections.append({
            "key": "lagna", "title": f"உங்கள் லக்னம்: {SIGN[sign]}",
            "text": f"{SIGN[sign]} லக்னத்தினர் மரபுப்படி {LAGNA[sign]} "
                    f"லக்னாதிபதி: {PLANET[lord]} ({SIGN[sign]} ராசியின் அதிபதி).",
            "why": f"லக்னம்: {SIGN[sign]} {chart['lagna']['degree']:.1f}°"})
    elif known:
        options = " / ".join(SIGN[s] for s in facts["lagna"])
        sections.append({
            "key": "lagna", "title": f"உங்கள் லக்னம்: {options} ஆக இருக்கலாம்",
            "text": "உங்கள் பிறந்த நேரம் லக்னம் மாறும் தருணத்துக்கு அருகில் உள்ளது; அதனால் "
                    "எது என்று உறுதியாகச் சொல்ல முடியாது. சரியான நேரத்தை உறுதி செய்தால் தெளிவாகும்.",
            "why": "பிறந்த நேரத் தோராய வரம்புக்குள் லக்னம் மாறுகிறது"})

    moon = chart["planets"]["Moon"]
    if "moon_sign" in facts:
        options = " / ".join(SIGN[s] for s in facts["moon_sign"])
        sections.append({
            "key": "moon", "title": f"உங்கள் ராசி: {options} ஆக இருக்கலாம்",
            "text": "உங்கள் பிறந்த நேரத்துக்கு அருகில் சந்திரன் ராசி மாறியது; அதனால் "
                    "இங்கே சரியான நேரம் முக்கியம்.",
            "why": "பிறந்த நேரத் தோராய வரம்புக்குள் சந்திரனின் ராசி மாறுகிறது"})
    else:
        sign, star = moon["sign"], moon["nakshatra"]
        sections.append({
            "key": "moon", "title": f"உங்கள் ராசி: {SIGN[sign]}",
            "text": f"ராசி, நீங்கள் எப்படி உணர்கிறீர்கள், எதிர்வினை ஆற்றுகிறீர்கள் என்பதைக் காட்டும். "
                    f"உங்கள் மனம்: {MOON[sign]}. உங்கள் நட்சத்திரம் {STAR[star['name']]} "
                    f"({star['pada']}-ஆம் பாதம்); உங்கள் வாழ்க்கை தொடங்கிய தசையை இதுவே தீர்மானிக்கிறது.",
            "why": f"சந்திரன்: {SIGN[sign]} {moon['degree']:.1f}°, {STAR[star['name']]} பாதம் {star['pada']}"})

    if known and "moon_nakshatra" not in facts:
        period = en._period(chart, now)
        if period:
            main, sub = period
            years = dict(DASHA_YEARS)[main["lord"]]
            sections.append({
                "key": "dasha", "title": f"நடப்பு காலம்: {_dasha_name(main['lord'], sub['lord'])}",
                "text": f"{STEM[main['lord']]} தசை (சுமார் {years} ஆண்டுகள்) இவற்றைப் பற்றியது: "
                        f"{DASHA[main['lord']]} அதற்குள் {PLANET[sub['lord']]} புக்தி "
                        f"{PLANETS[sub['lord']]} ஆகியவற்றின் இயல்புகளைச் சேர்க்கிறது. "
                        f"இது {day(sub['end'])} வரை நீடிக்கும்.",
                "why": f"{STEM[main['lord']]} தசை, {PLANET[sub['lord']]} புக்தி"})

    placements = []
    if known and "lagna" not in facts:
        for name, p in chart["planets"].items():
            line = (f"{PLANET[name]} — {p['house']}-ஆம் வீடு ({SIGN[p['sign']]}): "
                    f"{PLANETS[name]} ஆகியவை {HOUSES[p['house']]} தொடர்பான விஷயங்களில் தெரியும்.")
            if p["dignity"]:
                line += f" {PLANET[name]} {DIGNITY[p['dignity']]}."
            placements.append(line)
    return {"sections": sections, "placements": placements,
            "life": life_areas(chart, certainty, now),
            "rules": readings_rules.describe(chart, certainty, "ta"),
            "captions": CAPTIONS,
            "glossary": [{"term": t, "meaning": m} for _, t, m in GLOSSARY],
            "status": STATUS}


# ---------------------------------------------------------------------------
# The question helper. The question is first turned into English keywords, so
# the same matcher as the English version decides what is being asked. Only
# the answers are written in Tamil.
# ---------------------------------------------------------------------------
TAMIL = "\u0B80-\u0BFF"
KEYWORDS = [
    (r"(\d+)\s*-?\s*(?:ஆம்)?\s*(?:வீடு|வீட்டு|பாவம்|அதிபதி)", r" \1th house "),
    (r"என்றால் என்ன|என்றால்|என்ன அர்த்தம்|விளக்கு", " what is "),
    (rf"(?<![{TAMIL}])என்(?![{TAMIL}])|எனது|என்னுடைய", " my "),
    (r"இப்போது|தற்போது|நடக்கிற|நடப்பில்", " now "),
    (r"அடுத்த", " next "),
    (r"முடிகிற|முடியும்|எவ்வளவு காலம்", " ends "),
    (r"ஜாதகம்|ஜாதகத்", " kundli "),
    (r"லக்னம்|லக்னத்", " lagna "),
    (r"நட்சத்திரம்|நட்சத்திரத்", " nakshatra "),
    (r"ராசி", " rasi "),
    (r"நவாம்சம்", " navamsa "),
    (r"தசாம்சம்", " dasamsa "),
    (r"புக்தி|அந்தர்தசை", " antardasha "),
    (r"தசை|தசா|காலம்", " dasha "),
    (r"வக்ரம்|வக்கிரம்", " retrograde "),
    (r"வலிமை|வலுவான|உச்சம்|நீசம்|ஆட்சி", " strong "),
    (r"சூரியன்", " sun "), (r"சந்திரன்", " moon "), (r"செவ்வாய்", " mars "),
    (r"புதன்", " mercury "), (r"குரு", " jupiter "), (r"சுக்கிரன்|சுக்ரன்", " venus "),
    (r"சனி", " saturn "), (r"ராகு", " rahu "), (r"கேது", " ketu "),
    (r"தொழில்|வேலை|உத்தியோகம்", " career "),
    (r"திருமணம்|கல்யாணம்|மணம்", " marriage "),
    (r"பணம்|வருமானம்|சம்பளம்|சேமிப்பு|செல்வம்", " money "),
    (r"கல்வி|படிப்பு", " education "),
    (r"குழந்தை", " children "),
    (r"உடல்நலம்|ஆரோக்கியம்|நோய்", " health "),
    (r"இல்லம்|சொத்து|தாய்|வாகனம்", " home "),
    (r"பயணம்|வெளிநாடு", " travel "),
    (r"தந்தை|அதிர்ஷ்டம்", " fortune "),
    (r"எப்போது|நடக்குமா|வருமா|கிடைக்குமா|ஆகுமா|எதிர்காலம்|பலிக்குமா", " when will "),
    (r"நல்லதா|நல்ல|கெட்ட|கெடுதல்", " good "),
    (r"வணக்கம்", " hello "),
    (r"தோஷம்|தோஷ", " dosham "),
    (r"யோகங்கள்|யோகம்", " yoga "),
    (r"பஞ்சாங்கம்", " panchangam "),
    (r"திதி", " tithi "),
    (r"கரணம்", " karana "),
]


def to_english_keywords(q: str) -> str:
    for pattern, replacement in KEYWORDS:
        q = re.sub(pattern, replacement, q)
    return re.sub(r"\s+", " ", q).strip()


NEEDS_TIME = ("இதற்குப் பிறந்த நேரம் தேவை. திரும்பிச் சென்று 'உறுதி' அல்லது '± 15 நிமிடம்' "
              "என்பதைத் தேர்ந்தெடுத்து நேரத்தை உள்ளிட்டால் நான் பதில் சொல்வேன்.")
NO_PREDICTIONS = ("மரபு விதிகளின்படி போக்குகளை என்னால் விளக்க முடியும்; ஆனால் ஒரு குறிப்பிட்ட "
                  "நிகழ்வு நடக்கும் என்றோ, அதற்கான தேதிகளையோ என்னால் சொல்ல முடியாது.")
TOPIC_NAMES = {"career": "தொழில்", "marriage": "திருமணம்", "money": "பணம்",
               "education": "கல்வி", "children": "குழந்தைகள்", "health": "உடல்நலம்",
               "home": "இல்லம்", "travel": "பயணம்", "fortune": "அதிர்ஷ்டம்"}
SUGGESTIONS = ["என் லக்னம் என்ன?", "என் ராசி என்ன?", "எந்த தசை நடக்கிறது?",
               "தசை என்றால் என்ன?", "எனக்குச் செவ்வாய் தோஷம் உள்ளதா?",
               "என் ஜாதகத்தில் என்ன யோகங்கள் உள்ளன?", "தொழில் எப்படி?", "சனி பற்றிச் சொல்லுங்கள்",
               "7-ஆம் வீடு என்றால் என்ன?", "எந்தக் கிரகங்கள் வலுவானவை?",
               "என் காலம் எப்போது முடிகிறது?", "நட்சத்திரம் என்றால் என்ன?"]


def greeting() -> dict:
    return {"answer": "வணக்கம். நான் AI அல்ல; உங்கள் ஜாதகத்தையும் நிலையான விதிகளையும் "
                      "கொண்டு பதில் சொல்கிறேன். இந்தப் பக்கத்தில் உள்ளவற்றை விளக்க முடியும். "
                      "கீழே உள்ள கேள்விகளில் ஒன்றை முயலுங்கள், அல்லது உங்கள் கேள்வியை எழுதுங்கள்.",
            "why": None}


def future() -> dict:
    return {"answer": NO_PREDICTIONS + " உங்கள் ஜாதகத்தில் ஒரு வீடு, கிரகம் அல்லது காலத்தின் "
                      "பொருள் என்ன என்று கேட்கலாம்.", "why": None}


def fallback() -> dict:
    return {"answer": "மன்னிக்கவும், எனக்குப் புரியவில்லை. உங்கள் லக்னம், ராசி, நடப்பு காலம், "
                      "எந்தக் கிரகம் அல்லது வீடு, இந்தப் பக்கத்திலுள்ள சொற்கள் ஆகியவற்றை "
                      "விளக்க முடியும். கீழே உள்ள கேள்விகளில் ஒன்றை முயலுங்கள்.", "why": None}


def _describe_house(c, n: int) -> str:
    h = c.house(n)
    who = (f"இதில் {planets_of(h['inside'])} {'உள்ளன' if len(h['inside']) > 1 else 'உள்ளது'}" if h["inside"]
           else "இதில் எந்தக் கிரகமும் இல்லை")
    lord = h["lord_at"]
    return (f"{n}-ஆம் வீடு {HOUSES[n]} பற்றியது. உங்கள் ஜாதகத்தில் இது {SIGN[h['sign']]}; {who}. "
            f"இதன் அதிபதி {PLANET[h['lord']]}; அது {SIGN[lord['sign']]} ராசியில், "
            f"{lord['house']}-ஆம் வீட்டில் இருக்கிறது.")


def house_answer(c, n: int) -> dict:
    if not c.houses_known:
        return {"answer": f"{n}-ஆம் வீடு {HOUSES[n]} பற்றியது. அதில் எந்த ராசி, கிரகங்கள் "
                          "உள்ளன என்று காண, சரியான பிறந்த நேரம் தேவை.", "why": None}
    return {"answer": _describe_house(c, n),
            "why": f"லக்னத்திலிருந்து {n}-ஆம் வீடு"}


def planet(c, name: str, question: str = "") -> dict:
    p = c.chart["planets"][name]
    text = f"{PLANET[name]}: {PLANETS[name]} ஆகியவற்றைக் குறிக்கும் கிரகம். உங்கள் ஜாதகத்தில் ராசி: {SIGN[p['sign']]}"
    if c.houses_known:
        text += f"; வீடு: {p['house']}-ஆம் வீடு ({HOUSES[p['house']]})"
    text += "."
    if p["dignity"]:
        text += f" இது {DIGNITY[p['dignity']]}."
    if p["retrograde"] and name not in ("Rahu", "Ketu"):
        text += " இது வக்ரத்தில் உள்ளது: பூமியிலிருந்து பார்க்கப் பின்னோக்கிச் செல்வது போலத் தெரிகிறது."
    if en.JUDGING.search(question):
        text += (" இது உங்களுக்கு நல்லதா கெட்டதா என்று இப்போது என்னால் சொல்ல முடியாது; அதற்கு "
                 "இன்னும் உருவாக்கப்பட்டு வரும், மதிப்பாய்வு செய்யப்பட்ட விதித் தொகுப்பு தேவை.")
    return {"answer": text, "why": f"{PLANET[name]}: {SIGN[p['sign']]} {p['degree']:.1f}°"}


def topic(c, name: str, houses: list[int], future_question: bool) -> dict:
    if name in en.TOPIC_AREA and c.life["available"]:
        area = next(a for a in c.life["areas"] if a["key"] == en.TOPIC_AREA[name])
        lines = [area["about"], f"{area['label']}. {area['text']}"]
        lines += [f"{f['mark']} {f['text']}" for f in area["factors"]]
        if future_question:
            lines.append(NO_PREDICTIONS)
        return {"answer": "\n".join(lines), "why": area["rules"]}
    label = TOPIC_NAMES[name]
    if not c.houses_known:
        return {"answer": f"{label} குறித்து மரபு {'; '.join(HOUSES[n] for n in houses)} "
                          "ஆகியவற்றைப் பார்க்கிறது; உங்கள் சொந்த விவரங்களைக் காட்டச் "
                          "சரியான பிறந்த நேரம் தேவை.", "why": None}
    lines = [f"{label} குறித்து மரபு {houses_of(houses)}ப் பார்க்கிறது."]
    lines += [_describe_house(c, n) for n in houses]
    lines.append(NO_PREDICTIONS)
    if future_question and c.dasha_known:
        main, sub = en._period(c.chart, c.now) or (None, None)
        if main:
            lines.append(f"காலத்தைப் பொறுத்தவரை, நீங்கள் {day(sub['end'])} வரை "
                         f"{_dasha_name(main['lord'], sub['lord'])} காலத்தில் இருக்கிறீர்கள்.")
    return {"answer": "\n".join(lines), "why": "வீடுகள் " + ", ".join(map(str, houses))}


def dasha(c, question: str) -> dict:
    if not c.dasha_known:
        return {"answer": NEEDS_TIME, "why": None}
    period = en._period(c.chart, c.now)
    if not period:
        return {"answer": "இன்றைய தேதிக்கு நடப்பு காலத்தைக் கண்டுபிடிக்க முடியவில்லை.", "why": None}
    main, sub = period
    if re.search(r"\bnext\b|\bafter\b", question):
        subs = main["antardashas"]
        i = subs.index(sub)
        if i + 1 < len(subs):
            nxt = subs[i + 1]
            text = (f"{PLANET[sub['lord']]} புக்திக்குப் பிறகு {PLANET[nxt['lord']]} புக்தி "
                    f"{day(nxt['start'])} அன்று, அதே {STEM[main['lord']]} தசைக்குள் தொடங்குகிறது. "
                    f"இது {PLANETS[nxt['lord']]} ஆகியவற்றைக் கொண்டுவரும்.")
        else:
            text = f"உங்கள் {STEM[main['lord']]} தசை {day(main['end'])} அன்று முடிகிறது."
        return {"answer": text, "why": f"{_dasha_name(main['lord'], sub['lord'])}, {day(sub['end'])} வரை"}
    if re.search(r"\bend|\buntil\b|\bhow long\b|\bwhen\b", question):
        return {"answer": f"உங்கள் {PLANET[sub['lord']]} புக்தி {day(sub['end'])} அன்று முடிகிறது. "
                          f"முழு {STEM[main['lord']]} தசை {day(main['end'])} அன்று முடிகிறது.",
                "why": _dasha_name(main["lord"], sub["lord"])}
    s = c.sections["dasha"]
    return {"answer": s["text"], "why": s["why"]}


def strength(c) -> dict:
    strong = [f"{PLANET[n]} ({DIGNITY_SHORT[p['dignity']]})"
              for n, p in c.chart["planets"].items() if p["dignity"]]
    back = [PLANET[n] for n, p in c.chart["planets"].items()
            if p["retrograde"] and n not in ("Rahu", "Ketu")]
    text = (f"குறிப்பிடத்தக்க நிலையில் உள்ள கிரகங்கள்: {', '.join(strong)}." if strong
            else "எந்தக் கிரகமும் உச்சம், ஆட்சி அல்லது நீசத்தில் இல்லை.")
    if back:
        text += f" வக்ரத்தில்: {', '.join(back)}."
    return {"answer": text, "why": "கிரக நிலைகள்"}


def term(key: str) -> dict:
    _, name, meaning = next(g for g in GLOSSARY if g[0] == key)
    return {"answer": f"{name}: {meaning}", "why": None}


def section(c, key: str) -> dict:
    s = c.sections.get(key)
    if s:
        return {"answer": s["text"], "why": s["why"]}
    if key == "lagna":
        return {"answer": NEEDS_TIME, "why": None}
    return {"answer": "உங்கள் பிறந்த நேரத்துக்கு அருகில் சந்திரன் ராசி மாறுகிறது; சரியான நேரம் "
                      "தெரியும் வரை எது என்று என்னால் சொல்ல முடியாது.", "why": None}


def dosham(c) -> dict:
    return readings_rules.chat_dosham(c.rules, "ta")


def yogas(c) -> dict:
    return readings_rules.chat_yogas(c.rules, "ta")


def panchangam(c) -> dict:
    return readings_rules.chat_panchangam(c.rules, "ta")


# The English matcher calls these names.
house = house_answer
