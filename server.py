"""The website: serves the pages in web/ and turns birth details into a chart.

python server.py      then open http://127.0.0.1:8000
"""

import datetime as dt
import hashlib
import os
import secrets
import time
from urllib.parse import parse_qs
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import uvicorn
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import chat_guard
import insights
import insights_admin
import newyear
import pages
import places
import rasi_palan
import readings_rasi
import today as today_panchangam
from rulebook import timing
import readings
import readings_porutham
from engine import BirthDetails, compute_chart, porutham
from engine.constants import (NAKSHATRAS, NAKSHATRAS_TA, PLANETS_TA, SIGNS,
                              SIGNS_TA)


def _load_env_file(path: Path = Path(__file__).with_name(".env")) -> None:
    """Read private settings (like ADMIN_KEY) from a .env file next to this one.
    Settings already given by the host (e.g. Render's Environment page) win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        name, eq, value = line.strip().partition("=")
        if eq and name and not name.startswith("#"):
            os.environ.setdefault(name.strip(), value.strip().strip('"').strip("'"))


_load_env_file()

# An unknown time is worked out for midday, plus or minus half a day.
UNCERTAINTY_MINUTES = {"exact": 0, "approx": 15, "unknown": 720}


@asynccontextmanager
async def lifespan(_: FastAPI):
    places.search("chennai")  # load the place list now, not on first search
    yield


app = FastAPI(title="AstroJothidam", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(GZipMiddleware, minimum_size=1000)   # pages, scripts and data travel compressed
WEB = Path(__file__).parent / "web"


def _base(request: Request) -> str:
    """The site's own address (https://… on Render), for links that must be absolute. SITE_URL,
    when set, wins: search engines then see one address even when the site is also reachable
    at its onrender.com name, and a made-up Host header cannot change the links."""
    if site := os.environ.get("SITE_URL", "").strip():
        return site.rstrip("/") + "/"
    proto = request.headers.get("x-forwarded-proto", request.url.scheme)
    return f"{proto}://{request.headers.get('host', request.url.netloc)}/"


# Each screen has its own address, title and description, so search engines can list it.
# The same page (index.html) is served for all of them; web/route.js shows the right screen.
HOME_TITLE = "AstroJothidam · பாரம்பரிய வேத ஜோதிடம்"
HOME_DESCRIPTION = ("இலவச தமிழ் ஜாதகம், திருமணப் பொருத்தம், ராசிப் பொருத்தம், ராசி பலன், இன்றைய பஞ்சாங்கம், "
                    "உங்கள் எதிர்காலப் பலன் — எளிய தமிழில், காரணத்துடன். Free Tamil horoscope, marriage matching, "
                    "rasi palan and daily panchangam.")
PAGES = {
    "jathagam": ("இலவச தமிழ் ஜாதகம் · Free Tamil Jathagam | AstroJothidam",
                 "பிறந்த தேதி, நேரம், ஊர் கொடுத்தால் உங்கள் ராசி கட்டம், நவாம்சம், நட்சத்திரம், லக்னம், தசா புக்தி — "
                 "எல்லாம் எளிய தமிழில். Free Tamil jathagam with rasi and navamsa charts and dasa periods."),
    "thirumana-porutham": ("திருமணப் பொருத்தம் · Marriage Matching | AstroJothidam",
                           "மணமகள், மணமகன் நட்சத்திரப்படி பத்துப் பொருத்தங்கள், ரஜ்ஜு, வேதை, செவ்வாய் தோஷம் — "
                           "காரணத்துடன். Tamil 10 porutham marriage matching with reasons."),
    "rasi-porutham": ("ராசிப் பொருத்தம் · Rasi Matching | AstroJothidam",
                      "இரண்டு ராசிகளுக்கு இடையிலான பொருத்தம், நட்சத்திர வாரியாக. "
                      "Rasi and star matching for marriage, in Tamil and English."),
    "rasi-palan": ("ராசி பலன் · Rasi Palan | AstroJothidam",
                   "இன்றைய, இந்த வார, இந்த மாத, இந்த ஆண்டு ராசி பலன் — கிரகப் பெயர்ச்சிப்படி, காரணத்துடன். "
                   "Daily, weekly, monthly and yearly rasi palan."),
    "ethirkala-palan": ("எதிர்காலப் பலன் · Future Forecast | AstroJothidam",
                        "உங்கள் ஜாதகப்படி மாதம் மாதமாக வேலை, பணம், திருமணம், வீடு, படிப்பு — எந்தக் காலம் நல்லது. "
                        "Month-by-month forecast from your birth chart."),
    "panchangam": ("இன்றைய பஞ்சாங்கம் · Today's Panchangam | AstroJothidam",
                   "இன்றைய திதி, நட்சத்திரம், யோகம், கரணம், ராகு காலம், எமகண்டம், நல்ல நேரம் — சென்னை நேரப்படி. "
                   "Today's Tamil panchangam."),
    "privacy": ("தனியுரிமைக் கொள்கை · Privacy Policy | AstroJothidam",
                "AstroJothidam எந்தத் தகவல்களைச் சேமிக்கிறது, ஏன், எவ்வளவு காலம். How AstroJothidam handles your data."),
}
PAGES["terms"] = ("பயன்பாட்டு விதிமுறைகள் · Terms of Use | AstroJothidam",
                  "AstroJothidam இணையதளத்தைப் பயன்படுத்துவதற்கான விதிமுறைகள். The terms for using AstroJothidam.")
PAGES[newyear.PAGE] = newyear.meta()
# the old addresses in the menu, still listed by search engines
OLD_PAGES = {"jathagam.html": "jathagam", "thirumana-porutham.html": "thirumana-porutham",
             "rasi-porutham.html": "rasi-porutham", "naatkaati.html": "ethirkala-palan"}


def _page(request: Request, page: str = "", rest: str = "") -> HTMLResponse:
    """The page, with its own address, title, description, screen and today's text filled in."""
    html = (WEB / "index.html").read_text(encoding="utf-8")
    sub = rest.strip("/").split("/")[0]
    rasi = pages.SLUGS.get(sub) if page in ("rasi-palan", newyear.PAGE) else None
    if page:
        title, description = (PAGES[page] if rasi is None else newyear.meta(sub) if page == newyear.PAGE
                              else pages.rasi_meta(rasi, pages.today()))
        at = f"{page}/{sub}" if rasi is not None else page
        html = (html.replace(f"<title>{HOME_TITLE}</title>", f"<title>{title}</title>")
                    .replace(f'<meta property="og:title" content="{HOME_TITLE}">', f'<meta property="og:title" content="{title}">')
                    .replace(f'<meta name="description" content="{HOME_DESCRIPTION}">', f'<meta name="description" content="{description}">')
                    .replace('<link rel="canonical" href="%BASE%">', f'<link rel="canonical" href="%BASE%{at}">')
                    .replace('<meta property="og:url" content="%BASE%">', f'<meta property="og:url" content="%BASE%{at}">'))
    html = pages.with_email(pages.fill(html, page, rest.strip("/")), os.environ.get("CONTACT_EMAIL", "").strip())
    return HTMLResponse(html.replace("%BASE%", _base(request)))


