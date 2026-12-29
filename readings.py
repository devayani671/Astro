"""Plain-language explanations, chosen by code from the chart facts.

No AI is involved: every sentence below is fixed text, and the chart only
decides WHICH sentences appear. The wording is a first draft and must be
reviewed by an astrologer before it is called reliable.
"""

import rulebook
from datetime import datetime

import readings_rules

from engine.constants import DASHA_YEARS, SIGN_LORDS, SIGNS


# What each sign tends to give a person whose lagna (rising sign) it is.
LAGNA = {
    "Aries": "bold, direct and quick to act. You like to lead and start things.",
    "Taurus": "steady, patient and practical. You value comfort, loyalty and security.",
    "Gemini": "curious, talkative and adaptable. You learn fast and like variety.",
    "Cancer": "caring, sensitive and protective. Home and family matter a lot to you.",
    "Leo": "confident, warm and proud. You like to be respected and to give generously.",
    "Virgo": "careful, analytical and helpful. You notice details and like things done well.",
    "Libra": "fair-minded, gentle and sociable. You look for balance and harmony with others.",
    "Scorpio": "intense, determined and private. You feel deeply and do not give up easily.",
    "Sagittarius": "optimistic, honest and freedom-loving. You are drawn to learning and travel.",
    "Capricorn": "disciplined, responsible and patient. You build things slowly and well.",
    "Aquarius": "independent, thoughtful and original. You care about ideas and fairness.",
    "Pisces": "gentle, imaginative and compassionate. You sense moods and need quiet time.",
}

MOON = {
    "Aries": "quick to react, spirited and energetic",
    "Taurus": "calm, steady and fond of comfort",
    "Gemini": "restless, curious and talkative",
    "Cancer": "tender, caring and attached to home",
    "Leo": "proud, warm and in need of appreciation",
    "Virgo": "thoughtful, careful and inclined to worry about details",
    "Libra": "peaceful, fair and happier in company",
    "Scorpio": "deep, intense and slow to forgive or forget",
    "Sagittarius": "hopeful, cheerful and eager to explore",
    "Capricorn": "serious, composed and goal-minded",
    "Aquarius": "detached, friendly and independent-minded",
    "Pisces": "sensitive, dreamy and kind-hearted",
}

# What each planet stands for, in everyday words.
PLANETS = {
    "Sun": "self-confidence, authority and vitality",
    "Moon": "the mind, feelings and peace at home",
    "Mars": "energy, courage and drive",
    "Mercury": "thinking, speech, learning and trade",
    "Jupiter": "wisdom, growth and good fortune",
    "Venus": "relationships, comfort and the arts",
    "Saturn": "discipline, hard work and patience",
    "Rahu": "ambition, unusual paths and restlessness",
    "Ketu": "detachment, inner searching and letting go",
}

# What each house of the chart is about.
HOUSES = {
    1: "yourself, body and personality",
    2: "family, speech and savings",
    3: "courage, effort, skills and siblings",
    4: "home, mother, property and peace of mind",
    5: "education, creativity and children",
    6: "daily work, health habits, debts and competition",
    7: "marriage and close partnerships",
    8: "sudden changes, hidden matters and research",
    9: "fortune, teachers, father and higher learning",
    10: "career, status and public life",
    11: "gains, friends and long-term goals",
    12: "expenses, foreign places, rest and letting go",
}

# What a running period (dasha) tends to bring to the front of life.
DASHA = {
    "Ketu": "detachment and turning inward. Old things fall away, and spiritual or "
            "private interests grow.",
    "Venus": "relationships, comfort, money and the arts. Traditionally it is a "
             "time for more enjoyment and attention to family life.",
    "Sun": "career, recognition and confidence. Responsibilities and dealings with "
           "authority come forward.",
    "Moon": "feelings, home and family. The mind is more sensitive, and caring for "
            "others is a theme.",
    "Mars": "energy, action and ambition. A time for effort and courage, with care "
            "needed around temper and haste.",
    "Rahu": "ambition and change. New or unusual paths, travel and big goals are "
            "likely themes, along with restlessness.",
    "Jupiter": "learning, growth and good advice. A supportive time for education, "
               "teaching, family and wise decisions.",
    "Saturn": "hard work and responsibility. Progress is slow but most probably lasting, and "
              "patience and discipline are most probably rewarded.",
    "Mercury": "study, communication and business. A good time for learning "
               "skills, writing, trade and making contacts.",
}

DIGNITY = {
    "exalted": "is in its strongest position, so its themes tend to come easily",
    "moolatrikona": "is in a very strong position, so its themes tend to be reliable",
    "own": "is in its own sign, so it is comfortable and steady",
    "debilitated": "is in a weaker position, so its themes may need extra effort",
}

# One line for each tab: what the user is looking at.
CAPTIONS = {
    "charts": "These two boxes are your birth chart, a picture of the sky at the "
              "moment you were born. Each box is a sign of the zodiac and the "
              "short names are planets. The left chart (Rasi) is your main "
              "chart. The right one (Navamsa) is a closer look often used for "
              "marriage and inner strength.",
    "planets": "Where each planet stood when you were born: its sign, exact "
               "degree, birth star (nakshatra) and house. The house shows which "
               "part of life the planet touches.",
    "dasha": "A dasha is a long period of life ruled by one planet, and each "
             "holds shorter sub-periods inside. Tradition reads the ruling "
             "planet's themes into those years.",
}

