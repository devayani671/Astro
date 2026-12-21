"""The timing calendar: for each coming month, how each life area looks.

Each month is judged at its middle (the 15th, noon UTC) from three things:
the running dasha and sub-period (read from the chart, so they always agree
with Stage 1), where Jupiter and Saturn are that month, and the timing rules
in timing.json. Same chart + same start month + same rules = same calendar.
"""

import hashlib
import json
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path

from engine import ephemeris
from engine.constants import PLANETS_TA, SIGN_LORDS, SIGNS

from .engine import _check

TIMING_PATH = Path(__file__).with_name("timing.json")
AREA_HOUSES = {"career": [10], "money": [2, 11], "relationships": [7],
               "home": [4], "learning": [5]}
AREAS = list(AREA_HOUSES)
STEM_TA = {"Sun": "சூரிய", "Moon": "சந்திர", "Mars": "செவ்வாய்", "Mercury": "புத",
           "Jupiter": "குரு", "Venus": "சுக்கிர", "Saturn": "சனி", "Rahu": "ராகு",
           "Ketu": "கேது"}


@lru_cache(maxsize=1)
def _read() -> tuple[dict, str]:
    data = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
    canonical = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return data, hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:10]


def library() -> dict:
    return _read()[0]


def library_version() -> str:
    return _read()[1]


def reload() -> None:
    _read.cache_clear()


def get_rule(rule_id: str) -> dict:
    return next(r for r in library()["rules"] if r["id"] == rule_id)


def ordinal(n: int, lang: str) -> str:
    if lang == "ta":
        return f"{n}-ஆம்"
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


# ------------------------------------------------------------------ facts ----

class MonthFacts:
    """Everything the timing rules may ask about one month and one area."""

    def __init__(self, area, moon, lagna, transits, main, antar, natal_level, natal_houses):
        self.area, self.houses = area, AREA_HOUSES[area]
        self.moon, self.lagna = moon, lagna          # sign numbers, or None if unknown
        self.transits = transits                     # planet -> sign number this month
        self.main, self.antar = main, antar          # dasha lords, or None
        self.natal_level = natal_level               # strong / mixed / patience / unrated
        self.natal_houses = natal_houses             # planet -> house in the birth chart


def op_planet_from_moon_in(f, planet, houses):
    if f.moon is None:
        return None, {}
    h = (f.transits[planet] - f.moon) % 12 + 1
    return h in houses, {"planet": planet, "n": h}


def op_transit_touches_area(f, planet, offsets, exclude):
    if f.lagna is None:
        return None, {}
    h = (f.transits[planet] - f.lagna) % 12 + 1
    reached = {(h - 1 + k) % 12 + 1 for k in offsets}
    for n in f.houses:
        if n in reached and n not in exclude:
            return True, {"planet": planet, "n": n}
    return False, {}


def op_dasha_touches_area(f, which):
    """The period's lord rules one of the area's houses, or sits in one."""
    lord = f.main if which == "main" else f.antar
    if lord is None or f.lagna is None:
        return None, {}
    for n in f.houses:
        if SIGN_LORDS[(f.lagna + n - 1) % 12] == lord:
            return True, {"lord": lord, "n": n, "how": "rules"}
    for n in f.houses:
        if f.natal_houses[lord] == n:
            return True, {"lord": lord, "n": n, "how": "sits"}
    return False, {"lord": lord}


def op_natal_level_is(f, levels):
    return f.natal_level in levels, {}


OPS = {name[3:]: fn for name, fn in globals().items() if name.startswith("op_")}


# ------------------------------------------------------------------ words ----

def render(rule_id: str, bindings: dict, lang: str) -> str:
    rule = get_rule(rule_id)
    values = dict(bindings)
    n = bindings.get("n")
    values["ord"] = ordinal(n, lang) if n else ""
    if "planet" in bindings:
        values["planet"] = PLANETS_TA[bindings["planet"]] if lang == "ta" else bindings["planet"]
    if "lord" in bindings:
        lord = bindings["lord"]
        values["stem"] = STEM_TA[lord]
        values["lord"] = PLANETS_TA[lord] if lang == "ta" else lord
        how = bindings.get("how")
        if how == "rules":
            values["clause"] = (f"உங்கள் {values['ord']} வீட்டை ஆள்கிறது" if lang == "ta"
                                else f"rules your {values['ord']} house")
        elif how == "sits":
            values["clause"] = (f"உங்கள் {values['ord']} வீட்டில் அமர்ந்திருக்கிறது" if lang == "ta"
                                else f"sits in your {values['ord']} house")
    return rule["text"][lang].format_map(values)