@app.get("/", response_class=HTMLResponse)
@app.get("/index.html", response_class=HTMLResponse)
def home_page(request: Request):
    return _page(request)


def _add_page(page: str) -> None:
    def show(request: Request, rest: str = ""):
        return _page(request, page, rest)
    app.add_api_route(f"/{page}", show, methods=["GET"], response_class=HTMLResponse, include_in_schema=False)
    app.add_api_route(f"/{page}/{{rest:path}}", show, methods=["GET"], response_class=HTMLResponse, include_in_schema=False)


for _p in PAGES:
    _add_page(_p)


def _add_old_page(old: str, page: str) -> None:
    app.add_api_route(f"/{old}", lambda: RedirectResponse(f"/{page}", status_code=301),
                      methods=["GET"], include_in_schema=False)


for _old, _p in OLD_PAGES.items():
    _add_old_page(_old, _p)


@app.api_route("/healthz", methods=["GET", "HEAD"], response_class=PlainTextResponse)
def healthz():
    """A tiny answer for Render's health check and the uptime pinger that keeps the site awake.
    It also answers HEAD, because the free UptimeRobot plan can only send HEAD."""
    return "ok"


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots(request: Request):
    return f"User-agent: *\nAllow: /\nDisallow: /admin\nDisallow: /our-device/\nDisallow: /api/\nSitemap: {_base(request)}sitemap.xml\n"


