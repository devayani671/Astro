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
from newyear import YEAR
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
    "Aries": "நீங்கள் துணிச்சலானவர், மனதில் பட்டதை நேராகச் சொல்பவர். எந்த வேலையையும் முன்னின்று தொடங்குவது உங்களுக்குப் பிடிக்கும்.",
    "Taurus": "நீங்கள் நிதானமானவர், பொறுமைசாலி, நடைமுறையாகச் சிந்திப்பவர். வசதியான வாழ்க்கை, விசுவாசம், பாதுகாப்பு — இவற்றுக்கு நீங்கள் அதிக மதிப்பு கொடுப்பீர்கள்.",
    "Gemini": "நீங்கள் எதையும் தெரிந்துகொள்ள ஆர்வம் கொண்டவர், நன்றாகப் பேசக்கூடியவர், சூழ்நிலைக்கு ஏற்ப மாறிக்கொள்பவர். புதிய விஷயங்களைச் சீக்கிரம் கற்றுக்கொள்வீர்கள்.",
    "Cancer": "நீங்கள் அக்கறையும் மென்மையும் உள்ளவர், உங்களைச் சேர்ந்தவர்களைக் காப்பவர். உங்களுக்கு வீடும் குடும்பமும்தான் எல்லாம்.",
    "Leo": "நீங்கள் தன்னம்பிக்கையும் அன்பும் தன்மானமும் நிறைந்தவர். மற்றவர்கள் உங்களை மதிக்க வேண்டும் என்று விரும்புவீர்கள்; அதே அளவு தாராளமாகக் கொடுக்கவும் செய்வீர்கள்.",
    "Virgo": "நீங்கள் கவனமானவர், எதையும் ஆராய்ந்து பார்ப்பவர், உதவும் குணம் கொண்டவர். மற்றவர்கள் கவனிக்காத சின்னச் சின்ன விஷயங்களும் உங்கள் கண்ணில் படும்.",
    "Libra": "நீங்கள் நியாயமானவர், மென்மையானவர், எல்லோரிடமும் இனிமையாகப் பழகுபவர். உறவுகளில் சமநிலையும் ஒற்றுமையும் இருக்க வேண்டும் என்று நினைப்பீர்கள்.",
    "Scorpio": "நீங்கள் தீவிரமானவர், உறுதியானவர், உள்ளத்தை எளிதில் வெளிக்காட்டாதவர். எதையும் ஆழமாக உணர்வீர்கள்; ஒன்றைப் பிடித்தால் எளிதில் விட மாட்டீர்கள்.",
    "Sagittarius": "நீங்கள் நம்பிக்கையும் நேர்மையும் உள்ளவர், சுதந்திரத்தை விரும்புபவர். புதியவற்றைக் கற்பதிலும் பயணம் செய்வதிலும் உங்களுக்கு ஈடுபாடு அதிகம்.",
    "Capricorn": "நீங்கள் ஒழுக்கமும் பொறுப்பும் பொறுமையும் உள்ளவர். மெதுவாக, ஆனால் உறுதியாக உங்கள் வாழ்க்கையைக் கட்டி எழுப்புவீர்கள்.",
    "Aquarius": "நீங்கள் சுதந்திரமாகச் சிந்திப்பவர், மற்றவர்களிடமிருந்து தனித்துத் தெரிபவர். புதிய கருத்துகளிலும் நியாயத்திலும் உங்களுக்கு அக்கறை அதிகம்.",
    "Pisces": "நீங்கள் மென்மையானவர், கற்பனை வளம் மிக்கவர், இரக்க குணம் கொண்டவர். மற்றவர்களின் மனநிலையை எளிதில் உணர்வீர்கள்; உங்களுக்கென்று அமைதியான நேரமும் தேவைப்படும்.",
}

