"""Checks every rule in the library against a chart. No guessing, no AI: the
same chart and the same library always give the same result."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from engine.constants import EXALTED, OWN, PLANETS_TA, SIGN_LORDS, SIGNS, SIGNS_TA

LIBRARY_PATH = Path(__file__).with_name("library.json")
BENEFICS = {"Jupiter", "Venus", "Mercury"}
MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
UPACHAYA = {3, 6, 10, 11}     # houses where harsh planets are said to do well


@lru_cache(maxsize=1)
def _read() -> tuple[dict, str]:
    text = LIBRARY_PATH.read_text(encoding="utf-8")
    data = json.loads(text)
    canonical = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return data, hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:10]


def library() -> dict:
    return _read()[0]


def library_version() -> str:
    """Changes whenever any rule, weight or status changes."""
    return _read()[1]


def reload() -> None:
    _read.cache_clear()


# ----------------------------------------------------------------- facts ----

class Facts:
    """What rules are allowed to ask about a chart. A question that needs a
    fact the birth time cannot fix is answered None (unknown), never guessed."""

    def __init__(self, chart: dict):
        self.chart = chart
        self.planets = chart["planets"]
        uncertain = chart["birth_time"]["uncertain_facts"]
        self.lagna_known = "lagna" not in uncertain
        self.moon_known = "moon_sign" not in uncertain

    def lord(self, n: int) -> str:
        base = SIGNS.index(self.chart["lagna"]["sign"])
        return SIGN_LORDS[(base + n - 1) % 12]


def _need_lagna(f: Facts) -> bool:
    return f.lagna_known


def op_lord_in_houses(f, n, houses):
    if not f.lagna_known:
        return None, {}
    lord = f.lord(n)
    house = f.planets[lord]["house"]
    return house in houses, {"lord": lord, "lh": house, "n": n}


def op_lord_dignity_in(f, n, dignities):
    if not f.lagna_known:
        return None, {}
    lord = f.lord(n)
    return f.planets[lord]["dignity"] in dignities, {"lord": lord, "n": n}


def op_benefic_in(f, n):
    if not f.lagna_known:
        return None, {}
    lord = f.lord(n)
    found = [p for p, d in f.planets.items() if d["house"] == n and p != lord and p in BENEFICS]
    return bool(found), {"planets": found, "n": n}


def op_malefic_in(f, n):
    if not f.lagna_known:
        return None, {}
    if n in UPACHAYA:
        return False, {}
    lord = f.lord(n)
    found = [p for p, d in f.planets.items() if d["house"] == n and p != lord and p in MALEFICS]
    return bool(found), {"planets": found, "n": n}


def _looks_at(f, planet, offsets, n):
    if not f.lagna_known:
        return None, {}
    start = f.planets[planet]["house"]
    return n in {(start - 1 + k) % 12 + 1 for k in offsets}, {"n": n}


def op_jupiter_aspects(f, n):
    return _looks_at(f, "Jupiter", (4, 6, 8), n)      # 5th, 7th and 9th from itself


def op_saturn_aspects(f, n):
    return _looks_at(f, "Saturn", (2, 6, 9), n)       # 3rd, 7th and 10th from itself


def op_planet_in_house(f, planet, n):
    if not f.lagna_known:
        return None, {}
    return f.planets[planet]["house"] == n, {"planet": planet, "n": n}


def op_planet_in_houses(f, planet, houses):
    if not f.lagna_known:
        return None, {}
    house = f.planets[planet]["house"]
    return house in houses, {"planet": planet, "h": house}


def op_planet_dignity_in(f, planet, dignities):
    return f.planets[planet]["dignity"] in dignities, {"planet": planet}


def op_d9_strong(f, planet):
    if planet == "Moon" and not f.moon_known:
        return None, {}
    sign = SIGNS.index(f.planets[planet]["d9_sign"])
    return sign in OWN.get(planet, set()) or EXALTED.get(planet) == sign, {"planet": planet}


def op_yoga_present(f, key):
    yogas = f.chart["yogas"]
    if key in yogas["not_checked"]:
        return None, {}
    return any(y["key"] == key for y in yogas["found"]), {}


def op_dosham_status_in(f, statuses):
    status = f.chart["doshas"]["sevvai"]["status"]
    if status == "unclear":
        return None, {}
    return status in statuses, {}


OPS = {name[3:]: fn for name, fn in globals().items() if name.startswith("op_")}


def _check(f, cond: dict, ops: dict | None = None) -> tuple[bool | None, dict]:
    ops = ops or OPS
    if "op" in cond:
        return ops[cond["op"]](f, *cond["args"])
    if "all" in cond or "any" in cond:
        want_all = "all" in cond
        results = [_check(f, c, ops) for c in cond["all" if want_all else "any"]]
        values = [v for v, _ in results]
        bindings = {}
        for value, found in results:
            if value:
                bindings.update(found)
        if want_all:
            return (False if False in values else None if None in values else True), bindings
        return (True if True in values else None if None in values else False), bindings
    value, found = _check(f, cond["not"], ops)
    return (None if value is None else not value), found


# --------------------------------------------------------------- results ----

def _counted(rule: dict, mode: str) -> bool:
    return mode == "draft" or rule["status"] == "approved"


def evaluate(chart: dict) -> dict:
    """Which rules match this chart, and what they add up to, for each area."""
    lib = library()
    facts = Facts(chart)
    levels = lib["levels"]
    areas: dict[str, dict] = {}
    for rule in lib["rules"]:
        if not _counted(rule, lib["mode"]):
            continue
        area = areas.setdefault(rule["area"], {"score": 0, "matched": [], "skipped": [], "checked": 0})
        value, bindings = _check(facts, rule["when"])
        area["checked"] += 1
        if value is None:
            area["skipped"].append(rule["id"])
        elif value:
            sign = {"for": 1, "against": -1, "theme": 0}[rule["polarity"]]
            area["score"] += sign * rule["weight"]
            area["matched"].append({"id": rule["id"], "polarity": rule["polarity"],
                                    "weight": rule["weight"], "status": rule["status"],
                                    "bindings": bindings})
    for area in areas.values():
        score = area["score"]
        area["level"] = ("strong" if score >= levels["strong_at"]
                         else "mixed" if score >= levels["patience_below"] else "patience")
        area["supporting"] = sum(m["polarity"] == "for" for m in area["matched"])
        area["opposing"] = sum(m["polarity"] == "against" for m in area["matched"])
    return {"library_version": library_version(), "mode": lib["mode"], "areas": areas}


def _local(value, lang: str):
    if lang != "ta":
        return value
    if isinstance(value, list):
        return [_local(v, lang) for v in value]
    return PLANETS_TA.get(value) or dict(zip(SIGNS, SIGNS_TA)).get(value) or value


def render(rule_id: str, bindings: dict, lang: str) -> str:
    """The reading for a matched rule, with the chart's own planets and houses."""
    rule = next(r for r in library()["rules"] if r["id"] == rule_id)
    values = {k: (", ".join(_local(v, lang)) if isinstance(v, list) else _local(v, lang))
              for k, v in bindings.items()}
    return rule["text"][lang].format_map(values)