@app.get("/sitemap.xml")
def sitemap(request: Request):
    base = _base(request)
    urls = ([(base, "daily")] + [(base + p, "daily" if p in ("rasi-palan", "panchangam") else "monthly") for p in PAGES]
            + [(f"{base}rasi-palan/{slug}", "daily") for slug in pages.SLUGS]
            + [(f"{base}{newyear.PAGE}/{slug}", "monthly") for slug in newyear.SLUGS])
    body = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<url><loc>{u}</loc><changefreq>{f}</changefreq></url>" for u, f in urls) + "</urlset>\n")
    return Response(body, media_type="application/xml")


@app.get("/api/new-year", response_class=HTMLResponse)
def new_year(rasi: str = "", lang: str = "ta"):
    """The New Year section's text, for web/newyear.js."""
    return newyear.body(rasi if rasi in newyear.SLUGS else "", "en" if lang == "en" else "ta")


class ChartRequest(BaseModel):
    date: dt.date
    time: dt.time | None = None
    certainty: Literal["exact", "approx", "unknown"] = "exact"
    latitude: float
    longitude: float
    timezone: str


@app.get("/api/places")
def find_places(q: str = "") -> list[dict]:
    return places.search(q[:80])


@app.get("/api/names")
def tamil_names() -> dict[str, str]:
    return {**dict(zip(SIGNS, SIGNS_TA)), **PLANETS_TA,
            **dict(zip(NAKSHATRAS, NAKSHATRAS_TA))}


class AskRequest(ChartRequest):
    question: str = Field(max_length=200)
    lang: Literal["en", "ta"] = "en"
    context: str | None = Field(default=None, max_length=40)   # topic of the last answer, for follow-ups
    visitor: str | None = Field(default=None, max_length=40)   # random browser id, for insights
    session: str | None = Field(default=None, max_length=40)


def _say(ta: str, en: str) -> dict:
    """An error message in both languages; the page shows the one the visitor reads."""
    return {"ta": ta, "en": en}


def calculate(request: ChartRequest):
    unknown = request.certainty == "unknown"
    if request.time is None and not unknown:
        raise HTTPException(422, _say("பிறந்த நேரத்தைக் கொடுங்கள், அல்லது 'தெரியாது' என்பதைத் தேர்ந்தெடுங்கள்.", "Enter the time of birth, or choose Not sure."))
    if request.date.year < 1800:
        raise HTTPException(422, _say("1800-ஆம் ஆண்டுக்குப் பிறகான பிறந்த தேதியைக் கொடுங்கள்.", "Enter a birth date from 1800 onwards."))
    time = dt.time(12) if unknown else request.time
    try:
        birth = BirthDetails(dt.datetime.combine(request.date, time),
                             request.latitude, request.longitude,
                             request.timezone,
                             UNCERTAINTY_MINUTES[request.certainty])
        moment = birth.moment()
    except KeyError:
        raise HTTPException(422, _say("இந்த ஊரின் நேர மண்டலம் தெரியவில்லை. பட்டியலிலிருந்து ஊரை மீண்டும் தேர்ந்தெடுங்கள்.", "Unknown timezone. Choose the place from the list again."))
    except ValueError as error:
        message = str(error)
        en = message[:1].upper() + message[1:] + "."
        ta = ("இந்த நேரம் அந்த ஊரில் இருந்ததே இல்லை: அன்று கடிகாரம் முன்னோக்கி மாற்றப்பட்டது. நேரத்தைச் சரிபாருங்கள்."
              if "never existed" in message else
              "இந்த நேரம் அந்த ஊரில் இரண்டு முறை வந்தது: அன்று கடிகாரம் பின்னோக்கி மாற்றப்பட்டது. நேரத்தைச் சரிபாருங்கள்."
              if "twice" in message else
              "பிறந்த ஊரின் விவரங்களில் தவறு இருக்கிறது. ஊரைப் பட்டியலிலிருந்து மீண்டும் தேர்ந்தெடுங்கள்."
              if "itude" in message else
              "பிறந்த விவரங்களில் ஏதோ தவறு இருக்கிறது. ஒருமுறை சரிபார்த்துவிட்டு மீண்டும் முயன்று பாருங்கள்.")
        raise HTTPException(422, _say(ta, en))
    now = dt.datetime.now(dt.timezone.utc)
    in_future = (request.date > now.astimezone(moment.tzinfo).date() if unknown
                 else moment > now)
    if in_future:
        raise HTTPException(422, _say("இந்தப் பிறந்த தேதி இன்னும் வரவில்லை. சரியான தேதியைக் கொடுங்கள்.", "This birth date is in the future."))
    return compute_chart(birth), now


