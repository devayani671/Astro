"""Today's panchangam for the home page: Tamil date, tithi, star, Rahu kalam, Emakandam.

Worked out for Chennai in Indian time. Rahu kalam and Emakandam use the common
6:00-18:00 day split into eight parts of 90 minutes, by weekday.
"""

import datetime as dt
from functools import lru_cache
from zoneinfo import ZoneInfo

from engine import ephemeris, panchangam, zodiac

IST = ZoneInfo("Asia/Kolkata")
CHENNAI = (13.0827, 80.2707)
MONTHS_TA = ["சித்திரை", "வைகாசி", "ஆனி", "ஆடி", "ஆவணி", "புரட்டாசி",
             "ஐப்பசி", "கார்த்திகை", "மார்கழி", "தை", "மாசி", "பங்குனி"]
MONTHS_EN = ["Chithirai", "Vaikasi", "Aani", "Aadi", "Aavani", "Purattasi",
             "Aippasi", "Karthigai", "Margazhi", "Thai", "Maasi", "Panguni"]
# Which of the eight 90-minute parts (counted from 6:00, Sunday first).
RAHU = [8, 2, 7, 5, 6, 4, 3]
EMA = [5, 4, 3, 2, 1, 7, 6]
KULIGAI = [7, 6, 5, 4, 3, 2, 1]


