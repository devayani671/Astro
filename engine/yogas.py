"""Sevvai dosham, Rahu-Ketu dosham, Kala Sarpa dosham and the classical
yogas, worked out from chart facts.

Every rule here is a simplified first draft of a widely quoted rule. They are
written so each result carries the chart facts that caused it, and they are
meant to be checked by an astrologer before anyone relies on them.

A rule that needs the lagna or the Moon sign is skipped, not guessed, when the
birth time is too uncertain to fix that fact.
"""

from .constants import SIGN_LORDS, SIGNS

DOSHA_HOUSES = {2, 4, 7, 8, 12}     # houses counted from lagna, Moon and Venus
STRONG = {"own", "exalted", "moolatrikona"}
KENDRA, TRIKONA = {1, 4, 7, 10}, {5, 9}
MAHAPURUSHA = {"ruchaka": "Mars", "bhadra": "Mercury", "hamsa": "Jupiter",
               "malavya": "Venus", "sasa": "Saturn"}
YOGA_KEYS = [*MAHAPURUSHA, "gajakesari", "budhaditya", "chandra_mangala",
             "yogakaraka", "raja"]
NEEDS_LAGNA = {*MAHAPURUSHA, "yogakaraka", "raja"}
NEEDS_MOON = {"gajakesari", "chandra_mangala"}


def _sign(chart: dict, planet: str) -> int:
    return SIGNS.index(chart["planets"][planet]["sign"])


def _facts(chart: dict) -> tuple[bool, bool]:
    uncertain = chart["birth_time"]["uncertain_facts"]
    return "lagna" not in uncertain, "moon_sign" not in uncertain


# ---- Sevvai dosham, with the exception rules of the Tamil books ----
# Only rules that the Tamil sources agree on are used (Sakthi Vikatan
# "செவ்வாய் தோஷம் விதிவிலக்குகள்" and Astrosiva). When any of them applies,
# the dosham is "cancelled": Mars sits in a dosham house, but the dosham does not apply.
EXEMPT_LAGNAS = {"Cancer", "Leo"}                  # Mars is a yogakaraka for these lagnas
HOUSE_SIGN_EXEMPT = {2: {"Gemini", "Virgo"}, 4: {"Aries", "Scorpio"}, 7: {"Cancer", "Capricorn"},
                     8: {"Sagittarius", "Pisces"}, 12: {"Taurus", "Libra"}}
# Mars in its own sign (Aries, Scorpio), exalted (Capricorn), in Leo or Aquarius, or in
# a sign of the Sun, Moon or Jupiter (Leo, Cancer, Sagittarius, Pisces)
EXEMPT_MARS_SIGNS = {"Aries", "Scorpio", "Capricorn", "Leo", "Aquarius", "Cancer", "Sagittarius", "Pisces"}
GOOD_HOUSES_FOR_LORD = {1, 4, 5, 7, 9, 10}         # kendra and trikona from the lagna
HAS = ("present", "reduced")


def _options(chart: dict) -> tuple[list[int], list[int]]:
    """Every lagna sign and Moon sign that the birth-time range allows."""
    uncertain = chart["birth_time"]["uncertain_facts"]
    lagnas = [SIGNS.index(x) for x in uncertain.get("lagna", [])] or [SIGNS.index(chart["lagna"]["sign"])]
    moons = [SIGNS.index(x) for x in uncertain.get("moon_sign", [])] or [_sign(chart, "Moon")]
    return lagnas, moons


def _settle(results: list[dict], actual: dict) -> dict:
    """One answer for the whole birth-time range: the same answer for every possible
    lagna and Moon sign, or "unclear" when they differ."""
    if len({r["status"] in HAS for r in results}) > 1:
        return {**actual, "status": "unclear"}
    return actual


def _looks(by: int, at: int, extra=()) -> bool:
    """A planet in sign `by` looks at sign `at` (the 7th, plus Mars, Jupiter, Saturn's own)."""
    return (at - by) % 12 in (6, *extra)


