import sqlite3

from fastapi.testclient import TestClient

import insights
from server import app

client = TestClient(app)
PRIYA = {"date": "1995-08-15", "time": "10:30", "latitude": 13.0827,
         "longitude": 80.2707, "timezone": "Asia/Kolkata"}


def rows(sql):
    with sqlite3.connect(insights.DB_PATH) as db:
        return db.execute(sql).fetchall()


def test_tests_never_touch_the_real_file():
    assert "insights-test" in str(insights.DB_PATH)


def test_page_events_are_saved():
    r = client.post("/api/events", json={"visitor": "v-test", "session": "s-test", "lang": "ta", "width": 390,
                                         "events": [{"t": 1, "page": "home", "name": "page_view", "label": "home"},
                                                    {"t": 2, "page": "home", "name": "click", "label": "Jathagam"}]})
    assert r.status_code == 204
    saved = rows("SELECT name, label FROM events WHERE visitor='v-test' ORDER BY id")
    assert saved == [("page_view", "home"), ("click", "Jathagam")]


def test_chat_question_is_saved_without_birth_details():
    r = client.post("/api/ask", json={**PRIYA, "question": "When will I get married?", "lang": "en",
                                      "visitor": "v-chat", "session": "s-chat"})
    assert r.status_code == 200
    saved = rows("SELECT visitor, session, question, lang, topic, understood FROM chat WHERE visitor='v-chat'")
    assert len(saved) == 1
    text = " ".join(str(c) for c in saved[0])
    assert "married" in text
    assert "1995" not in text and "13.08" not in text and "10:30" not in text


def test_answer_rating_and_suggestion_are_saved():
    assert client.post("/api/feedback", json={"visitor": "v-fb", "kind": "answer", "rating": "down",
                                              "question": "When?", "text": "too vague"}).status_code == 204
    assert client.post("/api/feedback", json={"visitor": "v-fb", "kind": "suggestion",
                                              "text": "Add a page for names"}).status_code == 204
    saved = rows("SELECT kind, rating, text FROM feedback WHERE visitor='v-fb' ORDER BY id")
    assert saved == [("answer", "down", "too vague"), ("suggestion", None, "Add a page for names")]


def test_empty_suggestion_is_refused():
    assert client.post("/api/feedback", json={"kind": "suggestion", "text": "  "}).status_code == 422


def test_admin_is_hidden_without_a_key(monkeypatch):
    monkeypatch.delenv("ADMIN_KEY", raising=False)
    assert client.get("/admin").status_code == 404
    assert client.get("/admin/export/chat.csv").status_code == 404


