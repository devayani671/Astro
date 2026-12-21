"""Vimshottari dasha: mahadashas and antardashas from the Moon's longitude."""

from datetime import datetime, timedelta

from .constants import DASHA_YEARS

YEAR_DAYS = 365.25
NAKSHATRA_SPAN = 360 / 27


def vimshottari(moon_lon: float, birth: datetime) -> list[dict]:
    """Nine mahadashas. The first is cut to begin at birth."""
    position = moon_lon / NAKSHATRA_SPAN
    first = int(position) % 9
    elapsed_days = (position % 1) * DASHA_YEARS[first][1] * YEAR_DAYS
    start = birth - timedelta(days=elapsed_days)

    periods = []
    for i in range(9):
        lord, years = DASHA_YEARS[(first + i) % 9]
        end = start + timedelta(days=years * YEAR_DAYS)
        subs, sub_start = [], start
        for j in range(9):
            sub_lord, sub_years = DASHA_YEARS[(first + i + j) % 9]
            sub_end = (end if j == 8 else sub_start
                       + timedelta(days=years * sub_years / 120 * YEAR_DAYS))
            if sub_end > birth:
                subs.append({"lord": sub_lord, "start": max(sub_start, birth),
                             "end": sub_end})
            sub_start = sub_end
        periods.append({"lord": lord, "start": max(start, birth), "end": end,
                        "antardashas": subs})
        start = end
    return periods


def current_period(periods: list[dict], when: datetime) -> tuple[str, str] | None:
    """(mahadasha lord, antardasha lord) at a moment, or None if outside."""
    for maha in periods:
        for antar in maha["antardashas"]:
            if antar["start"] <= when < antar["end"]:
                return maha["lord"], antar["lord"]
    return None
