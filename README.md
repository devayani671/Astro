# AI Astrology Platform

Stage 1: the calculation engine (pure code, no AI) and the website that shows
its charts.

## Setup (Windows, Python 3.11)

    uv venv -p 3.11 .venv
    uv pip install --system-certs -p .venv -r requirements.txt

## Website

    .venv\Scripts\python server.py

Then open http://127.0.0.1:8000. Press Ctrl+C in the terminal to stop it.

- `web/`: the pages the browser shows (`index.html`, `style.css`, `app.js`)
- `server.py`: receives the birth details, calls the engine, returns the chart
- `places.py`: finds the birthplace's coordinates and timezone, offline
- `engine/`: the calculations
- `design/phase-1-ui.html`: the original design of all six screens

## Terminal

    .venv\Scripts\python main.py --date 1995-08-15 --time 10:30 --place Chennai
    .venv\Scripts\python main.py --date 1990-07-01 --time 14:05 --lat 51.5 --lon -0.12 --tz Europe/London --unsure 15
    .venv\Scripts\python -m pytest

Add `--json` for the full chart facts, including antardashas.

## Conventions

Sidereal zodiac, Lahiri ayanamsa, whole-sign houses, mean lunar node
(`--node true` to switch), 365.25-day dasha year. Other software may use
different settings, so match these before comparing.

## Licences

Swiss Ephemeris is AGPL. A private, closed-source product needs its
professional licence. Place data is from GeoNames (CC BY 4.0, credit
required). Font licences are in `web/fonts/LICENSES.txt`.
