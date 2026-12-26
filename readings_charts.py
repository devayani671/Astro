"""The guide on the Birth charts page: how to read the two charts, what stands
out in them, and which part of life each house covers.

No AI: every sentence is fixed text, and the chart only decides WHICH
sentences appear. Facts that need a birth time are left out when the time is
unknown or too close to a sign change to be sure."""

import readings
import readings_ta
from engine.constants import PLANETS_TA, SIGNS, SIGNS_TA, SIGN_LORDS

STRONG = ("exalted", "moolatrikona", "own")
# Planets that are shown as "turning back" only for the five true planets.
RETRO_PLANETS = ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")

TEXT = {
    "en": {
        "steps_title": "What am I looking at?",
        "steps_intro": "A birth chart is a map of the sky at the moment you were born, drawn as 12 boxes. Here is how to read it:",
        "hint": "Tap any planet or box in the charts above to see what it means for you.",
        "steps": [
            "Find the highlighted box. It is your lagna, the sign that was rising when you were born. The houses are counted from there, going clockwise.",
            "Each short name is a planet (see the key below). A planet stands in the box of the sign it was in at your birth.",
            "The planet tells you what kind of energy is at work. The house it stands in tells you which part of life it touches.",
        ],
        "key_title": "Key to the short names",
        "findings_title": "What your charts show",
        "findings_note": "These are traditional readings of your chart. They show tendencies, not certainties.",
        "needs_time": "The houses and the points about your lagna need a birth time that is exact enough to know your lagna. Planets and signs are shown above.",
        "lord_title": "Your lagna lord is in house {h}",
        "lord_text": "Your lagna is {sign}, ruled by {lord}. The lagna lord is the main planet of your chart. Yours stands in house {h} ({area}), so tradition says your energy tends to go there.",
        "lord_why": "Lagna {sign}, lord {lord}, in house {h}",
        "strong_title": "Planets in a strong position",
        "strong_text": "{names}. A planet in its own, exalted or very strong sign finds its themes come more easily.",
        "strong_why": "Dignity: {why}",
        "weak_title": "Planets that need extra effort",
        "weak_text": "{names}. A planet in a weaker sign (debilitated) tends to need more effort or patience in its themes. It is not a verdict; other parts of the chart can help.",
        "weak_why": "Debilitated: {why}",
        "varg_title": "Planets that are strong in both charts",
        "varg_text": "{names} {stand} in the same sign in your Rasi and Navamsa charts. Tradition calls this vargottama and treats such a planet as especially steady.",
        "varg_why": "Same sign in Rasi and Navamsa: {why}",
        "busy_title": "A busy house: house {n}",
        "busy_text": "{names} all stand in house {n} ({area}). Many planets in one house put a lot of focus on that part of life.",
        "busy_why": "House {n}: {names}",
        "retro_title": "Planets moving backwards",
        "retro_text": "{names} appeared to move backwards (retrograde) at your birth. Tradition reads this as that planet's themes working more inwardly or taking longer.",
        "retro_why": "Retrograde: {why}",
        "nav_title": "Marriage and inner strength (Navamsa)",
        "nav_text": "In your Navamsa chart the rising sign is {nav_lagna}, and Venus, the planet of relationships, stands in {venus}. Tradition uses the Navamsa to read marriage and the inner strength that grows with age.",
        "nav_why": "Navamsa lagna {nav_lagna}, Venus in {venus}",
        "houses_title": "Your 12 houses",
        "houses_note": "Count your houses from your lagna. This table shows which sign is in each house, which planets stand there, and what part of life it covers.",
        "house": "House", "sign": "Sign", "planets": "Planets", "covers": "Covers", "empty": "none",
        "uses_title": "What you can do with this",
        "uses": [
            {"text": "See when things are likely to feel easier or harder: your dasha periods and your forecast month by month.", "links": [["#kundli/dasha", "Dasha & timing"], ["#calendar", "Your future forecast"]]},
            {"text": "Check marriage compatibility. It starts from the Moon's birth star shown in these charts.", "links": [["#match", "Marriage matching"]]},
            {"text": "Read what the chart suggests for career, money, marriage, home and learning.", "links": [["#kundli/life", "Life analysis"]]},
            {"text": "Save your whole horoscope as a PDF and show it to an astrologer you trust, so you can ask about the points that matter to you.", "print": "Download as PDF"},
        ],
        "and": " and ",
    },
    "ta": {
        "steps_title": "இந்தக் கட்டங்களை எப்படிப் படிப்பது?",
        "steps_intro": "நீங்கள் பிறந்த அந்த நொடியில் வானம் எப்படி இருந்ததோ, அதன் படம்தான் இந்த ஜாதகக் கட்டம். 12 கட்டங்களாக வரையப்பட்டிருக்கும். இதை இப்படிப் படியுங்கள்:",
        "hint": "மேலே உள்ள கட்டங்களில் ஏதாவது ஒரு கிரகத்தையோ கட்டத்தையோ தொட்டுப் பாருங்கள்; அது உங்களுக்கு என்ன சொல்கிறது என்று தெரியும்.",
        "steps": [
            "நிறம் தீட்டிய கட்டம்தான் உங்கள் லக்னம் — நீங்கள் பிறந்தபோது கிழக்கில் உதித்துக்கொண்டிருந்த ராசி. அங்கிருந்து கடிகாரச் சுற்றில் வீடுகளை எண்ணுங்கள்.",
            "கட்டங்களில் உள்ள ஒவ்வொரு சுருக்கப் பெயரும் ஒரு கிரகம் (கீழே விளக்கம் உள்ளது). நீங்கள் பிறந்தபோது அந்தக் கிரகம் எந்த ராசியில் இருந்ததோ, அந்தக் கட்டத்தில் அது இருக்கும்.",
            "கிரகம் எந்த வகையான சக்தி என்பதைச் சொல்லும்; அது இருக்கும் வீடு, அந்தச் சக்தி உங்கள் வாழ்க்கையின் எந்தப் பகுதியில் வேலை செய்கிறது என்பதைச் சொல்லும்.",
        ],
        "key_title": "சுருக்கப் பெயர்கள் — எது எந்தக் கிரகம்?",
        "findings_title": "உங்கள் ஜாதகம் சொல்வது",
        "findings_note": "ஜோதிட மரபுப்படி உங்கள் ஜாதகத்தைப் பார்த்துச் சொன்னவை இவை. உங்கள் வாழ்க்கை எந்தப் பக்கம் சாய்கிறது என்பதைக் காட்டுகின்றன; இதுதான் நடக்கும் என்று உறுதியாகச் சொல்பவை அல்ல.",
        "needs_time": "வீடுகளையும் லக்னம் சார்ந்த விஷயங்களையும் சொல்ல, உங்கள் பிறந்த நேரம் சரியாகத் தெரிய வேண்டும். கிரகங்களும் ராசிகளும் மேலே காட்டப்பட்டுள்ளன.",
        "lord_title": "உங்கள் லக்னாதிபதி {h}-ஆம் வீட்டில் இருக்கிறார்",
        "lord_text": "உங்கள் லக்னம் {sign}; அதன் அதிபதி {lord}. உங்கள் ஜாதகத்திலேயே மிக முக்கியமான கிரகம் இவர்தான். இவர் உங்கள் {h}-ஆம் வீட்டில் ({area}) இருக்கிறார். அதனால் உங்கள் கவனமும் உழைப்பும் பெரும்பாலும் இந்த விஷயங்களை நோக்கியே போகும் என்று மரபு சொல்கிறது.",
        "lord_why": "லக்னம் {sign}, அதிபதி {lord}, {h}-ஆம் வீடு",
        "strong_title": "உங்கள் ஜாதகத்தில் பலமாக இருக்கும் கிரகங்கள்",
        "strong_text": "{names}. ஆட்சி, உச்சம் அல்லது மூலத்திரிகோணத்தில் இருக்கும் கிரகம் தன் நன்மைகளை உங்களுக்கு எளிதாகத் தரும்.",
        "strong_why": "நிலை: {why}",
        "weak_title": "கொஞ்சம் கூடுதல் முயற்சி கேட்கும் கிரகங்கள்",
        "weak_text": "{names}. நீசம் பெற்ற கிரகத்தின் நன்மைகளைப் பெற நீங்கள் கொஞ்சம் கூடுதலாக உழைக்கவும் பொறுமையாக இருக்கவும் வேண்டியிருக்கும். இது இறுதித் தீர்ப்பு அல்ல; ஜாதகத்தின் மற்ற பகுதிகள் இதை ஈடுகட்டலாம்.",
        "weak_why": "நீசம்: {why}",
        "varg_title": "இரண்டு கட்டங்களிலும் ஒரே ராசியில் இருக்கும் கிரகங்கள்",
        "varg_text": "{stand}{names} — இவை உங்கள் ராசிக் கட்டத்திலும் நவாம்சத்திலும் ஒரே ராசியில் இருக்கின்றன. இதை வர்கோத்தமம் என்பார்கள்; இப்படி இருக்கும் கிரகம் மிகவும் நிலையாகப் பலன் தரும் என்று மரபு சொல்கிறது.",
        "varg_why": "ராசி, நவாம்சம் இரண்டிலும் ஒரே ராசி: {why}",
        "busy_title": "பல கிரகங்கள் கூடியிருக்கும் வீடு: {n}-ஆம் வீடு",
        "busy_text": "{names} ஆகிய கிரகங்கள் அனைத்தும் உங்கள் {n}-ஆம் வீட்டில் ({area}) இருக்கின்றன. ஒரே வீட்டில் இத்தனை கிரகங்கள் இருப்பதால், உங்கள் வாழ்க்கையில் இந்தப் பகுதி மிக முக்கிய இடம் பிடிக்கும்.",
        "busy_why": "{n}-ஆம் வீடு: {names}",
        "retro_title": "வக்கிரத்தில் இருக்கும் கிரகங்கள்",
        "retro_text": "நீங்கள் பிறந்தபோது {names} பின்னோக்கிச் செல்வது போலத் தெரிந்தன (வக்கிரம்). இப்படிப்பட்ட கிரகங்களின் பலன்கள் வெளியே தெரிவதைவிட உங்களுக்குள் அதிகம் வேலை செய்யும், அல்லது கொஞ்சம் தாமதமாக வரும் என்று மரபு சொல்கிறது.",
        "retro_why": "வக்கிரம்: {why}",
        "nav_title": "திருமணமும் உள்ளார்ந்த பலமும் (நவாம்சம்)",
        "nav_text": "உங்கள் நவாம்சக் கட்டத்தில் லக்னம் {nav_lagna}. உறவுகளுக்குக் காரகரான சுக்கிரன் {venus} ராசியில் இருக்கிறார். திருமண வாழ்க்கையையும், வயது ஏற ஏற உங்களுக்குள் வளரும் பலத்தையும் பார்க்க மரபு நவாம்சத்தைத்தான் பயன்படுத்துகிறது.",
        "nav_why": "நவாம்ச லக்னம் {nav_lagna}, சுக்கிரன் {venus}",
        "houses_title": "உங்கள் 12 வீடுகள்",
        "houses_note": "உங்கள் லக்னத்திலிருந்து வீடுகளை எண்ணுங்கள். ஒவ்வொரு வீட்டிலும் எந்த ராசி, எந்தக் கிரகங்கள் இருக்கின்றன, அந்த வீடு உங்கள் வாழ்க்கையின் எந்தப் பகுதி என்பதை இந்த அட்டவணை காட்டுகிறது.",
        "house": "வீடு", "sign": "ராசி", "planets": "கிரகங்கள்", "covers": "எதைப் பற்றியது", "empty": "இல்லை",
        "uses_title": "இதைக் கொண்டு நீங்கள் என்ன செய்யலாம்?",
        "uses": [
            {"text": "உங்களுக்கு எப்போது காலம் சாதகமாக இருக்கும், எப்போது கடினமாக இருக்கும் என்று பாருங்கள்: தசா காலங்களும், மாதவாரியாக உங்கள் நல்ல காலமும்.", "links": [["#kundli/dasha", "தசை & காலம்"], ["#calendar", "உங்கள் எதிர்காலப் பலன்"]]},
            {"text": "திருமணப் பொருத்தம் பாருங்கள். இந்தக் கட்டத்தில் உள்ள உங்கள் சந்திர நட்சத்திரத்தை வைத்தே பொருத்தம் கணக்கிடப்படும்.", "links": [["#match", "திருமணப் பொருத்தம்"]]},
            {"text": "உங்கள் தொழில், பணம், திருமணம், குடும்பம், கல்வி பற்றி ஜாதகம் என்ன சொல்கிறது என்று படியுங்கள்.", "links": [["#kundli/life", "வாழ்க்கைப் பலன்கள்"]]},
            {"text": "உங்கள் முழு ஜாதகத்தையும் PDF-ஆகச் சேமித்து, நீங்கள் நம்பும் ஜோதிடரிடம் காட்டுங்கள்; உங்களுக்கு முக்கியமான விஷயங்களைப் பற்றி அவரிடம் விரிவாகக் கேட்கலாம்.", "print": "PDF-ஆகப் பதிவிறக்குங்கள்"},
        ],
        "and": ", ",
    },
}

