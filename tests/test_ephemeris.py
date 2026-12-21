"""Astronomy checked against sources other than Swiss Ephemeris."""

from datetime import datetime, timezone
from math import atan2, cos, degrees, radians, sin, tan

import pytest

from engine import ephemeris

JDS = [2433282.5, 2444239.75, 2451545.0, 2457023.25, 2460676.5]
# NASA JPL Horizons: apparent geocentric ecliptic longitude of date
# (observer table, quantity 31, centre 500@399), at the dates above in UT.
JPL = {
    "Sun": [280.0048301, 279.9696947, 280.3689092, 279.9756852, 280.8136000],
    "Moon": [61.4154091, 86.4546198, 223.3237860, 47.3113395, 293.9135958],
    "Mercury": [299.4472523, 268.3381992, 271.8892699, 293.2590389, 259.8699677],
    "Venus": [316.9794775, 311.7056225, 241.5657794, 296.4087302, 327.7120986],
    "Mars": [182.2111967, 164.0141711, 327.9632921, 320.8551817, 121.9179094],
    "Jupiter": [306.5053249, 160.1936030, 25.2530685, 141.7770785, 73.2154465],
    "Saturn": [169.4374218, 176.9896654, 40.3956366, 240.8409993, 344.5240525],
}


def gap_arcsec(a, b):
    return abs((a - b + 180) % 360 - 180) * 3600


@pytest.mark.parametrize("planet", JPL)
@pytest.mark.parametrize("n", range(len(JDS)))
def test_positions_match_nasa(planet, n):
    jd = JDS[n]
    tropical = ephemeris.planets(jd)[planet][0] + ephemeris.ayanamsa(jd)
    assert gap_arcsec(tropical, JPL[planet][n]) < 5


def test_lahiri_definition():
    # Official Indian value: 23°15'00.658" on 21 March 1956, 0h TT.
    jd = ephemeris.julian_day(datetime(1956, 3, 21, tzinfo=timezone.utc))
    assert gap_arcsec(ephemeris.ayanamsa(jd), 23 + 15 / 60 + 0.658 / 3600) < 1


@pytest.mark.parametrize("lat,lon", [(13.08, 80.27), (51.5, -0.12),
                                     (-33.87, 151.2), (40.7, -74.0)])
@pytest.mark.parametrize("jd", JDS)
def test_ascendant_matches_textbook_formula(jd, lat, lon):
    days = jd - 2451545.0
    sidereal = 280.46061837 + 360.98564736629 * days + lon
    ramc, tilt = radians(sidereal), radians(23.4392911 - 3.563e-7 * days)
    expected = degrees(atan2(cos(ramc), -(sin(ramc) * cos(tilt)
                                          + tan(radians(lat)) * sin(tilt))))
    tropical = ephemeris.ascendant(jd, lat, lon) + ephemeris.ayanamsa(jd)
    assert gap_arcsec(tropical, expected) < 60  # formula omits nutation


def test_ketu_is_opposite_rahu():
    p = ephemeris.planets(JDS[2])
    assert (p["Ketu"][0] - p["Rahu"][0]) % 360 == pytest.approx(180)