def test_admin_needs_the_right_key(monkeypatch):
    monkeypatch.setenv("ADMIN_KEY", "test-secret")
    c = TestClient(app)
    assert "password" in c.get("/admin").text.lower() or "key" in c.get("/admin").text.lower()
    assert c.post("/admin", content="key=wrong", headers={"Content-Type": "application/x-www-form-urlencoded"}).status_code == 401
    assert c.get("/admin/export/chat.csv").status_code == 404
    r = c.post("/admin", content="key=test-secret", headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert r.status_code == 200 and "noindex" in r.text
    csv = c.get("/admin/export/feedback.csv")
    assert csv.status_code == 200 and csv.headers["content-type"].startswith("text/csv")
    assert c.get("/admin/export/secrets.csv").status_code == 404
    z = c.get("/admin/export/all.zip")
    assert z.status_code == 200 and z.headers["content-type"] == "application/zip"
    import io, zipfile
    assert sorted(zipfile.ZipFile(io.BytesIO(z.content)).namelist()) == ["chat.csv", "events.csv", "feedback.csv", "people.csv"]
    assert TestClient(app).get("/admin/export/all.zip").status_code == 404      # not logged in


def test_admin_warns_when_storage_is_temporary(monkeypatch):
    import insights
    monkeypatch.setenv("ADMIN_KEY", "test-secret")
    c = TestClient(app)
    c.post("/admin", content="key=test-secret", headers={"Content-Type": "application/x-www-form-urlencoded"})
    monkeypatch.setattr(insights, "temporary", lambda: True)
    assert "Storage is temporary" in c.get("/admin").text
    monkeypatch.setattr(insights, "temporary", lambda: False)
    assert "Storage is temporary" not in c.get("/admin").text


PERSON = {"date": "1995-08-15", "time": "10:30", "certainty": "exact", "place": "Chennai", "region": "Tamil Nadu",
          "latitude": 13.0827, "longitude": 80.2707, "timezone": "Asia/Kolkata"}


def test_details_are_saved_only_with_consent():
    no = client.post("/api/details", json={"visitor": "v-p", "consent": False, "source": "chart",
                                           "people": [{**PERSON, "role": "self", "name": "Priya"}]})
    assert no.status_code == 422
    assert rows("SELECT COUNT(*) FROM people WHERE visitor='v-p'") == [(0,)]
    ok = client.post("/api/details", json={"visitor": "v-p", "consent": True, "source": "chart",
                                           "people": [{**PERSON, "role": "self", "name": "Priya"}]})
    assert ok.status_code == 204
    assert rows("SELECT name, birth_date, birth_time, place, gender FROM people WHERE visitor='v-p'") == \
        [("Priya", "1995-08-15", "10:30", "Chennai", None)]


def test_matching_saves_both_with_gender():
    r = client.post("/api/details", json={"visitor": "v-m", "consent": True, "source": "match", "people": [
        {**PERSON, "role": "bride", "name": "Meena"}, {**PERSON, "role": "groom", "name": "Arun"}]})
    assert r.status_code == 204
    assert rows("SELECT role, gender, name FROM people WHERE visitor='v-m' ORDER BY id") == \
        [("bride", "female", "Meena"), ("groom", "male", "Arun")]


def test_forget_my_details_deletes_the_server_copy():
    client.post("/api/details", json={"visitor": "v-f", "consent": True, "source": "chart",
                                      "people": [{**PERSON, "role": "self", "name": "Kavi"}]})
    assert client.post("/api/details/forget", json={"visitor": "v-f"}).status_code == 204
    assert rows("SELECT COUNT(*) FROM people WHERE visitor='v-f'") == [(0,)]


def test_making_a_chart_alone_saves_no_details():
    before = rows("SELECT COUNT(*) FROM people")
    client.post("/api/chart", json={k: PERSON[k] for k in ("date", "time", "latitude", "longitude", "timezone")})
    assert rows("SELECT COUNT(*) FROM people") == before


def test_old_records_are_deleted_as_the_privacy_page_says():
    import time
    with sqlite3.connect(insights.DB_PATH) as db:
        old = time.time() - 400 * 86400
        db.execute("INSERT INTO events(ts,visitor,name) VALUES (?,?,?)", (old, "v-old", "page_view"))
        db.execute("INSERT INTO people(ts,visitor,name) VALUES (?,?,?)", (old, "v-old", "Keep"))
    insights._last_purge = 0
    insights.purge()
    assert rows("SELECT COUNT(*) FROM events WHERE visitor='v-old'") == [(0,)]
    assert rows("SELECT COUNT(*) FROM people WHERE visitor='v-old'") == [(1,)]   # kept up to 3 years


def test_privacy_page_is_linked_from_the_footer():
    page = client.get("/").text
    assert 'id="privacy"' in page and page.count('href="/privacy"') >= 1


def test_birth_details_typed_into_a_question_are_blanked():
    client.post("/api/ask", json={**{k: PERSON[k] for k in ("date", "time", "latitude", "longitude", "timezone")},
                                  "question": "I was born on 15-06-1995 at 10:30 pm, call 9876543210", "lang": "en",
                                  "visitor": "v-scrub"})
    (saved,) = rows("SELECT question FROM chat WHERE visitor='v-scrub'")[0]
    assert "1995" not in saved and "10:30" not in saved and "98765" not in saved
    assert insights.scrub("What does the 7th house mean?") == "What does the 7th house mean?"


def test_birth_form_gender_is_saved_with_consent():
    client.post("/api/details", json={"visitor": "v-g", "consent": True, "source": "chart",
                                      "people": [{**PERSON, "role": "self", "gender": "female"}]})
    assert rows("SELECT gender FROM people WHERE visitor='v-g'") == [("female",)]


def test_owner_can_delete_one_person_and_log_out(monkeypatch):
    monkeypatch.setenv("ADMIN_KEY", "test-secret")
    c = TestClient(app)
    client.post("/api/details", json={"visitor": "v-del", "consent": True, "source": "chart",
                                      "people": [{**PERSON, "role": "self", "name": "Remove Me"}]})
    (row_id,) = rows("SELECT id FROM people WHERE visitor='v-del'")[0]
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    assert c.post("/admin/people/delete", content=f"id={row_id}", headers=form).status_code == 404   # not logged in
    c.post("/admin", content="key=test-secret", headers=form)
    page = c.get("/admin").text
    assert "Remove Me" in page and 'class="pii"' in page and "Log out" in page
    c.post("/admin/people/delete", content=f"id={row_id}", headers=form)
    assert rows("SELECT COUNT(*) FROM people WHERE visitor='v-del'") == [(0,)]
    c.get("/admin/logout")
    assert "Admin key" in c.get("/admin").text


def test_contact_email_comes_from_the_server_setting(monkeypatch):
    monkeypatch.delenv("CONTACT_EMAIL", raising=False)
    assert client.get("/api/site").json() == {"contact_email": None}
    monkeypatch.setenv("CONTACT_EMAIL", "privacy@example.com")
    assert client.get("/api/site").json() == {"contact_email": "privacy@example.com"}


def test_search_engines_and_link_previews():
    page = client.get("/").text
    assert "%BASE%" not in page and 'property="og:image" content="http://testserver/img/share.jpg"' in page
    assert 'name="description"' in page
    robots = client.get("/robots.txt").text
    assert "Disallow: /admin" in robots and "Sitemap: http://testserver/sitemap.xml" in robots
    assert "<loc>http://testserver/</loc>" in client.get("/sitemap.xml").text


def test_pages_travel_compressed():
    r = client.get("/app.js", headers={"Accept-Encoding": "gzip"})
    assert r.headers.get("content-encoding") == "gzip"


def test_admin_shows_each_day_what_is_working():
    import time as _t
    now, day = _t.time(), 86400
    events = lambda v, t, *names: client.post("/api/events", json={"visitor": v, "session": v + "-s", "events": [
        {"t": t, "page": "x", "name": n} for n in names]})
    # yesterday: one visitor starts and finishes both, shares the match; another only starts a jathagam
    events("v-day-a", now - day, "page_view", "jathagam_start", "jathagam_done", "match_start", "match_done", "match_share")
    events("v-day-b", now - day, "page_view", "jathagam_start", "panchangam_share")
    events("v-day-a", now, "page_view")                      # and the first one comes back today
    d = {r[0]: r for r in insights.summary(7)["daily"]}
    import datetime as _dt
    yday = (_dt.datetime.utcfromtimestamp(now - day) + _dt.timedelta(hours=5, minutes=30)).date().isoformat()
    _, visitors, j_start, j_done, m_start, m_done, shares, back = d[yday]
    assert (j_start, j_done, m_start, m_done) >= (2, 1, 1, 1) and shares >= 2 and back >= 1 and visitors >= 2
    from insights_admin import page
    html = page({**insights.summary(7), "temporary": False})
    assert "Jathagam started" in html and "Came back within 7 days" in html


FORM = {"Content-Type": "application/x-www-form-urlencoded"}
PHONE = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) Chrome/130 Mobile Safari/537.36 Telegram-Android/11"}