GLOSSARY = [
    ("Kundli", "Your birth chart: a map of where the Sun, Moon and planets were at "
               "your birth time and place."),
    ("Lagna", "The zodiac sign rising on the eastern horizon when you were born. "
              "It starts your chart and sets the 12 houses."),
    ("Rasi", "A zodiac sign. Your Moon sign is your rasi in the Tamil tradition."),
    ("Nakshatra", "One of 27 birth stars, found from where the Moon was. Each has "
                  "4 parts called padas."),
    ("House", "One of 12 areas of life, such as career, family or marriage. Each "
              "house is one sign of the chart."),
    ("Navamsa (D9)", "A second chart made by dividing each sign in 9. Tradition "
                     "uses it for marriage and for judging a planet's true strength."),
    ("Dasamsa (D10)", "A third chart made by dividing each sign in 10, used for "
                      "career."),
    ("Dasha", "A planet's period in your life. The Vimshottari system used here "
              "starts from your Moon's birth star."),
    ("Antardasha", "A shorter sub-period inside a dasha, also ruled by a planet."),
    ("Retrograde", "A planet that looks to move backwards from Earth. Tradition "
                   "says its effects are felt more inwardly."),
    ("Exalted / own sign", "Positions where a planet is considered strong or "
                           "comfortable. A weaker position is called debilitated."),
    ("Rahu and Ketu", "Two points where the Moon's path crosses the Sun's. They are "
                      "not physical planets, but in a chart they are read as planets."),
]


def _day(iso: str) -> str:
    """'2027-12-19T04:10+05:30' -> '19 December 2027', as people write a date."""
    d = datetime.fromisoformat(iso[:10])
    return f"{d.day} {d.strftime('%B')} {d.year}"


def _list(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " or " + items[-1]


def _guide(chart: dict, certainty: str, now) -> dict:
    import readings_charts   # imported here: readings_charts itself imports this module
    return readings_charts.describe(chart, certainty, "en", now)


def _period(chart: dict, now: datetime) -> tuple[dict, dict] | None:
    for main in chart["dashas"]:
        if datetime.fromisoformat(main["start"]) <= now < datetime.fromisoformat(main["end"]):
            for sub in main["antardashas"]:
                if datetime.fromisoformat(sub["start"]) <= now < datetime.fromisoformat(sub["end"]):
                    return main, sub
    return None


def explain(chart: dict, certainty: str, now: datetime, lang: str = "en") -> dict:
    """Plain-language sections for this chart. Facts that need a birth time
    are left out when the time is unknown, and shown as uncertain when the
    time is only approximate. lang is "en" or "ta"."""
    if lang == "ta":
        import readings_ta
        return readings_ta.explain(chart, certainty, now)
    known = certainty != "unknown"
    facts = chart["birth_time"]["uncertain_facts"]
    sections = []

    if known and "lagna" not in facts:
        sign = chart["lagna"]["sign"]
        lord = SIGN_LORDS[SIGNS.index(sign)]
        sections.append({
            "key": "lagna",
            "title": f"Your lagna is {sign}",
            "text": f"People with a {sign} lagna are usually {LAGNA[sign]} "
                    f"Your lagna lord is {lord}, the planet that rules {sign}.",
            "why": f"Lagna: {sign} at {chart['lagna']['degree']:.1f}°"})
    elif known:
        sections.append({
            "key": "lagna",
            "title": f"Your lagna could be {_list(facts['lagna'])}",
            "text": "Your birth time is close to the moment the rising sign "
                    "changes, so we cannot be sure which it is. Confirming the "
                    "exact time will settle this.",
            "why": "Lagna changes within the birth-time margin"})

    moon = chart["planets"]["Moon"]
    if "moon_sign" in facts:
        sections.append({
            "key": "moon",
            "title": f"Your Moon sign could be {_list(facts['moon_sign'])}",
            "text": "The Moon changed signs close to your birth time, so the "
                    "exact time matters here.",
            "why": "Moon sign changes within the birth-time margin"})
    else:
        sign = moon["sign"]
        star = moon["nakshatra"]
        sections.append({
            "key": "moon",
            "title": f"Your Moon is in {sign}",
            "text": f"Moon sign shows how you feel and react. Yours is {MOON[sign]}. "
                    f"Your birth star is {star['name']} (part {star['pada']} of 4), "
                    "and it decides which dasha your life began in.",
            "why": f"Moon: {sign} {moon['degree']:.1f}°, {star['name']} pada {star['pada']}"})

    if known and "moon_nakshatra" not in facts:
        period = _period(chart, now)
        if period:
            main, sub = period
            years = dict(DASHA_YEARS)[main["lord"]]
            sections.append({
                "key": "dasha",
            "title": f"You are in {main['lord']} – {sub['lord']} period",
                "text": f"The {main['lord']} dasha (about {years} years) is about "
                        f"{DASHA[main['lord']]} Inside it, the {sub['lord']} "
                        f"sub-period adds the themes of {PLANETS[sub['lord']]}. "
                        f"It runs until {_day(sub['end'])}.",
                "why": f"{main['lord']} mahadasha, {sub['lord']} antardasha"})

    placements = []
    if known and "lagna" not in facts:
        for name, p in chart["planets"].items():
            line = (f"{name} in house {p['house']} ({p['sign']}): "
                    f"{PLANETS[name]} show up in {HOUSES[p['house']]}.")
            if p["dignity"]:
                line += f" {name} {DIGNITY[p['dignity']]}."
            placements.append(line)
    return {"sections": sections, "placements": placements,
            "life": life_areas(chart, certainty, now),
            "rules": readings_rules.describe(chart, certainty, "en"),
            "guide": _guide(chart, certainty, now),
            "captions": CAPTIONS, "glossary": [
                {"term": t, "meaning": m} for t, m in GLOSSARY],
            "status": "Every reading here is worked out from your own birth chart."}


# ---------------------------------------------------------------------------
# The question-and-answer helper. It has no AI: it looks for known words in
# the question and builds the answer from the chart facts and the texts above.
# ---------------------------------------------------------------------------
import re

import chat_guard
import readings_ask
import readings_more
import readings_when
from newyear import YEAR

ORDINAL_WORDS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5,
                 "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9,
                 "tenth": 10, "eleventh": 11, "twelfth": 12}