MOON = {
    "Aries": "எதற்கும் சட்டென்று எதிர்வினை காட்டும், உற்சாகமும் சுறுசுறுப்பும் நிறைந்த மனம்",
    "Taurus": "அமைதியான, நிலையான, வசதியை விரும்பும் மனம்",
    "Gemini": "ஓரிடத்தில் நிற்காத, எல்லாவற்றையும் தெரிந்துகொள்ள ஆசைப்படும், பேச விரும்பும் மனம்",
    "Cancer": "மென்மையான, அக்கறை நிறைந்த, வீட்டின் மீது பற்றுள்ள மனம்",
    "Leo": "தன்மானமும் அன்பும் நிறைந்த, பாராட்டை விரும்பும் மனம்",
    "Virgo": "நன்றாகச் சிந்திக்கும், கவனமான, சின்ன விஷயங்களுக்கும் கவலைப்படும் மனம்",
    "Libra": "அமைதியான, நியாயமான, மற்றவர்களுடன் இருக்கும்போது மகிழும் மனம்",
    "Scorpio": "ஆழமான, தீவிரமான, எளிதில் மன்னிக்கவோ மறக்கவோ செய்யாத மனம்",
    "Sagittarius": "நம்பிக்கையான, மகிழ்ச்சியான, புதிய அனுபவங்களைத் தேடும் மனம்",
    "Capricorn": "பொறுப்பான, அமைதியான, இலக்கை நோக்கியே ஓடும் மனம்",
    "Aquarius": "எதிலும் அதிகம் ஒட்டிக்கொள்ளாத, நட்பான, சுதந்திரமாகச் சிந்திக்கும் மனம்",
    "Pisces": "உணர்ச்சிமிக்க, கனவு காணும், இரக்கம் நிறைந்த மனம்",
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
    "Ketu": "பற்றுகளிலிருந்து விலகி, உங்களுக்குள்ளேயே திரும்பிப் பார்க்கும் காலம். பழைய விஷயங்கள் தானாக விலகும்; ஆன்மிகத்திலும் தனிப்பட்ட தேடல்களிலும் ஆர்வம் கூடும்.",
    "Venus": "உறவுகள், வசதிகள், பணம், கலைகள் முன்னுக்கு வரும் காலம். பலருக்கு இந்தக் காலத்தில் மகிழ்ச்சி கூடும்; குடும்பத்தின் மீது கவனமும் அதிகரிக்கும்.",
    "Sun": "தொழில், அங்கீகாரம், தன்னம்பிக்கை முன்னுக்கு வரும் காலம். உங்கள் பொறுப்புகள் கூடும்; அதிகாரத்தில் உள்ளவர்களுடன் தொடர்பும் ஏற்படும்.",
    "Moon": "உணர்வுகள், வீடு, குடும்பம் முன்னுக்கு வரும் காலம். உங்கள் மனம் பெரும்பாலும் வழக்கத்தைவிட அதிகமாக உணர்ச்சிவசப்படும்; மற்றவர்களைக் கவனித்துக்கொள்வது உங்கள் வாழ்க்கையின் முக்கியப் பகுதியாகும்.",
    "Mars": "சக்தியும் செயலும் லட்சியமும் நிறைந்த காலம். துணிந்து முயற்சி செய்ய ஏற்ற நேரம் இது; ஆனால் கோபத்திலும் அவசரத்திலும் கவனமாக இருங்கள்.",
    "Rahu": "பெரிய லட்சியங்களும் மாற்றங்களும் வரும் காலம். புதிய அல்லது வழக்கத்துக்கு மாறான பாதைகள், பயணங்கள், பெரிய இலக்குகள் உங்கள் முன் வரலாம்; கூடவே மனதில் ஒருவித அமைதியின்மையும் இருக்கலாம்.",
    "Jupiter": "கல்வி, வளர்ச்சி, நல்ல வழிகாட்டுதல் கிடைக்கும் காலம். படிப்பு, கற்பித்தல், குடும்பம், விவேகமான முடிவுகள் — இவற்றுக்கு இது உங்களுக்குத் துணை நிற்கும் காலம்.",
    "Saturn": "கடின உழைப்பும் பொறுப்பும் நிறைந்த காலம். முன்னேற்றம் மெதுவாகத்தான் வரும், ஆனால் பெரும்பாலும் நிலையாக இருக்கும்; உங்கள் பொறுமைக்கும் ஒழுக்கத்துக்கும் பெரும்பாலும் நல்ல பலன் கிடைக்கும்.",
    "Mercury": "படிப்பு, பேச்சு, வியாபாரம் முன்னுக்கு வரும் காலம். புதிய திறமைகளைக் கற்க, எழுத, வியாபாரம் செய்ய, தொடர்புகளை வளர்த்துக்கொள்ள இது உங்களுக்கு நல்ல காலம்.",
}

DIGNITY = {
    "exalted": "உச்சம் பெற்றிருக்கிறார்; அதனால் இவரது நன்மைகள் பெரும்பாலும் உங்களுக்கு எளிதாக வந்து சேரும்",
    "moolatrikona": "மூலத்திரிகோணத்தில் மிகவும் பலமாக இருக்கிறார்; இவரது பலன்களை நீங்கள் நம்பலாம்",
    "own": "ஆட்சி பெற்று (சொந்த வீட்டில்) இருக்கிறார்; அதனால் நிலையாகவும் சௌகரியமாகவும் பலன் தருவார்",
    "debilitated": "நீசம் பெற்றிருக்கிறார்; அதனால் இவரது நன்மைகளைப் பெற நீங்கள் கொஞ்சம் கூடுதலாக உழைக்க வேண்டியிருக்கும்",
}
DIGNITY_SHORT = {"exalted": "உச்சம்", "moolatrikona": "மூலத்திரிகோணம்", "own": "ஆட்சி",
                 "debilitated": "நீசம்"}
STRENGTH = {"exalted": "உச்சத்தில் மிகவும் பலமாக இருக்கிறார்",
            "moolatrikona": "மூலத்திரிகோணத்தில் பலமாக இருக்கிறார்",
            "own": "தன் சொந்த வீட்டில் (ஆட்சி) இருக்கிறார்",
            "debilitated": "நீசத்தில் பலவீனமாக இருக்கிறார்"}