def visit(who, *names, agent=PHONE, **extra):
    import time
    evs = [n if isinstance(n, dict) else {"name": n} for n in names]
    r = client.post("/api/events", headers=agent, json={"visitor": who, "session": who + "-s", "lang": "ta", "width": 390, **extra,
                    "events": [{"t": time.time() + i / 100, "page": "home", "label": "home", **e} for i, e in enumerate(evs)]})
    assert r.status_code == 204


def kind(who):
    import time
    found = insights._sort_visitors(lambda sql, *a: insights._db().execute(sql, a).fetchall(), time.time() - 86400)
    return [k for k, v in found.items() if who in v]


def test_real_people_are_told_from_bots_and_from_us():
    stay = lambda secs, scrolled=0: {"name": "page_time", "detail": {"seconds": secs, "scrolled": scrolled}}
    visit("k-tapped", "page_view", "click")
    visit("k-scrolled", "page_view", stay(4, 25))
    visit("k-stayed", "page_view", stay(insights.STAYED))
    visit("k-glance", "page_view", stay(insights.STAYED - 1), "js_error")
    visit("k-bot-visit", "page_view", "click", agent={"User-Agent": "Mozilla/5.0 (compatible; Googlebot/2.1)"})
    visit("k-family", "page_view", "click")
    insights.set_ours("k-family")
    got = {w: kind(w) for w in ("k-tapped", "k-scrolled", "k-stayed", "k-glance", "k-bot-visit", "k-family")}
    assert got == {"k-tapped": ["real"], "k-scrolled": ["real"], "k-stayed": ["real"], "k-glance": ["glance"],
                   "k-bot-visit": ["bot"], "k-family": ["ours"]}
    assert "Googlebot" not in str(rows("SELECT * FROM events WHERE visitor='k-bot-visit'"))      # the browser name is not kept
    shown = {st["session"] for j in insights.summary(1)["journeys"] for st in j["steps"]}
    assert "k-tapped-s" in shown and not shown & {"k-glance-s", "k-bot-visit-s", "k-family-s"}
    insights.set_ours("k-family", False)
    assert kind("k-family") == ["real"]


