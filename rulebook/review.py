"""Make the sheet an astrologer reads and signs off: python -m rulebook.review"""

import html
from pathlib import Path

from . import timing
from .engine import library, library_version

AREA = {"career": "Career", "relationships": "Marriage", "timing": "Timing (monthly calendar)"}
WORDS = {
    "lord_in_houses": "Lord of house {0} sits in house {1}",
    "lord_dignity_in": "Lord of house {0} is {1}",
    "benefic_in": "A benefic (Jupiter, Venus, Mercury), not the lord, is in house {0}",
    "malefic_in": "A harsh planet (Sun, Mars, Saturn, Rahu, Ketu), not the lord, is in house {0} (never counted in houses 3, 6, 10, 11)",
    "jupiter_aspects": "Jupiter looks at house {0} (5th, 7th, 9th from itself)",
    "saturn_aspects": "Saturn looks at house {0} (3rd, 7th, 10th from itself)",
    "planet_in_house": "{0} is in house {1}",
    "planet_in_houses": "{0} is in one of the houses {1}",
    "planet_dignity_in": "{0} is {1}",
    "yoga_present": "The yoga '{0}' is present",
    "dosham_status_in": "Sevvai dosham status is {0}",
    "d9_strong": "{0} is in its own or exalted sign in the Navamsa",
    "planet_from_moon_in": "{0} is transiting house {1} counted from the birth Moon sign",
    "transit_touches_area": "{0} is transiting a house the area looks at, or aspecting it (offsets {1} from itself; houses {2} excluded)",
    "dasha_touches_area": "The running {0} dasha lord rules one of the area's houses or sits in one (main = mahadasha, antar = bhukti)",
    "natal_level_is": "The area's natal level (from the life-area rules) is one of: {0}",
}


def describe(cond: dict) -> str:
    if "op" in cond:
        return WORDS[cond["op"]].format(*[", ".join(map(str, a)) if isinstance(a, list) else a for a in cond["args"]])
    if "all" in cond:
        return " AND ".join(describe(c) for c in cond["all"])
    if "any" in cond:
        return " OR ".join(describe(c) for c in cond["any"])
    return "NOT (" + describe(cond["not"]) + ")"


def build() -> str:
    lib = library()
    rows = []
    for r in lib["rules"] + [dict(t, area="timing") for t in timing.library()["rules"]]:
        effect = {"for": "Supports", "against": "Opposes", "theme": "Theme (no score)"}[r["polarity"]]
        src = r["source"]
        rows.append(
            "<tr><td>{id}</td><td>{area}</td><td>{effect}</td><td>{w}</td><td>{cond}</td>"
            "<td>{en}</td><td lang='ta'>{ta}</td><td>{work}<br>{loc}</td><td>{status}</td>"
            "<td class='sign'></td></tr>".format(
                id=r["id"], area=AREA.get(r["area"], r["area"]), effect=effect, w=r["weight"],
                cond=html.escape(describe(r["when"])), en=html.escape(r["text"]["en"]),
                ta=html.escape(r["text"]["ta"]), work=html.escape(src["work"]),
                loc=html.escape(src["locator"] or "(chapter/verse to fill in)"),
                status=r["status"]))
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Rule review sheet</title>
<style>body{{font:13px system-ui,'Noto Sans Tamil',sans-serif;margin:1.5rem}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #999;padding:.35rem;vertical-align:top}}th{{background:#eee}}.sign{{min-width:9rem}}</style></head><body>
<h1>Rule review sheet (life-area rules {library_version()}, timing rules {timing.library_version()})</h1>
<p>For each rule please write Approve / Change / Reject, the chapter and verse of the source, and sign.
Weight is how many points the rule adds (Supports) or removes (Opposes). Score of 2 or more: "Supportive";
0 or 1: "Mixed"; below 0: "Needs patience". Please also check the Tamil text.</p>
<table><tr><th>ID</th><th>Area</th><th>Effect</th><th>Weight</th><th>Condition</th><th>English text</th>
<th>Tamil text</th><th>Source</th><th>Status</th><th>Decision, verse, sign</th></tr>
{''.join(rows)}</table></body></html>"""


def main() -> None:
    out = Path(__file__).with_name("review_sheet.html")
    out.write_text(build(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