def get_rule(rule_id: str) -> dict:
    return next(r for r in library()["rules"] if r["id"] == rule_id)


NOTES = {
    "en": {"draft": "Worked out from {counted} rules (set {version}). An astrologer has not approved these rules yet, so treat this as a draft.",
           "live": "Worked out from {counted} rules (set {version}), all approved by an astrologer."},
    "ta": {"draft": "{counted} விதிகளிலிருந்து கணிக்கப்பட்டது (தொகுப்பு {version}). இந்த விதிகளை ஜோதிடர் இன்னும் ஒப்புக்கொள்ளவில்லை; எனவே இதை வரைவாகக் கருதுங்கள்.",
           "live": "{counted} விதிகளிலிருந்து கணிக்கப்பட்டது (தொகுப்பு {version}); அனைத்தையும் ஜோதிடர் ஒப்புக்கொண்டுள்ளார்."},
}


def area_view(chart: dict, area: str, lang: str) -> dict | None:
    """What the readings show for an area that the rule library covers:
    its level, the rules for and against (with ids), and the themes."""
    result = chart.get("rulebook", {}).get("areas", {}).get(area)
    if not result:
        return None
    factors, themes = [], []
    for m in result["matched"]:
        item = {"id": m["id"], "status": m["status"], "text": render(m["id"], m["bindings"], lang)}
        if m["polarity"] == "theme":
            themes.append(item)
        else:
            item["mark"] = "+" if m["polarity"] == "for" else "−"
            factors.append(item)
    mode = chart["rulebook"]["mode"]
    note = NOTES[lang][mode].format(version=chart["rulebook"]["library_version"],
                                    counted=result["checked"])
    return {"level": result["level"], "factors": factors, "themes": themes, "note": note,
            "supporting": result["supporting"], "opposing": result["opposing"]}