CAPTIONS = {
    "charts": "நீங்கள் பிறந்த நேரத்தில் வானம் எப்படி இருந்தது என்பதன் படம் இது. ஒவ்வொரு கட்டமும் ஒரு ராசி; உள்ளே இருக்கும் சுருக்கப் பெயர்கள் கிரகங்கள். இடது பக்கம் ராசிக் கட்டம்; வலது பக்கம் நவாம்சம் — திருமணத்தையும் உங்கள் உள்ளார்ந்த பலத்தையும் பார்க்க இது உதவும்.",
    "planets": "நீங்கள் பிறந்தபோது ஒவ்வொரு கிரகமும் எங்கே இருந்தது: ராசி, துல்லியமான பாகை, நட்சத்திரம், வீடு. கிரகம் இருக்கும் வீடு, அது உங்கள் வாழ்க்கையின் எந்தப் பகுதியைத் தொடுகிறது என்பதைக் காட்டும்.",
    "dasha": "தசை என்பது உங்கள் வாழ்க்கையில் ஒரு கிரகம் ஆட்சி செய்யும் நீண்ட காலம்; அதற்குள் சிறு சிறு புக்திகள் வரும். அந்த ஆண்டுகளில் அந்தக் கிரகத்தின் இயல்புகள் உங்கள் வாழ்க்கையில் அதிகம் தெரியும்.",
}

