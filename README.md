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

## Deploying on Render (free plan)

1. Push this project to GitHub (`git push origin main`).
2. On https://render.com sign up with your GitHub account.
3. Choose **New +, Blueprint**, pick this repository, and press **Apply**.
   Render reads `render.yaml`, so you do not type any settings.
4. Wait for the first build (a few minutes). When it says **Live**, open the
   `https://astroveda-xxxx.onrender.com` address shown on the page.
5. Test marriage matching, a chart and the Good Times page once on that address.

If the build fails, open the service's **Logs** tab. The usual cause is the
Python version: the `PYTHON_VERSION` setting in `render.yaml` must stay on 3.11.

Free plan limits: the site sleeps after about 15 minutes without visitors and
the next visitor waits 30-60 seconds. To keep it awake, change `plan: free` to
`plan: starter` in `render.yaml` (paid). A custom domain can be added later in
the service's **Settings, Custom Domains**.

Nothing is stored on the server: birth details are used for one calculation
and are not saved. There is no database and there are no secret keys to set.

Before sharing the site publicly, settle the Swiss Ephemeris licence below.

## Licences

Swiss Ephemeris is AGPL. A private, closed-source product needs its
professional licence. Place data is from GeoNames (CC BY 4.0, credit
required). Font licences are in `web/fonts/LICENSES.txt`.
