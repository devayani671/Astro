"""Pure arithmetic on sidereal longitudes (degrees, 0 <= lon < 360)."""

from .constants import (EXALTED, MOOLATRIKONA, NAKSHATRAS, NAKSHATRAS_TA, OWN)


def sign_index(lon: float) -> int:
    return int(lon // 30) % 12


def navamsa_index(lon: float) -> int:
    """D9 sign: 108 navamsas of 3°20' run continuously from Aries."""
    return int(lon * 108 / 360) % 12


def dasamsa_index(lon: float) -> int:
    """D10 sign: odd signs count from themselves, even signs from the 9th."""
    sign = sign_index(lon)
    part = int((lon % 30) // 3)
    start = sign if sign % 2 == 0 else sign + 8  # index 0 = Aries, an odd sign
    return (start + part) % 12


def nakshatra(lon: float) -> dict:
    quarter = int(lon * 108 / 360) % 108
    index = quarter // 4
    return {"index": index, "name": NAKSHATRAS[index],
            "name_ta": NAKSHATRAS_TA[index], "pada": quarter % 4 + 1}


def dignity(planet: str, lon: float) -> str | None:
    """Exalted, debilitated, moolatrikona, own, or None.

    Rahu and Ketu always give None because traditions disagree on them.
    """
    if planet not in EXALTED:
        return None
    sign, degree = sign_index(lon), lon % 30
    mt_sign, mt_from, mt_to = MOOLATRIKONA[planet]
    if sign == mt_sign and mt_from <= degree < mt_to:
        return "moolatrikona"
    if sign == EXALTED[planet]:
        # Mercury is exalted in Virgo, also its own sign: own after 20 degrees.
        return "own" if planet == "Mercury" and degree >= 20 else "exalted"
    if sign == (EXALTED[planet] + 6) % 12:
        return "debilitated"
    return "own" if sign in OWN[planet] else None