DETAIL = {
    "en": {
        "labels": ["What it represents", "Where it is placed", "What that traditionally means", "How it relates to your horoscope"],
        "close": "Close",
        "kinds": {"kendra": "a pillar house (kendra): matters here are visible and carry weight in life",
                  "trikona": "a luck house (trikona): traditionally supportive",
                  "dusthana": "a challenge house (dusthana): it asks for effort or brings change",
                  "upachaya": "a growth house (upachaya): it tends to improve with time"},
        "areas": {"career": "career", "money": "money", "relationships": "marriage and relationships", "home": "home", "learning": "learning"},
        "p_rep": "{p} stands for {means}.",
        "p_placed": "{p} is in {sign} at {deg}°, in the {star} star (part {pada}){house}.",
        "p_house": ", in house {h} ({area})",
        "p_moon": " Your Moon is close to a sign change, so its sign could be either one; your exact birth time will settle it.",
        "p_mean": "Traditionally, a planet in house {h} brings its themes ({means}) into {area}.",
        "p_nohouse": "We cannot say which house {p} is in without an exact enough birth time, so its meaning by house is left out.",
        "p_dig": "{p} {dig}.",
        "p_retro": "{p} appeared to move backwards (retrograde) at your birth. Tradition reads this as its themes working more inwardly or taking longer.",
        "r_rules": "{p} rules {houses} in your chart.",
        "r_house": "house {h} ({area})",
        "r_lord": "{p} is your lagna lord, the main planet of your chart.",
        "r_main": "{p} is running your main period (dasha) until {date}.",
        "r_sub": "{p} is running your current sub-period until {date}.",
        "r_nav": "In your Navamsa chart {p} stands in {d9}.",
        "r_varg": " That is the same sign as in the Rasi chart (vargottama), which tradition treats as steady.",
        "r_nodes": "{p} is a shadow point, not a physical planet. It has no sign of its own to rule, so tradition reads it by where it stands.",
        "h_rep": "House {n} is about {area}.",
        "h_kind": " Traditionally it is {kinds}.",
        "h_placed": "House {n} is the sign {sign}. Its ruler, {lord}, stands in house {h} ({harea}).",
        "h_inside": "{names} {stand} here. Their themes show up in {area}. {themes}",
        "h_empty": "No planet stands here. An empty house is normal. Read it through its ruler, {lord}, which stands in house {h}.",
        "h_theme": "{p}: {means}.",
        "h_count": "Counted from your lagna, this is house {n}.",
        "h_first": "This is your lagna house: the starting point from which every other house is counted. Your lagna is {sign}.",
        "h_used": "It is one of the houses used for your {areas} reading.",
    },
    "ta": {
        "labels": ["இது எதைக் குறிக்கிறது?", "உங்கள் ஜாதகத்தில் எங்கே இருக்கிறது?", "இதற்கு மரபு சொல்லும் பொருள்", "உங்கள் ஜாதகத்தில் இதன் பங்கு"],
        "close": "மூடு",
        "kinds": {"kendra": "கேந்திர வீடு (தூண் போன்ற வீடு): இங்கே உள்ளவை உங்கள் வாழ்க்கையில் வெளிப்படையாகத் தெரியும், அதிக எடை கொண்டவை",
                  "trikona": "திரிகோண வீடு (அதிர்ஷ்ட வீடு): மரபுப்படி உங்களுக்குத் துணை நிற்கும் வீடு",
                  "dusthana": "துஸ்தான வீடு (சவாலான வீடு): இங்கே முயற்சியும் சில மாற்றங்களும் தேவைப்படும்",
                  "upachaya": "உபசய வீடு (வளரும் வீடு): காலம் போகப் போக இதன் பலன்கள் மேம்படும்"},
        "areas": {"career": "தொழில்", "money": "பணம்", "relationships": "திருமணம், உறவுகள்", "home": "குடும்பம்", "learning": "கல்வி"},
        "p_rep": "{p} — {means} ஆகியவற்றுக்குக் காரகர்.",
        "p_placed": "உங்கள் ஜாதகத்தில் {p} {sign} ராசியில் {deg}°-இல், {star} நட்சத்திரம் {pada}-ஆம் பாதத்தில்{house} இருக்கிறார்.",
        "p_house": ", {h}-ஆம் வீட்டில் ({area})",
        "p_moon": " உங்கள் சந்திரன் ராசி மாறும் நேரத்துக்கு மிக அருகில் இருக்கிறார்; அதனால் இந்த இரண்டு ராசிகளில் எதுவாகவும் இருக்கலாம். சரியான பிறந்த நேரம் தெரிந்தால் இது தெளிவாகும்.",
        "p_mean": "{h}-ஆம் வீட்டில் இருக்கும் கிரகம், தன் இயல்புகளை ({means}) உங்கள் {area} விஷயங்களில் கொண்டுவரும் என்று மரபு சொல்கிறது.",
        "p_nohouse": "உங்கள் பிறந்த நேரம் போதுமான அளவு துல்லியமாக இல்லாததால், {p} எந்த வீட்டில் இருக்கிறார் என்று சொல்ல முடியவில்லை. அதனால் வீட்டின்படி பலனைத் தரவில்லை.",
        "p_dig": "{p} {dig}.",
        "p_retro": "நீங்கள் பிறந்தபோது {p} பின்னோக்கிச் செல்வது போலத் தெரிந்தார் (வக்கிரம்). இதனால் இவரது பலன்கள் வெளியே தெரிவதைவிட உங்களுக்குள் அதிகம் வேலை செய்யும், அல்லது கொஞ்சம் தாமதமாக வரும் என்று மரபு சொல்கிறது.",
        "r_rules": "உங்கள் ஜாதகத்தில் {p} {houses} ஆட்சி செய்கிறார்.",
        "r_house": "{h}-ஆம் வீட்டை ({area})",
        "r_lord": "{p}தான் உங்கள் லக்னாதிபதி — உங்கள் ஜாதகத்தின் மிக முக்கியமான கிரகம்.",
        "r_main": "இப்போது உங்களுக்கு நடப்பது {p} தசை; இது {date} வரை நீடிக்கும்.",
        "r_sub": "இப்போது உங்களுக்கு நடப்பது {p} புக்தி; இது {date} வரை நீடிக்கும்.",
        "r_nav": "உங்கள் நவாம்சக் கட்டத்தில் {p} {d9} ராசியில் இருக்கிறார்.",
        "r_varg": " ராசிக் கட்டத்திலும் இதே ராசிதான் (வர்கோத்தமம்); இப்படி இருந்தால் கிரகம் நிலையாகப் பலன் தரும் என்று மரபு சொல்கிறது.",
        "r_nodes": "{p} ஒரு நிழல் கிரகம்; கண்ணுக்குத் தெரியும் கோள் அல்ல. இதற்கென்று சொந்த ராசி கிடையாது; அதனால் இது எங்கே இருக்கிறது என்பதை வைத்தே மரபு இதன் பலனைச் சொல்கிறது.",
        "h_rep": "{n}-ஆம் வீடு உங்கள் {area} பற்றியது.",
        "h_kind": " மரபுப்படி இது {kinds}.",
        "h_placed": "உங்கள் {n}-ஆம் வீடு {sign} ராசி. இதன் அதிபதி {lord}, உங்கள் {h}-ஆம் வீட்டில் ({harea}) இருக்கிறார்.",
        "h_inside": "{names} இந்த வீட்டில் இருக்கின்றனர். இவர்களின் பலன்கள் உங்கள் {area} விஷயங்களில் வெளிப்படும். {themes}",
        "h_empty": "இந்த வீட்டில் கிரகம் எதுவும் இல்லை — இது சாதாரணமானதுதான். இதன் அதிபதி {lord} இருக்கும் {h}-ஆம் வீட்டை வைத்து இதன் பலனைப் புரிந்துகொள்ளலாம்.",
        "h_theme": "{p}: {means}.",
        "h_count": "உங்கள் லக்னத்திலிருந்து எண்ணினால் இது {n}-ஆம் வீடு.",
        "h_first": "இதுதான் உங்கள் லக்ன வீடு; மற்ற எல்லா வீடுகளும் இங்கிருந்துதான் எண்ணப்படுகின்றன. உங்கள் லக்னம் {sign}.",
        "h_used": "உங்கள் {areas} பலன்களைச் சொல்லப் பயன்படும் வீடுகளில் இதுவும் ஒன்று.",
    },
}
KIND_HOUSES = {"kendra": (1, 4, 7, 10), "trikona": (1, 5, 9), "dusthana": (6, 8, 12), "upachaya": (3, 6, 10, 11)}

