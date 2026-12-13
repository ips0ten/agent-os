import unittest
from check_session_bundle import validate_session_bundle


class SessionBundleTests(unittest.TestCase):
    def test_valid_compacted_bundle_passes(self):
        bundle = {
            "summary_text": "فشل 3 اختبارات؛ المرجع src/auth/token.py#L42-L58 عند v2.4.1",
            "required_anchors": ["v2.4.1", "src/auth/token.py#L42-L58"],
            "retrieval_pointers": ["logs/test-run-400.json#L12-L40"],
            "included_files": ["src/auth/token.py"],
            "confirmed": ["تثبيت v2.4.1"],
            "unverified": ["اختبار التكامل على CI"],
        }
        ok, errs = validate_session_bundle(bundle, original_len=1000)
        self.assertTrue(ok, errs)

    def test_rejects_env_and_lost_anchor(self):
        bundle = {
            "summary_text": "ملخص طويل نسبياً",
            "required_anchors": ["v2.4.1"],
            "retrieval_pointers": [],
            "included_files": [".env"],
        }
        ok, errs = validate_session_bundle(bundle, original_len=20)
        self.assertFalse(ok)
        self.assertEqual(len(errs), 5)


if __name__ == "__main__":
    unittest.main()
