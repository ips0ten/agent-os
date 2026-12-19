import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'skills/contract-review'
spec = importlib.util.spec_from_file_location('contract_gate', ROOT / 'check.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class ContractMemo(unittest.TestCase):
    def setUp(self):
        self.memo = json.loads((ROOT / 'memo.json').read_text())

    def test_reordered(self):
        self.memo['evidence'].reverse()
        gate.reference_case(self.memo)

    def test_complete_but_wrong(self):
        a, b = self.memo['evidence']
        for field in ('quote', 'days', 'id'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                gate.reference_case({**self.memo, 'evidence': [{**a, field: b[field]}, b]})
        for field, value in [('decision', 'اعتماد الملحق'), ('finding', 'مهلتان متطابقتان'),
                             ('refer', 'تأكيد نطاق التطبيق'), ('impact', 'لا اختلاف زمني ظاهر')]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                gate.reference_case({**self.memo, field: value})

    def test_unseen_wording_and_trigger(self):
        # صياغة وأرقام ومواضع خارج مثال المهارة، مع تغيير الحدث وحده.
        for event in ('رصد العطل', 'إغلاق البلاغ'):
            clauses = {'أ': 'يبلغ المورد المشتري خلال 7 أيام من رصد العطل.',
                       'ب': f'أمام المورد لإبلاغ المشتري 14 يومًا من {event}.'}
            facts = {'أ': ('رصد العطل', 7), 'ب': (event, 14)}
            rows = [dict(id=k, quote=clauses[k], event=e, days=d) for k, (e,d) in facts.items()]
            memo = {**self.memo, 'evidence': rows}
            if event != 'رصد العطل':
                with self.assertRaises(ValueError):
                    gate.assess(memo, clauses, facts)
                memo.update(finding='حدثان مختلفان', impact='خلط المواعيد', refer='تحديد بداية كل مهلة')
            gate.assess(memo, clauses, facts)

    def test_same_deadline_in_other_words(self):
        clauses = {'ع': 'يخطر المورد العميل خلال أسبوع من الرصد.',
                   'م': 'للمورد سبعة أيام من الرصد لإخطار العميل.'}
        facts = {key: ('الرصد', 7) for key in clauses}
        rows = [dict(id=k, quote=v, event='الرصد', days=7) for k, v in clauses.items()]
        memo = {**self.memo, 'evidence': rows}
        with self.assertRaises(ValueError):
            gate.assess(memo, clauses, facts)
        memo.update(finding='مهلتان متطابقتان', impact='لا اختلاف زمني ظاهر', refer='تأكيد نطاق التطبيق')
        gate.assess(memo, clauses, facts)
