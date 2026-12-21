"""Sevvai dosham and the classical yogas, worked out from chart facts.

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


def sevvai_dosham(chart: dict) -> dict:
    """Mars in the 2nd, 4th, 7th, 8th or 12th house, counted from the lagna,
    from the Moon and from Venus."""
    lagna_known, moon_known = _facts(chart)
    mars = _sign(chart, "Mars")
    starts = {"venus": _sign(chart, "Venus")}
    if lagna_known:
        starts["lagna"] = SIGNS.index(chart["lagna"]["sign"])
    if moon_known:
        starts["moon"] = _sign(chart, "Moon")
    houses = {name: (mars - sign) % 12 + 1 for name, sign in starts.items()}
    flagged = [name for name, house in houses.items() if house in DOSHA_HOUSES]

    reliefs = []
    if chart["planets"]["Mars"]["dignity"] in STRONG:
        reliefs.append("strong_mars")
    jupiter = _sign(chart, "Jupiter")
    if jupiter == mars:
        reliefs.append("with_jupiter")
    elif (mars - jupiter) % 12 in (4, 6, 8):
        reliefs.append("jupiter_looks")
    if moon_known and _sign(chart, "Moon") == mars:
        reliefs.append("with_moon")

    missing = [n for n in ("lagna", "moon") if n not in starts]
    # Without the lagna or Moon, "not found" only means "not found from Venus".
    status = ("reduced" if reliefs else "present") if flagged else \
             "unclear" if missing else "none"
    return {"status": status, "houses": houses, "flagged": flagged,
            "reliefs": reliefs if flagged else [],
            "not_checked": missing}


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
