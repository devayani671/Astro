"""The website: serves the pages in web/ and turns birth details into a chart.

python server.py      then open http://127.0.0.1:8000
"""

import datetime as dt
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import places
from rulebook import timing
import readings
import readings_porutham
from engine import BirthDetails, compute_chart, porutham
from engine.constants import (NAKSHATRAS, NAKSHATRAS_TA, PLANETS_TA, SIGNS,
                              SIGNS_TA)

# An unknown time is worked out for midday, plus or minus half a day.
UNCERTAINTY_MINUTES = {"exact": 0, "approx": 15, "unknown": 720}


@asynccontextmanager
async def lifespan(_: FastAPI):
    places.search("chennai")  # load the place list now, not on first search
    yield


app = FastAPI(title="Tara", lifespan=lifespan)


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
# Nothing is stored, and the question is not logged.
@app.post("/api/chart")
def chart(request: ChartRequest) -> dict:
    result, now = calculate(request)
    return {"certainty": request.certainty, **result,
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


@app.post("/api/ask")
def ask(request: AskRequest) -> dict:
    result, now = calculate(request)
    return readings.answer(request.question, result, request.certainty, now,
                           request.lang)


@app.middleware("http")
async def always_check_for_new_pages(request, call_next):
    """Pages and scripts are re-checked on every load, so an old copy cached
    by the browser can never run against a newer server."""
    response = await call_next(request)
    if not request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-cache"
    return response


app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
