"""Record an astrologer's decision on a rule.

    python -m rulebook.approve CAR-001 --reviewer "Name" --work "BPHS" --locator "Ch. 24"
    python -m rulebook.approve CAR-001 --reject --reviewer "Name" --note "Too strong"

Approval needs a reviewer name and a source that someone has actually checked.
"""

import argparse
import json
from datetime import date

from .engine import LIBRARY_PATH
from .timing import TIMING_PATH


def decide(rule_id: str, reviewer: str, approve: bool = True, work: str = "",
           locator: str = "", note: str = "", today: date | None = None, path=None) -> dict:
    """path: the file holding the rule; by default the rule is looked for in
    the life-area library and then in the timing rules."""
    for candidate in ([path] if path else [LIBRARY_PATH, TIMING_PATH]):
        data = json.loads(candidate.read_text(encoding="utf-8"))
        rule = next((r for r in data["rules"] if r["id"] == rule_id), None)
        if rule is not None:
            path = candidate
            break
    else:
        raise SystemExit(f"No rule called {rule_id}")
    if not reviewer.strip():
        raise SystemExit("A reviewer name is required")
    if approve:
        if work:
            rule["source"]["work"] = work
        if locator:
            rule["source"]["locator"] = locator
        if not rule["source"]["locator"].strip():
            raise SystemExit("Approval needs the chapter/verse (--locator) the reviewer checked")
        rule["source"]["checked"] = True
    rule["status"] = "approved" if approve else "rejected"
    rule["reviewer"] = reviewer.strip()
    rule["approved_on"] = (today or date.today()).isoformat()
    if note:
        rule["review_note"] = note
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return rule


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("rule_id")
    ap.add_argument("--reviewer", required=True)
    ap.add_argument("--reject", action="store_true")
    ap.add_argument("--work", default="")
    ap.add_argument("--locator", default="")
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    rule = decide(a.rule_id, a.reviewer, not a.reject, a.work, a.locator, a.note)
    print(f"{rule['id']}: {rule['status']} by {rule['reviewer']} on {rule['approved_on']}")


if __name__ == "__main__":
    main()
