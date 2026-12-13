import unittest
from check_perf_report import validate_perf_report


class PerfReportTests(unittest.TestCase):
    def test_valid_report_passes(self):
        ok, errs = validate_perf_report({
            "target": "checkout-api",
            "k6_thresholds": {"http_req_duration": ["p(95)<300"]},
            "otel_trace_id_propagation": True,
            "pii_redacted": True,
            "metrics": {"p95_ms": 182.5},
        })
        self.assertTrue(ok, errs)

    def test_rejects_missing_thresholds_and_pii(self):
        ok, errs = validate_perf_report({
            "target": "checkout-api",
            "k6_thresholds": {},
            "otel_trace_id_propagation": False,
            "pii_redacted": False,
            "metrics": {},
        })
        self.assertFalse(ok)
        self.assertEqual(len(errs), 4)


if __name__ == "__main__":
    unittest.main()
