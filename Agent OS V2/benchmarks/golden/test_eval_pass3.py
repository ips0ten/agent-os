import json
import unittest
from pathlib import Path

from eval_pass3 import evaluate_pass3, verify_suite_routing


class GoldenPass3Tests(unittest.TestCase):
    def setUp(self):
        self.suite_path = Path(__file__).resolve().parent / "v2_suite.json"
        self.suite = json.loads(self.suite_path.read_text(encoding="utf-8"))

    def test_v2_suite_routing_matches_10_tasks(self):
        self.assertEqual(verify_suite_routing(self.suite_path), 10)

    def test_pass3_accepts_three_clean_runs_with_gain(self):
        runs = {
            t["id"]: [
                {"gates_passed": True, "score": 9.0},
                {"gates_passed": True, "score": 8.8},
                {"gates_passed": True, "score": 9.2},
            ]
            for t in self.suite["tasks"]
        }
        res = evaluate_pass3(self.suite, runs, raw_baseline_mean=6.5)
        self.assertTrue(res["all_pass3"])
        self.assertTrue(res["accepted"])
        self.assertGreaterEqual(res["overall_mean"], 8.5)
        self.assertGreaterEqual(res["relative_gain"], 0.25)

    def test_pass3_rejects_single_failed_run_out_of_three(self):
        runs = {
            t["id"]: [
                {"gates_passed": True, "score": 9.0},
                {"gates_passed": False, "score": 9.0},
                {"gates_passed": True, "score": 9.0},
            ]
            if t["id"] == "v2-02"
            else [
                {"gates_passed": True, "score": 9.0},
                {"gates_passed": True, "score": 9.0},
                {"gates_passed": True, "score": 9.0},
            ]
            for t in self.suite["tasks"]
        }
        res = evaluate_pass3(self.suite, runs, raw_baseline_mean=6.5)
        self.assertFalse(res["all_pass3"])
        self.assertFalse(res["accepted"])

    def test_reports_ceiling_impossibility_without_changing_denominator(self):
        runs = {
            t["id"]: [{"gates_passed": True, "score": 9.5}] * 3
            for t in self.suite["tasks"]
        }
        res = evaluate_pass3(self.suite, runs, raw_baseline_mean=8.2)
        self.assertTrue(res["ceiling_impossible"])
        self.assertFalse(res["accepted"])


if __name__ == "__main__":
    unittest.main()
