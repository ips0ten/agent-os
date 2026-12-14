"""اختبارات القبول والرفض الحتمية لمهارة api-and-integration-testing دون شبكة."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_api_evidence import SAMPLE, validate_evidence


class TestApiIntegrationEvidence(unittest.TestCase):
    def setUp(self):
        self.base = json.loads(SAMPLE.read_text(encoding="utf-8"))

    def test_accepts_valid_synthetic_evidence(self):
        self.assertEqual(validate_evidence(self.base), [])

    def test_rejects_live_production_target_and_unsanitized_secrets(self):
        bad = deepcopy(self.base)
        bad["live_production_target"] = True
        bad["secrets_sanitized"] = False
        bad["interactions"][0]["request"]["headers"]["Authorization"] = "Bearer live_token_1234567890abcdef"
        errs = validate_evidence(bad)
        self.assertTrue(any("live_production_target" in e for e in errs))
        self.assertTrue(any("secrets_sanitized" in e for e in errs))
        self.assertTrue(any("سرّ" in e for e in errs))

    def test_rejects_missing_failure_and_timeout_coverage(self):
        bad = deepcopy(self.base)
        bad["interactions"] = [bad["interactions"][0]]
        errs = validate_evidence(bad)
        self.assertTrue(any("4xx" in e for e in errs))
        self.assertTrue(any("5xx" in e or "timeout" in e for e in errs))

    def test_rejects_non_idempotent_retry_on_mutation(self):
        bad = deepcopy(self.base)
        bad["interactions"][0]["idempotency_key_required"] = False
        bad["interactions"][0]["duplicate_replay_safe"] = False
        errs = validate_evidence(bad)
        self.assertTrue(any("idempotency_key" in e for e in errs))

    def test_rejects_stubbing_before_validation_and_brittle_matching(self):
        bad = deepcopy(self.base)
        bad["provider_verification"]["stubbed_below_validation"] = False
        bad["interactions"][0]["dynamic_fields_exact_match"] = True
        errs = validate_evidence(bad)
        self.assertTrue(any("جسم الطلب" in e for e in errs))
        self.assertTrue(any("حرفية" in e for e in errs))

    def test_rejects_missing_can_i_deploy_and_provider_state(self):
        bad = deepcopy(self.base)
        bad["can_i_deploy"]["compatible"] = False
        bad["interactions"][1]["provider_state"] = ""
        errs = validate_evidence(bad)
        self.assertTrue(any("can_i_deploy" in e for e in errs))
        self.assertTrue(any("provider_state" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