HOUSE_NUMBER = re.compile(
    r"\b(1[0-2]|[1-9])\s*(?:st|nd|rd|th)?\s*(?:house|bhava|lord)\b"
    r"|\bhouse\s*(?:no\.?|number)?\s*(1[0-2]|[1-9])\b"
    r"|\b(" + "|".join(ORDINAL_WORDS) + r")\s+(?:house|lord)\b")

# Tamil typed in English letters (Tanglish), turned into the English keywords below.
TANGLISH = [
    (r"\b(?:kalyana?m|kalyaanam|kalyanam|thirumanam|tirumanam|thirumanum)\b", " marriage "),
    (r"\b(?:velai|vela|velaila|udhyogam|udyogam|udhyogum)\b", " job "),
    (r"\b(?:kuzhandh?ai|kuzhanthai|kulandh?ai|kulanthai|kozhandh?ai|kozhanthai|pappa|paapa)\b", " child "),
    (r"\b(?:sondha|sontha|sonta|puthu|pudhu) ?(?:veedu|vidu)\b|\bveedu\b", " new house "),
    (r"\b(?:padippu|padipu|padikka|padippula)\b", " study "),
    (r"\b(?:panam|kasu|selvam|varumanam|sambalam)\b", " money "),
    (r"\b(?:videsam|velinadu|velinaadu|foreignla)\b", " abroad "),
    (r"\b(?:epo|eppo|eppa|yeppo|eppothu|eppodhu|eppozhudhu|endha varusham|entha varusham)\b", " when "),
    (r"\b(?:kidaikkum|kidaikum|kedaikkum|kedaikum|nadakkum|nadakum|aagum|agum|varum|kidaikk?uma|kedaikk?uma|nadakk?uma|aaguma|varuma|mudiyuma|vaangalama|vangalama|pogalama)\b", " will "),
    (r"\b(?:enakku|enaku|yenakku|yenaku|naan|naa)\b", " me "),
]


def from_tanglish(q: str) -> str:
    for pattern, replacement in TANGLISH:
        q = re.sub(pattern, replacement, q)
    return re.sub(r"\s+", " ", q).strip()


# Everyday topics, and the houses that tradition reads for them.
TOPICS = [
    (r"own business|my business|start(?:ing)? a (?:business|company|shop|firm)|self.?employ|businessfield", "business", [7, 10]),
    (r"\bcar\b|\bbike\b|vehicle|scooter|two.?wheeler", "vehicle", [4]),
    (r"own (?:house|home|flat)|new (?:house|home)|buy (?:a |my |our )?(?:house|home|flat|land|plot|apartment)|"
     r"build (?:a |my )?(?:house|home)|apartment|\bplot\b", "home", [4]),
    (r"career|job|work|profession|promotion|business", "career", [10, 6]),
    (r"marr(?:i|y)|wedding|spouse|husband|wife|partner|love", "marriage", [7]),
    (r"money|wealth|income|salary|saving|finance|rich", "money", [2, 11]),
    (r"educat|study|studies|exam|school|college|learn|degree|masters|higher stud", "education", [5, 4]),
    (r"child|children|baby|kids?|pregnan", "children", [5]),
    (r"health|illness|disease|sick", "health", [1, 6]),
    (r"home|house purchase|property|land|vehicle|mother", "home", [4]),
    (r"travel|abroad|foreign|overseas|settle", "travel", [9, 12]),
    (r"father|luck|fortune", "fortune", [9]),
]
FUTURE_WORDS = re.compile(r"\b(when|will|going to|future|predict|prediction|"
                          r"chance|likely|good time|bad time|good year|bad year|year|20\d\d|"
                          r"lucky)\b")
# Questions with their own straight answers (readings_more.py)
INTENT_WORDS = [
    ("lucky", r"lucky? ?(?:colou?rs?|numbers?|no\b|direction|day)|athirsh?ta|அதிர்ஷ்ட (?:நிறம்|எண்|திசை)"),
    ("sadesati", r"sadesati|sade ?sati|ezharai|elarai|ashtama sani|ardhashtama"),
    ("careerfield", r"careerfield|which (?:career|job|profession|field|line)|what (?:career|job|profession|field) "
                    r"(?:suits|is (?:good|best|right))|suit(?:s|able)? (?:for )?me|best (?:career|field|profession)"),
    ("deity", r"\bdeity\b|which god|what god|worship|pray to|remed|parihar"),
    ("goodnow", r"goodnow|good time (?:for me )?(?:now|right now)|(?:is|am) (?:this|now|it) (?:a )?good time|"
                r"how is my time|my time (?:now|good)|current time good"),
]
# A "when" question about a life event gets dates (readings_when.py).
WHEN_WORDS = re.compile(r"\b(when|will|going to|which year|what age|dates?|how soon|chance|likely|"
                        r"future|predict|prediction|time for|get married|have a (?:baby|child)|20\d\d|this year|next year|soon|right time|good time)\b")
