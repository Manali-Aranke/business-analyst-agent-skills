import csv
import tempfile
import unittest
from pathlib import Path

from helpers import load, run

stories = load("call-to-stories", "stories")
CALL = """Priya: Customers can't see where their order is.
Priya: The stage should show. Placed, booked, live.
Tom: It has to load quickly.
Analyst: How quickly do you need it?
Tom: No idea.
Elena: Billing must start only when the line is live and tested.
Tom: Did you see the match?
Priya: Flag anything over five working days."""
GOOD = """# User stories: orders

Status: Draft
Approved by:

## US-01 See the stage of an order
- Priority: Must
- Source: L1-L2
- Quote: "The stage should show"

As a customer, I want to see the stage of my order, so that I know where it is.

Acceptance criteria
- AC1 [L2]: Given an open order, when I look it up, then I see placed, booked or live.
- AC2 [Q1]: Given an open order, when I look it up, then the page loads within the time limit to be confirmed.

## US-02 Bill after the line works
- Priority: Must
- Source: L6
- Quote: "Billing must start only when the line is live and tested"

As a billing lead, I want billing to wait for a tested line, so that nobody pays for a dead one.

Acceptance criteria
- AC1 [L6]: Given a line with no passed test, when the bill run starts, then the order is left out.

## US-03 See late orders
- Priority: Should
- Source: L8
- Quote: "over five working days"

As a head of orders, I want late orders flagged, so that someone picks them up.

Acceptance criteria
- AC1 [L8]: Given an order past 5 working days in one stage, when the list opens, then it is flagged.

## Open questions
- Q1 [L3-L5]: For Tom: how many seconds is quick enough?
"""


class Stories(unittest.TestCase):
    def problems(self, text, call=CALL):
        return stories.check(text, call)[1]

    def assertProblem(self, text, part):
        found = self.problems(text)
        self.assertTrue(any(part in p for p in found), f"{part!r} not in {found}")

    def test_good_file_is_clean(self):
        self.assertEqual(self.problems(GOOD), [])

    def test_invented_number_is_caught(self):
        self.assertProblem(GOOD.replace("then I see placed", "then within 3 seconds I see placed"), "the number 3 was not said")

    def test_number_words_match_digits(self):
        self.assertEqual(stories.numbers("forty eight hours, 1,240 orders, 2.50"), {"48", "1240", "2.5"})

    def test_suggested_number_is_allowed_inside_a_question(self):
        text = GOOD.replace("quick enough?", "quick enough? Suggested: 3 seconds").replace("the time limit to be confirmed", "3 seconds (suggested)")
        self.assertEqual(self.problems(text), [])

    def test_changed_quote_is_caught(self):
        self.assertProblem(GOOD.replace('"The stage should show"', '"The stage must show"'), "is not on the lines it cites")

    def test_missed_request_is_caught(self):
        self.assertProblem(GOOD.replace("L6", "L7").replace("Billing must start only when the line is live and tested", "Did you see the match?"), "L6 may be a request")

    def test_analyst_questions_are_not_requests(self):
        self.assertFalse(any("L4 may be" in p for p in self.problems(GOOD.replace("[L3-L5]", "[L3]"))))

    def test_as_the_is_a_role_too(self):
        self.assertEqual(self.problems(GOOD.replace("As a billing lead", "As the billing lead")), [])

    def test_vague_word_is_caught(self):
        self.assertProblem(GOOD.replace("then it is flagged", "then it is flagged quickly"), "'quickly' can't be tested")

    def test_line_that_does_not_exist(self):
        self.assertProblem(GOOD.replace("Source: L8", "Source: L8, L99"), "L99 is not a line")

    def test_personal_details_are_caught(self):
        self.assertProblem(GOOD.replace("As a customer,", "As a customer (07700 900123),"), "a phone number")

    def test_approval_needs_a_name(self):
        self.assertProblem(GOOD.replace("Status: Draft", "Status: Approved"), "nobody is named")

    def test_export_waits_for_approval(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "call.txt").write_text(CALL, encoding="utf-8")
            (d / "s.md").write_text(GOOD, encoding="utf-8")
            code, out = run("call-to-stories", "stories", "export", d / "s.md", d / "call.txt", "-o", d / "s.csv")
            self.assertEqual(code, 1)
            self.assertIn("still a draft", out)
            self.assertFalse((d / "s.csv").exists())
            (d / "s.md").write_text(GOOD.replace("Status: Draft\nApproved by:", "Status: Approved\nApproved by: Priya"), encoding="utf-8")
            code, out = run("call-to-stories", "stories", "export", d / "s.md", d / "call.txt", "-o", d / "s.csv")
            self.assertEqual(code, 0, out)
            with open(d / "s.csv", encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 3)
            self.assertEqual(rows[0]["Priority"], "High")
            self.assertIn("Acceptance criteria", rows[0]["Description"])
            self.assertIn("(not confirmed, see Q1)", rows[0]["Description"])
            self.assertIn("Q1: For Tom", rows[0]["Description"])


if __name__ == "__main__":
    unittest.main()
