import unittest
from check_onboarding_plan import validate_onboarding_plan


class OnboardingPlanTests(unittest.TestCase):
    def test_valid_plan_passes(self):
        ok, errs = validate_onboarding_plan({
            "onboarding_stages": ["activation", "first_value_ttv", "weekly_review"],
            "sla": {"business_hours_calendar": "Sun-Thu 09:00-17:00"},
            "messages": [{"id": "welcome", "status": "DRAFT", "auto_send": False}],
            "pii_stripped_from_reports": True,
        })
        self.assertTrue(ok, errs)

    def test_rejects_auto_send_and_raw_pii(self):
        ok, errs = validate_onboarding_plan({
            "onboarding_stages": ["only_one"],
            "sla": {},
            "messages": [{"id": "m1", "status": "LIVE", "auto_send": True}],
            "pii_stripped_from_reports": False,
        })
        self.assertFalse(ok)
        self.assertEqual(len(errs), 5)


if __name__ == "__main__":
    unittest.main()