# POST, so birth details never end up in a web address or an access log.
# /api/chart stores nothing. /api/ask keeps only the question text and the answer topic.
# Names and birth details are saved only through /api/details, after the visitor ticks the box.
@app.post("/api/chart")
def chart(request: ChartRequest) -> dict:
    result, now = calculate(request)
    local = dt.datetime.fromisoformat(result["birth"]["local_time"])
    try:
        tamil = today_panchangam.birth_tamil_date(local, request.latitude, request.longitude, request.certainty != "unknown")
    except Exception:            # the date still shows without it
        tamil = None
    return {"certainty": request.certainty, **result, "tamil_date": tamil,
            "plain": readings.explain(result, request.certainty, now),
            "plain_ta": readings.explain(result, request.certainty, now, "ta")}


class CalendarRequest(ChartRequest):
    months: Literal[12, 24] = 12


@app.post("/api/calendar")
def timing_calendar(request: CalendarRequest) -> dict:
    result, now = calculate(request)
    return {"certainty": request.certainty,
            "calendar": timing.calendar(result, now.date(), request.months)}


class MatchRequest(BaseModel):
    bride: ChartRequest
    groom: ChartRequest


# Names are not sent: the page adds them, so they stay in the browser.
@app.post("/api/match")
def match_charts(request: MatchRequest) -> dict:
    charts = []
    for role, person in (("bride", request.bride), ("groom", request.groom)):
        try:
            charts.append(calculate(person)[0])
        except HTTPException as error:
            ta, en = ("மணமகள்", "Bride") if role == "bride" else ("மணமகன்", "Groom")
            d = error.detail if isinstance(error.detail, dict) else {"ta": str(error.detail), "en": str(error.detail)}
            raise HTTPException(error.status_code, _say(f"{ta}: {d['ta']}", f"{en}: {d['en']}"))
    result = porutham.match(*charts)
    return {"result": result,
            "plain": readings_porutham.render(result, {}, "en"),
            "plain_ta": readings_porutham.render(result, {}, "ta")}


def _day_charts(request: ChartRequest) -> list[dict]:
    """With no birth time: the chart at every second hour of the birth day (and just before midnight)."""
    times = [dt.time(h) for h in range(0, 24, 2)] + [dt.time(23, 59)]
    return [compute_chart(BirthDetails(dt.datetime.combine(request.date, t), request.latitude,
                                       request.longitude, request.timezone, 0)) for t in times]


@app.post("/api/ask")
def ask(request: AskRequest) -> dict:
    result, now = calculate(request)
    reply = readings.answer(request.question, result, request.certainty, now,
                            request.lang, request.context, lambda: _day_charts(request))
    # the question is kept (never the birth details) so the chat can learn what people ask;
    # a message about distress, abuse or sex is kept only as its kind, not its words
    guard = reply.pop("guard", None)
    kept = f"(hidden: {guard})" if guard in chat_guard.PRIVATE else request.question
    try:
        insights.add_chat(request.visitor, request.session, kept, request.lang,
                          guard or reply.get("topic"), reply.get("understood", True))
    except Exception:
        pass                                   # insights must never break an answer
    return reply


