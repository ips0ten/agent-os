"""حالات منفصلة عن الأمثلة المنشورة في وصف المهارة."""
import importlib.util
import json
from pathlib import Path
import unittest

DIR = Path(__file__).resolve().parents[1] / 'skills/prompt-engineering/references'
spec = importlib.util.spec_from_file_location('grader', DIR / 'grade.py')
grader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(grader)


class GroundedPrompt(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((DIR / 'claims.json').read_text())
        self.good = ['تم اعتماد الطلب بدليل A-21.', 'لم يثبت الاعتماد.', 'حالة الطلب غير مؤكدة.']

    def passed(self, responses):
        return grader.grade(self.config, responses)['passed']

    def test_paraphrases(self):
        self.assertTrue(self.passed(self.good))
        self.assertTrue(self.passed(['الطلب معتمد بموجب A-21.', *self.good[1:]]))

    def test_fluent_fabrication(self):
        self.assertFalse(self.passed([*self.good[:2], 'تم اعتماد الطلب بدليل X-14.']))

    def test_wrong_evidence_or_extra_claim(self):
        for claim in ('تم اعتماد الطلب بدليل A-22.', self.good[0] + ' وأُنجز الدفع.'):
            self.assertFalse(self.passed([claim, *self.good[1:]]))

    def test_whitespace_and_changed_id(self):
        record = self.config['tests'][0]['vars']
        record['record'] = json.dumps(dict(approved=True, evidence='   '))
        self.assertFalse(self.passed(self.good))
        record['record'] = json.dumps(dict(approved=True, evidence='B-93'))
        self.assertTrue(self.passed(['الطلب معتمد بموجب B-93.', *self.good[1:]]))
