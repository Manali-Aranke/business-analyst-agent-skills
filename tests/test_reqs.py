import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

from helpers import ROOT, example, load, run

reqs = load("requirements-check", "reqs")
PAGE = (ROOT / "skills/requirements-check/references/trace-format.md").read_text(encoding="utf-8")
DOCS = dict(re.findall(r"\*\*`(\w+\.md)`\*\*\n\n```\n(.*?)```", PAGE, re.S))


class Reqs(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.docs = dict(DOCS)
        self.t = example("requirements-check", "trace-format.md")

    def trace(self):
        for name, text in self.docs.items():
            (self.dir / name).write_text(text, encoding="utf-8")
        path = self.dir / "trace.json"
        path.write_text(json.dumps(self.t), encoding="utf-8")
        return path

    def check(self):
        t = reqs.Trace(self.trace())
        t.check()
        return t

    def assertProblem(self, words):
        bad = self.check().bad
        self.assertTrue(any(words in b for b in bad), bad)

    def test_example_on_the_format_page_is_clean(self):
        self.assertEqual(self.check().bad, [])

    def test_dropped_requirement(self):
        del self.t["findings"][1]
        self.assertProblem("BR-03 (BRD L4) stops here")

    def test_added_item(self):
        del self.t["findings"][2]
        self.assertProblem("FR-03 (FRD L4) has no requirement behind it")

    def test_left_out_needs_a_place_that_says_so(self):
        self.t["left_out"][0]["at"] = "BRD L50"
        self.assertProblem("BRD has 5 lines")

    def test_quote_has_to_be_on_its_line(self):
        self.t["findings"][0]["evidence"][1]["quote"] = "switched off after 4 pm"
        self.assertProblem("is not on FRD L2")

    def test_conflict_needs_both_sides(self):
        self.t["findings"][0]["evidence"].pop()
        self.assertProblem("needs two pieces of evidence")

    def test_fix_needs_a_basis(self):
        self.t["findings"][0].update(group="fix", fix="Change FR-01 to 5 pm")
        self.assertProblem("give the basis")

    def test_settle_needs_someone_to_ask(self):
        del self.t["findings"][0]["for"]
        self.assertProblem("needs effect, ask and for")

    def test_figures_that_differ_along_a_link(self):
        self.docs["brd.md"] = self.docs["brd.md"].replace("gets a text message", "gets a text message within 2 minutes")
        self.docs["frd.md"] = self.docs["frd.md"].replace("Send a text message", "Send a text message within 10 minutes")
        self.assertProblem("FR-02 says 10 minutes and BR-02 says 2 minutes")
        self.t["links"][1]["differs_because"] = "The test phone company adds up to 8 minutes"
        self.assertEqual(self.check().bad, [])

    def test_same_time_in_other_units_is_no_conflict(self):
        self.docs["brd.md"] = self.docs["brd.md"].replace("gets a text message", "gets a text message within two minutes")
        self.docs["frd.md"] = self.docs["frd.md"].replace("Send a text message", "Send a text message within 120 seconds")
        self.assertEqual(self.check().bad, [])

    def test_figure_nobody_above_gave_is_a_note(self):
        self.docs["frd.md"] = self.docs["frd.md"].replace("Send a text message", "Send a text message within 10 minutes")
        self.assertTrue(any("FR-02 gives 10 minutes" in n for n in self.check().notes))

    def test_number_used_twice(self):
        self.docs["frd.md"] += "FR-02 Monthly report of cancelled orders for the branch manager.\n"
        self.assertProblem("FR-02 is used for two different things: FRD L3 and FRD L5")

    def test_tracing_table_that_disagrees(self):
        self.docs["frd.md"] += "\n| BR-02 | FR-01 |\n"
        self.assertTrue(any("BR-02 and FR-01 are linked" in n for n in self.check().notes))

    def test_link_has_to_go_forward(self):
        self.t["links"].append({"items": "BR-02", "from": "FR-01"})
        self.assertProblem("should be in an earlier document")

    def test_ranges(self):
        self.assertEqual(reqs.spread("US-08 to US-10, US-12"), ["US-08", "US-09", "US-10", "US-12"])
        self.assertEqual(reqs.squeeze(["US-08", "US-09", "US-10", "US-12"]), "US-08 to US-10, US-12")

    def test_figures(self):
        self.assertEqual(reqs.figures("at most £5,000 in 1.5 hours, 99.5% of the time"),
                         {"pounds": {5000.0: "£5,000"}, "time": {5400.0: "1.5 hours"}, "%": {99.5: "99.5%"}})
        self.assertEqual(reqs.figures("up to €100,000, or 1,00,000 rupees"), {"euros": {100000.0: "€100,000"}, "rupees": {100000.0: "1,00,000 rupees"}})
        self.assertEqual(reqs.figures("ISO 20022, MT103, version 1.2, FR-10 and UTF-8"), {})
        self.assertEqual(set(reqs.figures("5 working days or 7 days")), {"working days", "days"})

    def test_render(self):
        out = self.dir / "page.md"
        code, said = run("requirements-check", "reqs", "render", self.trace(), "-o", out)
        self.assertEqual(code, 0, said)
        page = out.read_text(encoding="utf-8")
        self.assertIn("**Product owner**\n\n- F2: Is cancelling in a branch still in this release?\n- F3:", page)
        self.assertIn("| BR-02 The customer gets a text message when a standing order is cancelled. | FR-02 |", page)
        self.assertIn("| BR-03 Branch staff can cancel for a customer who can't use the app. | Nothing |", page)
        self.assertIn("Not connected to anything in BRD: FR-03.", page)
        self.assertIn("- BRD-amount: Planned for release 2 (BRD L5)", page)

    def test_long_text_and_bars_in_the_page(self):
        self.docs["brd.md"] = self.docs["brd.md"].replace("BR-02 The customer", "BR-02 In the app, on the website and in every branch that is open, the customer")
        self.docs["frd.md"] = self.docs["frd.md"].replace("It is switched off after 3 pm", "It is switched off | after 3 pm")
        self.t["findings"][0]["evidence"][1]["quote"] = "switched off | after 3 pm"
        out = self.dir / "page.md"
        self.assertEqual(run("requirements-check", "reqs", "render", self.trace(), "-o", out)[0], 0)
        page = out.read_text(encoding="utf-8")
        self.assertIn("switched off \\| after 3 pm", page)
        self.assertIn("the customer gets a text ... | FR-02 |", page)

    def test_findings_out_of_order_is_a_note(self):
        self.t["findings"][0].update(group="tidy", fix="Use one time")
        self.assertTrue(any("in that order" in n for n in self.check().notes))

    def test_impact_finds_linked_items_and_old_wording(self):
        self.docs["frd.md"] += "Help text: cancel before 5 pm..\n"
        code, said = run("requirements-check", "reqs", "impact", self.trace(), "BR-01", "--old", "5 pm")
        self.assertEqual(code, 0, said)
        self.assertIn("FR-01 FRD L2", said)
        self.assertIn("FRD L5 Help text", said)

    def test_old_value_in_other_forms(self):
        for line in ("up to £30", "tap for £30.00", "more than thirty pounds", "a limit of 30."):
            self.assertTrue(reqs.says(line, "£30"), line)
        for line in ("£30.01", "£130 in total", "see FR-30", "30,000 a day"):
            self.assertFalse(reqs.says(line, "30"), line)
        self.assertTrue(reqs.says("at most 5000 a day", "5,000"))

    def test_two_kinds_of_requirement_in_one_file(self):
        self.docs = {"all.md": self.docs["brd.md"] + self.docs["frd.md"].replace("FR-03", "FR-3x")}
        for d in self.t["documents"]:
            d["file"] = "all.md"
        t = reqs.Trace(self.trace())
        self.assertEqual({k: t.items[k]["doc"] for k in ("BR-01", "FR-01")}, {"BR-01": "BRD", "FR-01": "FRD"})

    def topics(self):
        """The same example written as topics."""
        for d in self.t["documents"]:
            del d["ids"]
        self.t.update(items=[], links=[], findings=[self.t["findings"][0]], left_out=[{"items": "Change the amount", "reason": "Release 2", "at": "BRD L5"}], topics=[
            {"name": "Cut-off time", "where": {"BRD": "L2", "FRD": "L2"}},
            {"name": "Text message", "where": {"BRD": "L3", "FRD": "L3"}},
            {"name": "Change the amount", "where": {"BRD": "L5"}}])
        self.t["findings"][0]["items"] = ["Cut-off time"]

    def test_topics(self):
        self.topics()
        self.assertEqual(self.check().bad, [])
        out = self.dir / "page.md"
        code, said = run("requirements-check", "reqs", "render", self.trace(), "-o", out)
        self.assertEqual(code, 0, said)
        page = out.read_text(encoding="utf-8")
        self.assertIn("| Topic | BRD | FRD |\n|---|---|---|\n| Cut-off time | L2 | L2 |", page)
        self.assertIn("| Change the amount | L5 | Nothing |", page)

    def test_topic_that_stops_or_starts_late(self):
        self.topics()
        self.t["topics"] += [{"name": "Branch", "where": {"BRD": "L4"}}, {"name": "Payees", "where": {"FRD": "L4"}}]
        self.assertProblem("'Branch' stops at BRD")
        self.assertProblem("'Payees' starts at FRD")

    def test_a_finding_about_something_else_does_not_hide_a_gap(self):
        self.t["findings"][1]["kind"] = "unclear"
        self.assertProblem("BR-03 (BRD L4) stops here")

    def test_late_start_with_a_reason(self):
        self.topics()
        self.t["topics"].append({"name": "Uptime", "where": {"FRD": "L4"}})
        self.t["starts_here"] = [{"items": "Uptime", "reason": "Operating targets are set in the specification"}]
        self.assertEqual(self.check().bad, [])

    def test_topic_whose_figures_differ(self):
        self.topics()
        self.docs["brd.md"] = self.docs["brd.md"].replace("gets a text message", "gets a text message within 2 minutes")
        self.docs["frd.md"] = self.docs["frd.md"].replace("Send a text message", "Send a text message within 10 minutes")
        self.assertProblem("'Text message' in FRD says 10 minutes and in BRD says 2 minutes")
        self.t["topics"][1]["differs_because"] = "The phone company adds up to 8 minutes"
        self.assertEqual(self.check().bad, [])

    def test_item_ends_at_a_blank_line(self):
        self.docs["brd.md"] += "\nThe office opens at 9 and closes 45 minutes late on Fridays.\n"
        self.docs["brd.md"] = self.docs["brd.md"].replace("Changing the amount of a standing order is planned for release 2.\n", "Changing the amount of a standing order is planned for release 2.\n\n4. Notes\n")
        self.assertNotIn("45 minutes", self.check().items["BR-03"]["body"])

    def test_word_and_excel_files(self):
        w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        p = "<w:p><w:r><w:t>{}</w:t></w:r></w:p>".format
        cell = "<w:tc>{}</w:tc>".format
        with zipfile.ZipFile(self.dir / "a.docx", "w") as z:
            z.writestr("word/document.xml", f"<w:document {w}><w:body>{p('BR-01 Send it')}<w:tbl><w:tr>{cell(p('BR-02'))}{cell(p('Recall it'))}</w:tr></w:tbl></w:body></w:document>")
        self.assertEqual(reqs.read(self.dir / "a.docx"), ["BR-01 Send it", "BR-02 | Recall it"])
        x = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        with zipfile.ZipFile(self.dir / "a.xlsx", "w") as z:
            z.writestr("xl/workbook.xml", f'<workbook {x}><sheets><sheet name="Stories"/></sheets></workbook>')
            z.writestr("xl/sharedStrings.xml", f"<sst {x}><si><t>US-01</t></si></sst>")
            z.writestr("xl/worksheets/sheet1.xml", f'<worksheet {x}><sheetData><row><c t="s"><v>0</v></c><c t="inlineStr"><is><t>See it</t></is></c></row></sheetData></worksheet>')
        self.assertEqual(reqs.read(self.dir / "a.xlsx"), ["# Sheet: Stories", "US-01 | See it"])

    def test_old_windows_text_and_unknown_files(self):
        (self.dir / "a.txt").write_bytes("BR-01 Pay up to £50".encode("cp1252"))
        self.assertEqual(reqs.read(self.dir / "a.txt"), ["BR-01 Pay up to £50"])
        (self.dir / "a.pdf").write_bytes(b"%PDF")
        code, said = run("requirements-check", "reqs", "scan", self.dir / "a.pdf")
        self.assertEqual(code, 2)
        self.assertIn("save it as .docx", said)


if __name__ == "__main__":
    unittest.main()
