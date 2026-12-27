"""A small stand-in for a sqlite3 connection that keeps the data in a Turso
database (hosted SQLite) instead of a local file, so it survives restarts and
deploys on a free server.

It speaks Turso's SQL-over-HTTP API (POST /v2/pipeline) with the standard
library only. insights.py uses it when TURSO_DATABASE_URL and TURSO_AUTH_TOKEN
are set; otherwise it keeps using the local SQLite file.
"""

import base64
import json
import urllib.request


class TursoError(Exception):
    pass


def _arg(v) -> dict:
    if v is None:
        return {"type": "null"}
    if isinstance(v, bool):
        return {"type": "integer", "value": str(int(v))}
    if isinstance(v, int):
        return {"type": "integer", "value": str(v)}   # sent as text so large numbers stay exact
    if isinstance(v, float):
        return {"type": "float", "value": v}
    if isinstance(v, (bytes, bytearray)):
        return {"type": "blob", "base64": base64.b64encode(v).decode()}
    return {"type": "text", "value": str(v)}


def _value(cell: dict):
    t = cell.get("type")
    if t == "null":
        return None
    if t == "integer":
        return int(cell["value"])
    if t == "float":
        return float(cell["value"])
    if t == "blob":
        return base64.b64decode(cell.get("base64", ""))
    return cell.get("value")


class Cursor:
    """What execute() returns: the rows, the column names and the rows changed."""

    def __init__(self, result: dict):
        self.description = [(c.get("name"), None, None, None, None, None, None) for c in result.get("cols", [])]
        self._rows = [tuple(_value(c) for c in row) for row in result.get("rows", [])]
        self.rowcount = result.get("affected_row_count", -1)
        self.lastrowid = result.get("last_insert_rowid")

    def fetchall(self) -> list[tuple]:
        return self._rows

    def fetchone(self):
        return self._rows[0] if self._rows else None


class Connection:
    def __init__(self, url: str, token: str, timeout: float = 10):
        for scheme in ("libsql://", "turso://", "wss://", "ws://"):
            if url.startswith(scheme):
                url = "https://" + url[len(scheme):]
        self.url = url.rstrip("/") + "/v2/pipeline"
        self.token = token
        self.timeout = timeout

    def _post(self, body: dict) -> dict:
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(), method="POST", headers={
            "Authorization": f"Bearer {self.token}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return json.loads(r.read())

    def _run(self, statements: list[tuple[str, tuple]]) -> list[dict]:
        """Run the statements in one round trip; each one is saved as it runs."""
        if not statements:
            return []
        requests = [{"type": "execute", "stmt": {"sql": sql, "args": [_arg(a) for a in args]}}
                    for sql, args in statements]
        out = self._post({"requests": requests + [{"type": "close"}]})
        results = []
        for r in out.get("results", [])[:len(statements)]:
            if r.get("type") != "ok":
                raise TursoError((r.get("error") or {}).get("message", "Turso request failed"))
            results.append(r["response"]["result"])
        return results

    # --- the parts of the sqlite3 connection that insights.py uses ---
    def execute(self, sql: str, args=()) -> Cursor:
        return Cursor(self._run([(sql, tuple(args))])[0])

    def executemany(self, sql: str, rows) -> None:
        self._run([(sql, tuple(r)) for r in rows])

    def executescript(self, script: str) -> None:
        self._run([(s.strip(), ()) for s in script.split(";") if s.strip()])

    def commit(self) -> None:
        pass   # Turso saves each statement as soon as it runs
