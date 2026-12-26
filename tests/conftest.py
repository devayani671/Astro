import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

# Tests write their visits and questions to a throwaway file, never to data/insights.db.
os.environ["INSIGHTS_DB"] = str(Path(tempfile.mkdtemp()) / "insights-test.db")