def test_phones_are_not_taken_for_bots():
    for agent in ("Mozilla/5.0 (Linux; Android 13; CUBOT NOTE 30) Chrome/120", "Mozilla/5.0 (iPhone) Instagram 300.0", PHONE["User-Agent"]):
        assert not insights.BOTS.search(agent)
    for agent in ("facebookexternalhit/1.1", "WhatsApp/2.23", "TelegramBot (like TwitterBot)", "AhrefsBot/7.0", "UptimeRobot/2.0", "HeadlessChrome/130"):
        assert insights.BOTS.search(agent)


def test_a_visitor_id_with_a_quote_cannot_break_the_counts():
    visit("x' OR 1=1 --\"]", "page_view", "click")
    assert kind("x' OR 1=1 --\"]") == ["real"]
    assert insights.summary(1)["visitors"] == insights.summary(1)["kinds"]["real"]


def test_the_owner_sees_each_step_but_no_personal_details():
    from insights_admin import page
    client.post("/api/details", json={"visitor": "v-trip", "consent": True, "source": "chart",
                                      "people": [{**PERSON, "role": "self", "name": "Secretname"}]})
    visit("v-trip", "page_view", {"name": "field", "label": "date", "detail": {"filled": True}},
          {"name": "click", "label": "<script>alert(1)</script>"}, "jathagam_done", {"name": "page_time", "detail": {"seconds": 75, "scrolled": 50}})
    client.post("/api/ask", json={**PRIYA, "question": "When will I get a trip job?", "lang": "en", "visitor": "v-trip", "session": "v-trip-s"})
    s = insights.summary(1)
    (trip,) = [j for j in s["journeys"] if any(st["session"] == "v-trip-s" for st in j["steps"])]
    told = str([(st["label"], st["detail"]) for st in trip["steps"]])
    assert "Secretname" not in told and "1995" not in told
    html = page({**s, "journeys": [trip]})
    for words in ("Opened the home page", "Filled the birth date box", "Saw the jathagam result", "Spent 1 min 15 sec", "trip job", "phone"):
        assert words in html
    assert "<script>alert" not in html and " onchange=" not in html and " onsubmit=" not in html


