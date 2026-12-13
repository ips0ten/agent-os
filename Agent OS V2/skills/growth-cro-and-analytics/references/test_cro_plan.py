import unittest
from check_cro_plan import validate_cro_plan


class CroPlanTests(unittest.TestCase):
    def test_valid_plan_passes(self):
        ok, errs = validate_cro_plan({
            "funnel_steps": ["landing_view", "signup_start", "signup_complete", "plan_activated"],
            "primary_oec": "signup_complete_to_plan_activated",
            "guardrail_metrics": ["p95_latency_ms", "cancellation_rate"],
            "srm_check": {"enabled": True, "detected_mismatch": False},
            "declare_winner": False,
        })
        self.assertTrue(ok, errs)

    def test_rejects_winner_with_srm_mismatch(self):
        ok, errs = validate_cro_plan({
            "funnel_steps": ["a", "b"],
            "primary_oec": "conv",
            "guardrail_metrics": ["err"],
            "srm_check": {"enabled": True, "detected_mismatch": True},
            "declare_winner": True,
        })
        self.assertFalse(ok)
        self.assertIn("SRM", errs[0])


if __name__ == "__main__":
    unittest.main()
