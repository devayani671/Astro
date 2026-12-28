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
    saved = rows("SELECT * FROM chat WHERE visitor='v-chat'")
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


def test_privacy_page_is_linked_from_footer_and_box():
    page = client.get("/").text
    assert 'id="privacy"' in page and page.count('href="/privacy"') >= 3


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