DIGNITY_NAME = {
    "en": {"exalted": "exalted", "moolatrikona": "moolatrikona", "own": "own sign", "debilitated": "debilitated"},
    "ta": {"exalted": "உச்சம்", "moolatrikona": "மூலத்திரிகோணம்", "own": "ஆட்சி", "debilitated": "நீசம்"},
}


def _join(items: list[str], lang: str) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + TEXT[lang]["and"] + items[-1]


def describe(chart: dict, certainty: str, lang: str = "en", now=None) -> dict:
    """The guide for the Birth charts page, in "en" or "ta"."""
    t = TEXT[lang]
    houses_en, houses_ta = readings.HOUSES, readings_ta.HOUSES
    area = (houses_ta if lang == "ta" else houses_en)
    planets_meaning = readings_ta.PLANETS if lang == "ta" else readings.PLANETS
    sign_name = (lambda s: SIGNS_TA[SIGNS.index(s)]) if lang == "ta" else (lambda s: s)
    pname = (lambda p: PLANETS_TA[p]) if lang == "ta" else (lambda p: p)

    known = certainty != "unknown"
    facts = chart["birth_time"]["uncertain_facts"]
    lagna_sure = known and "lagna" not in facts
    # If the Moon is close to a sign change at the birth time, do not read facts from its sign.
    moon_unsure = "moon_sign" in facts
    planets = chart["planets"]
    sure = {p: v for p, v in planets.items() if not (p == "Moon" and moon_unsure)}
    findings = []

    if lagna_sure:
        sign = chart["lagna"]["sign"]
        lord = SIGN_LORDS[SIGNS.index(sign)]
        h = planets[lord]["house"]
        findings.append({"key": "lord", "title": t["lord_title"].format(h=h),
                         "text": t["lord_text"].format(sign=sign_name(sign), lord=pname(lord), h=h, area=area[h]),
                         "why": t["lord_why"].format(sign=sign_name(sign), lord=pname(lord), h=h)})

    strong = [(p, v["dignity"]) for p, v in sure.items() if v["dignity"] in STRONG]
    if strong:
        names = _join([f"{pname(p)} ({DIGNITY_NAME[lang][d]})" for p, d in strong], lang)
        why = ", ".join(f"{pname(p)}: {sign_name(planets[p]['sign'])}" for p, _ in strong)
        findings.append({"key": "strong", "title": t["strong_title"],
                         "text": t["strong_text"].format(names=names), "why": t["strong_why"].format(why=why)})

    weak = [p for p, v in sure.items() if v["dignity"] == "debilitated"]
    if weak:
        why = ", ".join(f"{pname(p)}: {sign_name(planets[p]['sign'])}" for p in weak)
        findings.append({"key": "weak", "title": t["weak_title"],
                         "text": t["weak_text"].format(names=_join([pname(p) for p in weak], lang)),
                         "why": t["weak_why"].format(why=why)})

    if known:
        varg = [p for p, v in sure.items() if v["sign"] == v["d9_sign"]]
        if varg:
            why = ", ".join(f"{pname(p)}: {sign_name(planets[p]['sign'])}" for p in varg)
            findings.append({"key": "varg", "title": t["varg_title"],
                             "text": t["varg_text"].format(names=_join([pname(p) for p in varg], lang),
                                                          stand="stands" if len(varg) == 1 else "stand") if lang == "en"
                             else t["varg_text"].format(names=_join([pname(p) for p in varg], lang), stand=""),
                             "why": t["varg_why"].format(why=why)})

    if lagna_sure:
        by_house: dict[int, list[str]] = {}
        for p, v in sure.items():
            by_house.setdefault(v["house"], []).append(p)
        for n, inside in sorted(by_house.items()):
            if len(inside) >= 3:
                names = _join([pname(p) for p in inside], lang)
                findings.append({"key": f"busy{n}", "title": t["busy_title"].format(n=n),
                                 "text": t["busy_text"].format(names=names, n=n, area=area[n]),
                                 "why": t["busy_why"].format(n=n, names=names)})

    retro = [p for p in RETRO_PLANETS if planets[p]["retrograde"]]
    if retro:
        why = ", ".join(f"{pname(p)}: {sign_name(planets[p]['sign'])}" for p in retro)
        findings.append({"key": "retro", "title": t["retro_title"],
                         "text": t["retro_text"].format(names=_join([pname(p) for p in retro], lang)),
                         "why": t["retro_why"].format(why=why)})

    if lagna_sure:
        nav_lagna = sign_name(chart["lagna"]["d9_sign"])
        venus = sign_name(planets["Venus"]["d9_sign"])
        findings.append({"key": "navamsa", "title": t["nav_title"],
                         "text": t["nav_text"].format(nav_lagna=nav_lagna, venus=venus),
                         "why": t["nav_why"].format(nav_lagna=nav_lagna, venus=venus)})

    houses = []
    if lagna_sure:
        start = SIGNS.index(chart["lagna"]["sign"])
        for n in range(1, 13):
            sign = SIGNS[(start + n - 1) % 12]
            inside = [pname(p) + ("?" if p == "Moon" and moon_unsure else "") for p, v in planets.items() if v["house"] == n]
            houses.append({"n": n, "sign": sign_name(sign), "planets": inside, "means": area[n]})

    details = _details(chart, lang, lagna_sure, known, moon_unsure, now)
    legend = [{"planet": p, "name": pname(p), "means": planets_meaning[p]} for p in planets]
    return {"steps_title": t["steps_title"], "steps": t["steps"], "key_title": t["key_title"], "legend": legend,
            "findings_title": t["findings_title"], "findings_note": t["findings_note"], "findings": findings,
            "needs_time": None if lagna_sure else t["needs_time"],
            "houses_title": t["houses_title"], "houses_note": t["houses_note"], "houses": houses,
            "houses_labels": [t["house"], t["sign"], t["planets"], t["covers"]], "empty": t["empty"],
            "uses_title": t["uses_title"], "uses": t["uses"],
            "steps_intro": t["steps_intro"], "hint": t["hint"], "details": details,
            "detail_labels": DETAIL[lang]["labels"], "detail_close": DETAIL[lang]["close"]}


