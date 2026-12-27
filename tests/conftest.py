import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

# Tests write their visits and questions to a throwaway file, never to data/insights.db.
os.environ["INSIGHTS_DB"] = str(Path(tempfile.mkdtemp()) / "insights-test.db")

import pytest


@pytest.fixture(autouse=True)
def _fresh_request_counts():
    """Each test starts with no requests counted, so the per-minute limits
    in server.py never trip just because the whole suite runs fast."""
    import server
    server._recent.clear()
    yield