# (English key used by the question matcher, Tamil term, meaning)
GLOSSARY = [
    ("Kundli", "ஜாதகம்", "நீங்கள் பிறந்த நேரத்திலும் இடத்திலும் சூரியன், சந்திரன், கிரகங்கள் இருந்த இடங்களின் வரைபடம்."),
    ("Lagna", "லக்னம்", "நீங்கள் பிறந்தபோது கிழக்கு அடிவானத்தில் உதித்த ராசி. ஜாதகம் இதிலிருந்தே தொடங்குகிறது; 12 வீடுகளும் இதனால் அமைகின்றன."),
    ("Rasi", "ராசி", "ராசி மண்டலத்தின் ஒரு பிரிவு. தமிழ் மரபில் உங்கள் சந்திரன் இருக்கும் ராசியே உங்கள் ராசி."),
    ("Nakshatra", "நட்சத்திரம்", "27 நட்சத்திரங்களில் ஒன்று; பிறக்கும்போது சந்திரன் இருந்த இடத்தால் தீர்மானிக்கப்படும். ஒவ்வொன்றிலும் 4 பாதங்கள் உண்டு."),
    ("House", "வீடு (பாவம்)", "வாழ்க்கையின் 12 பகுதிகளில் ஒன்று (தொழில், குடும்பம், திருமணம் போல). ஒவ்வொரு வீடும் ஜாதகத்தின் ஒரு ராசி."),
    ("Navamsa (D9)", "நவாம்சம் (D9)", "ஒவ்வொரு ராசியையும் 9 ஆகப் பிரித்து உருவாக்கும் இரண்டாவது கட்டம். திருமணத்தையும் கிரகத்தின் உண்மையான வலிமையையும் இதை வைத்தே பார்க்கிறோம்."),
    ("Dasamsa (D10)", "தசாம்சம் (D10)", "ஒவ்வொரு ராசியையும் 10 ஆகப் பிரித்து உருவாக்கும் மூன்றாவது கட்டம்; தொழிலுக்குப் பயன்படும்."),
    ("Dasha", "தசை", "உங்கள் வாழ்க்கையில் ஒரு கிரகத்தின் காலம். இங்கு பயன்படுத்தும் விம்சோத்தரி முறை, பிறந்த நட்சத்திரத்திலிருந்து தொடங்குகிறது."),
    ("Antardasha", "புக்தி (அந்தர்தசை)", "தசைக்குள் வரும் சிறிய உட்காலம்; அதுவும் ஒரு கிரகத்தால் ஆளப்படும்."),
    ("Retrograde", "வக்கிரம்", "பூமியிலிருந்து பார்க்கும்போது பின்னோக்கிச் செல்வது போலத் தோன்றும் கிரகம். இதன் பலன்கள் வெளியே தெரிவதைவிட உள்ளுக்குள் அதிகம் உணரப்படும்."),
    ("Exalted / own sign", "உச்சம் / ஆட்சி", "ஒரு கிரகம் வலிமையாக அல்லது வசதியாகக் கருதப்படும் நிலைகள். பலவீனமான நிலை நீசம் எனப்படும்."),
    ("Rahu and Ketu", "ராகு, கேது", "சந்திரனின் பாதை சூரியனின் பாதையைக் கடக்கும் இரு புள்ளிகள். இவை பௌதிகக் கோள்கள் அல்ல; ஆனால் ஜாதகத்தில் இவற்றையும் கிரகங்களாகவே பார்க்கிறோம்."),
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
LABELS = {"strong": "சாதகம்", "mixed": "கலவையான பலன்", "patience": "கடினம்"}
LABEL_TEXT = {
    "strong": "இந்த விஷயத்தில் உங்கள் ஜாதகம் உங்களுக்கு நன்றாகத் துணை நிற்கிறது. பெரும்பாலான அம்சங்கள் உங்களுக்குச் சாதகமாக இருக்கின்றன.",
    "mixed": "இந்த விஷயத்தில் உங்கள் ஜாதகம் கலவையாக இருக்கிறது: சில அம்சங்கள் உங்களுக்கு உதவுகின்றன, சில எதிராக இருக்கின்றன.",
    "patience": "இந்த விஷயத்தில் உங்கள் ஜாதகம் உங்களுக்குச் சாதகமாக இல்லை. உதவும் அம்சங்களைவிட எதிரான அம்சங்கள் அதிகம்; அதனால் நீங்கள் கூடுதலாக உழைக்க வேண்டியிருக்கும், சில விஷயங்கள் தாமதமாகலாம். விடாமுயற்சி இருந்தால் இதைக் கடந்துவிடலாம்.",
}
RULES_NOTE = ("இதை எப்படிக் கணித்தோம்: வீட்டு அதிபதியின் பலம், அவர் இருக்கும் வீடு, அந்த "
              "வீட்டில் உள்ள கிரகங்கள், குருவின் பார்வை, இப்போது உங்களுக்கு நடக்கும் காலம்.")
STATUS = "இங்கே உள்ள பலன்கள் அனைத்தும் உங்கள் ஜாதகத்தை வைத்தே கணிக்கப்பட்டவை."
LIFE_STATUS = "உங்கள் வாழ்க்கையின் ஒவ்வொரு பகுதிக்கும் உங்கள் ஜாதகம் காட்டுவது இவை."
LIFE_NEEDS_TIME = ("இந்தப் பலன்கள் உங்கள் லக்னத்தை வைத்துச் சொல்லப்படுபவை; அதற்கு உங்கள் பிறந்த நேரம் "
                   "தேவை. முந்தைய பக்கத்துக்குச் சென்று நேரத்தைக் கொடுங்கள். சரியான நேரம் தெரியாவிட்டால் "
                   "'± 15 நிமிடம்' என்பதைத் தேர்ந்தெடுங்கள்.")


def _dasha_name(main: str, sub: str) -> str:
    return f"{STEM[main]} தசை – {PLANET[sub]} புக்தி"


def _fact(mark: str, kind: str, d: tuple) -> str:
    if kind == "strength":
        lord, n, dignity = d
        return f"உங்கள் {n}-ஆம் வீட்டு அதிபதி {PLANET[lord]} {STRENGTH[dignity]}"
    if kind == "lord_sits":
        lord, n, h = d
        tail = "இது உங்களுக்கு நல்ல இடம்" if mark == "+" else "இது சிரமமான இடம்"
        return f"உங்கள் {n}-ஆம் வீட்டு அதிபதி {PLANET[lord]} {h}-ஆம் வீட்டில் இருக்கிறார்; {tail}"
    if kind == "inside":
        names, n = d
        return (f"உங்கள் {n}-ஆம் வீட்டில் {planets_of(names)} இருப்பது இந்த விஷயத்தில் உங்களுக்கு உதவுகிறது" if mark == "+"
                else f"உங்கள் {n}-ஆம் வீட்டில் {planets_of(names)} இருப்பது இந்த விஷயத்தில் உங்களுக்கு எதிராக இருக்கிறது")
    return f"குரு உங்கள் {d[0]}-ஆம் வீட்டைப் பார்க்கிறார்; இது உங்களுக்குப் பாதுகாப்பும் துணையும் தருகிறது"


def _clause(label: str, code: tuple[str, int]) -> str:
    kind, n = code
    return (f"{label} உங்கள் {n}-ஆம் வீட்டுக்கு அதிபதி" if kind == "rules"
            else f"{label} உங்கள் {n}-ஆம் வீட்டில் இருக்கிறார்")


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
        about = (f"இதற்கு உங்கள் {houses_of(houses)}ப் பார்க்கிறோம் "
                 f"({'; '.join(HOUSES[n] for n in houses)}).")
        spot, now_text, next_text = 0, "", ""
        if period:
            main, sub = period
            r_main = en._reason_code(chart, main["lord"], houses)
            r_sub = en._reason_code(chart, sub["lord"], houses)
            spot = (r_main is not None) + (r_sub is not None)
            m_label, s_label = f"தசாநாதன் {PLANET[main['lord']]}", f"புக்திநாதன் {PLANET[sub['lord']]}"
            if spot == 2:
                now_text = (f"இப்போது {_clause(m_label, r_main)}; {_clause(s_label, r_sub)}. "
                            "அதனால் இந்தக் காலத்தில் இந்த விஷயம் பெரும்பாலும் உங்கள் வாழ்க்கையில் மிகவும் முக்கியமாக இருக்கும்.")
            elif spot == 1:
                clause = _clause(m_label, r_main) if r_main else _clause(s_label, r_sub)
                now_text = f"இப்போது {clause}. அதனால் இந்தக் காலத்தில் இந்த விஷயம் பெரும்பாலும் உங்கள் வாழ்க்கையில் முக்கியமாக இருக்கும்."
            else:
                now_text = "இப்போது நடக்கும் காலம் இந்த விஷயத்தைத் தனியாக முன்னுக்குக் கொண்டுவரவில்லை."
            subs = main["antardashas"]
            i = subs.index(sub)
            if i + 1 < len(subs):
                nxt = subs[i + 1]
                r_next = en._reason_code(chart, nxt["lord"], houses)
                if r_next:
                    next_text = (f"{day(nxt['start'])} முதல் {PLANET[nxt['lord']]} புக்தி தொடங்கும்; "
                                 f"{_clause('புக்திநாதன் ' + PLANET[nxt['lord']], r_next)}. "
                                 "அதனால் அப்போது இந்த விஷயம் பெரும்பாலும் உங்கள் வாழ்க்கையில் முன்னுக்கு வரும்.")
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
        headline = (f"இப்போது உங்களுக்கு <b>{_dasha_name(main['lord'], sub['lord'])}</b> நடக்கிறது "
                    f"({day(sub['end'])} வரை). ")
        headline += (f"உங்கள் ஜாதகப்படி, இந்தக் காலத்தில் உங்கள் <b>{', '.join(front)}</b> விஷயங்கள் பெரும்பாலும் முன்னுக்கு வரும்."
                     if front else "இந்தக் காலத்தில் எந்த ஒரு விஷயமும் தனியாக முன்னுக்கு வரவில்லை.")
    else:
        headline = ("இப்போது உங்களுக்கு எந்தத் தசை நடக்கிறது என்று சொல்லுமளவுக்கு உங்கள் பிறந்த நேரம் "
                    "துல்லியமாக இல்லை. ஆனால் கீழே உள்ள ஒவ்வொரு விஷயத்துக்கும் உங்கள் ஜாதகம் சொல்வது பொருந்தும்.")
    return {"available": True, "areas": areas, "headline": headline, "note": "",
            "status": LIFE_STATUS}


def _guide(chart: dict, certainty: str, now) -> dict:
    import readings_charts   # imported here: readings_charts itself imports this module
    return readings_charts.describe(chart, certainty, "ta", now)


def explain(chart: dict, certainty: str, now: datetime) -> dict:
    known = certainty != "unknown"
    facts = chart["birth_time"]["uncertain_facts"]
    sections = []

    if known and "lagna" not in facts:
        sign = chart["lagna"]["sign"]
        lord = en.SIGN_LORDS[SIGNS.index(sign)]
        sections.append({
            "key": "lagna", "title": f"உங்கள் லக்னம்: {SIGN[sign]}",
            "text": f"நீங்கள் {SIGN[sign]} லக்னத்தில் பிறந்தவர். {LAGNA[sign]} "
                    f"உங்கள் லக்னாதிபதி {PLANET[lord]}.",
            "why": f"லக்னம்: {SIGN[sign]} {chart['lagna']['degree']:.1f}°"})
    elif known:
        options = " / ".join(SIGN[s] for s in facts["lagna"])
        sections.append({
            "key": "lagna", "title": f"உங்கள் லக்னம்: {options} ஆக இருக்கலாம்",
            "text": "நீங்கள் பிறந்த நேரம், லக்னம் மாறும் நேரத்துக்கு மிக அருகில் இருக்கிறது; அதனால் "
                    "இதில் எது என்று உறுதியாகச் சொல்ல முடியவில்லை. சரியான நேரம் தெரிந்தால் தெளிவாகும்.",
            "why": "பிறந்த நேரத் தோராய வரம்புக்குள் லக்னம் மாறுகிறது"})

    moon = chart["planets"]["Moon"]
    if "moon_sign" in facts:
        options = " / ".join(SIGN[s] for s in facts["moon_sign"])
        sections.append({
            "key": "moon", "title": f"உங்கள் ராசி: {options} ஆக இருக்கலாம்",
            "text": "நீங்கள் பிறந்த நேரத்தை ஒட்டியே சந்திரன் ராசி மாறியிருக்கிறார்; அதனால் "
                    "உங்கள் ராசியைச் சொல்ல சரியான பிறந்த நேரம் முக்கியம்.",
            "why": "பிறந்த நேரத் தோராய வரம்புக்குள் சந்திரனின் ராசி மாறுகிறது"})
    else:
        sign, star = moon["sign"], moon["nakshatra"]
        sections.append({
            "key": "moon", "title": f"உங்கள் ராசி: {SIGN[sign]}",
            "text": f"நீங்கள் எப்படி உணர்கிறீர்கள், எதற்கு எப்படி எதிர்வினை காட்டுகிறீர்கள் என்பதை ராசி சொல்லும். "
                    f"உங்களுடையது {MOON[sign]}. உங்கள் நட்சத்திரம் {STAR[star['name']]} "
                    f"({star['pada']}-ஆம் பாதம்); நீங்கள் பிறந்தபோது எந்தத் தசையில் வாழ்க்கை தொடங்கியது என்பதை இதுதான் தீர்மானிக்கிறது.",
            "why": f"சந்திரன்: {SIGN[sign]} {moon['degree']:.1f}°, {STAR[star['name']]} பாதம் {star['pada']}"})

    if known and "moon_nakshatra" not in facts:
        period = en._period(chart, now)
        if period:
            main, sub = period
            years = dict(DASHA_YEARS)[main["lord"]]
            sections.append({
                "key": "dasha", "title": f"இப்போது நடப்பது: {_dasha_name(main['lord'], sub['lord'])}",
                "text": f"இப்போது உங்களுக்கு {STEM[main['lord']]} தசை நடக்கிறது (மொத்தம் சுமார் {years} ஆண்டுகள்). "
                        f"{DASHA[main['lord']]} இதற்குள் இப்போது {PLANET[sub['lord']]} புக்தி நடப்பதால், "
                        f"{PLANETS[sub['lord']]} ஆகியவையும் சேர்ந்து பெரும்பாலும் உங்கள் வாழ்க்கையில் முன்னுக்கு வரும். "
                        f"இந்தப் புக்தி {day(sub['end'])} வரை நீடிக்கும்.",
                "why": f"{STEM[main['lord']]} தசை, {PLANET[sub['lord']]} புக்தி"})

    placements = []
    if known and "lagna" not in facts:
        for name, p in chart["planets"].items():
            line = (f"{PLANET[name]} — {p['house']}-ஆம் வீடு ({SIGN[p['sign']]}): "
                    f"உங்கள் {PLANETS[name]} ஆகியவை, {HOUSES[p['house']]} போன்ற விஷயங்களில் வெளிப்படும்.")
            if p["dignity"]:
                line += f" {PLANET[name]} {DIGNITY[p['dignity']]}."
            placements.append(line)
    return {"sections": sections, "placements": placements,
            "life": life_areas(chart, certainty, now),
            "rules": readings_rules.describe(chart, certainty, "ta"),
            "guide": _guide(chart, certainty, now),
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
    (r"ஏழரைச் சனி|ஏழரை சனி|ஏழரைச்சனி|அஷ்டமச் சனி|அஷ்டம சனி|அர்த்தாஷ்டம", " sadesati "),
    (r"எந்த(?:த்)? ?தொழில்|எந்த வேலை|எந்த(?:த்)? ?துறை|பொருந்தும் தொழில்|ஏற்ற தொழில்", " careerfield "),
    (r"தெய்வ|கடவுள்|வணங்க|பரிகார", " deity "),
    (r"நல்ல காலமா|நல்ல நேரமா|காலம் எப்படி|நேரம் எப்படி|நேரம் நல்லா", " goodnow "),
    (r"சொந்தத் தொழில்|சொந்த தொழில்|வியாபார|பிசினஸ்|கடை தொடங்க|கடை வைக்க", " businessfield "),
    (r"வாகன|கார் வாங்க|பைக்|வண்டி", " vehicle "),
    (r"மேற்படிப்பு|படிப்புக்கு|தேர்வு|பட்டப்படிப்பு", " education "),    (r"(\d+)\s*-?\s*(?:ஆம்)?\s*(?:வீடு|வீட்டு|பாவம்|அதிபதி)", r" \1th house "),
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
    (r"சொந்த வீடு|வீடு வாங்க|வீடு கட்ட|மனை வாங்க|நிலம் வாங்க", " home "),
    (r"தொழில்|வேலை|உத்தியோக|பதவி உயர்வு|ப்ரமோஷன்", " career "),
    (r"திருமணம்|திருமணத்|திருமணமா|கல்யாணம்|கல்யாணத்|கல்யாணமா|மணம்", " marriage "),
    (r"பணம்|பண ?வரவு|பண ?நிலை|பணத்தை|பணத்துக்கு|வருமான|சம்பள|சேமிப்பு|செல்வம்", " money "),
    (r"கல்வி|படிப்பு", " education "),
    (r"குழந்தை|பிள்ளை|வாரிசு", " children "),
    (r"உடல்நலம்|ஆரோக்கியம்|நோய்", " health "),
    (r"இல்லம்|சொத்து|தாய்", " home "),
    (r"பயணம்|வெளிநாடு", " travel "),
    (r"தந்தை|அதிர்ஷ்டம்", " fortune "),
    (r"எப்போது|எப்போ|எப்ப(?!\u0b9f)|எந்த வருடம்|எந்த வயதில்|எந்த வயசுல|நடக்குமா|வருமா|கிடைக்குமா|ஆகுமா|பிறக்குமா|"
     r"வாங்குவேனா|போவேனா|எதிர்காலம்|பலிக்குமா|நடக்கும்|கிடைக்கும்|பிறக்கும்|வாங்குவேன்|போவேன்|வாங்கலாமா|கட்டலாமா|போகலாமா|போக முடியுமா|உண்டா|தீரும்", " when will "),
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


NEEDS_TIME = ("இதற்குப் பதில் சொல்ல உங்கள் பிறந்த நேரம் தேவை. முந்தைய பக்கத்துக்குச் சென்று 'உறுதி' அல்லது "
              "'± 15 நிமிடம்' என்பதைத் தேர்ந்தெடுத்து நேரத்தைக் கொடுங்கள்; பிறகு நான் சொல்கிறேன்.")
NO_PREDICTIONS = ("தேதியுடன் தெரிந்துகொள்ள, 'எனக்கு எப்போது திருமணம் நடக்கும்?' என்பது போலக் கேளுங்கள்; "
                  "உங்கள் ஜாதகம் காட்டும் மாதங்களைச் சொல்கிறேன்.")
TOPIC_NAMES = {"business": "சொந்தத் தொழில்", "vehicle": "வாகனம்", "career": "தொழில்", "marriage": "திருமணம்", "money": "பணம்",
               "education": "கல்வி", "children": "குழந்தைகள்", "health": "உடல்நலம்",
               "home": "இல்லம்", "travel": "பயணம்", "fortune": "அதிர்ஷ்டம்"}
SUGGESTIONS = [f"எனக்கு {YEAR} எப்படி இருக்கும்?", "கஷ்டம் எப்போது தீரும்?", "எனக்கு எப்போது திருமணம் நடக்கும்?", "எப்போது குழந்தை பிறக்கும்?",
               "எப்போது நல்ல வேலை கிடைக்கும்?", "எப்போது சொந்த வீடு வாங்குவேன்?",
               "இப்போது எனக்கு நல்ல காலமா?", "எனக்கு ஏழரைச் சனி எப்போது?",
               "எப்போது வெளிநாடு போவேன்?",
               "எப்போது சொந்தத் தொழில் தொடங்கலாம்?", "எப்போது வாகனம் வாங்குவேன்?",
               "எப்போது பணம் சேரும்?", "படிப்புக்கு நல்ல காலம் எப்போது?",
               "இப்போது எந்தத் தெய்வத்தை வணங்க வேண்டும்?", "என் லக்னம் என்ன?", "என் ராசி என்ன?", "எந்தத் தசை நடக்கிறது?",
               "தசை என்றால் என்ன?", "எனக்குச் செவ்வாய் தோஷம் உள்ளதா?",
               "என் ஜாதகத்தில் என்ன யோகங்கள் உள்ளன?", "தொழில் எப்படி?", "சனி பற்றிச் சொல்லுங்கள்",
               "7-ஆம் வீடு என்றால் என்ன?", "எந்தக் கிரகங்கள் வலுவானவை?",
               "என் காலம் எப்போது முடிகிறது?", "நட்சத்திரம் என்றால் என்ன?"]


def greeting() -> dict:
    return {"answer": "வணக்கம்! நான் AI அல்ல; உங்கள் ஜாதகத்தையும் ஜோதிட விதிகளையும் வைத்துப் "
                      "பதில் சொல்கிறேன். இந்தப் பக்கத்தில் உள்ள எதைப் பற்றியும் கேட்கலாம். "
                      "கீழே உள்ள கேள்விகளில் ஒன்றைத் தொட்டுப் பாருங்கள், அல்லது உங்கள் கேள்வியை எழுதுங்கள்.",
            "why": None}


def future() -> dict:
    return {"answer": NO_PREDICTIONS + " உங்கள் ஜாதகத்தில் ஒரு வீடு, கிரகம் அல்லது தசை என்ன "
                      "சொல்கிறது என்று கேளுங்கள்; விளக்குகிறேன்.", "why": None}


def fallback() -> dict:
    return {"answer": "மன்னிக்கவும், இந்தக் கேள்வியை என்னால் சரியாகப் புரிந்துகொள்ள முடியவில்லை. "
                      "திருமணம், குழந்தை, வேலை, சொந்த வீடு, வாகனம், வெளிநாடு, சொந்தத் தொழில், பணம், படிப்பு — இவை எப்போது என்று கேளுங்கள்; "
                      "தேதிகளுடன் சொல்கிறேன். ஏழரைச் சனி, உங்களுக்கு ஏற்ற தொழில், வணங்க வேண்டிய தெய்வம், உங்கள் லக்னம், ராசி, தசை பற்றியும் கேட்கலாம். "
                      "கீழே உள்ள கேள்விகளில் ஒன்றைத் தொட்டுப் பாருங்கள்.", "why": None}


def _describe_house(c, n: int) -> str:
    h = c.house(n)
    who = (f"இதில் {planets_of(h['inside'])} {'இருக்கின்றனர்' if len(h['inside']) > 1 else 'இருக்கிறார்'}" if h["inside"]
           else "இதில் கிரகம் எதுவும் இல்லை")
    lord = h["lord_at"]
    return (f"{n}-ஆம் வீடு {HOUSES[n]} பற்றியது. உங்கள் ஜாதகத்தில் இது {SIGN[h['sign']]} ராசி; {who}. "
            f"இதன் அதிபதி {PLANET[h['lord']]}, {SIGN[lord['sign']]} ராசியில், "
            f"உங்கள் {lord['house']}-ஆம் வீட்டில் இருக்கிறார்.")


def house_answer(c, n: int) -> dict:
    if not c.houses_known:
        return {"answer": f"{n}-ஆம் வீடு {HOUSES[n]} பற்றியது. உங்கள் ஜாதகத்தில் அதில் எந்த ராசி, எந்தக் கிரகங்கள் "
                          "இருக்கின்றன என்று சொல்ல, உங்கள் சரியான பிறந்த நேரம் தேவை.", "why": None}
    return {"answer": _describe_house(c, n),
            "why": f"லக்னத்திலிருந்து {n}-ஆம் வீடு"}


def planet(c, name: str, question: str = "") -> dict:
    p = c.chart["planets"][name]
    text = f"{PLANET[name]} — {PLANETS[name]} ஆகியவற்றுக்குக் காரகர். உங்கள் ஜாதகத்தில் இவர் {SIGN[p['sign']]} ராசியில்"
    if c.houses_known:
        text += f", உங்கள் {p['house']}-ஆம் வீட்டில் ({HOUSES[p['house']]})"
    text += " இருக்கிறார்."
    if p["dignity"]:
        text += f" இது {DIGNITY[p['dignity']]}."
    if p["retrograde"] and name not in ("Rahu", "Ketu"):
        text += " இவர் வக்கிரத்தில் இருக்கிறார் — பூமியிலிருந்து பார்க்கும்போது பின்னோக்கிச் செல்வது போலத் தெரிவார்."
    if en.JUDGING.search(question):
        text += (" இவர் உங்களுக்கு நல்லவரா கெட்டவரா என்பதை இவர் ஒருவரை மட்டும் வைத்துச் சொல்ல முடியாது; "
                 "மேலே உள்ள 'வாழ்க்கைப் பலன்கள்' பகுதியில் முழுப் படம் இருக்கிறது.")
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
        return {"answer": f"{label} பற்றிச் சொல்ல {'; '.join(HOUSES[n] for n in houses)} "
                          "ஆகியவற்றைப் பார்ப்போம். உங்கள் ஜாதகத்தில் இவை எப்படி இருக்கின்றன என்று சொல்ல, "
                          "உங்கள் சரியான பிறந்த நேரம் தேவை.", "why": None}
    lines = [f"{label} பற்றிச் சொல்ல, உங்கள் {houses_of(houses)}ப் பார்க்கிறோம்."]
    lines += [_describe_house(c, n) for n in houses]
    lines.append(NO_PREDICTIONS)
    if future_question and c.dasha_known:
        main, sub = en._period(c.chart, c.now) or (None, None)
        if main:
            lines.append(f"காலத்தைப் பொறுத்தவரை, {day(sub['end'])} வரை உங்களுக்கு "
                         f"{_dasha_name(main['lord'], sub['lord'])} நடக்கிறது.")
    return {"answer": "\n".join(lines), "why": "வீடுகள் " + ", ".join(map(str, houses))}


def dasha(c, question: str) -> dict:
    if not c.dasha_known:
        return {"answer": NEEDS_TIME, "why": None}
    period = en._period(c.chart, c.now)
    if not period:
        return {"answer": "இன்றைய தேதிக்கு உங்களுக்கு எந்தத் தசை நடக்கிறது என்று கண்டுபிடிக்க முடியவில்லை.", "why": None}
    main, sub = period
    if re.search(r"\bnext\b|\bafter\b", question):
        subs = main["antardashas"]
        i = subs.index(sub)
        if i + 1 < len(subs):
            nxt = subs[i + 1]
            text = (f"இப்போது நடக்கும் {PLANET[sub['lord']]} புக்தி முடிந்ததும், {day(nxt['start'])} முதல் "
                    f"அதே {STEM[main['lord']]} தசைக்குள் {PLANET[nxt['lord']]} புக்தி தொடங்கும். "
                    f"அப்போது {PLANETS[nxt['lord']]} ஆகியவை பெரும்பாலும் உங்கள் வாழ்க்கையில் முன்னுக்கு வரும்.")
        else:
            text = f"உங்கள் {STEM[main['lord']]} தசை {day(main['end'])} அன்று முடிகிறது."
        return {"answer": text, "why": f"{_dasha_name(main['lord'], sub['lord'])}, {day(sub['end'])} வரை"}
    if re.search(r"\bend|\buntil\b|\bhow long\b|\bwhen\b", question):
        return {"answer": f"உங்களுக்கு இப்போது நடக்கும் {PLANET[sub['lord']]} புக்தி {day(sub['end'])} அன்று முடியும். "
                          f"{STEM[main['lord']]} தசை முழுவதும் {day(main['end'])} அன்று முடியும்.",
                "why": _dasha_name(main["lord"], sub["lord"])}
    s = c.sections["dasha"]
    return {"answer": s["text"], "why": s["why"]}


def strength(c) -> dict:
    strong = [f"{PLANET[n]} ({DIGNITY_SHORT[p['dignity']]})"
              for n, p in c.chart["planets"].items() if p["dignity"]]
    back = [PLANET[n] for n, p in c.chart["planets"].items()
            if p["retrograde"] and n not in ("Rahu", "Ketu")]
    text = (f"உங்கள் ஜாதகத்தில் தனி நிலையில் இருக்கும் கிரகங்கள்: {', '.join(strong)}." if strong
            else "உங்கள் ஜாதகத்தில் எந்தக் கிரகமும் உச்சம், ஆட்சி அல்லது நீசத்தில் இல்லை.")
    if back:
        text += f" வக்கிரத்தில் இருப்பவை: {', '.join(back)}."
    return {"answer": text, "why": "கிரக நிலைகள்"}


def term(key: str) -> dict:
    _, name, meaning = next(g for g in GLOSSARY if g[0] == key)
    return {"answer": f"{name}: {meaning}", "why": None}


def section(c, key: str) -> dict:
    s = c.sections.get(key)
    if s:   # the ராசி text describes the sign without naming it, so the title goes first
        return {"answer": f"{s['title']}.\n{s['text']}" if key == "moon" else s["text"], "why": s["why"]}
    if key == "lagna":
        return {"answer": NEEDS_TIME, "why": None}
    return {"answer": "நீங்கள் பிறந்த நேரத்தை ஒட்டியே சந்திரன் ராசி மாறுகிறார்; உங்கள் சரியான பிறந்த நேரம் "
                      "தெரியும் வரை உங்கள் ராசி எது என்று என்னால் உறுதியாகச் சொல்ல முடியாது.", "why": None}


def dosham(c, which=None) -> dict:
    return readings_rules.chat_dosham(c.rules, "ta", which)


def yogas(c) -> dict:
    return readings_rules.chat_yogas(c.rules, "ta")


def panchangam(c) -> dict:
    return readings_rules.chat_panchangam(c.rules, "ta")


# The English matcher calls these names.
house = house_answer
