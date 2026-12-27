import json
import shutil
import tempfile
import unittest
from pathlib import Path

from helpers import CASES, load, run

status = load("project-status-check", "status")
KESTREL = CASES / "status-reported-green" / "files" / "week-08"
WEEKS = CASES / "status-quiet-changes" / "files"


class Status(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)

    def copy(self, source, name="p", **edits):
        """Copy a project folder. Edits are file stem = (old text, new text)."""
        out = self.dir / name
        shutil.copytree(source, out)
        for stem, (old, new) in edits.items():
            path = next(out.glob(stem + ".*"))
            text = path.read_text(encoding="utf-8")
            self.assertIn(old, text)
            path.write_text(text.replace(old, new), encoding="utf-8")
        return out

    def test_kestrel_is_amber_and_differs_from_reported(self):
        r = status.work_out(KESTREL)
        self.assertEqual(r["overall"], "Amber")
        self.assertEqual([r["areas"][a]["colour"] for a in status.AREAS], ["Amber", "Amber", "Green", "Amber", "Amber"])
        self.assertEqual(r["evidence"]["pct"], 83.3)
        self.assertEqual(r["differences"][0]["reported"], "Green")

    def test_fourteen_days_is_amber_and_fifteen_is_red(self):
        for forecast, colour in (("2026-05-29", "Amber"), ("2026-05-30", "Red")):
            p = self.copy(KESTREL, forecast, milestones=("2026-05-15,2026-05-22", f"2026-05-15,{forecast}"))
            self.assertEqual(status.work_out(p)["areas"]["schedule"]["colour"], colour)

    def test_ten_percent_over_is_amber_and_more_is_red(self):
        for spent, colour in ((33000, "Green"), (36300, "Amber"), (36301, "Red")):
            p = self.copy(KESTREL, str(spent), project=("34800", str(spent)))
            self.assertEqual(status.work_out(p)["areas"]["budget"]["colour"], colour)

    def test_forecast_in_the_past_is_red(self):
        p = self.copy(KESTREL, milestones=("2026-05-01,2026-05-08", "2026-05-01,2026-04-23"))
        self.assertEqual(status.work_out(p)["areas"]["schedule"]["colour"], "Red")

    def test_missing_facts_are_never_green(self):
        p = self.copy(KESTREL, milestones=("2026-05-15,2026-05-22", "2026-05-15,"), project=("34800", "null"))
        r = status.work_out(p)
        self.assertEqual(r["areas"]["schedule"]["colour"], "Not known")
        self.assertEqual(r["areas"]["budget"]["colour"], "Not known")
        self.assertEqual((r["overall"], r["at_least"]), ("Not known", "Amber"))

    def test_overdue_high_issue_is_red(self):
        p = self.copy(KESTREL, raid=("H,,IT security,2026-04-30", "H,,IT security,2026-04-20"))
        self.assertEqual(status.work_out(p)["areas"]["risks and issues"]["colour"], "Red")

    def test_filed_without_a_location_counts_as_missing(self):
        p = self.copy(KESTREL, evidence=("01-initiation/raci-v1.1.xlsx", ""))
        self.assertEqual(status.work_out(p)["evidence"]["pct"], 75.0)

    def test_quiet_changes(self):
        r = status.work_out(WEEKS / "week-06", WEEKS / "week-05")
        check = " | ".join(c["text"] for c in r["changed_since_last_week"] if c["kind"] == "check")
        for part in ("M03", "R03", "I02", "Total budget"):
            self.assertIn(part, check)
        self.assertNotIn("M04", check)
        self.assertEqual(r["overall"], "Red")
        self.assertIn("measured against the last approved date, 2026-03-10", r["areas"]["schedule"]["why"][0])
        self.assertEqual(r["areas"]["budget"]["colour"], "Amber")

    def test_vanished_risk_still_counts(self):
        area = status.work_out(WEEKS / "week-06", WEEKS / "week-05")["areas"]["risks and issues"]
        self.assertEqual(area["colour"], "Amber")
        self.assertIn("from last week's log", area["why"][0])

    def test_passed_date_with_no_forecast(self):
        for planned, colour in (("2026-04-17", "Not known"), ("2026-04-01", "Red")):
            p = self.copy(KESTREL, planned, milestones=("2026-05-01,2026-05-08", planned + ","))
            area = status.work_out(p)["areas"]["schedule"]
            self.assertEqual(area["colour"], colour)
            self.assertTrue(any("at least" in w for w in area["why"]))

    def test_week_six_looks_green_without_last_week(self):
        self.assertEqual(status.work_out(WEEKS / "week-06")["overall"], "Green")

    def test_override_needs_a_name_and_a_reason(self):
        p = self.copy(KESTREL, project=('"overrides": []', '"overrides": [{"area": "schedule", "colour": "Green"}]'))
        r = status.work_out(p)
        self.assertEqual(r["overrides"], [])
        self.assertTrue(any("Override for schedule" in g for g in r["gaps"]))

    def test_own_limits(self):
        limits = self.dir / "limits.json"
        limits.write_text(json.dumps({"days_late_amber_up_to": 5}), encoding="utf-8")
        code, out = run("project-status-check", "status", KESTREL, "--limits", limits)
        self.assertEqual(code, 0)
        self.assertIn("Schedule: Red", out)
        limits.write_text(json.dumps({"days_late": 5}), encoding="utf-8")
        self.assertEqual(run("project-status-check", "status", KESTREL, "--limits", limits)[0], 2)


if __name__ == "__main__":
    unittest.main()