def _sevvai_once(chart: dict, lagna: int, moon: int) -> dict:
    mars = _sign(chart, "Mars")
    mars_sign = SIGNS[mars]
    starts = {"lagna": lagna, "moon": moon, "venus": _sign(chart, "Venus")}
    houses = {name: (mars - sign) % 12 + 1 for name, sign in starts.items()}
    in_house = [n for n, h in houses.items() if h in DOSHA_HOUSES]
    house_sign = [n for n in in_house if mars_sign in HOUSE_SIGN_EXEMPT[houses[n]]]
    flagged = [n for n in in_house if n not in house_sign]

    cancels = []
    if SIGNS[lagna] in EXEMPT_LAGNAS:
        cancels.append("lagna")
    if mars_sign in EXEMPT_MARS_SIGNS:
        cancels.append("mars_sign")
    for planet, key in (("Jupiter", "with_jupiter"), ("Moon", "with_moon"),
                        ("Mercury", "with_mercury"), ("Sun", "with_sun")):
        where = moon if planet == "Moon" else _sign(chart, planet)
        if where == mars:
            cancels.append(key)
    if _looks(_sign(chart, "Jupiter"), mars, (4, 8)):
        cancels.append("jupiter_looks")
    if _looks(_sign(chart, "Mercury"), mars):
        cancels.append("mercury_looks")
    if _looks(_sign(chart, "Sun"), mars):
        cancels.append("sun_looks")
    lord = SIGN_LORDS[mars]
    lord_house = ((moon if lord == "Moon" else _sign(chart, lord)) - lagna) % 12 + 1
    if lord != "Mars" and lord_house in GOOD_HOUSES_FOR_LORD:
        cancels.append("lord_strong")

    if flagged and not cancels:
        status = "reduced" if flagged == ["venus"] else "present"   # from Venus alone: mild
    elif in_house:
        status = "cancelled"
    else:
        status = "none"
    return {"status": status, "houses": houses, "flagged": flagged if status in HAS else [],
            "in_house": in_house, "house_sign": house_sign, "candidates": flagged,
            "cancels": cancels if in_house else [], "lord": lord, "lord_house": lord_house,
            "reliefs": ["venus_only"] if status == "reduced" else []}


def sevvai_dosham(chart: dict) -> dict:
    """Mars in the 2nd, 4th, 7th, 8th or 12th house, counted from the lagna, the
    Moon and Venus, unless one of the exception rules applies."""
    lagnas, moons = _options(chart)
    actual = _sevvai_once(chart, SIGNS.index(chart["lagna"]["sign"]), _sign(chart, "Moon"))
    out = _settle([_sevvai_once(chart, l, m) for l in lagnas for m in moons], actual)
    out["not_checked"] = [n for n, opts in (("lagna", lagnas), ("moon", moons)) if len(opts) > 1]
    return out


# ---- Rahu-Ketu (Sarpa) dosham ----
RAHU_KETU_HOUSES = {1, 2, 7, 8}     # Rahu or Ketu here, counted from the lagna
SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
MOON_FASTEST = 0.65                 # degrees an hour, a little above the Moon's fastest
# Rahu or Ketu in the 1st, 2nd, 7th or 8th house from the lagna. Jupiter with or
# looking at Rahu or Ketu cancels it; a benefic with the node, or the node in a
# benefic's sign, makes it mild.
BENEFIC_SIGNS = {"Sagittarius", "Pisces", "Taurus", "Libra", "Gemini", "Virgo"}   # Jupiter, Venus, Mercury


def _rahu_ketu_once(chart: dict, lagna: int) -> dict:
    rahu, ketu = _sign(chart, "Rahu"), _sign(chart, "Ketu")
    houses = {"lagna": {"rahu": (rahu - lagna) % 12 + 1, "ketu": (ketu - lagna) % 12 + 1}}
    in_house = houses["lagna"]["rahu"] in RAHU_KETU_HOUSES
    jupiter = _sign(chart, "Jupiter")
    cancels = []
    if jupiter in (rahu, ketu):
        cancels.append("with_jupiter")
    elif any(_looks(jupiter, node, (4, 8)) for node in (rahu, ketu)):
        cancels.append("jupiter_looks")
    reliefs = []
    if any(_sign(chart, p) in (rahu, ketu) for p in ("Venus", "Mercury")):
        reliefs.append("with_benefic")
    if SIGNS[rahu] in BENEFIC_SIGNS or SIGNS[ketu] in BENEFIC_SIGNS:
        reliefs.append("benefic_sign")
    if not in_house:
        status = "none"
    elif cancels:
        status = "cancelled"
    else:
        status = "reduced" if reliefs else "present"
    return {"status": status, "houses": houses, "flagged": ["lagna"] if status in HAS else [],
            "cancels": cancels if in_house else [], "reliefs": reliefs if status == "reduced" else []}


def rahu_ketu_dosham(chart: dict) -> dict:
    lagnas, _ = _options(chart)
    actual = _rahu_ketu_once(chart, SIGNS.index(chart["lagna"]["sign"]))
    out = _settle([_rahu_ketu_once(chart, l) for l in lagnas], actual)
    out["not_checked"] = ["lagna"] if len(lagnas) > 1 else []
    return out