JUDGING = re.compile(r"\b(good|bad|lucky|unlucky|auspicious|harmful|benefic|"
                     r"malefic|dangerous|safe|problem|worry|bother)\b")
DEFINITION_WORDS = re.compile(r"\b(what is|what's|what are|meaning|mean|means|"
                              r"define|explain|stands? for)\b")
MINE_WORDS = re.compile(r"\b(my|me|i|am|current|currently|now|running|present|"
                        r"next|ends?|ending|yours?)\b")

TERMS = [
    ("Kundli", r"kundli|kundali|birth chart|horoscope|janam"),
    ("Lagna", r"lagna|ascendant|rising"),
    ("Rasi", r"\brasi\b|raasi|moon sign"),
    ("Nakshatra", r"nakshatra|nakshathra|birth star|\bstar\b|\bpada\b"),
    ("House", r"\bhouses?\b|bhava"),
    ("Navamsa (D9)", r"navamsa|navamsam|\bd9\b"),
    ("Dasamsa (D10)", r"dasamsa|\bd10\b"),
    ("Antardasha", r"antardasha|antar dasha|bhukti|sub.?period"),
    ("Dasha", r"dasha|dasa\b|mahadasha|vimshottari|period"),
    ("Retrograde", r"retrograde|vakra"),
    ("Exalted / own sign", r"exalted|debilitated|own sign|moolatrikona"),
    ("Rahu and Ketu", r"\brahu\b|\bketu\b|\bnodes?\b"),
]

NEEDS_TIME = ("This part of the chart needs your birth time. Go back, choose "
              "Exact or ± 15 min and enter a time, and I can answer it.")
NO_PREDICTIONS = ("For dates, ask me 'When will I get married?' or 'When will I get a good job?' "
                  "and I will give you the months your chart shows.")
# Which doshas a question names; none named means all three.
_KALA = r"ka+la\s*sarpa?|ka+l\s*sarp|கால\s*சர்ப்ப"
_DOSHA_NAMES = [("dosham", r"sevvai|chevvai|\bkuja\b|mangal|\bmars\b|செவ்வாய்"),
                ("rahu_ketu", r"\brahu\b|\bketu\b|sarpa|\bsarp\b|\bnaga\b|ராகு|கேது|சர்ப்ப|நாக")]


def _which_dosham(text: str) -> tuple | None:
    text = text.lower()
    kala = re.search(_KALA, text) is not None
    rest = re.sub(_KALA, " ", text)
    which = [k for k, pat in _DOSHA_NAMES if re.search(pat, rest)] + (["kala_sarpa"] if kala else [])
    if which == ["rahu_ketu"]:
        which.append("kala_sarpa")      # both come from Rahu and Ketu, so they are told together
    return tuple(which) or None


GREETING = ("Hello. I answer from your chart and a set of fixed rules, not AI, "
            "so I can explain what is on this page. Try one of the questions "
            "below, or type your own.")
SUGGESTIONS = [f"How will {YEAR} be for me?", "When will my problems end?", "When will I get married?", "When will I have a child?",
               "When will I get a good job?", "When will I buy my own house?",
               "Is this a good time for me?", "When is my Sade Sati?",
               "When will I go abroad?",
               "When can I start my own business?", "When will I buy a vehicle?",
               "When will money come in?", "When is a good time for my studies?",
               "Which god should I worship now?", "What is my lagna?", "What is my Moon sign?",
               "What period am I in?", "What is a dasha?",
               "Do I have Sevvai dosham?", "Which yogas do I have?",
               "Tell me about my career house", "Tell me about Saturn",
               "What does the 7th house mean?", "Which planets are strong?",
               "When does my period end?", "What is a nakshatra?"]


