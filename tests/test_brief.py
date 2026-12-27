import copy
import unittest

from helpers import example, load

brief = load("agent-brief", "brief")


class Brief(unittest.TestCase):
    def setUp(self):
        self.b = copy.deepcopy(example("agent-brief", "brief-format.md"))
        self.agent = self.b["steps"][1]

    def assertProblem(self, part):
        found = brief.check(self.b)[0]
        self.assertTrue(any(part in p for p in found), f"{part!r} not in {found}")

    def test_example_in_the_reference_is_clean(self):
        self.assertEqual(brief.check(self.b)[0], [])

    def test_most_freedom_a_step_can_have(self):
        for undo, touches, level in (("yes", [], "act alone"), ("yes", ["money"], "act with approval"), ("with effort", [], "act with approval"),
                                     ("no", ["records"], "act with approval"), ("no", ["money"], "suggest"), ("no", ["safety"], "suggest")):
            self.assertEqual(brief.highest({"can_undo": undo, "touches": touches}), level)

    def test_too_much_freedom_is_refused(self):
        self.agent["permission"] = "act alone"
        self.assertProblem("too much freedom")

    def test_open_door_for_a_tricked_agent(self):
        self.agent.update(permission="act alone", can_undo="yes", touches=["customer contact"])
        self.assertProblem("could write a message that tricks it")

    def test_every_kind_of_test_is_needed(self):
        self.agent["tests"] = self.agent["tests"][:2]
        self.assertProblem("no 'hand over' test")

    def test_minutes_need_a_source(self):
        del self.agent["minutes_source"]
        self.assertProblem("needs a source")

    def test_missing_start_figure_needs_a_question(self):
        self.b["goal"].update(today=None)
        self.b["open_questions"] = []
        self.assertProblem("no open question asks for it")

    def test_checking_that_takes_longer_than_the_work(self):
        self.agent["minutes_checking"] = 7
        self.assertTrue(any("saves no time" in n for n in brief.check(self.b)[1]))

    def test_no_agent_is_a_valid_answer(self):
        self.b["steps"] = [self.b["steps"][0], self.b["steps"][2]]
        del self.b["pass_mark"], self.b["stop_rule"]
        bad, _, agents = brief.check(self.b)
        self.assertEqual((bad, agents), ([], []))
        self.assertIn("No step here needs an AI agent", brief.render(self.b, agents))

    def test_rule_that_moves_money_needs_safeguards(self):
        rule = self.b["steps"][0]
        self.b["steps"] = [rule]
        del self.b["stop_rule"]
        rule["touches"] = ["money"]
        self.assertProblem("S1: the rule touches money")
        self.assertProblem("Stop rule")
        rule["safeguards"] = ["Nothing over 100 pounds"]
        self.b["stop_rule"] = {"when": "One wrong payment", "who": "Finance lead"}
        self.assertEqual(brief.check(self.b)[0], [])
        self.assertIn("Safeguard: Nothing over 100 pounds", brief.render(self.b, []))

    def test_approval_needs_a_name(self):
        self.b["status"] = "Approved"
        self.assertProblem("nobody is named")


if __name__ == "__main__":
    unittest.main()
