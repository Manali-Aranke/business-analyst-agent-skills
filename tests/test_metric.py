import unittest

from helpers import CASES, load, run

metric = load("metric-check", "metric")


def out(*args):
    code, text = run("metric-check", "metric", *args)
    assert code == 0, text
    return text


class Metric(unittest.TestCase):
    def test_wilson_against_published_values(self):
        # Newcombe 1998, table I: 81/263 and 15/148 with the Wilson score method
        for k, n, lo, hi in ((81, 263, 0.2553, 0.3662), (15, 148, 0.0624, 0.1605)):
            a, b = metric.wilson(k, n)
            self.assertAlmostEqual(a, lo, 4)
            self.assertAlmostEqual(b, hi, 4)

    def test_newcombe_against_published_values(self):
        # Newcombe 1998, comparison of 56/70 with 48/80, method 10
        d, lo, hi = metric.gap(48, 80, 56, 70)
        self.assertAlmostEqual(d, 0.2, 4)
        self.assertAlmostEqual(lo, 0.0524, 4)
        self.assertAlmostEqual(hi, 0.3339, 4)

    def test_count_and_rate_disagree(self):
        text = out("rates", CASES / "metric-worst-depot/files/by-depot.csv", "--group", "depot", "--total", "parcels", "--hits", "damaged")
        self.assertIn("Highest count: Leeds (214). Highest rate: York (1.7%)", text)
        self.assertIn("too close to call", text)
        self.assertIn("York and Leeds: 0.9 points", text)
        self.assertIn("0.9%", text)

    def test_mix(self):
        text = out("mix", CASES / "metric-why-did-it-drop/files/repairs.csv", "--period", "quarter", "--segment", "region", "--total", "repairs", "--hits", "on_time")
        self.assertIn("87.4%", text)
        self.assertIn("Every group moved the opposite way", text)

    def test_mix_can_be_told_the_order(self):
        text = out("mix", CASES / "metric-why-did-it-drop/files/repairs.csv", "--period", "quarter", "--segment", "region", "--total", "repairs", "--hits", "on_time", "--first", "Q2", "--last", "Q1")
        self.assertIn("+7.8 pt", text)

    def test_points_and_percent(self):
        text = out("change", 40, 48, "--percent")
        self.assertIn("8 percentage points", text)
        self.assertIn("20.0%", text)

    def test_small_trial_could_be_chance(self):
        self.assertIn("could be chance", out("compare", 10, 25, 12, 25))
        self.assertIn("real gap", out("compare", 1020, 6000, 1240, 6000))

    def test_accuracy_no_better_than_saying_no(self):
        text = out("baseline", "--total", 5000, "--positives", 200, "--accuracy", 96)
        self.assertIn("right 96.0% of the time", text)
        self.assertIn("is the same as that", text)

    def test_bad_input_is_refused(self):
        self.assertEqual(run("metric-check", "metric", "range", 5, 3)[0], 2)
        self.assertEqual(run("metric-check", "metric", "range", 0, 0)[0], 2)
        code, text = run("metric-check", "metric", "rates", CASES / "metric-worst-depot/files/by-depot.csv", "--group", "team", "--total", "parcels", "--hits", "damaged")
        self.assertEqual(code, 2)
        self.assertIn("no column called team", text)


if __name__ == "__main__":
    unittest.main()
