import unittest
from check_human_writing import validate_human_draft


class HumanWritingTests(unittest.TestCase):
    def test_clean_bilingual_memo_passes(self):
        memo = (
            "قرر فريق البنية تأجيل الإطلاق إلى 2026-12-20 مع توقف متوقع مدته 15 دقيقة.\n"
            "The Infrastructure Team rescheduled the cutover to 2026-12-20 (15 دقيقة downtime window)."
        )
        ok, errs = validate_human_draft(memo, ["2026-12-20", "15 دقيقة", "فريق البنية"])
        self.assertTrue(ok, errs)

    def test_rejects_ai_slop_and_missing_fact(self):
        slop = "في ظل التحولات الرقمية المتسارعة، it's not just an update, it's a testament."
        ok, errs = validate_human_draft(slop, ["2026-12-20"])
        self.assertFalse(ok)
        self.assertGreaterEqual(len(errs), 3)


if __name__ == "__main__":
    unittest.main()