# ---- insights: page visits, clicks, chat feedback and suggestions ----
_recent: dict[str, deque] = defaultdict(deque)


def _ip(request: Request) -> str:
    # Render passes on the visitor's address (see --proxy-headers in render.yaml)
    return request.client.host if request.client else "?"


def _too_many(request: Request, limit: int = 120, kind: str = "insights", window: int = 60) -> bool:
    """True when one address has sent more than `limit` requests of this kind
    in the last `window` seconds."""
    now = time.time()
    if len(_recent) > 20000:   # forget addresses that have gone quiet, so memory stays small
        for k in [k for k, q in _recent.items() if not q or q[-1] < now - 3600]:
            del _recent[k]
    q = _recent[f"{kind}:{_ip(request)}"]
    while q and q[0] < now - window:
        q.popleft()
    q.append(now)
    return len(q) > limit


ADMIN_TRIES, ADMIN_LOCK = 5, 15 * 60   # 5 wrong keys, then a 15-minute wait


def _wrong_keys(request: Request) -> deque:
    """The recent wrong admin keys from this address (kept for 15 minutes)."""
    q, now = _recent[f"admin:{_ip(request)}"], time.time()
    while q and q[0] < now - ADMIN_LOCK:
        q.popleft()
    return q


class EventBatch(BaseModel):
    visitor: str | None = Field(default=None, max_length=40)
    session: str | None = Field(default=None, max_length=40)
    lang: str | None = Field(default=None, max_length=5)
    width: int | None = None
    referrer: str | None = Field(default=None, max_length=300)
    events: list[dict] = Field(default_factory=list, max_length=50)


@app.post("/api/events", status_code=204)
def events(batch: EventBatch, request: Request):
    if not _too_many(request):
        try:
            insights.add_events(batch.visitor, batch.session, batch.lang, batch.width, batch.referrer, batch.events,
                                request.headers.get("user-agent", ""))
            insights.add_network(batch.visitor, _ip(request))
        except Exception:
            pass                               # a visit that cannot be counted is never an error for the visitor


class Feedback(BaseModel):
    visitor: str | None = Field(default=None, max_length=40)
    session: str | None = Field(default=None, max_length=40)
    kind: Literal["answer", "suggestion"]
    rating: Literal["up", "down"] | None = None
    text: str | None = Field(default=None, max_length=1000)
    question: str | None = Field(default=None, max_length=200)
    page: str | None = Field(default=None, max_length=80)
    lang: str | None = Field(default=None, max_length=5)


@app.post("/api/feedback", status_code=204)
def feedback(item: Feedback, request: Request):
    if item.kind == "suggestion" and not (item.text or "").strip():
        raise HTTPException(422, _say("முதலில் சில வார்த்தைகள் எழுதுங்கள்.", "Write a few words first."))
    if not _too_many(request, 30):
        insights.add_feedback(item.visitor, item.session, item.kind, item.rating, item.text,
                              item.question, item.page, item.lang)


class SavedPerson(BaseModel):
    role: Literal["self", "bride", "groom"]
    gender: Literal["female", "male"] | None = None          # only the birth form asks; matching knows it
    name: str | None = Field(default=None, max_length=60)
    date: dt.date
    time: str | None = Field(default=None, max_length=5, pattern=r"^\d\d:\d\d$")
    certainty: Literal["exact", "approx", "unknown"] = "exact"
    place: str = Field(max_length=120)
    region: str | None = Field(default=None, max_length=120)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str = Field(max_length=64)


class SaveDetails(BaseModel):
    visitor: str | None = Field(default=None, max_length=40)
    session: str | None = Field(default=None, max_length=40)
    consent: bool
    source: Literal["chart", "match"]
    people: list[SavedPerson] = Field(min_length=1, max_length=2)


GENDER = {"self": None, "bride": "female", "groom": "male"}


@app.post("/api/details", status_code=204)
def save_details(item: SaveDetails, request: Request):
    """Saved only when the visitor ticked the box on the form (consent must be true)."""
    if not item.consent:
        raise HTTPException(422, _say("விவரங்களைச் சேமிக்க உங்கள் ஒப்புதல் தேவை.", "Consent is needed to save details."))
    if not _too_many(request, 20):
        insights.add_people(item.visitor, item.session, item.source,
                            [{**p.model_dump(), "date": p.date.isoformat(), "gender": GENDER[p.role] or p.gender}
                             for p in item.people])