# the 12 kinds of Kala Sarpa, by the house Rahu is in from the lagna
KALA_SARPA_TYPES = ["anantha", "kulika", "vasuki", "sankhapala", "padma", "mahapadma", "takshaka",
                    "karkotaka", "sankhachooda", "ghataka", "vishadhara", "sheshanaga"]


def kala_sarpa(chart: dict) -> dict:
    """All seven planets (Sun to Saturn) on one side of the Rahu-Ketu line, by degree.
    The Moon moves fast, so when the birth time is uncertain and the Moon is near
    Rahu or Ketu, the answer is "unclear" rather than a guess."""
    planets = chart["planets"]
    rahu = planets["Rahu"]["longitude"]
    first_half = lambda lon: (lon - rahu) % 360 < 180      # from Rahu round to Ketu

    def outcome(moon_side: bool) -> tuple[str, list]:
        sides = {p: (moon_side if p == "Moon" else first_half(planets[p]["longitude"])) for p in SEVEN}
        rahu_side = [p for p, s in sides.items() if s]
        if len(rahu_side) in (0, 7):
            return ("rahu_to_ketu" if rahu_side else "ketu_to_rahu"), []
        smaller = rahu_side if len(rahu_side) <= 3 else [p for p in SEVEN if p not in rahu_side]
        return "", smaller

    moon = planets["Moon"]["longitude"]
    drift = MOON_FASTEST * chart["birth_time"].get("uncertainty_minutes", 0) / 60
    moon_sides = {first_half(moon - drift), first_half(moon), first_half(moon + drift)}
    if len({bool(outcome(side)[0]) for side in moon_sides}) > 1:
        return {"status": "unclear", "side": "", "outside": [], "type": ""}
    side, outside = outcome(first_half(moon))
    lagnas, _ = _options(chart)
    kinds = {KALA_SARPA_TYPES[(_sign(chart, "Rahu") - l) % 12] for l in lagnas}
    return {"status": "present" if side else "none", "side": side, "outside": outside,
            "type": next(iter(kinds)) if side and len(kinds) == 1 else ""}

def yogas(chart: dict) -> dict:
    lagna_known, moon_known = _facts(chart)
    planets = chart["planets"]
    found = []

    if lagna_known:
        for key, planet in MAHAPURUSHA.items():
            p = planets[planet]
            if p["dignity"] in STRONG and p["house"] in KENDRA:
                found.append({"key": key, "planet": planet, "house": p["house"],
                              "dignity": p["dignity"]})

    if moon_known:
        moon = _sign(chart, "Moon")
        from_moon = (_sign(chart, "Jupiter") - moon) % 12 + 1
        if from_moon in KENDRA and planets["Jupiter"]["dignity"] != "debilitated":
            found.append({"key": "gajakesari", "house_from_moon": from_moon})
        if _sign(chart, "Mars") == moon:
            found.append({"key": "chandra_mangala", "sign": SIGNS[moon]})

    if _sign(chart, "Sun") == _sign(chart, "Mercury"):
        gap = abs(planets["Sun"]["longitude"] - planets["Mercury"]["longitude"])
        found.append({"key": "budhaditya", "sign": planets["Sun"]["sign"],
                      "gap": round(gap, 1)})

    if lagna_known:
        base = SIGNS.index(chart["lagna"]["sign"])
        lord = {n: SIGN_LORDS[(base + n - 1) % 12] for n in range(1, 13)}
        for planet in dict.fromkeys(lord.values()):
            owns = [n for n, l in lord.items() if l == planet]
            kendra = [n for n in owns if n in {4, 7, 10}]
            trikona = [n for n in owns if n in TRIKONA]
            if kendra and trikona:
                found.append({"key": "yogakaraka", "planet": planet,
                              "houses": [kendra[0], trikona[0]]})
        seen = set()
        for k in (4, 7, 10):
            for t in (5, 9):
                a, b = lord[k], lord[t]
                pair = frozenset((a, b))
                if a != b and pair not in seen and _sign(chart, a) == _sign(chart, b):
                    seen.add(pair)
                    found.append({"key": "raja", "planets": [a, b], "houses": [k, t],
                                  "sign": planets[a]["sign"]})

    skipped = ([k for k in YOGA_KEYS if k in NEEDS_LAGNA] if not lagna_known else []) + \
              ([k for k in YOGA_KEYS if k in NEEDS_MOON] if not moon_known else [])
    return {"found": found, "not_checked": skipped,
            "checked": [k for k in YOGA_KEYS if k not in skipped]}
