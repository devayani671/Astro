"""The only module that talks to Swiss Ephemeris."""

from datetime import datetime, timezone

import swisseph as swe

# Built-in Moshier model: no data files needed. Stated explicitly so results
# cannot change depending on whether ephemeris files happen to be installed.
EPHEMERIS = swe.FLG_MOSEPH
BODIES = {"Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS,
          "Mercury": swe.MERCURY, "Jupiter": swe.JUPITER, "Venus": swe.VENUS,
          "Saturn": swe.SATURN}
NODES = {"mean": swe.MEAN_NODE, "true": swe.TRUE_NODE}


def julian_day(moment: datetime) -> float:
    u = moment.astimezone(timezone.utc)
    hours = u.hour + u.minute / 60 + (u.second + u.microsecond / 1e6) / 3600
    return swe.julday(u.year, u.month, u.day, hours)


def _longitude(jd: float, body: int) -> tuple[float, float]:
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = EPHEMERIS | swe.FLG_SIDEREAL | swe.FLG_SPEED
    values, _ = swe.calc_ut(jd, body, flags)
    return values[0] % 360, values[3]


def moon(jd: float) -> float:
    return _longitude(jd, swe.MOON)[0]


def planets(jd: float, node: str = "mean") -> dict[str, tuple[float, float]]:
    """Sidereal (longitude, speed in degrees per day) for the nine grahas."""
    result = {name: _longitude(jd, body) for name, body in BODIES.items()}
    rahu, speed = _longitude(jd, NODES[node])
    result["Rahu"] = (rahu, speed)
    result["Ketu"] = ((rahu + 180) % 360, speed)
    return result


def ascendant(jd: float, latitude: float, longitude: float) -> float:
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    _, points = swe.houses_ex(jd, latitude, longitude, b"W",
                              EPHEMERIS | swe.FLG_SIDEREAL)
    return points[0] % 360


def ayanamsa(jd: float) -> float:
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    return swe.get_ayanamsa_ex_ut(jd, EPHEMERIS)[1]


def sunrise(jd_after: float, latitude: float, longitude: float) -> float | None:
    """Julian day (UT) of the first sunrise after jd_after, or None if the Sun
    does not rise (polar day or night)."""
    found, times = swe.rise_trans(jd_after, swe.SUN, swe.CALC_RISE,
                                  (longitude, latitude, 0), 1013.25, 15.0, EPHEMERIS)
    return times[0] if found == 0 else None


def sunset(jd_after: float, latitude: float, longitude: float) -> float | None:
    """Julian day (UT) of the first sunset after jd_after, or None."""
    found, times = swe.rise_trans(jd_after, swe.SUN, swe.CALC_SET,
                                  (longitude, latitude, 0), 1013.25, 15.0, EPHEMERIS)
    return times[0] if found == 0 else None