# --------------------------------------------------------------- calendar ----

def _month_starts(start: date, months: int):
    y, m = start.year, start.month
    for _ in range(months):
        yield date(y, m, 1)
        m += 1
        if m == 13:
            y, m = y + 1, 1


def _lords_at(chart: dict, moment: datetime):
    for main in chart["dashas"]:
        if datetime.fromisoformat(main["start"]) <= moment < datetime.fromisoformat(main["end"]):
            for sub in main["antardashas"]:
                if datetime.fromisoformat(sub["start"]) <= moment < datetime.fromisoformat(sub["end"]):
                    return main["lord"], sub["lord"]
    return None, None


def _changes(chart: dict, first: datetime, last: datetime) -> list[dict]:
    out = []
    for main in chart["dashas"]:
        for sub in main["antardashas"]:
            begins = datetime.fromisoformat(sub["start"])
            if first <= begins < last:
                out.append({"date": begins.date().isoformat(), "main": main["lord"], "antar": sub["lord"]})
    return out


def _counted(rule: dict, mode: str) -> bool:
    return mode == "draft" or rule["status"] == "approved"


def calendar(chart: dict, start: date, months: int = 12) -> dict:
    """The month-by-month calendar. start is rounded down to its month."""
    lib = library()
    uncertain = chart["birth_time"]["uncertain_facts"]
    if "moon_nakshatra" in uncertain:
        return {"available": False, "months": [], "library_version": library_version(),
                "mode": lib["mode"]}
    lagna = None if "lagna" in uncertain else SIGNS.index(chart["lagna"]["sign"])
    moon = None if "moon_sign" in uncertain else SIGNS.index(chart["planets"]["Moon"]["sign"])
    natal_houses = {p: d["house"] for p, d in chart["planets"].items()}
    natal = chart.get("rulebook", {}).get("areas", {})
    levels = lib["levels"]
    out = []
    starts = list(_month_starts(start, months))
    for first in starts:
        end_year, end_month = (first.year + (first.month == 12), first.month % 12 + 1)
        mid = datetime(first.year, first.month, 15, 12, tzinfo=timezone.utc)
        month_start = datetime(first.year, first.month, 1, tzinfo=timezone.utc)
        month_end = datetime(end_year, end_month, 1, tzinfo=timezone.utc)
        main, antar = _lords_at(chart, mid)
        slow = ephemeris.planets(ephemeris.julian_day(mid))
        transits = {p: int(slow[p][0] // 30) for p in ("Jupiter", "Saturn")}
        month = {"month": first.strftime("%Y-%m"), "main": main, "antar": antar,
                 "transits": {p: SIGNS[s] for p, s in transits.items()},
                 "changes": _changes(chart, month_start, month_end), "areas": {}}
        for area in AREAS:
            level = natal.get(area, {}).get("level", "unrated") if lagna is not None else "unrated"
            facts = MonthFacts(area, moon, lagna, transits, main, antar, level, natal_houses)
            score, matched, skipped = 0, [], []
            for rule in lib["rules"]:
                if not _counted(rule, lib["mode"]):
                    continue
                value, bindings = _check(facts, rule["when"], OPS)
                if value is None:
                    skipped.append(rule["id"])
                elif value:
                    score += {"for": 1, "against": -1, "theme": 0}[rule["polarity"]] * rule["weight"]
                    matched.append((rule, bindings))
            rating = ("good" if score >= levels["good_at"] else "steady" if score >= levels["slow_below"]
                      else "slow")
            entry = {"score": score, "rating": rating, "skipped": skipped,
                     "matched": [{"id": r["id"], "polarity": r["polarity"], "weight": r["weight"],
                                  "status": r["status"], "bindings": b} for r, b in matched],
                     "factors": {}, "themes": {}}
            for lang in ("en", "ta"):
                entry["factors"][lang] = [
                    {"id": r["id"], "status": r["status"], "mark": "+" if r["polarity"] == "for" else "−",
                     "text": render(r["id"], b, lang)} for r, b in matched if r["polarity"] != "theme"]
                entry["themes"][lang] = [
                    {"id": r["id"], "status": r["status"], "text": render(r["id"], b, lang)}
                    for r, b in matched if r["polarity"] == "theme"]
            month["areas"][area] = entry
        out.append(month)
    return {"available": True, "months": out, "library_version": library_version(),
            "mode": lib["mode"]}