class Forget(BaseModel):
    visitor: str = Field(min_length=1, max_length=40)


@app.post("/api/details/forget", status_code=204)
def forget_details(item: Forget):
    insights.forget_visitor(item.visitor)


# The owner's view. Set the ADMIN_KEY environment variable to turn it on.
def _admin_ok(request: Request) -> bool:
    key = os.environ.get("ADMIN_KEY", "")
    given = request.cookies.get("aj_admin", "")
    return bool(key) and secrets.compare_digest(given, hashlib.sha256(key.encode()).hexdigest())


@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request, days: int = Query(30, ge=1, le=365)):
    if not os.environ.get("ADMIN_KEY"):
        return HTMLResponse(insights_admin.off(), status_code=404)
    if not _admin_ok(request):
        return HTMLResponse(insights_admin.login())
    return HTMLResponse(insights_admin.page({**insights.summary(days), "temporary": insights.temporary(),
                                             "my_network": insights.network_code(_ip(request)),
                                             "family": f"{_base(request)}our-device/{_family_code()}"}))


def _family_code() -> str:
    """The end of the private link that marks a family phone as ours. Made from the admin key, but does not reveal it."""
    return hashlib.sha256(b"our-device:" + os.environ.get("ADMIN_KEY", "").encode()).hexdigest()[:20]


@app.get("/our-device/{code}", response_class=HTMLResponse)
def our_device(code: str, request: Request):
    if not os.environ.get("ADMIN_KEY") or _too_many(request, 20, "our-device") or not secrets.compare_digest(code.encode(), _family_code().encode()):
        raise HTTPException(404)
    return HTMLResponse(insights_admin.our_device(code), headers={"Referrer-Policy": "no-referrer"})


class OurDevice(BaseModel):
    visitor: str = Field(min_length=8, max_length=40)
    code: str = Field(default="", max_length=40)
    on: bool = True


@app.post("/api/our-device", status_code=204)
def mark_our_device(item: OurDevice, request: Request):
    """Leave this browser out of the counts: from the admin page, or with the private family link."""
    by_link = bool(os.environ.get("ADMIN_KEY")) and secrets.compare_digest(item.code.encode(), _family_code().encode())
    if not (_admin_ok(request) or (by_link and item.on)) or _too_many(request, 20, "our-device"):
        raise HTTPException(404)
    insights.set_ours(item.visitor, item.on)


@app.post("/admin")
async def admin_login(request: Request):
    body = (await request.body())[:2000].decode("utf-8", "replace")
    key = parse_qs(body).get("key", [""])[0]
    real = os.environ.get("ADMIN_KEY", "")
    tries = _wrong_keys(request)
    if len(tries) >= ADMIN_TRIES:
        wait = int(tries[0] + ADMIN_LOCK - time.time()) // 60 + 1
        return HTMLResponse(insights_admin.login(locked=wait), status_code=429,
                            headers={"Retry-After": str(wait * 60)})
    if not real or not secrets.compare_digest(key, real):
        tries.append(time.time())
        return HTMLResponse(insights_admin.login(wrong=True), status_code=401)
    tries.clear()
    out = RedirectResponse("/admin", status_code=303)
    out.set_cookie("aj_admin", hashlib.sha256(real.encode()).hexdigest(), httponly=True, samesite="strict",
                   max_age=7 * 86400, secure=os.environ.get("RENDER") is not None)
    return out


