import copy
import unittest

from helpers import example, load

process = load("process-review", "process")


class Process(unittest.TestCase):
    def setUp(self):
        self.p = copy.deepcopy(example("process-review", "process-format.md"))

    def assertProblem(self, part):
        found = process.check(self.p)[0]
        self.assertTrue(any(part in p for p in found), f"{part!r} not in {found}")

    def test_example_in_the_reference_is_clean(self):
        self.assertEqual(process.check(self.p)[0], [])

    def test_times(self):
        t = process.total(self.p["as_is"])
        # Work 10 + 2 + 45. Waiting 960 + 240. One in four repeats the whole loop of 1,257 minutes.
        self.assertEqual((t["work"], t["wait"], t["again"]), (57, 1200, 314.25))
        self.assertAlmostEqual(process.total(self.p["to_be"])["wait"], 0.1 * 960 + 240)

    def test_extra_minutes_replace_the_loop(self):
        self.p["as_is"][2]["sent_back"]["extra_minutes"] = 60
        self.assertEqual(process.total(self.p["as_is"])["again"], 15)

    def test_step_that_vanishes_is_caught(self):
        self.p["to_be"][3]["from"] = []
        self.p["to_be"][3]["why"] = "New"
        self.assertProblem("A3: is in today's process and nobody said what happens to it")

    def test_control_that_vanishes_is_caught(self):
        for s in self.p["to_be"]:
            s.pop("control", None)
        self.assertProblem("A2: is a control")

    def test_dropped_control_needs_a_keeper_that_is_a_control(self):
        self.p["to_be"] = [s for s in self.p["to_be"] if s["id"] != "T3"]
        self.p["to_be"][1]["from"] = []
        self.p["to_be"][1]["why"] = "Checks the budget"
        self.p["dropped"] = [{"id": "A2", "why": "Slow"}]
        self.assertProblem("A2: is a control")
        self.p["dropped"][0]["control_kept_by"] = "T4"
        self.assertProblem("A2: is a control")
        self.p["dropped"][0]["control_kept_by"] = "T2"
        self.assertEqual(process.check(self.p)[0], [])

    def test_unknown_time_is_left_out_and_said(self):
        self.p["as_is"][1]["wait_minutes"] = None
        self.assertTrue(any("A2 waiting" in n for n in process.check(self.p)[1]))
        self.assertIn("at least", process.render(self.p))

    def test_nothing_timed_gives_no_total(self):
        self.p["to_be"], self.p["dropped"] = [], []
        for s in self.p["as_is"]:
            s.update(work_minutes=None, wait_minutes=None)
        page = process.render(self.p)
        self.assertIn("| Average time for one case | Not known |", page)
        self.assertNotIn("0 min", page)

    def test_untimed_comparison_reports_no_saving(self):
        for s in self.p["as_is"] + self.p["to_be"]:
            s.update(work_minutes=None, wait_minutes=None)
        page = process.render(self.p)
        self.assertIn("no saving to report yet", page)
        self.assertNotIn("| Waiting |", page)

    def test_page_says_what_each_control_stops(self):
        self.assertIn("| A2 Approve the cost | Stops spending outside the team's budget | T2, T3 |", process.render(self.p))
        self.p["to_be"], self.p["dropped"] = [], []
        self.assertIn("| A2 Approve the cost | Stops spending outside the team's budget |\n", process.render(self.p))

    def test_a_system_is_not_a_handoff(self):
        # Today: employee, manager, IT. Proposed: employee, system, manager, IT.
        self.assertEqual(process.handoffs(self.p["as_is"]), 2)
        self.assertEqual(process.handoffs(self.p["to_be"]), 2)

    def test_unknown_share_and_loop(self):
        self.p["to_be"], self.p["dropped"] = [], []
        self.p["as_is"][1]["share"] = "not known"
        self.p["as_is"][2]["sent_back"]["share"] = "not known"
        self.assertEqual(process.check(self.p)[0], [])
        page = process.render(self.p)
        self.assertIn("how often is not known", page)
        self.assertIn("| Repeats | Not known |", page)

    def test_branches(self):
        self.p["as_is"][0]["next"] = [{"to": "A2", "when": "above budget"}, {"to": "A3", "when": "standard"}]
        self.assertEqual(process.check(self.p)[0], [])
        page = process.render(self.p)
        self.assertIn('A1 -->|"standard, waits 4.0 h"| A3', page)
        self.p["as_is"][0]["next"][0]["to"] = "T1"
        self.assertProblem("next goes to T1")

    def test_losing_a_control_needs_a_named_person(self):
        for s in self.p["to_be"]:
            s.pop("control", None)
        self.p["to_be"][1].update({"from": [], "why": "New"})
        self.p["to_be"][2].update({"from": [], "why": "New"})
        self.p["dropped"] = [{"id": "A2", "why": "Asked for", "risk": "Spending over budget"}]
        self.assertProblem("A2: is a control")
        self.p["dropped"][0]["accepted_by"] = "Finance Director, 5 May 2026"
        self.assertEqual(process.check(self.p)[0], [])
        self.assertIn("Accepted by Finance Director", process.render(self.p))

    def test_time_needs_a_source(self):
        del self.p["as_is"][0]["source"]
        self.assertProblem("where the times come from")

    def test_fix_without_a_step_is_caught(self):
        self.p["to_be"][0]["fixes"] = []
        self.assertProblem("F2: marked fix")

    def test_same_person_checks_own_work(self):
        self.p["to_be"][1].update(who="Employee", automatic=False)
        self.assertTrue(any("has to be independent" in n for n in process.check(self.p)[1]))

    def test_map_only(self):
        self.p["to_be"] = []
        self.assertEqual(process.check(self.p)[0], [])
        self.assertIn("## Time today", process.render(self.p))


if __name__ == "__main__":
    unittest.main()
