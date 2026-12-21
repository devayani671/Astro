"""Print a birth chart.

python main.py --date 1995-08-15 --time 10:30 --place Chennai
"""

import argparse
import json
import sys
from datetime import datetime, timezone

from engine import BirthDetails, compute_chart
from engine.constants import SIGNS
from engine.dasha import current_period

# A few cities for trying things out; a geocoding service replaces this later.
PLACES = {
    "chennai": (13.0827, 80.2707), "madurai": (9.9252, 78.1198),
    "coimbatore": (11.0168, 76.9558), "salem": (11.6643, 78.1460),
    "tiruchirappalli": (10.7905, 78.7047), "tirunelveli": (8.7139, 77.7567),
    "thanjavur": (10.7870, 79.1378), "vellore": (12.9165, 79.1325),
}
SHORT = {"Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Mercury": "Me",
         "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa", "Rahu": "Ra",
         "Ketu": "Ke"}
# South Indian chart: signs stay fixed, Pisces top left, clockwise.
GRID = [[11, 0, 1, 2], [10, None, None, 3], [9, None, None, 4], [8, 7, 6, 5]]


def south_indian(chart: dict, key: str, title: str) -> str:
    cells = {s: [] for s in SIGNS}
    cells[chart["lagna"][key]].append("As")
    for name, p in chart["planets"].items():
        cells[p[key]].append(SHORT[name])
    width, rule = 15, "+" + ("-" * 15 + "+") * 4
    lines = [title, rule]
    for row in GRID:
        for part in range(3):
            line = "|"
            for column, i in enumerate(row):
                items = [] if i is None else cells[SIGNS[i]]
                text = ("" if i is None else SIGNS[i] if part == 0
                        else " ".join(items[(part - 1) * 5:part * 5]))
                line += text.ljust(width) + (" " if i is None and column == 1 else "|")
            lines.append(line)
        lines.append(rule)
    return "\n".join(lines)


def dms(degree: float) -> str:
    seconds = int(degree * 3600)
    return f"{seconds // 3600:02}°{seconds // 60 % 60:02}'{seconds % 60:02}\""


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Print a Vedic birth chart")
    ap.add_argument("--date", required=True, help="YYYY-MM-DD")
    ap.add_argument("--time", required=True, help="HH:MM, 24-hour local time")
    ap.add_argument("--place", help=", ".join(PLACES))
    ap.add_argument("--lat", type=float)
    ap.add_argument("--lon", type=float)
    ap.add_argument("--tz", default="Asia/Kolkata")
    ap.add_argument("--unsure", type=int, default=0, metavar="MINUTES",
                    help="how far off the birth time could be")
    ap.add_argument("--node", choices=["mean", "true"], default="mean")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.place:
        if args.place.lower() not in PLACES:
            ap.error("unknown place: use --lat, --lon and --tz instead")
        args.lat, args.lon = PLACES[args.place.lower()]
        args.tz = "Asia/Kolkata"
    elif args.lat is None or args.lon is None:
        ap.error("give --place, or both --lat and --lon")
    try:
        when = datetime.fromisoformat(f"{args.date}T{args.time}")
        chart = compute_chart(BirthDetails(when, args.lat, args.lon, args.tz,
                                           args.unsure), args.node)
    except (ValueError, KeyError) as error:
        ap.error(str(error))

    if args.json:
        print(json.dumps(chart, ensure_ascii=False, indent=2))
        return

    s = chart["settings"]
    print(f"Birth: {chart['birth']['local_time']}   Ayanamsa: {s['ayanamsa']} "
          f"{dms(s['ayanamsa_degrees'])}   Houses: {s['houses']}   "
          f"Node: {s['node']}\n")
    rows = [("Lagna", {**chart["lagna"], "house": 1, "name_ta": "லக்னம்"}),
            *chart["planets"].items()]
    print(f"{'':8} {'Sign':12} {'Degree':10} {'Hs':>2}  {'Nakshatra':19} "
          f"{'D9':12} {'D10':12} Notes")
    for name, p in rows:
        star = f"{p['nakshatra']['name']} {p['nakshatra']['pada']}"
        notes = ", ".join(filter(None, [
            p.get("dignity"),
            "retrograde" if p.get("retrograde") and name not in ("Rahu", "Ketu")
            else None]))
        print(f"{name:8} {p['sign']:12} {dms(p['degree']):10} {p['house']:>2}  "
              f"{star:19} {p['d9_sign']:12} {p['d10_sign']:12} "
              f"{p['name_ta']} · {p['sign_ta']} · {p['nakshatra']['name_ta']}"
              + (f" · {notes}" if notes else ""))
    print("\n" + south_indian(chart, "sign", "Rasi (D1)"))
    print("\n" + south_indian(chart, "d9_sign", "Navamsa (D9)"))

    print("\nVimshottari dasha")
    for p in chart["dashas"]:
        print(f"  {p['lord']:8} {p['start'][:10]} to {p['end'][:10]}")
    periods = [{**p, "antardashas": [
        {**a, "start": datetime.fromisoformat(a["start"]),
         "end": datetime.fromisoformat(a["end"])} for a in p["antardashas"]]}
        for p in chart["dashas"]]
    now = current_period(periods, datetime.now(timezone.utc))
    if now:
        print(f"  Running now: {now[0]} mahadasha, {now[1]} antardasha")
    for fact, options in chart["birth_time"]["uncertain_facts"].items():
        print(f"  Uncertain birth time: {fact} could be {', '.join(options)}")


if __name__ == "__main__":
    main()