def _details(chart: dict, lang: str, lagna_sure: bool, known: bool, moon_unsure: bool, now) -> dict:
    """What to show when someone taps a planet or a house in the charts."""
    from rulebook.timing import AREA_HOUSES
    d = DETAIL[lang]
    is_ta = lang == "ta"
    area = readings_ta.HOUSES if is_ta else readings.HOUSES
    means = readings_ta.PLANETS if is_ta else readings.PLANETS
    dignity = readings_ta.DIGNITY if is_ta else readings.DIGNITY
    sign_name = (lambda s: SIGNS_TA[SIGNS.index(s)]) if is_ta else (lambda s: s)
    pname = (lambda p: PLANETS_TA[p]) if is_ta else (lambda p: p)
    planets = chart["planets"]
    lagna_idx = SIGNS.index(chart["lagna"]["sign"]) if lagna_sure else None
    period = None
    if known and now is not None:
        period = readings._period(chart, now)
    date = lambda iso: iso[:10]

    out_planets = {}
    for p, v in planets.items():
        star = v["nakshatra"]
        house = d["p_house"].format(h=v["house"], area=area[v["house"]]) if lagna_sure else ""
        placed = d["p_placed"].format(p=pname(p), sign=sign_name(v["sign"]), deg=f"{v['degree']:.1f}",
                                      star=star["name_ta"] if is_ta else star["name"], pada=star["pada"], house=house)
        if p == "Moon" and moon_unsure:
            placed += d["p_moon"]
        meaning = []
        if lagna_sure:
            meaning.append(d["p_mean"].format(h=v["house"], means=means[p], area=area[v["house"]]))
        else:
            meaning.append(d["p_nohouse"].format(p=pname(p)))
        if v["dignity"]:
            meaning.append(d["p_dig"].format(p=pname(p), dig=dignity[v["dignity"]]))
        if p in RETRO_PLANETS and v["retrograde"]:
            meaning.append(d["p_retro"].format(p=pname(p)))
        relates = []
        if p in ("Rahu", "Ketu"):
            relates.append(d["r_nodes"].format(p=pname(p)))
        elif lagna_sure:
            ruled = [(i - lagna_idx) % 12 + 1 for i, lord in enumerate(SIGN_LORDS) if lord == p]
            parts = [d["r_house"].format(h=h, area=area[h]) for h in sorted(ruled)]
            relates.append(d["r_rules"].format(p=pname(p), houses=_join(parts, lang)))
            if SIGN_LORDS[lagna_idx] == p:
                relates.append(d["r_lord"].format(p=pname(p)))
        if period:
            main, sub = period
            if main["lord"] == p:
                relates.append(d["r_main"].format(p=pname(p), date=date(main["end"])))
            if sub["lord"] == p:
                relates.append(d["r_sub"].format(p=pname(p), date=date(sub["end"])))
        if known:
            nav = d["r_nav"].format(p=pname(p), d9=sign_name(v["d9_sign"]))
            if v["sign"] == v["d9_sign"]:
                nav += d["r_varg"]
            relates.append(nav)
        out_planets[p] = {"title": pname(p), "represents": d["p_rep"].format(p=pname(p), means=means[p]),
                          "placed": placed, "meaning": meaning, "relates": relates}

    out_houses = {}
    if lagna_sure:
        for n in range(1, 13):
            sign = SIGNS[(lagna_idx + n - 1) % 12]
            lord = SIGN_LORDS[SIGNS.index(sign)]
            lord_house = planets[lord]["house"]
            inside = [p for p, v in planets.items() if v["house"] == n]
            kinds = [d["kinds"][k] for k, hs in KIND_HOUSES.items() if n in hs]
            rep = d["h_rep"].format(n=n, area=area[n]) + d["h_kind"].format(kinds=("; மேலும் " if is_ta else "; and also ").join(kinds))
            placed = d["h_placed"].format(n=n, sign=sign_name(sign), lord=pname(lord), h=lord_house, harea=area[lord_house])
            if inside:
                themes = " ".join(d["h_theme"].format(p=pname(p), means=means[p]) for p in inside)
                stand = ("stands" if len(inside) == 1 else "stand")
                text = d["h_inside"].format(names=_join([pname(p) for p in inside], lang), stand=stand,
                                            area=area[n], themes=themes)
            else:
                text = d["h_empty"].format(lord=pname(lord), h=lord_house)
            relates = [d["h_first"].format(sign=sign_name(sign)) if n == 1 else d["h_count"].format(n=n)]
            used = [d["areas"][k] for k, hs in AREA_HOUSES.items() if n in hs]
            if used:
                relates.append(d["h_used"].format(areas=_join(used, lang)))
            out_houses[str(n)] = {"title": (f"{n}-ஆம் வீடு · {sign_name(sign)}" if is_ta else f"House {n} · {sign}"),
                                  "represents": rep, "placed": placed, "meaning": [text], "relates": relates}
    return {"planets": out_planets, "houses": out_houses}
