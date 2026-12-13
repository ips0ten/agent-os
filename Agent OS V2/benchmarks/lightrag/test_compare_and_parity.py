import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "rag/lightrag_adapter"))
sys.path.insert(0, str(ROOT / "benchmarks/lightrag"))

from compare import evaluate_stage_b


class LightRagCompareAndParityTests(unittest.TestCase):
    def test_stage_b_accepts_passing_metrics(self):
        res = evaluate_stage_b({
            "question_count": 150,
            "citation_accuracy": 0.96,
            "recall_at_10": 0.88,
            "domain_accuracy": 0.97,
            "general_leakage": 0.01,
            "fast_p95_ms": 110.0,
            "deep_p95_ms": 220.0,
            "coverage_regressed": False,
        })
        self.assertTrue(res["accepted"], res["failures"])

    def test_stage_b_rejects_coverage_regression_and_latency(self):
        res = evaluate_stage_b({
            "question_count": 150,
            "citation_accuracy": 0.97,
            "recall_at_10": 0.90,
            "domain_accuracy": 0.98,
            "general_leakage": 0.0,
            "fast_p95_ms": 180.0,
            "deep_p95_ms": 250.0,
            "coverage_regressed": True,
        })
        self.assertFalse(res["accepted"])
        self.assertEqual(len(res["failures"]), 2)

    def test_cli_and_mcp_wrapper_parity(self):
        try:
            import jsonschema  # noqa: F401
        except ImportError:
            self.skipTest("jsonschema not installed in system python")
        from rag_query import execute_query
        from mcp_server import call_query_tool

        req = {"query": "KHR_materials_clearcoat", "mode": "deep", "domain_hint": "graphics.rendering", "language": "en"}
        self.assertEqual(execute_query(req), call_query_tool(req))


if __name__ == "__main__":
    unittest.main()
