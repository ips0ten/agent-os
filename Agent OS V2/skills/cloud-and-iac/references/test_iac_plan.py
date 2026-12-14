"""اختبارات القبول والرفض الحتمية لمهارة cloud-and-iac دون شبكة."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_iac_plan import SAMPLE, validate_plan


class TestCloudIacPlan(unittest.TestCase):
    def setUp(self):
        self.base = json.loads(SAMPLE.read_text(encoding="utf-8"))

    def test_accepts_valid_synthetic_plan(self):
        self.assertEqual(validate_plan(self.base), [])

    def test_rejects_unencrypted_state_and_missing_fallback(self):
        bad = deepcopy(self.base)
        bad["state_encryption"]["enabled"] = False
        bad["state_encryption"]["fallback_policy"] = ""
        errs = validate_plan(bad)
        self.assertTrue(any("state_encryption" in e for e in errs))
        self.assertTrue(any("fallback" in e for e in errs))

    def test_rejects_shared_state_key_and_unlocked_backend(self):
        bad = deepcopy(self.base)
        bad["state_backend"]["locking_enabled"] = False
        bad["state_backend"]["other_env_keys"]["prod"] = bad["state_backend"]["key"]
        errs = validate_plan(bad)
        self.assertTrue(any("locking_enabled" in e for e in errs))
        self.assertTrue(any("prod" in e for e in errs))

    def test_rejects_wildcard_iam_and_unpinned_provider(self):
        bad = deepcopy(self.base)
        bad["iam_policies"].append({"role": "admin", "actions": ["*"], "resources": ["*"]})
        bad["providers"][0]["version_constraint"] = "*"
        errs = validate_plan(bad)
        self.assertTrue(any("IAM" in e for e in errs))
        self.assertTrue(any("مزود غير مثبّت" in e for e in errs))

    def test_rejects_create_before_destroy_static_name_and_missing_rollback(self):
        bad = deepcopy(self.base)
        bad["resources"][2]["static_name"] = True
        bad["rollback_plan"]["restore_steps"] = []
        errs = validate_plan(bad)
        self.assertTrue(any("create_before_destroy" in e for e in errs))
        self.assertTrue(any("restore_steps" in e for e in errs))

    def test_rejects_unguarded_stateful_replace(self):
        bad = deepcopy(self.base)
        bad["approval_required"] = False
        bad["resources"][1]["action"] = "replace"
        errs = validate_plan(bad)
        self.assertTrue(any("موافقة" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
