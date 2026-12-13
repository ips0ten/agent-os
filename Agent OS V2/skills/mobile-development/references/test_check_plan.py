"""Acceptance tests for the local release-plan checker; negative fixtures must fail."""

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from check_plan import check  # noqa: E402

SAMPLE = json.loads((HERE / "release_plan.json").read_text(encoding="utf-8"))


class PlanAcceptance(unittest.TestCase):
    def test_sample_plan_passes(self):
        self.assertEqual(check(copy.deepcopy(SAMPLE)), "field-visits-app-1.4")

    def test_silent_conflict_policy_fails(self):
        bad = copy.deepcopy(SAMPLE)
        bad["features"][0]["conflict_policy"] = "server_wins_silently"
        with self.assertRaisesRegex(ValueError, "silent overwrite"):
            check(bad)

    def test_store_upload_flag_fails(self):
        bad = copy.deepcopy(SAMPLE)
        bad["store_upload"] = True
        with self.assertRaisesRegex(ValueError, "store_upload"):
            check(bad)

    def test_uploaded_artifact_fails(self):
        bad = copy.deepcopy(SAMPLE)
        bad["artifacts"]["android_aab"]["uploaded"] = True
        with self.assertRaisesRegex(ValueError, "uploaded"):
            check(bad)

    def test_device_without_rtl_check_fails(self):
        bad = copy.deepcopy(SAMPLE)
        bad["device_matrix"][0]["rtl_ar"] = "fail"
        with self.assertRaisesRegex(ValueError, "RTL/LTR"):
            check(bad)

    def test_feature_without_offline_policy_fails(self):
        bad = copy.deepcopy(SAMPLE)
        del bad["features"][1]["offline_policy"]
        with self.assertRaisesRegex(ValueError, "offline_policy"):
            check(bad)


if __name__ == "__main__":
    unittest.main()
