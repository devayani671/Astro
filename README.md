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

## Deploying (free: Render + Turso + UptimeRobot)

The site runs on Render's free plan. Visits, chat questions, feedback and saved
details (only with the visitor's consent) are kept in a free Turso database, so
nothing is lost when Render restarts or redeploys. A free UptimeRobot check opens
the site every 5 minutes so it never falls asleep.

**1. Turso (the database)**
1. On https://turso.tech sign up (GitHub login is fine, no card needed).
2. Create a database, e.g. `astrojothidam`; pick the location closest to India.
3. On the database page copy its **URL** (starts with `libsql://`).
4. Create a **token** for the database (read and write, no expiry) and copy it.
   Keep it secret: anyone with it can read the saved details.

**2. Render (the site)**
1. Push this project to GitHub (`git push origin main`).
2. On https://render.com sign up with your GitHub account.
3. Choose **New +, Blueprint**, pick this repository, and press **Apply**.
   Render reads `render.yaml` and asks for four values:
   `ADMIN_KEY` (a long secret for /admin), `CONTACT_EMAIL` (the site's contact
   address), `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN` (from step 1).
   If the site already exists on Render, add the two Turso values in the
   service's **Environment** tab instead and save; Render restarts the site.
4. When it says **Live**, open the `https://….onrender.com` address and test a
   chart, matching and the chat. Open /admin: the red "temporary" warning must
   not appear.

**3. Your domain (astrojothidam.in)**
1. In the Render service open **Settings, Custom Domains** and add
   `astrojothidam.in` and `www.astrojothidam.in`.
2. At the company the domain was bought from, open its DNS settings and add the
   records Render shows: usually an **A** record for `@` to `216.24.57.1` and a
   **CNAME** for `www` to the `….onrender.com` address. Delete any AAAA or
   parking records. Then press **Verify** on Render; HTTPS is set up by itself.

**4. UptimeRobot (keeps the site awake)**
1. On https://uptimerobot.com sign up (free).
2. **Add New Monitor**: type HTTP(s), URL `https://astrojothidam.in/healthz`,
   interval 5 minutes. It also emails you if the site goes down.

If the build fails, open the service's **Logs** tab. The usual cause is the
Python version: the `PYTHON_VERSION` setting in `render.yaml` must stay on 3.11.

Before sharing the site publicly, settle the Swiss Ephemeris licence below.

## Licences

Swiss Ephemeris is AGPL. A private, closed-source product needs its
professional licence. Place data is from GeoNames (CC BY 4.0, credit
required). Font licences are in `web/fonts/LICENSES.txt`.
