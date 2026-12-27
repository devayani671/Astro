"""Tamil marriage matching: the 10 Poruthams, worked out from the two Moon
positions, plus a Sevvai dosham comparison.

Everything here is a fixed table or a counting rule. A porutham answers
True (matches), False (does not) or None (cannot be said, because the birth
time leaves the Moon's star or sign uncertain). There is no text here: the
words live in readings_porutham.py.

These are the commonly taught rules of the Tamil tradition. Schools differ on
a few of them, so every rule is a draft until an astrologer approves it.
"""

from .constants import PLANETS, SIGN_LORDS, SIGNS

# Star numbers follow constants.NAKSHATRAS: 0 Ashwini ... 26 Revati.

GANA = ("deva", "manushya", "rakshasa")
_GANA_OF = {
    "deva": (0, 4, 6, 7, 12, 14, 16, 21, 26),
    "manushya": (1, 3, 5, 10, 11, 19, 20, 24, 25),
    "rakshasa": (2, 8, 9, 13, 15, 17, 18, 22, 23),
}
GANA_OF = {n: g for g, stars in _GANA_OF.items() for n in stars}

YONI_OF = {
    0: "horse", 1: "elephant", 2: "sheep", 3: "serpent", 4: "serpent", 5: "dog",
    6: "cat", 7: "sheep", 8: "cat", 9: "rat", 10: "rat", 11: "cow", 12: "buffalo",
    13: "tiger", 14: "buffalo", 15: "tiger", 16: "deer", 17: "deer", 18: "dog",
    19: "monkey", 20: "mongoose", 21: "monkey", 22: "lion", 23: "horse",
    24: "lion", 25: "cow", 26: "elephant",
}
YONI_ENEMIES = {frozenset(p) for p in [
    ("cow", "tiger"), ("elephant", "lion"), ("horse", "buffalo"), ("dog", "deer"),
    ("serpent", "mongoose"), ("monkey", "sheep"), ("cat", "rat")]}

_RAJJU_OF = {
    "feet": (0, 8, 9, 17, 18, 26),
    "thigh": (1, 7, 10, 16, 19, 25),
    "navel": (2, 6, 11, 15, 20, 24),
    "neck": (3, 5, 12, 14, 21, 23),
    "head": (4, 13, 22),
}
RAJJU_OF = {n: r for r, stars in _RAJJU_OF.items() for n in stars}

VEDHA_PAIRS = {frozenset(p) for p in [
    (0, 17), (1, 16), (2, 15), (3, 14), (5, 21), (6, 20), (7, 19), (8, 18),
    (9, 26), (10, 25), (11, 24), (12, 23),
    (4, 13), (4, 22), (13, 22)]}   # Mrigasira, Chitra and Dhanishta are vedha to one another

# Rasis the sign "holds sway over" (vasya).
VASYA = {
    "Aries": ("Leo", "Scorpio"), "Taurus": ("Cancer", "Libra"), "Gemini": ("Virgo",),
    "Cancer": ("Scorpio", "Sagittarius"), "Leo": ("Libra",),
    "Virgo": ("Pisces", "Gemini"), "Libra": ("Capricorn", "Virgo"),
    "Scorpio": ("Cancer",), "Sagittarius": ("Pisces",),
    "Capricorn": ("Aries", "Aquarius"), "Aquarius": ("Aries",), "Pisces": ("Capricorn",),
}

# Natural enemies among the seven planets that rule signs.
ENEMIES = {
    "Sun": {"Venus", "Saturn"}, "Moon": set(), "Mars": {"Mercury"},
    "Mercury": {"Moon"}, "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"}, "Saturn": {"Sun", "Moon", "Mars"},
}

KEYS = ["dina", "gana", "mahendra", "stree_deergha", "yoni", "rasi",
        "rasi_adhipati", "vasya", "rajju", "vedha"]
# The traditions treat these two as serious on their own.
CRITICAL = ("rajju", "vedha")


def _count(a: int, b: int, size: int) -> int:
    """Counting from a to b, both included: the same place is 1."""
    return (b - a) % size + 1


def _person(chart: dict) -> dict:
    moon = chart["planets"]["Moon"]
    uncertain = chart["birth_time"]["uncertain_facts"]
    star_known = "moon_nakshatra" not in uncertain
    sign_known = "moon_sign" not in uncertain
    return {
        "star": moon["nakshatra"]["index"] if star_known else None,
        "pada": moon["nakshatra"]["pada"] if star_known else None,
        "sign": SIGNS.index(moon["sign"]) if sign_known else None,
        "star_options": uncertain.get("moon_nakshatra", []),
        "sign_options": uncertain.get("moon_sign", []),
    }


def _dina(b, g):
    if b["star"] is None or g["star"] is None:
        return None, {}
    count = _count(b["star"], g["star"], 27)
    rem = count % 9
    return rem in (2, 4, 6, 8, 0), {"count": count, "rem": rem}


def _gana(b, g):
    if b["star"] is None or g["star"] is None:
        return None, {}
    bg, gg = GANA_OF[b["star"]], GANA_OF[g["star"]]
    ok = bg == gg or {bg, gg} == {"deva", "manushya"}
    return ok, {"bride": bg, "groom": gg}


def _mahendra(b, g):
    if b["star"] is None or g["star"] is None:
        return None, {}
    count = _count(b["star"], g["star"], 27)
    return count in (4, 7, 10, 13, 16, 19, 22, 25), {"count": count}


