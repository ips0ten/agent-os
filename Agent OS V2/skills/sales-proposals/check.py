"""شاهد محلي لعرض بثلاث مراحل وأسعار اصطناعية."""
import unittest

OPTIONS = {'تهيئة': 1800, 'إطلاق': 3000, 'إطلاق وتدريب': 4200}
STAGES = (
    ('تصميم', 600, 'قبول التصميم', 'اعتماد ثلاث شاشات من قائمة النطاق'),
    ('بناء', 1500, 'قبول البناء', 'نجاح رحلة التسجيل المحلية دون أخطاء'),
    ('تسليم', 900, 'قبول التسليم', 'مطابقة ملف التسليم لقائمة الأصول'),
)
CHANGE_GATE = 'اعتماد أثر التغيير في السعر والموعد قبل التنفيذ'


def validate(price, stages, change_gate):
    if len(stages) != 3 or any(not name or amount <= 0 or not trigger or not witness for name, amount, trigger, witness in stages):
        raise ValueError('مرحلة بلا دفعة أو حدث قبول أو شاهد')
    if sum(stage[1] for stage in stages) != price:
        raise ValueError('مجموع الدفعات لا يطابق السعر')
    if not change_gate:
        raise ValueError('لا توجد بوابة لتغييرات النطاق')


class ProposalTests(unittest.TestCase):
    def test_proposal(self):
        validate(OPTIONS['إطلاق'], STAGES, CHANGE_GATE)

    def test_wrong_total(self):
        with self.assertRaisesRegex(ValueError, 'مجموع الدفعات'):
            validate(OPTIONS['تهيئة'], STAGES, CHANGE_GATE)

    def test_missing_acceptance(self):
        with self.assertRaisesRegex(ValueError, 'شاهد'):
            validate(OPTIONS['إطلاق'], STAGES[:2] + (('تسليم', 900, 'موعد التسليم', ''),), CHANGE_GATE)

    def test_missing_change_gate(self):
        with self.assertRaisesRegex(ValueError, 'النطاق'):
            validate(OPTIONS['إطلاق'], STAGES, '')


if __name__ == '__main__':
    unittest.main()