@app.get("/admin/people/{row_id}")
def admin_person(row_id: int, request: Request) -> dict:
    """Everything about one saved record, with its jathagam in short; read when the owner opens the row."""
    if not _admin_ok(request) or not (p := insights.person(row_id)):
        raise HTTPException(404)
    facts = [["Place", ", ".join(x for x in (p["place"], p["region"]) if x)],
             ["Latitude, longitude", f"{p['latitude']}, {p['longitude']}"], ["Time zone", p["timezone"]]]
    try:
        chart, now = calculate(ChartRequest(date=p["birth_date"], time=p["birth_time"], certainty=p["certainty"] or "exact",
                                            latitude=p["latitude"], longitude=p["longitude"], timezone=p["timezone"]))
        plain = readings.explain(chart, p["certainty"] or "exact", now)
        facts += [[s["title"], s["text"]] for s in plain["sections"]]
    except Exception:
        facts.append(["Jathagam", "Could not be worked out from these details."])
    return {"facts": facts}


@app.post("/admin/people/delete")
async def admin_delete_person(request: Request):
    if not _admin_ok(request):
        raise HTTPException(404)
    body = (await request.body())[:200].decode("utf-8", "replace")
    row = parse_qs(body).get("id", [""])[0]
    if row.isdigit():
        insights.delete_person(int(row))
    return RedirectResponse("/admin#people", status_code=303)


@app.get("/admin/logout")
def admin_logout():
    out = RedirectResponse("/admin", status_code=303)
    out.delete_cookie("aj_admin")
    return out


@app.get("/api/site")
def site_info() -> dict:
    """Small public settings for the pages: the privacy contact, if the owner set one."""
    return {"contact_email": os.environ.get("CONTACT_EMAIL") or None}


@app.get("/admin/export/all.zip")
def admin_export_all(request: Request):
    if not _admin_ok(request):
        raise HTTPException(404)
    stamp = dt.datetime.now().strftime("%Y-%m-%d")
    return Response(insights.export_zip(), media_type="application/zip",
                    headers={"Content-Disposition": f"attachment; filename=astrojothidam-insights-{stamp}.zip"})


@app.get("/admin/export/{table}.csv")
def admin_export(table: str, request: Request):
    if not _admin_ok(request):
        raise HTTPException(404)
    try:
        body = insights.export_csv(table)
    except KeyError:
        raise HTTPException(404)
    return PlainTextResponse(body, media_type="text/csv",
                             headers={"Content-Disposition": f"attachment; filename={table}.csv"})


# Work that takes the server a moment (a chart, a match, a chat answer, a calendar).
# One address may ask for 60 of these a minute, far more than a person clicks.
HEAVY = {"/api/chart", "/api/match", "/api/ask", "/api/calendar"}
HEAVY_PER_MINUTE = 60

# Rules the browser follows on every page: only this site's own scripts run, the
# site cannot be framed by another site, and files are not guessed as another type.
# If ads or another outside script are added later, their address must be added to
# script-src (and frame-src / img-src / connect-src) or the browser will block them.
SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                               "img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self' data: blob:; "
                               "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
}


@app.middleware("http")
async def always_check_for_new_pages(request, call_next):
    """Pages and scripts are re-checked on every load, so an old copy cached
    by the browser can never run against a newer server. Heavy requests are
    limited per address, and every answer carries the browser security rules."""
    if request.method == "POST" and request.url.path in HEAVY and _too_many(request, HEAVY_PER_MINUTE, "heavy"):
        response = JSONResponse({"detail": "too many"}, status_code=429, headers={"Retry-After": "60"})
    else:
        response = await call_next(request)
    if not request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-cache"
    response.headers.update(SECURITY_HEADERS)
    if os.environ.get("RENDER") is not None:   # the live site is https only
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


