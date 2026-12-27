"""Birth details in, complete JSON-ready chart facts out."""

import rulebook
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from . import ephemeris, panchangam
from .constants import PLANETS, PLANETS_TA, SIGNS, SIGNS_TA
from .dasha import YEAR_DAYS, vimshottari
from .yogas import kala_sarpa, rahu_ketu_dosham, sevvai_dosham, yogas
from .zodiac import (dasamsa_index, dignity, nakshatra, navamsa_index,
                     sign_index)


@dataclass(frozen=True)
class BirthDetails:
    local_time: datetime          # clock time at the birthplace, no tzinfo
    latitude: float               # north positive
    longitude: float              # east positive
    timezone: str                 # IANA name, e.g. "Asia/Kolkata"
    uncertainty_minutes: int = 0  # birth time could be off by this much

    def __post_init__(self):
        if self.local_time.tzinfo is not None:
            raise ValueError("local_time must not carry a timezone")
        if not -66 <= self.latitude <= 66:
            raise ValueError("latitude must be between -66 and 66 (the "
                             "ascendant is unreliable in polar regions)")
        if not -180 <= self.longitude <= 180:
            raise ValueError("longitude must be between -180 and 180")
        if not 0 <= self.uncertainty_minutes <= 720:
            raise ValueError("uncertainty_minutes must be between 0 and 720")

    def moment(self) -> datetime:
        """Exact birth moment, using the historical rules of the timezone."""
        zone = ZoneInfo(self.timezone)
        first = self.local_time.replace(tzinfo=zone, fold=0)
        second = self.local_time.replace(tzinfo=zone, fold=1)
        if first.utcoffset() != second.utcoffset():
            back = first.astimezone(timezone.utc).astimezone(zone)
            if back.replace(tzinfo=None) != self.local_time:
                raise ValueError("this clock time never existed: clocks were "
                                 "moved forward over it")
            raise ValueError("this clock time happened twice: clocks were "
                             "moved back over it")
        return first


def _place(lon: float) -> dict:
    sign = sign_index(lon)
    return {"longitude": round(lon, 6), "sign": SIGNS[sign],
            "sign_ta": SIGNS_TA[sign], "degree": round(lon - sign * 30, 6),
            "nakshatra": nakshatra(lon), "d9_sign": SIGNS[navamsa_index(lon)],
            "d10_sign": SIGNS[dasamsa_index(lon)]}


def _time_sensitivity(birth: BirthDetails, moment: datetime) -> dict:
    """Which key facts change anywhere inside the birth-time uncertainty."""
    seen = {"lagna": set(), "d9_lagna": set(), "moon_sign": set(),
            "moon_nakshatra": set()}
    margin = birth.uncertainty_minutes
    # Subtracting in UTC keeps this right across daylight-saving changes.
    base = moment.astimezone(timezone.utc)
    for offset in range(-margin, margin + 1):
        jd = ephemeris.julian_day(base + timedelta(minutes=offset))
        asc = ephemeris.ascendant(jd, birth.latitude, birth.longitude)
        moon = ephemeris.moon(jd)
        seen["lagna"].add(SIGNS[sign_index(asc)])
        seen["d9_lagna"].add(SIGNS[navamsa_index(asc)])
        seen["moon_sign"].add(SIGNS[sign_index(moon)])
        seen["moon_nakshatra"].add(nakshatra(moon)["name"])
    return {"uncertainty_minutes": margin,
            "uncertain_facts": {k: sorted(v) for k, v in seen.items()
                                if len(v) > 1}}


def compute_chart(birth: BirthDetails, node: str = "mean") -> dict:
    if node not in ephemeris.NODES:
        raise ValueError("node must be 'mean' or 'true'")
    moment = birth.moment()
    jd = ephemeris.julian_day(moment)
    asc = ephemeris.ascendant(jd, birth.latitude, birth.longitude)
    positions = ephemeris.planets(jd, node)

    planets = {}
    for name in PLANETS:
        lon, speed = positions[name]
        planets[name] = {
            **_place(lon), "name_ta": PLANETS_TA[name],
            "house": (sign_index(lon) - sign_index(asc)) % 12 + 1,
            "retrograde": speed < 0, "dignity": dignity(name, lon)}

    def dated(period):
        out = {**period, "start": period["start"].isoformat(),
               "end": period["end"].isoformat()}
        if "antardashas" in period:
            out["antardashas"] = [dated(a) for a in period["antardashas"]]
        return out

    birth_utc = moment.astimezone(timezone.utc)
    chart = {
        "settings": {"zodiac": "sidereal", "ayanamsa": "Lahiri",
                     "ayanamsa_degrees": round(ephemeris.ayanamsa(jd), 6),
                     "houses": "whole sign", "node": node,
                     "dasha_year_days": YEAR_DAYS},
        "birth": {"local_time": moment.isoformat(),
                  "utc_time": birth_utc.isoformat(),
                  "latitude": birth.latitude, "longitude": birth.longitude,
                  "timezone": birth.timezone},
        "lagna": _place(asc),
        "planets": planets,
        "dashas": [dated(p) for p in
                   vimshottari(positions["Moon"][0], birth_utc)],
        "birth_time": _time_sensitivity(birth, moment),
        "panchangam": panchangam.with_uncertainty(
            moment, birth.latitude, birth.longitude, birth.uncertainty_minutes),
    }
    chart["doshas"] = {"sevvai": sevvai_dosham(chart), "rahu_ketu": rahu_ketu_dosham(chart),
                       "kala_sarpa": kala_sarpa(chart)}
    chart["yogas"] = yogas(chart)
    chart["rulebook"] = rulebook.evaluate(chart)
    return chart