def _ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _names(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


class _Chart:
    """The facts an answer is built from."""

    def __init__(self, chart: dict, certainty: str, now: datetime, lang: str = "en"):
        self.chart, self.now, self.lang = chart, now, lang
        facts = chart["birth_time"]["uncertain_facts"]
        self.houses_known = certainty != "unknown" and "lagna" not in facts
        self.dasha_known = certainty != "unknown" and "moon_nakshatra" not in facts
        plain = explain(chart, certainty, now, lang)
        self.sections = {s["key"]: s for s in plain["sections"]}
        self.life = plain["life"]
        self.rules = plain["rules"]

    def house(self, n: int) -> dict:
        sign = SIGNS[(SIGNS.index(self.chart["lagna"]["sign"]) + n - 1) % 12]
        lord = SIGN_LORDS[SIGNS.index(sign)]
        inside = [p for p, d in self.chart["planets"].items() if d["house"] == n]
        return {"n": n, "sign": sign, "lord": lord, "inside": inside,
                "lord_at": self.chart["planets"][lord]}

    def describe_house(self, n: int) -> str:
        h = self.house(n)
        who = (f"with {_names(h['inside'])} in it" if h["inside"]
               else "with no planet in it")
        lord = h["lord_at"]
        return (f"The {_ordinal(n)} house is about {HOUSES[n]}. In your chart it is "
                f"{h['sign']}, {who}. Its lord is {h['lord']}, placed in "
                f"{lord['sign']} in house {lord['house']}.")


def _answer_house(c: _Chart, n: int) -> dict:
    if not c.houses_known:
        return {"answer": f"The {_ordinal(n)} house is about {HOUSES[n]}. "
                          "To see which sign and planets are in it, I need your "
                          "exact birth time.", "why": None}
    return {"answer": c.describe_house(n), "why": f"House {n} from lagna "
            f"{c.chart['lagna']['sign']}"}


def _answer_planet(c: _Chart, name: str, question: str = "") -> dict:
    p = c.chart["planets"][name]
    text = f"{name} stands for {PLANETS[name]}. In your chart it is in {p['sign']}"
    if c.houses_known:
        text += (f", in house {p['house']}, which is about {HOUSES[p['house']]}")
    text += "."
    if p["dignity"]:
        text += f" It {DIGNITY[p['dignity']]}."
    if p["retrograde"] and name not in ("Rahu", "Ketu"):
        text += " It is retrograde: it looks to move backwards from Earth."
    if JUDGING.search(question):
        text += (" I cannot say whether it is good or bad for you yet. That "
                 "needs the reviewed rule library that is still being built.")
    return {"answer": text, "why": f"{name}: {p['sign']} {p['degree']:.1f}°"}


def _answer_topic(c: _Chart, topic: str, houses: list[int], future: bool) -> dict:
    if topic in TOPIC_AREA and c.life["available"]:
        area = next(a for a in c.life["areas"] if a["key"] == TOPIC_AREA[topic])
        lines = [area["about"], f"{area['label']}. {area['text']}"]
        lines += [f"{f['mark']} {f['text']}" for f in area["factors"]]
        if future:
            lines.append(NO_PREDICTIONS)
        return {"answer": "\n".join(lines), "why": area["rules"]}
    if not c.houses_known:
        return {"answer": f"Tradition reads {_names([HOUSES[n] for n in houses])} "
                          f"for {topic}, but showing your own facts needs your "
                          "exact birth time.", "why": None}
    lines = [f"For {topic}, we look at the "
             f"{_names([_ordinal(n) for n in houses])} "
             f"house{'s' if len(houses) > 1 else ''}."]
    lines += [c.describe_house(n) for n in houses]
    lines.append(NO_PREDICTIONS)
    if future and c.dasha_known:
        main, sub = _period(c.chart, c.now) or (None, None)
        if main:
            lines.append(f"For timing, you are in the {main['lord']} – "
                         f"{sub['lord']} period until {_day(sub['end'])}.")
    return {"answer": "\n".join(lines), "why": "Houses " + ", ".join(map(str, houses))}


def _answer_dasha(c: _Chart, question: str) -> dict:
    if not c.dasha_known:
        return {"answer": NEEDS_TIME, "why": None}
    period = _period(c.chart, c.now)
    if not period:
        return {"answer": "I cannot find a running period for today.", "why": None}
    main, sub = period
    if re.search(r"\bnext\b|\bafter\b", question):
        subs = main["antardashas"]
        i = subs.index(sub)
        if i + 1 < len(subs):
            nxt = subs[i + 1]
            text = (f"After the {sub['lord']} sub-period, the {nxt['lord']} "
                    f"sub-period starts on {_day(nxt['start'])}, inside the same "
                    f"{main['lord']} dasha. It brings {PLANETS[nxt['lord']]}.")
        else:
            text = f"Your {main['lord']} dasha ends on {_day(main['end'])}."
        return {"answer": text, "why": f"{main['lord']} – {sub['lord']} until "
                f"{_day(sub['end'])}"}
    if re.search(r"\bend|\buntil\b|\bhow long\b|\bwhen\b", question):
        return {"answer": f"Your {sub['lord']} sub-period ends on {_day(sub['end'])}. "
                          f"The whole {main['lord']} dasha ends on {_day(main['end'])}.",
                "why": f"{main['lord']} – {sub['lord']}"}
    return {"answer": c.sections["dasha"]["text"], "why": c.sections["dasha"]["why"]}


def _answer_strength(c: _Chart) -> dict:
    strong = [f"{n} ({p['dignity'] if p['dignity'] != 'own' else 'own sign'})"
              for n, p in c.chart["planets"].items() if p["dignity"]]
    back = [n for n, p in c.chart["planets"].items()
            if p["retrograde"] and n not in ("Rahu", "Ketu")]
    text = (f"Planets in a notable position: {_names(strong)}." if strong
            else "No planet is exalted, in its own sign or debilitated.")
    if back:
        text += f" Retrograde: {_names(back)}."
    return {"answer": text, "why": "Planet positions"}


def _answer_term(term: str) -> dict:
    meaning = next(m for t, m in GLOSSARY if t == term)
    return {"answer": f"{term}: {meaning}", "why": None}


def _first(pattern: str, text: str) -> bool:
    return re.search(pattern, text) is not None


class _English:
    """The English wording for each kind of answer."""
    SUGGESTIONS = SUGGESTIONS
    greeting = staticmethod(lambda: {"answer": GREETING, "why": None})
    house = staticmethod(lambda c, n: _answer_house(c, n))
    dosham = staticmethod(lambda c, which=None: readings_rules.chat_dosham(c.rules, "en", which))
    yogas = staticmethod(lambda c: readings_rules.chat_yogas(c.rules, "en"))
    panchangam = staticmethod(lambda c: readings_rules.chat_panchangam(c.rules, "en"))
    planet = staticmethod(lambda c, name, q: _answer_planet(c, name, q))
    topic = staticmethod(lambda c, t, h, f: _answer_topic(c, t, h, f))
    strength = staticmethod(lambda c: _answer_strength(c))
    dasha = staticmethod(lambda c, q: _answer_dasha(c, q))
    term = staticmethod(lambda t: _answer_term(t))

    @staticmethod
    def section(c, key):
        s = c.sections.get(key)
        if s:   # the Moon text describes the sign without naming it, so the title goes first
            return {"answer": f"{s['title']}.\n{s['text']}" if key == "moon" else s["text"], "why": s["why"]}
        if key == "lagna":
            return {"answer": NEEDS_TIME, "why": None}
        return {"answer": "Your Moon changes sign close to your birth time, so I "
                          "cannot say which until the exact time is known.", "why": None}

    @staticmethod
    def future():
        return {"answer": NO_PREDICTIONS + " You can ask what a house, planet or "
                          "period means in your chart instead.", "why": None}

    @staticmethod
    def fallback():
        return {"answer": "Sorry, I could not quite follow that. Ask me when marriage, a child, a job, "
                          "your own house, a vehicle, travel abroad, your own business, money or studies "
                          "will come, and I will give you dates. You can also ask about Sade Sati, the career "
                          "that suits you, which god to worship, or your lagna, Moon sign and period. "
                          "Try one of the questions below.", "why": None}


def answer(question: str, chart: dict, certainty: str, now: datetime,
           lang: str = "en", context: str | None = None, day_charts=None) -> dict:
    """Answer a question from the chart. Returns the answer, the chart fact it
    rests on (or None), a topic tag the page sends back with the next question
    (so a follow-up like "is that conception or birth?" is understood) and
    follow-up questions to suggest."""
    raw = re.sub(r"\s+", " ", question.casefold()).strip()
    q = raw
    if lang == "ta" or re.search("[\u0b80-\u0bff]", q):   # Tamil words are understood in either language
        import readings_ta
        q = readings_ta.to_english_keywords(q)
    out = readings_ta if lang == "ta" else _English
    q = from_tanglish(q)
    # distress, abuse, death dates, lottery numbers and the like get a careful reply, not a reading
    guard = chat_guard.check(raw + " " + q)
    if guard == "gender":   # the child follow-up says why, and gives the dates for a child
        told = readings_when.follow_up(chart, certainty, now, "when:children", raw + " " + q, lang, day_charts)
        if told:
            return _finish(told, True, question, lang)
    if guard and guard not in chat_guard.SOFT:
        return _finish(chat_guard.reply(guard, lang), True, question, lang)
    c = _Chart(chart, certainty, now, lang)
    mine = MINE_WORDS.search(q) is not None
    defining = DEFINITION_WORDS.search(q) is not None and not mine
    result = None
    intent = next((k for k, pat in INTENT_WORDS if _first(pat, q)), None)
    topic = next(((n, h) for pat, n, h in TOPICS if _first(pat, q)), None)
    asked = readings_ask.find(raw, now, topic[0] if topic else None) if intent not in ("sadesati", "lucky") else None
    # a follow-up about the last answer: same topic or none named, and a follow-up word
    if context and not intent and not asked and (topic is None or f"when:{topic[0]}" == context):
        kind = next((k for k, pat in readings_when.FOLLOW if re.search(pat, raw + " " + q)), None)
        if kind:
            result = readings_when.follow_up(chart, certainty, now, context, raw + " " + q, lang, day_charts)

    if result is not None:
        pass
    elif asked:
        result = readings_ask.reply(asked, chart, certainty, now, lang, c, out, day_charts, raw)
    elif intent:
        result = readings_more.INTENTS[intent](chart, certainty, now, lang)
        result["topic"] = intent
    elif not q or _first(r"^(hi|hello|hey|vanakkam|help)\b|what can (i|you)", q):
        result = out.greeting()
    elif _first(r"dosham|dosha\b|dosh\b|sevvai|chevvai|\bkuja\b|mangal dosh|sarpa|sarp\b|naga dosh", q):
        result = out.dosham(c, _which_dosham(raw + " " + q))
    elif _first(r"\byogas?\b|yogam", q):
        result = out.yogas(c)
    elif _first(r"panchang|\btithi\b|\bkarana\b|\bvara\b|weekday|day of the week", q):
        result = out.panchangam(c)
    elif (m := HOUSE_NUMBER.search(q)):
        n = int(m.group(1) or m.group(2) or ORDINAL_WORDS[m.group(3)])
        result = out.house(c, n)
    elif not _first(r"moon sign|moon's sign|moon star", q) and (
            planet := next((p for p in PLANETS if re.search(rf"\b{p.casefold()}\b", q)), None)):
        result = out.planet(c, planet, q)
    else:
        if topic and not defining and topic[0] in readings_when.EVENTS and WHEN_WORDS.search(q):
            result = readings_when.answer(chart, certainty, now, topic[0], lang, day_charts)
            year = readings_ask._year(raw, now)
            line = year and readings_ask.in_year(chart, certainty, now, topic[0], year, lang)
            if line:
                result["answer"] = line + "\n" + result["answer"]
        elif topic and not defining:
            result = out.topic(c, topic[0], topic[1], FUTURE_WORDS.search(q) is not None)
        elif _first(r"strong|weak|exalt|debilit|retrograde|best planet", q) and not defining:
            result = out.strength(c)
        elif not defining and _first(r"dasha|dasa\b|period|bhukti", q):
            result = out.dasha(c, q)
        elif not defining and _first(r"lagna|ascendant|rising", q):
            result = out.section(c, "lagna")
        elif not defining and _first(r"moon sign|\brasi\b|raasi|nakshatra|birth star|\bstar\b|\bpada\b", q):
            result = out.section(c, "moon")
        elif (term := next((t for t, pat in TERMS if _first(pat, q)), None)):
            result = out.term(term)
        elif FUTURE_WORDS.search(q):
            result = {"generic": True}
    # nothing specific found, but we were talking about a life event: answer about that window, frankly
    if context and (result is None or result.pop("generic", False)):
        result = readings_when.follow_up(chart, certainty, now, context, raw + " " + q, lang, day_charts) or result
    if (result is None or result.get("generic")) and chat_guard.off_topic(raw + " " + q):
        return _finish(chat_guard.reply("off_topic", lang), False, question, lang)
    if result and result.get("generic"):
        result = None
    understood = result is not None
    if guard:
        result = chat_guard.soften(guard, result, lang) if understood else chat_guard.reply(guard, lang)
        understood = True
    if result is None:
        result = readings_ask.fallback({"chart": chart, "certainty": certainty, "now": now, "lang": lang,
                                        "ta": lang == "ta"}) or out.fallback()
    result.setdefault("topic", context if result.get("why") is None and context else None)
    return _finish(result, understood, question, lang)


def _finish(result: dict, understood: bool, question: str, lang: str) -> dict:
    result["understood"] = understood
    if lang == "ta":
        import readings_ta
        suggestions = readings_ta.SUGGESTIONS
    else:
        suggestions = SUGGESTIONS
    asked = question.casefold().strip().rstrip("?")
    # the page hides the ones already asked and shows the first few left
    result["suggestions"] = [s for s in suggestions if s.casefold().rstrip("?") != asked]
    return result


# ---------------------------------------------------------------------------
# "Your life right now": for each area of life, how well the chart supports it
# and whether the running period puts it in front. Simplified classical rules.
# The weights are a first draft and must be checked by an astrologer.
# ---------------------------------------------------------------------------
BENEFICS = {"Jupiter", "Venus", "Mercury"}
MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
SUPPORTIVE_HOUSES = {1, 4, 5, 7, 9, 10}
HARD_HOUSES = {6, 8, 12}
UPACHAYA = {3, 6, 10, 11}   # houses where harsh planets are said to do well

AREAS = [
    ("career", "Career and work", [10]),
    ("money", "Money and savings", [2, 11]),
    ("relationships", "Marriage and relationships", [7]),
    ("home", "Home and family", [4]),
    ("learning", "Education and children", [5]),
]
TOPIC_AREA = {"career": "career", "money": "money", "marriage": "relationships",
              "home": "home", "education": "learning", "children": "learning"}
STRENGTH_WORDS = {"exalted": "exalted, a very strong position",
                  "moolatrikona": "in a very strong position",
                  "own": "in its own sign",
                  "debilitated": "in a weaker position"}
RULES_NOTE = ("How this was worked out: the strength of the house lord, where it sits, "
              "the planets inside the house, Jupiter's look and your running period.")


def _house_codes(chart: dict, n: int) -> tuple[int, list[tuple]]:
    """Score and reasons for one house. Each reason is
    (mark, kind, details): '+' or '−', what it is, and the facts behind it,
    so the same reasons can be written in any language."""
    planets = chart["planets"]
    base = SIGNS.index(chart["lagna"]["sign"])
    lord = SIGN_LORDS[(base + n - 1) % 12]
    lp = planets[lord]
    out: list[tuple] = []

    if lp["dignity"] in ("exalted", "moolatrikona", "own"):
        out.append(("+", "strength", (lord, n, lp["dignity"])))
    elif lp["dignity"] == "debilitated":
        out.append(("−", "strength", (lord, n, "debilitated")))
    if lp["house"] in SUPPORTIVE_HOUSES:
        out.append(("+", "lord_sits", (lord, n, lp["house"])))
    elif lp["house"] in HARD_HOUSES:
        out.append(("−", "lord_sits", (lord, n, lp["house"])))

    inside = [p for p, d in planets.items() if d["house"] == n and p != lord]
    good = [p for p in inside if p in BENEFICS]
    hard = [p for p in inside if p in MALEFICS and n not in UPACHAYA]
    if good:
        out.append(("+", "inside", (good, n)))
    if hard:
        out.append(("−", "inside", (hard, n)))

    jupiter = planets["Jupiter"]["house"]
    if n in {(jupiter - 1 + k) % 12 + 1 for k in (4, 6, 8)}:
        out.append(("+", "jupiter", (n,)))
    score = sum(1 if mark == "+" else -1 for mark, _, _ in out)
    return score, out


def _house_facts(chart: dict, n: int) -> tuple[int, list[tuple[str, str]]]:
    """Score and reasons for one house. Each reason is ('+' or '−', text)."""
    score, codes = _house_codes(chart, n)
    out = []
    for mark, kind, d in codes:
        if kind == "strength":
            lord, k, dignity = d
            out.append((mark, f"{lord}, lord of your {_ordinal(k)} house, is {STRENGTH_WORDS[dignity]}"))
        elif kind == "lord_sits":
            lord, k, house = d
            tail = "a good place for it" if mark == "+" else "a difficult place for it"
            out.append((mark, f"{lord}, lord of your {_ordinal(k)} house, sits in house {house}, {tail}"))
        elif kind == "inside":
            names, k = d
            out.append((mark, f"{_names(names)} in your {_ordinal(k)} house "
                              + ("helps this area" if mark == "+" else "works against this area")))
        else:
            out.append((mark, f"Jupiter looks at your {_ordinal(d[0])} house, which helps and protects it"))
    return score, out


def _reason_code(chart: dict, planet: str, houses: list[int]) -> tuple[str, int] | None:
    """Why a running-period planet touches this area, if it does:
    ("rules" or "sits", house number)."""
    base = SIGNS.index(chart["lagna"]["sign"])
    for n in houses:
        if SIGN_LORDS[(base + n - 1) % 12] == planet:
            return "rules", n
        if chart["planets"][planet]["house"] == n:
            return "sits", n
    return None


def _reason(chart: dict, planet: str, houses: list[int]) -> str | None:
    """Why a running-period planet touches this area, if it does."""
    code = _reason_code(chart, planet, houses)
    return (f"{'rules' if code[0] == 'rules' else 'sits in'} your {_ordinal(code[1])} house"
            if code else None)


LABELS = {"strong": "Favourable", "mixed": "Mixed", "patience": "Difficult"}
LABEL_TEXT = {
    "strong": "Your chart supports this area well. Most of the signs are in your favour.",
    "mixed": "Your chart is mixed here: some signs help you and some work against you.",
    "patience": "Your chart is not favourable here. More signs work against you than "
                "for you, so expect extra effort and delay. Steady effort "
                "carries you through.",
}


def life_areas(chart: dict, certainty: str, now: datetime) -> dict:
    facts = chart["birth_time"]["uncertain_facts"]
    if certainty == "unknown" or "lagna" in facts:
        return {"available": False, "areas": [], "headline": "", "status": "",
                "note": "Life-area readings need your birth time, because they "
                        "depend on your lagna. Go back and enter the time, or "
                        "choose ± 15 min if you are close."}
    period = _period(chart, now) if "moon_nakshatra" not in facts else None
    areas = []
    for key, title, houses in AREAS:
        score, reasons = 0, []
        for n in houses:
            s, r = _house_facts(chart, n)
            score, reasons = score + s, reasons + r
        average = score / len(houses)
        level = "strong" if average >= 2 else "mixed" if average >= 0 else "patience"
        view = rulebook.area_view(chart, key, "en")
        if view:
            level = view["level"]
            reasons = [(f["mark"], f["text"], f["id"], f["status"]) for f in view["factors"]]
        about = (f"{title} looks at your {_names([_ordinal(n) for n in houses])} "
                 f"house{'s' if len(houses) > 1 else ''} "
                 f"({_names([HOUSES[n] for n in houses])}).")
        spot, now_text, next_text = 0, "", ""
        if period:
            main, sub = period
            r_main = _reason(chart, main["lord"], houses)
            r_sub = _reason(chart, sub["lord"], houses)
            spot = (r_main is not None) + (r_sub is not None)
            if spot == 2:
                now_text = (f"Right now the {main['lord']} dasha {r_main} and the "
                            f"{sub['lord']} sub-period {r_sub}, so this area is "
                            "most probably strongly in focus.")
            elif spot == 1:
                who = (f"{main['lord']} dasha {r_main}" if r_main
                       else f"{sub['lord']} sub-period {r_sub}")
                now_text = f"Right now the {who}, so this area is most probably in focus."
            else:
                now_text = "Your current period does not put this area in focus."
            subs = main["antardashas"]
            i = subs.index(sub)
            if i + 1 < len(subs):
                nxt = subs[i + 1]
                r_next = _reason(chart, nxt["lord"], houses)
                if r_next:
                    next_text = (f"From {_day(nxt['start'])}, the {nxt['lord']} "
                                 f"sub-period {r_next}, so this area comes into focus.")
        areas.append({
            "key": key, "title": title, "level": level, "label": LABELS[level],
            "spotlight": spot, "about": about,
            "text": " ".join(t for t in (LABEL_TEXT[level], now_text, next_text) if t),
            "factors": [({"mark": r[0], "text": r[1]} if len(r) == 2 else
                         {"mark": r[0], "text": r[1], "id": r[2], "status": r[3]})
                        for r in reasons],
            "themes": view["themes"] if view else [],
            "rules": view["note"] if view else RULES_NOTE})

    if period:
        main, sub = period
        front = [a["title"].split(" and ")[0].lower() for a in
                 sorted(areas, key=lambda a: -a["spotlight"]) if a["spotlight"]]
        headline = (f"You are in the {main['lord']} – {sub['lord']} period until "
                    f"{_day(sub['end'])}. ")
        headline += (f"In your chart it puts {_names(front)} in front. " if front
                     else "No single area stands out in this period. ")
        headline += f"The {main['lord']} dasha is about {DASHA[main['lord']]}"
    else:
        headline = ("Your birth time is not exact enough to say which period you "
                    "are in, but the support in each area below still holds.")
    return {"available": True, "areas": areas, "headline": headline, "note": "",
            "status": "This is what your chart points to for each part of your life."}