def test_only_the_owner_or_the_family_link_can_leave_a_device_out(monkeypatch):
    monkeypatch.setenv("ADMIN_KEY", "test-secret")
    mark = lambda c, **k: c.post("/api/our-device", json={"visitor": "k-phone-1", **k}).status_code
    stranger, owner = TestClient(app), TestClient(app)
    assert mark(stranger) == 404 and mark(stranger, code="wrong") == 404
    assert stranger.get("/our-device/wrong").status_code == 404
    owner.post("/admin", content="key=test-secret", headers=FORM)
    import re
    link = re.search(r'data-link="[^"]*(/our-device/[0-9a-f]+)"', owner.get("/admin").text)[1]
    assert "test-secret" not in link
    page = stranger.get(link)
    assert page.status_code == 200 and "noindex" in page.text and "Insights" not in page.text.split("<body>")[1]
    code = link.rsplit("/", 1)[1]
    assert mark(stranger, code=code) == 204 and ("k-phone-1",) in rows("SELECT visitor FROM ours")
    assert mark(stranger, code=code, on=False) == 404                # the link can only leave a device out
    assert mark(owner, on=False) == 204 and ("k-phone-1",) not in rows("SELECT visitor FROM ours")
    monkeypatch.delenv("ADMIN_KEY")
    assert stranger.get(link).status_code == 404 and mark(stranger, code=code) == 404


def test_privacy_page_says_which_boxes_are_recorded():
    page = client.get("/privacy").text
    assert "எந்தக் கட்டங்களை நிரப்பினீர்கள்" in page
    assert "which boxes of a form you filled (never what you type into them)" in client.get("/i18n.js").text


def test_the_save_box_says_what_it_does():
    page = client.get("/").text
    assert '<input type="checkbox" id="save-ok" checked>' in page        # starts ticked, and can be unticked
    assert '<input type="checkbox" id="m-save-ok" checked><span><b>விவரங்களைச் சேமிக்கலாம்</b>' in page
    assert page.count('data-clear="birth"') == page.count('data-clear="match"') == 2          # Clear, above and below each form
    assert 'id="forget"' in page.split('id="privacy"')[1]                                    # saved details can be deleted
    privacy = page.split('id="privacy"')[1]
    assert "எங்கள் நிர்வாகி" in privacy and "டிக் முன்பே இருக்கும்" in privacy


def test_visits_from_one_network_are_shown_together(monkeypatch):
    from insights_admin import page
    monkeypatch.setenv("ADMIN_KEY", "test-secret")
    monkeypatch.setattr(insights, "_seen_networks", {})
    for who, ip in (("n-one", "203.0.113.7"), ("n-two", "203.0.113.7"), ("n-far", "198.51.100.9"), ("n-us", "198.51.100.9")):
        visit(who, "page_view", "click")
        insights.add_network(who, ip)
    insights.set_ours("n-us")
    s = insights.summary(1)
    trips = {j["steps"][0]["session"]: j for j in s["journeys"]}
    one, two, far = trips["n-one-s"], trips["n-two-s"], trips["n-far-s"]
    assert one["network"] == two["network"] != far["network"] and far["near_us"] and not one["near_us"]
    html = page({**s, "journeys": [one, far, two]})
    assert "Same network · 2 devices" in html and html.count("same network as you<") == 1
    # the owner looking from the other network: now those two are the likely ones
    assert page({**s, "journeys": [one, far, two], "my_network": one["network"]}).count("same network as you<") == 3
    insights.set_ours("n-us", False)


def test_the_address_itself_is_never_saved(monkeypatch):
    monkeypatch.setenv("ADMIN_KEY", "test-secret")
    a = insights.network_code("203.0.113.7")
    assert a and len(a) == 12
    assert rows("SELECT COUNT(*) FROM networks WHERE network LIKE '%203.0.113%' OR network LIKE '%198.51%'") == [(0,)]
    assert insights.network_code("2001:db8:1:2::5") == insights.network_code("2001:db8:1:2:ffff::9") != insights.network_code("2001:db8:1:3::5")
    assert insights.network_code("testclient") is None
    monkeypatch.setenv("ADMIN_KEY", "another")
    assert insights.network_code("203.0.113.7") != a
    monkeypatch.delenv("ADMIN_KEY")
    assert insights.network_code("203.0.113.7") is None