def _sun_sign_at_sunset(day: dt.date) -> int:
    """Tamil months follow the Sun's sign at sunset (taken as 18:00)."""
    moment = dt.datetime(day.year, day.month, day.day, 18, 0, tzinfo=IST)
    return int(ephemeris.planets(ephemeris.julian_day(moment))["Sun"][0] // 30)


def tamil_date(day: dt.date) -> dict:
    month = _sun_sign_at_sunset(day)
    number, back = 1, day - dt.timedelta(days=1)
    while _sun_sign_at_sunset(back) == month and number < 32:
        number += 1
        back -= dt.timedelta(days=1)
    return {"month": MONTHS_TA[month], "month_en": MONTHS_EN[month], "day": number}


def birth_tamil_date(local: dt.datetime, latitude: float, longitude: float, time_known: bool = True) -> dict:
    """The Tamil date of a birth, as a printed jathagam gives it: year name, month and day.
    A Tamil day runs from sunrise to sunrise, so a birth before sunrise belongs to the day before."""
    from rasi_palan import YEAR_NAMES, tamil_new_year
    day = local.date()
    if time_known:
        midnight = dt.datetime(day.year, day.month, day.day, tzinfo=local.tzinfo)
        rise = ephemeris.sunrise(ephemeris.julian_day(midnight), latitude, longitude)
        if rise is not None and ephemeris.julian_day(local) < rise:
            day -= dt.timedelta(days=1)
    t = tamil_date(day)
    year = day.year if day >= tamil_new_year(day.year) else day.year - 1
    ta, en = YEAR_NAMES[(year - 1987) % 60]
    return {"year": ta, "year_en": en, "month": t["month"], "month_en": t["month_en"], "day": t["day"]}


def _slot(part: int) -> str:
    start = 6 * 60 + (part - 1) * 90
    return f"{start // 60}:{start % 60:02d}-{(start + 90) // 60}:{(start + 90) % 60:02d}"


def _limbs(day: dt.date, hour: int, minute: int = 0) -> tuple[dict, int]:
    """Tithi and Moon star (index 0-26) at a clock time in Chennai."""
    moment = dt.datetime(day.year, day.month, day.day, hour, minute, tzinfo=IST)
    tithi = panchangam.at(moment, *CHENNAI)["tithi"]
    moon = ephemeris.planets(ephemeris.julian_day(moment))["Moon"][0]
    return tithi, zodiac.nakshatra(moon)["index"]


# ---------- which day an observance falls on ----------
# Each observance is kept at a set time of day: sunrise for a star and for Ekadashi, midday for
# most tithis, sunset for Pradosham, moonrise for Sankatahara Chaturthi, midnight for Shivaratri.
# A tithi or star that runs past two of those times would show on both days, and one that falls
# between two of them would be missed. So each one belongs to exactly one day: the first day it is
# running at that time, or, if it starts and ends between two of them, the day holding most of it.

RISE, NOON, SUNSET, MOONRISE, NIGHT, DAWN = "rise", (12, 0), (18, 0), (21, 0), (23, 30), (5, 0)
EVENING = (19, 0)   # Karthigai Deepam: the star running in the evening the lamps are lit


@lru_cache(maxsize=8192)
def _moment(day: dt.date, when) -> float:
    if when == RISE:
        midnight = dt.datetime(day.year, day.month, day.day, tzinfo=IST)
        rise = ephemeris.sunrise(ephemeris.julian_day(midnight), *CHENNAI)
        return rise if rise is not None else ephemeris.julian_day(midnight + dt.timedelta(hours=6))
    return ephemeris.julian_day(dt.datetime(day.year, day.month, day.day, *when, tzinfo=IST))


@lru_cache(maxsize=8192)
def _value(kind: str, day: dt.date, when) -> int:
    """The tithi number (1-30, 15 is full moon, 30 is new moon) or star index (0-26) at that time."""
    jd = _moment(day, when)
    return _tithi_index(jd) + 1 if kind == "tithi" else _star_index(jd)


def _between(day: dt.date, kind: str, value: int, when) -> dt.date | None:
    """If this tithi or star starts and ends between the set time on `day` and on the next day,
    the date holding the middle of it; else None."""
    size = 30 if kind == "tithi" else 27
    nxt = day + dt.timedelta(days=1)
    a, b = _value(kind, day, when), _value(kind, nxt, when)
    if a == value or b == value or not 0 < (value - a) % size < (b - a) % size:
        return None
    f = _tithi_index if kind == "tithi" else _star_index
    want = value - 1 if kind == "tithi" else value
    x, limit = _moment(day, when), _moment(nxt, when)
    while x < limit:
        x = _end_of(x, f)
        if f(x + 1 / 1440) == want:
            middle = (x + _end_of(x + 1 / 1440, f)) / 2
            return _jd_to_ist(middle).date()
    return None


def _falls_on(day: dt.date, kind: str, value: int, when) -> bool:
    """True if this tithi or star is kept on this day (see above)."""
    before, now = _value(kind, day - dt.timedelta(days=1), when), _value(kind, day, when)
    if now == value:
        return before != value
    yesterday = day - dt.timedelta(days=1)
    return day in (_between(yesterday, kind, value, when), _between(day, kind, value, when))


def _full_moon_star_day(day: dt.date, star: int, month: str) -> bool:
    """Thai Poosam, Panguni Uthiram: of the days the star runs at sunrise or midday, the one
    nearest the full moon of that Tamil month (on a tie, the day the star runs at sunrise)."""
    on = lambda d: _value("star", d, RISE) == star or _value("star", d, NOON) == star
    if not on(day):
        return False
    one = dt.timedelta(days=1)
    days = [d for d in (day - one, day, day + one) if on(d)]
    score = lambda d: (abs(_value("tithi", d, NOON) - 15), _value("star", d, RISE) != star)
    best = min(days, key=score)
    return best == day and score(day)[0] <= 2 and _full_moon_in(day, month)


def _full_moon_in(day: dt.date, month: str) -> bool:
    """A star festival is kept by the full moon of its Tamil month: is there a full moon within
    two days of this one, and does it fall in that month?"""
    for k in range(-2, 3):
        d = day + dt.timedelta(days=k)
        if _falls_on(d, "tithi", 15, NOON):
            return tamil_date(d)["month_en"] == month
    return False


def _last_of_month(day: dt.date, star: int) -> bool:
    """A star can come twice in one Tamil month; temples then keep the second (Aadi Pooram)."""
    later = (day + dt.timedelta(days=k) for k in range(20, 32))
    return not any(tamil_date(d)["month"] == tamil_date(day)["month"] and _falls_on(d, "star", star, RISE) for d in later)


def _visakam(day: dt.date) -> bool:
    """Vaikasi Visakam: the day Visakam runs at midday; if it does on two days, the one it also
    runs at sunrise."""
    one = dt.timedelta(days=1)
    days = [d for d in (day - one, day, day + one) if _value("star", d, NOON) == 15]
    return day in days and day == min(days, key=lambda d: _value("star", d, RISE) != 15)


def _elongation(jd: float) -> float:
    b = ephemeris.planets(jd)
    return (b["Moon"][0] - b["Sun"][0]) % 360


def _new_moon_before(jd: float) -> float:
    t = jd - _elongation(jd) / 12.19
    for _ in range(5):
        e = _elongation(t)
        t -= (e - 360 if e > 180 else e) / 12.19
    return t


@lru_cache(maxsize=4096)
def _lunar_month(day: dt.date) -> tuple[int, bool]:
    """The lunar month (amanta, as Tamil temples count it) by the Sun's sign at the new moon that
    began it: 4 (Simha) is Avani/Bhadrapada, 5 (Kanni) is Purattasi/Ashwin. Second value: a leap
    month (adhika), when the Sun does not change sign during it; festivals skip that month."""
    start = _new_moon_before(_moment(day, NOON))
    end = _new_moon_before(start + 31)
    sign = lambda jd: int(ephemeris.planets(jd)["Sun"][0] // 30)
    return sign(start), sign(start) == sign(end)


def _in_lunar_month(day: dt.date, sign: int) -> bool:
    month, leap = _lunar_month(day)
    return month == sign and not leap


def specials(day: dt.date) -> list[dict]:
    """Observances for a day, worked out from the tithi, star and Tamil date (see _falls_on for
    which day each one is kept on). A local panchangam can still differ by a day at the edges.
    Each entry has `key` (picks the picture), Tamil and English names, `kind`.
    """
    out: list[dict] = []
    add = lambda key, ta, en, kind="vrata": out.append({"key": key, "ta": ta, "en": en, "kind": kind})
    tithi = lambda n, when=NOON: _falls_on(day, "tithi", n, when)
    star = lambda n, when=RISE: _falls_on(day, "star", n, when)
    t = tamil_date(day)
    month, dnum = t["month_en"], t["day"]
    tomorrow = tamil_date(day + dt.timedelta(days=1))

    # yearly festivals first, so they lead the list
    if month == "Chithirai" and dnum == 1:
        add("newyear", "தமிழ்ப் புத்தாண்டு", "Tamil New Year", "festival")
    if tomorrow["month_en"] == "Thai" and tomorrow["day"] == 1:
        add("pongal", "போகிப் பண்டிகை", "Bhogi", "festival")
    if month == "Thai" and dnum == 1:
        add("pongal", "தைப் பொங்கல்", "Thai Pongal", "festival")
    if month == "Thai" and dnum == 2:
        add("pongal", "மாட்டுப் பொங்கல்", "Mattu Pongal", "festival")
    if month == "Aadi" and dnum == 18:
        add("water", "ஆடிப் பெருக்கு", "Aadi Perukku", "festival")
    if month == "Aadi" and star(10) and _last_of_month(day, 10):
        add("amman", "ஆடிப் பூரம்", "Aadi Pooram", "festival")
    if month in ("Vaikasi", "Aani") and _visakam(day) and _full_moon_in(day, "Vaikasi"):
        add("murugan", "வைகாசி விசாகம்", "Vaikasi Visakam", "festival")
    if month in ("Margazhi", "Thai") and _full_moon_star_day(day, 5, "Margazhi"):
        add("shiva", "ஆருத்ரா தரிசனம்", "Arudra Darshan", "festival")
    if month == "Margazhi" and tithi(30):
        add("hanuman", "அனுமன் ஜெயந்தி", "Hanuman Jayanthi", "festival")
    if _in_lunar_month(day, 11) and tithi(9):
        add("rama", "ஸ்ரீ ராம நவமி", "Sri Rama Navami", "festival")
    if _in_lunar_month(day, 0) and tithi(3):
        add("lakshmi", "அட்சய திருதியை", "Akshaya Tritiya", "festival")
    if day.weekday() == 4 and any(_in_lunar_month(d, 3) and _falls_on(d, "tithi", 15, RISE)
                                  for d in (day + dt.timedelta(days=k) for k in range(7))):
        add("lakshmi", "வரலட்சுமி விரதம்", "Varalakshmi Vratam", "festival")
    if _in_lunar_month(day, 3) and tithi(23, NIGHT):
        add("krishna", "கிருஷ்ண ஜெயந்தி", "Krishna Jayanthi", "festival")
    if _in_lunar_month(day, 6) and tithi(6):
        add("murugan", "கந்த சஷ்டி, சூரசம்ஹாரம்", "Kanda Sashti (Soorasamharam)", "festival")
    if month in ("Thai", "Maasi") and _full_moon_star_day(day, 7, "Thai"):
        add("murugan", "தைப்பூசம்", "Thai Poosam", "festival")
    if month in ("Panguni", "Chithirai") and _full_moon_star_day(day, 11, "Panguni"):
        add("murugan", "பங்குனி உத்திரம்", "Panguni Uthiram", "festival")
    if star(2, EVENING) and _full_moon_in(day, "Karthigai"):
        add("shiva", "திருக்கார்த்திகை தீபம்", "Karthigai Deepam", "festival")
    vinayagar = _in_lunar_month(day, 4) and tithi(4)
    if vinayagar:
        add("ganesha", "விநாயகர் சதுர்த்தி", "Vinayagar Chaturthi", "festival")
    if _in_lunar_month(day, 5) and tithi(9):
        add("saraswati", "சரஸ்வதி பூஜை, ஆயுத பூஜை", "Saraswati Puja, Ayudha Puja", "festival")
    if _in_lunar_month(day, 5) and tithi(10):
        add("amman", "விஜயதசமி", "Vijayadashami", "festival")
    if _in_lunar_month(day, 5) and tithi(29, DAWN):
        add("deepavali", "தீபாவளி", "Deepavali", "festival")
    # Navaratri: three days each for Durga, Lakshmi and Saraswati
    step = _value("tithi", day, NOON)
    if step <= 8 and _in_lunar_month(day, 5):
        add(("amman", "lakshmi", "saraswati")[(step - 1) // 3], "நவராத்திரி", "Navaratri", "festival")
    if month == "Aadi" and day.weekday() == 4:
        add("amman", "ஆடி வெள்ளி", "Aadi Friday", "festival")
    if tithi(29, NIGHT):
        if month == "Maasi":
            add("shiva", "மகா சிவராத்திரி", "Maha Shivaratri", "festival")
        else:
            add("shiva", "மாத சிவராத்திரி", "Masa Shivaratri")
    if tithi(11, RISE) or tithi(26, RISE):
        if month == "Margazhi" and tithi(11, RISE):
            add("perumal", "வைகுண்ட ஏகாதசி", "Vaikunta Ekadashi", "festival")
        else:
            add("perumal", "ஏகாதசி", "Ekadashi")

    # monthly observances
    if tithi(15):
        add("moon", "பௌர்ணமி", "Pournami (full moon)")
    if tithi(30):
        names = {"Aadi": ("ஆடி அமாவாசை", "Aadi Amavasai"), "Thai": ("தை அமாவாசை", "Thai Amavasai"),
                 "Purattasi": ("மகாளய அமாவாசை", "Mahalaya Amavasai")}
        add("newmoon", *names.get(month, ("அமாவாசை", "Amavasai")))
    if tithi(13, SUNSET) or tithi(28, SUNSET):
        add("shiva", "பிரதோஷம்", "Pradosham")
    if tithi(19, MOONRISE):
        add("ganesha", "சங்கடஹர சதுர்த்தி", "Sankatahara Chaturthi")
    if tithi(4) and not vinayagar:
        add("ganesha", "விநாயகர் சதுர்த்தி (மாதச் சதுர்த்தி)", "Shukla Chaturthi (Ganesha)")
    if tithi(6):
        if not _in_lunar_month(day, 6):              # that one is Kanda Sashti, above
            add("murugan", "சஷ்டி", "Sashti")
    if star(2):
        add("murugan", "கிருத்திகை (கார்த்திகை நட்சத்திரம்)", "Krithigai (Karthigai star)")
    if star(21):
        add("perumal", "திருவோணம்", "Thiruvonam")
    # a festival leads over a monthly day, so it decides the god of the day
    return sorted(out, key=lambda x: x["kind"] != "festival")


def today(now: dt.datetime | None = None) -> dict:
    now = (now or dt.datetime.now(IST)).astimezone(IST)
    limbs = panchangam.at(now, *CHENNAI)
    moon = ephemeris.planets(ephemeris.julian_day(now))["Moon"][0]
    star = zodiac.nakshatra(moon)
    weekday = limbs["vara"]["number"] - 1          # 0 = Sunday
    return {"date": now.date().isoformat(), "tamil": tamil_date(now.date()),
            "vara": limbs["vara"], "tithi": limbs["tithi"], "star": star,
            "rahu": _slot(RAHU[weekday]), "ema": _slot(EMA[weekday]),
            "specials": specials(now.date())}


# ---------- the daily share card ----------

# Customary worship for each weekday (Sunday first): picture key, Tamil, English.
WEEKDAY = [
    ("surya", "ஞாயிறு – சூரிய பகவான் வழிபாடு", "Sunday: worship of Surya"),
    ("shiva", "சோமவாரம் – சிவ வழிபாடு", "Monday: worship of Shiva"),
    ("murugan", "செவ்வாய் – முருகன் வழிபாடு", "Tuesday: worship of Murugan"),
    ("perumal", "புதன் – பெருமாள் வழிபாடு", "Wednesday: worship of Perumal"),
    ("guru", "வியாழன் – குரு பகவான் வழிபாடு", "Thursday: worship of Guru Bhagavan"),
    ("lakshmi", "வெள்ளி – மகாலட்சுமி வழிபாடு", "Friday: worship of Mahalakshmi"),
    ("venkatesa", "சனி – ஸ்ரீ வெங்கடேசப் பெருமாள் வழிபாடு", "Saturday: worship of Sri Venkatesa Perumal"),
]
# Which deity a special day calls for (by the special's key).
DEITY_OF = {"moon": "amman", "newmoon": "pitru", "murugan": "murugan", "shiva": "shiva",
            "perumal": "perumal", "ganesha": "ganesha", "pongal": "surya", "water": "amman",
            "newyear": "ganesha", "deepavali": "lakshmi", "amman": "amman", "lakshmi": "lakshmi",
            "saraswati": "saraswati", "krishna": "krishna", "rama": "rama", "hanuman": "hanuman"}
BLESSING = {
    "murugan": ("முருகப்பெருமானை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Lord Murugan and be blessed."),
    "shiva": ("சிவபெருமானை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Lord Shiva and be blessed."),
    "perumal": ("பெருமாளை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Lord Perumal and be blessed."),
    "ganesha": ("விநாயகரை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Lord Ganesha and be blessed."),
    "amman": ("அம்மனை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Amman and be blessed."),
    "surya": ("சூரிய பகவானை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Surya and be blessed."),
    "guru": ("குரு பகவானை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Guru Bhagavan and be blessed."),
    "venkatesa": ("வெங்கடேசப் பெருமாளை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Venkatesa Perumal and be blessed."),
    "lakshmi": ("மகாலட்சுமியை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Mahalakshmi and be blessed."),
    "saraswati": ("சரஸ்வதி தேவியை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Saraswati and be blessed."),
    "krishna": ("கிருஷ்ணரை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Lord Krishna and be blessed."),
    "rama": ("ஸ்ரீ ராமரை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Lord Rama and be blessed."),
    "hanuman": ("ஆஞ்சநேயரை வழிபட்டு நன்மை பெறுங்கள்.", "Worship Lord Hanuman and be blessed."),
    "pitru": ("முன்னோர்களை நினைத்து வழிபடுங்கள்.", "Remember and honour your ancestors today."),
}


def _jd_to_ist(jd: float) -> dt.datetime:
    import swisseph as swe
    y, m, d, h = swe.revjul(jd)
    base = dt.datetime(y, m, d, tzinfo=dt.timezone.utc) + dt.timedelta(hours=h)
    return base.astimezone(IST).replace(microsecond=0)


def _end_of(jd: float, index_of) -> float:
    """First moment after jd when index_of(jd) changes (to within a minute)."""
    start = index_of(jd)
    step = 1 / 24
    hi = jd + step
    while index_of(hi) == start and hi - jd < 2.5:
        hi += step
    lo = hi - step
    while hi - lo > 1 / 1440:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if index_of(mid) == start else (lo, mid)
    return hi


def _tithi_index(jd: float) -> int:
    b = ephemeris.planets(jd)
    return int(((b["Moon"][0] - b["Sun"][0]) % 360) // 12)


def _star_index(jd: float) -> int:
    return int(ephemeris.planets(jd)["Moon"][0] // (360 / 27))


# Gowri panchangam: the order of the 8 day parts (sunrise to sunset) and 8 night
# parts (sunset to next sunrise) for each weekday, Sunday first. Same on
# kundligpt.com, astrotamil.co.in and epanchang.com (checked 23 Dec 2026).
U, A, R, L, D, S, C, V = "uthi", "amirtham", "rogam", "laabam", "dhanam", "sugam", "soram", "visham"
GOWRI_DAY = [[U, A, R, L, D, S, C, V], [A, V, R, L, D, S, C, U], [R, L, D, S, C, U, V, A], [L, D, S, C, V, U, A, R],
             [D, S, C, U, A, V, R, L], [S, C, U, V, A, R, L, D], [C, U, V, A, R, L, D, S]]
GOWRI_NIGHT = [[D, S, C, V, U, A, R, L], [S, C, U, A, V, R, L, D], [C, U, V, A, R, L, D, S], [U, A, R, L, D, S, C, V],
               [A, V, R, L, D, S, C, U], [R, L, D, S, C, U, V, A], [L, D, S, C, U, V, A, R]]
GOWRI_GOOD = {U, A, L, D, S}
GOWRI_TA = {U: "உத்தியோகம்", A: "அமிர்தம்", R: "ரோகம்", L: "லாபம்", D: "தனம்", S: "சுகம்", C: "சோரம்", V: "விஷம்"}


def gowri(rise: float, sets: float, next_rise: float, weekday: int) -> list[dict]:
    """The 16 Gowri parts of a day: start/end as Julian days, name, good or not."""
    out = []
    for names, a, b in ((GOWRI_DAY[weekday], rise, sets), (GOWRI_NIGHT[weekday], sets, next_rise)):
        step = (b - a) / 8
        out += [{"name": n, "start": a + i * step, "end": a + (i + 1) * step, "good": n in GOWRI_GOOD} for i, n in enumerate(names)]
    return out


def nalla_neram(parts: list[dict], day: dt.date, avoid: list[str]) -> list[dict]:
    """Good Gowri time with Rahu kalam, Yamagandam and Kuligai taken out: the longest
    stretch before noon, and the longest from noon to sunset (or, if the
    afternoon has none, from sunset to 9 pm)."""
    at = lambda h, m=0: ephemeris.julian_day(dt.datetime(day.year, day.month, day.day, h, m, tzinfo=IST))
    good = []
    for p in parts:                                   # join neighbouring good parts
        if p["good"]:
            if good and abs(good[-1][1] - p["start"]) < 1e-6:
                good[-1][1] = p["end"]
            else:
                good.append([p["start"], p["end"]])
    for slot in avoid:                                # cut out Rahu kalam, Yamagandam and Kuligai
        h1, m1, h2, m2 = (int(x) for x in slot.replace("-", ":").split(":"))
        a, b = at(h1, m1), at(h2, m2)
        cut = []
        for s, e in good:
            if e <= a or s >= b:
                cut.append([s, e])
            else:
                if s < a: cut.append([s, a])
                if e > b: cut.append([b, e])
        good = cut
    windows = []
    sunset = parts[8]["start"] if len(parts) > 8 else at(18)
    for spans in (((0, at(12)),), ((at(12), sunset), (sunset, at(21)))):
        pieces = []
        for lo, hi in spans:
            pieces = [(max(s, lo), min(e, hi)) for s, e in good if min(e, hi) - max(s, lo) >= 30 / 1440]
            if pieces:
                break
        if pieces:
            s, e = max(pieces, key=lambda p: p[1] - p[0])
            windows.append({"start": _jd_to_ist(s).isoformat(timespec="minutes"), "end": _jd_to_ist(e).isoformat(timespec="minutes")})
    return windows


def card(day: dt.date) -> dict:
    """Everything the share card shows for one day: tithi and star at sunrise
    with the time each ends, sunrise and sunset, the day's observances, and
    the deity to show (a special day's deity first, else the weekday's)."""
    midnight = dt.datetime(day.year, day.month, day.day, tzinfo=IST)
    jd0 = ephemeris.julian_day(midnight)
    rise = ephemeris.sunrise(jd0, *CHENNAI) or ephemeris.julian_day(midnight + dt.timedelta(hours=6))
    sets = ephemeris.sunset(rise, *CHENNAI)
    limbs = panchangam.at(_jd_to_ist(rise) + dt.timedelta(minutes=2), *CHENNAI)
    star = zodiac.nakshatra(ephemeris.planets(rise)["Moon"][0])
    tithi_end, star_end = _end_of(rise, _tithi_index), _end_of(rise, _star_index)
    next_star = zodiac.nakshatra(ephemeris.planets(star_end + 1 / 1440)["Moon"][0])
    next_tithi = panchangam.at(_jd_to_ist(tithi_end + 1 / 1440), *CHENNAI)["tithi"]
    weekday = limbs["vara"]["number"] - 1
    next_rise = ephemeris.sunrise(rise + 0.5, *CHENNAI) or rise + 1
    parts = gowri(rise, sets, next_rise, weekday) if sets else []
    sp = specials(day)
    deity = DEITY_OF.get(sp[0]["key"], WEEKDAY[weekday][0]) if sp else WEEKDAY[weekday][0]
    iso = lambda jd: _jd_to_ist(jd).isoformat(timespec="minutes")
    return {
        "date": day.isoformat(), "tamil": tamil_date(day), "vara": limbs["vara"],
        "sunrise": iso(rise), "sunset": iso(sets) if sets else None,
        "tithi": {**limbs["tithi"], "ends": iso(tithi_end), "next": next_tithi,
                  "next_ends": iso(_end_of(tithi_end + 1 / 1440, _tithi_index))},
        "star": {**star, "ends": iso(star_end), "next": next_star,
                 "next_ends": iso(_end_of(star_end + 1 / 1440, _star_index))},
        "rahu": _slot(RAHU[weekday]), "ema": _slot(EMA[weekday]), "kuligai": _slot(KULIGAI[weekday]),
        "nalla_neram": nalla_neram(parts, day, [_slot(RAHU[weekday]), _slot(EMA[weekday]), _slot(KULIGAI[weekday])]),
        "gowri": [{**p, "ta": GOWRI_TA[p["name"]], "start": iso(p["start"]), "end": iso(p["end"])} for p in parts],
        "specials": sp,
        "weekday_worship": {"key": WEEKDAY[weekday][0], "ta": WEEKDAY[weekday][1], "en": WEEKDAY[weekday][2]},
        "deity": deity, "blessing": {"ta": BLESSING[deity][0], "en": BLESSING[deity][1]},
    }
