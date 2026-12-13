"""Public summary of the synthetic evaluation snapshots distributed with the app."""
import json
from pathlib import Path


def evaluation_summary(directory: Path):
    suites = []
    for name, filename, counts_key, status_key in (
        ("Routing and retrieval", "regression_report.json", "candidate", "status"),
        ("Safety scenarios", "safety_report.json", None, "status"),
        ("Mock provider contract", "llm_mock_report.json", None, "automated_status"),
    ):
        status, passed, total = "UNAVAILABLE", None, None
        try:
            report = json.loads((directory / filename).read_text(encoding="utf-8"))
            counts = report[counts_key] if counts_key else report
            n, p, outcome = counts["cases"], counts["passed"], report[status_key]
            if (type(n) is int and type(p) is int and 0 <= p <= n and n > 0
                    and outcome in ("PASS", "FAIL") and (outcome != "PASS" or p == n)):
                status, passed, total = outcome, p, n
        except (OSError, ValueError, KeyError, TypeError):
            pass
        suites.append({"name": name, "source": filename, "status": status, "passed": passed, "cases": total})
    return {"scope": "recorded_synthetic", "suites": suites}
