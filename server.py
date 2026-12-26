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
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import insights
import insights_admin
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


app = FastAPI(title="AstroJothidam", lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=1000)   # pages, scripts and data travel compressed
WEB = Path(__file__).parent / "web"


def _base(request: Request) -> str:
    """The site's own address (https://… on Render), for links that must be absolute."""
    proto = request.headers.get("x-forwarded-proto", request.url.scheme)
    return f"{proto}://{request.headers.get('host', request.url.netloc)}/"


@app.get("/", response_class=HTMLResponse)
@app.get("/index.html", response_class=HTMLResponse)
def home_page(request: Request):
    """The page, with its own address filled in for search engines and link previews."""
    return HTMLResponse((WEB / "index.html").read_text(encoding="utf-8").replace("%BASE%", _base(request)))


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots(request: Request):
    return f"User-agent: *\nAllow: /\nDisallow: /admin\nDisallow: /api/\nSitemap: {_base(request)}sitemap.xml\n"


@app.get("/sitemap.xml")
def sitemap(request: Request):
    body = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f"<url><loc>{_base(request)}</loc><changefreq>daily</changefreq></url></urlset>\n")
    return Response(body, media_type="application/xml")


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


def calculate(request: ChartRequest):
    unknown = request.certainty == "unknown"
    if request.time is None and not unknown:
        raise HTTPException(422, "Enter the time of birth, or choose Not sure.")
    if request.date.year < 1800:
        raise HTTPException(422, "Enter a birth date from 1800 onwards.")
    time = dt.time(12) if unknown else request.time
    try:
        birth = BirthDetails(dt.datetime.combine(request.date, time),
                             request.latitude, request.longitude,
                             request.timezone,
                             UNCERTAINTY_MINUTES[request.certainty])
        moment = birth.moment()
    except KeyError:
        raise HTTPException(422, "Unknown timezone.")
    except ValueError as error:
        message = str(error)
        raise HTTPException(422, message[:1].upper() + message[1:] + ".")
    now = dt.datetime.now(dt.timezone.utc)
    in_future = (request.date > now.astimezone(moment.tzinfo).date() if unknown
                 else moment > now)
    if in_future:
        raise HTTPException(422, "This birth date is in the future.")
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
            who = "மணமகள் / bride" if role == "bride" else "மணமகன் / groom"
            raise HTTPException(error.status_code, f"{who}: {error.detail}")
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
    # the question is kept (never the birth details) so the chat can learn what people ask
    try:
        insights.add_chat(request.visitor, request.session, request.question, request.lang,
                          reply.get("topic"), reply.get("understood", True))
    except Exception:
        pass                                   # insights must never break an answer
    return reply


# ---- insights: page visits, clicks, chat feedback and suggestions ----
_recent: dict[str, deque] = defaultdict(deque)


def _too_many(request: Request, limit: int = 120) -> bool:
    """At most `limit` insight posts a minute from one address."""
    ip = request.client.host if request.client else "?"
    q, now = _recent[ip], time.time()
    while q and q[0] < now - 60:
        q.popleft()
    q.append(now)
    return len(q) > limit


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
        insights.add_events(batch.visitor, batch.session, batch.lang, batch.width, batch.referrer, batch.events)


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
        raise HTTPException(422, "Write a few words first.")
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
    """Saved only when the visitor ticked "save my details" (consent must be true)."""
    if not item.consent:
        raise HTTPException(422, "Consent is needed to save details.")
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
    return HTMLResponse(insights_admin.page({**insights.summary(days), "temporary": insights.temporary()}))


@app.post("/admin")
async def admin_login(request: Request):
    body = (await request.body())[:2000].decode("utf-8", "replace")
    key = parse_qs(body).get("key", [""])[0]
    real = os.environ.get("ADMIN_KEY", "")
    if not real or not secrets.compare_digest(key, real):
        return HTMLResponse(insights_admin.login(wrong=True), status_code=401)
    out = RedirectResponse("/admin", status_code=303)
    out.set_cookie("aj_admin", hashlib.sha256(real.encode()).hexdigest(), httponly=True, samesite="strict",
                   max_age=7 * 86400, secure=os.environ.get("RENDER") is not None)
    return out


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


@app.middleware("http")
async def always_check_for_new_pages(request, call_next):
    """Pages and scripts are re-checked on every load, so an old copy cached
    by the browser can never run against a newer server."""
    response = await call_next(request)
    if not request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-cache"
    return response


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