def test_every_row_opens_to_the_visits_behind_it():
    from insights_admin import page
    visit("r-one", "page_view", {"name": "click", "label": "Row <b>button</b>"})
    s = insights.summary(1)
    (trip,) = [j for j in s["journeys"] if j["steps"][0]["session"] == "r-one-s"]
    html = page({**s, "journeys": [trip], "clicks": [("home", "Row <b>button</b>", 1), ("home", "someone else", 1)], "people": []})
    part = html.split("Most clicked")[1].split("</section>")[0]
    assert part.count('class="row"') == 2 and part.count('href="#visitor-1"') == 1 and "Not among the latest" in part
    assert 'id="visitor-1"' in html and "<b>button" not in html


def test_a_saved_person_opens_only_for_the_owner(monkeypatch):
    monkeypatch.setenv("ADMIN_KEY", "test-secret")
    client.post("/api/details", json={"visitor": "v-open", "consent": True, "source": "chart", "people": [{**PERSON, "role": "self", "name": "Open"}]})
    ((row_id,),) = rows("SELECT id FROM people WHERE visitor='v-open'")
    c = TestClient(app)
    assert c.get(f"/admin/people/{row_id}").status_code == 404
    c.post("/admin", content="key=test-secret", headers=FORM)
    facts = dict(c.get(f"/admin/people/{row_id}").json()["facts"])
    assert facts["Place"] == "Chennai, Tamil Nadu" and any("lagna" in k for k in facts)
    assert c.get("/admin/people/99999999").status_code == 404


def test_the_admin_page_says_how_people_came_here():
    from insights_admin import page
    names = {(None, None): insights.DIRECT, (None, "https://www.google.co.in/"): "Google search", (None, "https://l.instagram.com/"): "Instagram",
             (None, "http://m.facebook.com/x"): "Facebook", (None, "https://t.co/abc"): "X (Twitter)", (None, "android-app://com.google.android.gm/"): "Email",
             (None, "https://www.someblog.in/post"): "someblog.in", (None, "https://notgoogle.example/"): "notgoogle.example",
             ("wa", "https://x.example/"): "WhatsApp", ("poster", None): "poster", (None, "https://astrojothidam.in/jathagam"): None}
    assert {k: insights.came_from(*k) for k in names} == names
    first = lambda via=None: {"name": "page_view", "detail": {"first": True, **({"via": via} if via else {})}}
    visit("c-insta", first("instagram"), "click")
    visit("c-goog", first(), "click", referrer="https://www.google.com/")
    s = insights.summary(1)
    assert s["came"]["c-insta-s"] == "Instagram" and s["came"]["c-goog-s"] == "Google search"
    assert ("Instagram", 1, 1) in s["sources"]
    html = page(s)
    assert "How people came here" in html and "came from: Instagram" in html


def test_errors_of_other_apps_scripts_are_left_out():
    theirs = "Uncaught Error: Java object is gone @ navigation_performance_logger_android:1"
    visit("e-app", "page_view", "click", {"name": "js_error", "label": theirs}, {"name": "js_error", "label": "Uncaught TypeError: ours @ app.js:12"})
    s = insights.summary(1)
    assert not any("Java object" in r[0] for r in s["errors"]) and any("ours @ app.js" in r[0] for r in s["errors"])
    assert "Java object" not in str(s["journeys"])


def test_a_visit_by_a_test_tool_is_marked_and_can_be_left_out():
    from insights_admin import page
    visit("g-tool", {"name": "page_view", "detail": {"first": True, "auto": True}}, "click")
    visit("g-person", "page_view", "click")
    s = insights.summary(1)
    line = lambda who: page({**s, "journeys": [j for j in s["journeys"] if j["visitor"] == who]}).split("What each visitor did")[1].split("</section>")[0]
    assert "Probably Claude or a test tool" in line("g-tool") and 'data-visitor="g-tool"' in line("g-tool")
    assert 'class="trip"' in line("g-person") and "Probably Claude or a test tool" not in line("g-person")


def test_a_page_left_open_is_not_counted_as_hours_of_reading():
    from insights_admin import page
    stay = lambda secs: {"name": "page_time", "detail": {"seconds": secs, "scrolled": 25}}
    visit("t-open", "page_view", "click", stay(38000), stay(65))
    s = insights.summary(1)
    html = page({**s, "journeys": [j for j in s["journeys"] if j["visitor"] == "t-open"]})
    assert "11 min 5 sec on the site" in html and "open for a long time" in html and "633 min" not in html
