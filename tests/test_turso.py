"""The live site keeps insights in Turso. These tests run every insights feature
through turso.Connection against a stand-in Turso server (an in-memory SQLite
answering in Turso's /v2/pipeline format), so the request and answer formats
are checked without the internet."""

import base64
import sqlite3

import pytest

import insights
import turso


def _decode(arg):
    t = arg["type"]
    return (None if t == "null" else int(arg["value"]) if t == "integer" else float(arg["value"]) if t == "float"
            else base64.b64decode(arg["base64"]) if t == "blob" else arg["value"])


def _encode(v):
    if v is None:
        return {"type": "null"}
    if isinstance(v, int):
        return {"type": "integer", "value": str(v)}
    if isinstance(v, float):
        return {"type": "float", "value": v}
    return {"type": "text", "value": v}


class FakeTurso:
    """Answers /v2/pipeline bodies the way Turso does."""

    def __init__(self):
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.bodies = []

    def __call__(self, body):
        self.bodies.append(body)
        results = []
        for req in body["requests"]:
            if req["type"] == "close":
                results.append({"type": "ok", "response": {"type": "close"}})
                continue
            stmt = req["stmt"]
            try:
                cur = self.db.execute(stmt["sql"], [_decode(a) for a in stmt.get("args", [])])
                rows = cur.fetchall()
                self.db.commit()
            except sqlite3.Error as e:
                results.append({"type": "error", "error": {"message": str(e), "code": "SQLITE_ERROR"}})
                continue
            results.append({"type": "ok", "response": {"type": "execute", "result": {
                "cols": [{"name": d[0], "decltype": None} for d in cur.description or []],
                "rows": [[_encode(v) for v in r] for r in rows],
                "affected_row_count": cur.rowcount if cur.rowcount >= 0 else 0,
                "last_insert_rowid": str(cur.lastrowid) if cur.lastrowid else None}}})
        return {"baton": None, "base_url": None, "results": results}


@pytest.fixture
def remote(monkeypatch):
    fake = FakeTurso()
    monkeypatch.setenv("TURSO_DATABASE_URL", "libsql://astro-test.turso.io")
    monkeypatch.setenv("TURSO_AUTH_TOKEN", "token")
    monkeypatch.setenv("RENDER", "1")
    monkeypatch.setattr(turso.Connection, "_post", lambda self, body: fake(body))
    monkeypatch.setattr(insights, "_conn", None)
    monkeypatch.setattr(insights, "_last_purge", 0.0)
    yield fake
    monkeypatch.setattr(insights, "_conn", None)   # the next test opens its own database again


def test_the_turso_address_and_values_are_sent_in_its_format():
    c = turso.Connection("libsql://astro-me.turso.io", "t")
    assert c.url == "https://astro-me.turso.io/v2/pipeline"
    assert turso._arg(5) == {"type": "integer", "value": "5"}
    assert turso._arg(1.5) == {"type": "float", "value": 1.5}
    assert turso._arg(None) == {"type": "null"} and turso._arg("அ") == {"type": "text", "value": "அ"}
    assert turso._value({"type": "integer", "value": "7"}) == 7


def test_every_insight_is_kept_in_turso(remote):
    assert isinstance(insights._db(), turso.Connection)
    insights.add_events("v1", "s1", "ta", 390, None, [{"name": "page_view", "page": "/jathagam"},
                                                      {"name": "click", "page": "/", "label": "start"}])
    insights.add_chat("v1", "s1", "When will I marry? born 15-06-1995", "en", "when:marriage", True)
    insights.add_feedback("v1", "s1", "suggestion", None, "நல்ல தளம்", None, "/", "ta")
    insights.add_people("v1", "s1", "chart", [{"role": "self", "name": "Priya", "date": "1995-06-15",
                                                "time": "10:30", "latitude": 13.08, "longitude": 80.27}])
    s = insights.summary(30)
    assert s["visitors"] == 1 and s["people_count"] == 1
    assert ("/jathagam", 1, 1) in s["pages"]
    assert s["questions"][0][0] == "When will I marry? born …"      # birth details are blanked
    assert s["suggestions"][0][1] == "நல்ல தளம்"
    assert s["people"][0][5] == "Priya"
    assert "Priya" in insights.export_csv("people") and insights.export_zip()[:2] == b"PK"
    assert insights.temporary() is False            # Turso keeps the data, so no red warning
    assert insights.forget_visitor("v1") == 1 and insights.summary(30)["people_count"] == 0


def test_a_turso_error_is_raised_not_hidden(remote):
    with pytest.raises(turso.TursoError):
        insights._db().execute("SELECT * FROM no_such_table")


def test_without_turso_settings_the_local_file_is_used(monkeypatch):
    monkeypatch.delenv("TURSO_DATABASE_URL", raising=False)
    monkeypatch.setattr(insights, "_conn", None)
    assert isinstance(insights._db(), sqlite3.Connection)
    monkeypatch.setattr(insights, "_conn", None)