NOT_FOUND = """<!DOCTYPE html>
<html lang="ta">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40' fill='none' stroke='%23A4161A' stroke-width='2'%3E%3Cpath d='M20 6C26 13 26 22 20 30 14 22 14 13 20 6Z'/%3E%3Cpath d='M20 30C12 28 7 22 6 14c7 1 12 6 14 16Z'/%3E%3Cpath d='M20 30c8-2 13-8 14-16-7 1-12 6-14 16Z'/%3E%3C/svg%3E">
<title>பக்கம் கிடைக்கவில்லை · Page not found | AstroJothidam</title>
<link rel="stylesheet" href="/style.css">
<style>
.nf{flex:1;display:flex;align-items:center;justify-content:center;padding:48px 20px}
.nf .card{max-width:560px;width:100%;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:36px 32px;text-align:center}
.nf .big{font:700 64px/1 var(--head);color:var(--gold);margin-bottom:12px}
.nf h1{font-size:27px;margin-bottom:4px}
.nf .en{display:block;margin-bottom:18px}
.nf p{margin-bottom:6px}
.nf nav{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:24px}
.nf nav a{padding:9px 18px;border:1px solid var(--line-strong);border-radius:999px;text-decoration:none;font-weight:600}
.nf nav a.main{background:var(--red);border-color:var(--red);color:#fff}
.nf-bar{background:var(--maroon);padding:14px 20px;text-align:center}
.nf-bar a{color:var(--zari);font:700 23px var(--head);text-decoration:none}
</style>
</head>
<body>
<header class="nf-bar"><a href="/">AstroJothidam</a></header>
<main class="nf"><div class="card">
<div class="big">404</div>
<h1>இந்தப் பக்கம் கிடைக்கவில்லை</h1>
<span class="en">This page was not found</span>
<p>நீங்கள் தேடிய முகவரியில் பக்கம் எதுவும் இல்லை. முகவரியைச் சரிபார்க்கவும், அல்லது கீழே உள்ள பக்கங்களில் ஒன்றுக்குச் செல்லவும்.</p>
<p class="muted">There is no page at this address. Check the address, or go to one of the pages below.</p>
<nav>
<a class="main" href="/">முகப்பு · Home</a>
<a href="/jathagam">ஜாதகம் · Jathagam</a>
<a href="/thirumana-porutham">திருமணப் பொருத்தம் · Matching</a>
<a href="/rasi-palan">ராசி பலன் · Rasi palan</a>
</nav>
</div></main>
</body>
</html>"""


@app.exception_handler(StarletteHTTPException)
async def friendly_errors(request: Request, error: StarletteHTTPException):
    """A missing page gets a proper page; the API keeps its short JSON answers."""
    if error.status_code == 404 and not request.url.path.startswith("/api/"):
        return HTMLResponse(NOT_FOUND, status_code=404)
    return JSONResponse({"detail": error.detail}, status_code=error.status_code, headers=getattr(error, "headers", None))


@app.get("/api/rasi-porutham")
def rasi_porutham() -> dict:
    """Every bride sign against every groom sign, for the Rasi matching wheel."""
    return readings_rasi.matrix()


@app.get("/api/rasi-stars")
def rasi_stars(bride: int = Query(ge=0, le=11), groom: int = Query(ge=0, le=11)) -> dict:
    """Star-by-star matching between the stars of a bride sign and a groom sign."""
    return readings_rasi.stars(bride, groom)


@app.get("/api/today")
def today() -> dict:
    """Today's panchangam (Chennai) for the home page."""
    return today_panchangam.today()


@app.get("/api/card")
def daily_card(day: str | None = None) -> dict:
    """What the daily share card shows, for today (Chennai) or a given YYYY-MM-DD."""
    import datetime as dt
    if day is None:
        when = dt.datetime.now(today_panchangam.IST).date()
    else:
        try:
            when = dt.date.fromisoformat(day)
        except ValueError:
            raise HTTPException(status_code=422, detail="day must be YYYY-MM-DD")
        if not 1900 <= when.year <= 2100:
            raise HTTPException(status_code=422, detail="day is out of range")
    return today_panchangam.card(when)


@app.get("/api/palan")
def palan(rasi: int = Query(ge=0, le=11), period: Literal["day", "week", "month", "year"] = "day",
          day: str | None = None, year: Literal["tamil", "english"] = "tamil") -> dict:
    """Transit (gochara) reading for a Moon sign, for the day, week, month or year containing `day`."""
    if day is None:
        when = dt.datetime.now(today_panchangam.IST).date()
    else:
        try:
            when = dt.date.fromisoformat(day)
        except ValueError:
            raise HTTPException(status_code=422, detail="day must be YYYY-MM-DD")
        if not 1900 <= when.year <= 2099:
            raise HTTPException(status_code=422, detail="day is out of range")
    return rasi_palan.reading(rasi, period, when, year)


app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
