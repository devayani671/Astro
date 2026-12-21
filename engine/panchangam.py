"""The five limbs (panchangam) of a moment: vara, tithi, nakshatra, yoga, karana.

Tithi, yoga and karana come from how far apart the Sun and Moon are, so they
need no birth-place maths. Vara is the weekday, counted from sunrise.
"""

from datetime import datetime, timedelta, timezone

from . import ephemeris

NAMES = {
    "vara": [("Sunday", "ஞாயிறு"), ("Monday", "திங்கள்"), ("Tuesday", "செவ்வாய்"),
             ("Wednesday", "புதன்"), ("Thursday", "வியாழன்"), ("Friday", "வெள்ளி"),
             ("Saturday", "சனி")],
    "tithi": [("Pratipada", "பிரதமை"), ("Dwitiya", "துவிதியை"), ("Tritiya", "திருதியை"),
              ("Chaturthi", "சதுர்த்தி"), ("Panchami", "பஞ்சமி"), ("Shashti", "சஷ்டி"),
              ("Saptami", "சப்தமி"), ("Ashtami", "அஷ்டமி"), ("Navami", "நவமி"),
              ("Dashami", "தசமி"), ("Ekadashi", "ஏகாதசி"), ("Dwadashi", "துவாதசி"),
              ("Trayodashi", "திரயோதசி"), ("Chaturdashi", "சதுர்த்தசி"),
              ("Purnima", "பௌர்ணமி")],   # the 15th of a dark fortnight is Amavasya
    "yoga": [("Vishkambha", "விஷ்கம்பம்"), ("Priti", "ப்ரீதி"), ("Ayushman", "ஆயுஷ்மான்"),
             ("Saubhagya", "சௌபாக்யம்"), ("Shobhana", "சோபனம்"), ("Atiganda", "அதிகண்டம்"),
             ("Sukarma", "சுகர்மம்"), ("Dhriti", "திருதி"), ("Shula", "சூலம்"),
             ("Ganda", "கண்டம்"), ("Vriddhi", "விருத்தி"), ("Dhruva", "துருவம்"),
             ("Vyaghata", "வியாகாதம்"), ("Harshana", "ஹர்ஷணம்"), ("Vajra", "வஜ்ரம்"),
             ("Siddhi", "சித்தி"), ("Vyatipata", "வியதீபாதம்"), ("Variyana", "வரீயான்"),
             ("Parigha", "பரிகம்"), ("Shiva", "சிவம்"), ("Siddha", "சித்தம்"),
             ("Sadhya", "சாத்தியம்"), ("Shubha", "சுபம்"), ("Shukla", "சுக்லம்"),
             ("Brahma", "பிரம்மம்"), ("Indra", "ஐந்திரம்"), ("Vaidhriti", "வைதிருதி")],
    "karana": [("Bava", "பவம்"), ("Balava", "பாலவம்"), ("Kaulava", "கௌலவம்"),
               ("Taitila", "தைதுலை"), ("Garaja", "கரசை"), ("Vanija", "வணிஜை"),
               ("Vishti", "விஷ்டி (பத்திரை)")],
}
AMAVASYA = ("Amavasya", "அமாவாசை")
FIXED_KARANAS = {0: ("Kimstughna", "கிம்ஸ்துக்னம்"), 57: ("Shakuni", "சகுனி"),
                 58: ("Chatushpada", "சதுஷ்பாதம்"), 59: ("Naga", "நாகவம்")}


def from_longitudes(sun: float, moon: float) -> dict:
    """Tithi, yoga and karana from sidereal Sun and Moon longitudes."""
    gap = (moon - sun) % 360
    tithi = int(gap // 12)                     # 0..29
    in_paksha = tithi % 15 + 1                 # 1..15
    paksha = "shukla" if tithi < 15 else "krishna"
    tithi_name = (AMAVASYA if tithi == 29 else NAMES["tithi"][in_paksha - 1])
    half = int(gap // 6)                       # 0..59
    karana = FIXED_KARANAS.get(half) or NAMES["karana"][(half - 1) % 7]
    yoga = int(((sun + moon) % 360) // (360 / 27))
    return {
        "tithi": {"number": tithi + 1, "in_paksha": in_paksha, "paksha": paksha,
                  "name": tithi_name[0], "name_ta": tithi_name[1]},
        "yoga": {"number": yoga + 1, "name": NAMES["yoga"][yoga][0],
                 "name_ta": NAMES["yoga"][yoga][1]},
        "karana": {"number": half + 1, "name": karana[0], "name_ta": karana[1]},
    }


def vara(moment: datetime, latitude: float, longitude: float) -> dict:
    """The weekday that rules this moment. The day changes at sunrise, so a
    birth before sunrise belongs to the previous weekday."""
    local_midnight = moment.replace(hour=0, minute=0, second=0, microsecond=0)
    rise = ephemeris.sunrise(ephemeris.julian_day(local_midnight), latitude, longitude)
    weekday = moment.weekday()
    if rise is not None and ephemeris.julian_day(moment) < rise:
        weekday = (weekday - 1) % 7
    index = (weekday + 1) % 7                  # Python counts from Monday
    return {"number": index + 1, "name": NAMES["vara"][index][0],
            "name_ta": NAMES["vara"][index][1]}


def at(moment: datetime, latitude: float, longitude: float) -> dict:
    jd = ephemeris.julian_day(moment)
    bodies = ephemeris.planets(jd)
    limbs = from_longitudes(bodies["Sun"][0], bodies["Moon"][0])
    return {"vara": vara(moment, latitude, longitude), **limbs}


def with_uncertainty(moment: datetime, latitude: float, longitude: float,
                     margin_minutes: int) -> dict:
    """The panchangam at the birth moment, and which limbs change anywhere
    inside the birth-time margin (each listed with every name it could be)."""
    main = at(moment, latitude, longitude)
    options = {key: {} for key in main}
    base = moment.astimezone(timezone.utc)
    zone = moment.tzinfo
    step = 1 if margin_minutes <= 60 else 10   # a tithi lasts hours, not minutes
    for offset in range(-margin_minutes, margin_minutes + 1, step):
        point = (base + timedelta(minutes=offset)).astimezone(zone)
        for key, value in at(point, latitude, longitude).items():
            options[key][value["name"]] = value["name_ta"]
    main["uncertain"] = {key: [{"name": n, "name_ta": t} for n, t in found.items()]
                         for key, found in options.items() if len(found) > 1}
    return main