def _stree_deergha(b, g):
    if b["star"] is None or g["star"] is None:
        return None, {}
    count = _count(b["star"], g["star"], 27)
    return count > 13, {"count": count}


def _yoni(b, g):
    if b["star"] is None or g["star"] is None:
        return None, {}
    ba, ga = YONI_OF[b["star"]], YONI_OF[g["star"]]
    return frozenset((ba, ga)) not in YONI_ENEMIES, {"bride": ba, "groom": ga}


def _rasi(b, g):
    if b["sign"] is None or g["sign"] is None:
        return None, {}
    count = _count(b["sign"], g["sign"], 12)
    return count > 6 and count != 8, {"count": count}


def _rasi_adhipati(b, g):
    if b["sign"] is None or g["sign"] is None:
        return None, {}
    bl, gl = SIGN_LORDS[b["sign"]], SIGN_LORDS[g["sign"]]
    ok = bl == gl or (gl not in ENEMIES[bl] and bl not in ENEMIES[gl])
    return ok, {"bride": bl, "groom": gl}


def _vasya(b, g):
    if b["sign"] is None or g["sign"] is None:
        return None, {}
    bs, gs = SIGNS[b["sign"]], SIGNS[g["sign"]]
    return gs in VASYA[bs] or bs in VASYA[gs], {"bride": bs, "groom": gs}


def _rajju(b, g):
    if b["star"] is None or g["star"] is None:
        return None, {}
    br, gr = RAJJU_OF[b["star"]], RAJJU_OF[g["star"]]
    return br != gr, {"bride": br, "groom": gr}


def _vedha(b, g):
    if b["star"] is None or g["star"] is None:
        return None, {}
    return frozenset((b["star"], g["star"])) not in VEDHA_PAIRS, {}


RULES = {"dina": _dina, "gana": _gana, "mahendra": _mahendra,
         "stree_deergha": _stree_deergha, "yoni": _yoni, "rasi": _rasi,
         "rasi_adhipati": _rasi_adhipati, "vasya": _vasya, "rajju": _rajju,
         "vedha": _vedha}


def sevvai_comparison(bride: dict, groom: dict, key: str = "sevvai") -> dict:
    """Compares the two Sevvai (or, with key="rahu_ketu", Rahu-Ketu) dosham results.
    Dosham on both sides is said to balance out; dosham on one side only is the
    case that needs care."""
    # a dosham that an exception rule cancels counts as no dosham
    b = bride["doshas"][key]["status"].replace("cancelled", "none")
    g = groom["doshas"][key]["status"].replace("cancelled", "none")
    if "unclear" in (b, g):
        outcome = "unclear"
    elif b == g == "none":
        outcome = "none"
    elif "reduced" in (b, g) and "present" not in (b, g):
        outcome = "mild"                       # only reduced on one or both sides
    elif b in ("present", "reduced") and g in ("present", "reduced"):
        outcome = "balanced"
    elif b == "present" or g == "present":
        outcome = "bride_only" if b == "present" else "groom_only"
    else:
        outcome = "mild"                       # one side reduced, other none
    return {"bride": bride["doshas"][key]["status"], "groom": groom["doshas"][key]["status"], "outcome": outcome}


ONE_SIDED = ("bride_only", "groom_only")
HAS = ("present", "reduced")


def cross_balance(sevvai: dict, rahu_ketu: dict) -> None:
    """Tradition says a Sevvai dosham on one side is balanced by a Rahu-Ketu
    dosham on the other side, and the other way round."""
    for this, other in ((sevvai, rahu_ketu), (rahu_ketu, sevvai)):
        if this["outcome"] in ONE_SIDED:
            partner = "groom" if this["outcome"] == "bride_only" else "bride"
            if other[partner] in HAS:
                this["outcome"] = "balanced_other"


def verdict(matched: int, unknown: int, failed: set, sevvai: str, rahu_ketu: str = "none") -> str:
    """incomplete / good / acceptable / needs_review. Draft thresholds.
    A dosham on one side only (Sevvai or Rahu-Ketu) lowers the level by one."""
    if unknown:
        return "incomplete"
    if failed & set(CRITICAL):
        return "needs_review"
    level = 2 if matched >= 7 else 1 if matched >= 6 else 0
    if sevvai in ONE_SIDED or rahu_ketu in ONE_SIDED:
        level -= 1
    return ("needs_review", "acceptable", "good")[max(level, 0)]


def match(bride_chart: dict, groom_chart: dict) -> dict:
    b, g = _person(bride_chart), _person(groom_chart)
    items = []
    for key in KEYS:
        ok, values = RULES[key](b, g)
        items.append({"key": key, "ok": ok, "values": values})
    matched = sum(i["ok"] is True for i in items)
    unknown = sum(i["ok"] is None for i in items)
    failed = {i["key"] for i in items if i["ok"] is False}
    sevvai = sevvai_comparison(bride_chart, groom_chart)
    rahu_ketu = sevvai_comparison(bride_chart, groom_chart, "rahu_ketu")
    cross_balance(sevvai, rahu_ketu)
    return {
        "bride": b, "groom": g, "poruthams": items,
        "matched": matched, "failed_count": len(failed), "unknown": unknown,
        "sevvai": sevvai, "rahu_ketu": rahu_ketu,
        "kala_sarpa": {"bride": bride_chart["doshas"]["kala_sarpa"]["status"],
                       "groom": groom_chart["doshas"]["kala_sarpa"]["status"]},
        "verdict": verdict(matched, unknown, failed, sevvai["outcome"], rahu_ketu["outcome"]),
    }
