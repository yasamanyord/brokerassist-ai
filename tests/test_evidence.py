import json
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from app.evidence import evaluation_summary
from app.main import app


class EvidenceTests(unittest.TestCase):
    def test_api_identifies_snapshot_and_agrees_with_files(self):
        data = TestClient(app).get("/api/evaluations").json()
        self.assertEqual(data["scope"], "recorded_synthetic")
        self.assertEqual(len(data["suites"]), 3)
        for suite in data["suites"]:
            record = json.loads((Path(__file__).resolve().parents[1] / "evaluations" / suite["source"]).read_text())
            counts = record.get("candidate", record)
            self.assertEqual((suite["passed"], suite["cases"]), (counts["passed"], counts["cases"]))
            self.assertEqual(suite["status"], record.get("automated_status", record.get("status")))

    def test_failure_is_visible_even_when_all_cases_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "regression_report.json").write_text(json.dumps({
                "candidate": {"cases": 3, "passed": 3}, "status": "FAIL"
            }))
            (directory / "safety_report.json").write_text("invalid")
            suites = evaluation_summary(directory)["suites"]
            self.assertEqual([s["status"] for s in suites], ["FAIL", "UNAVAILABLE", "UNAVAILABLE"])
            self.assertIsNone(suites[1]["passed"])
