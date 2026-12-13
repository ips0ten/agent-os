import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import evaluate as ev


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.answers, self.routes = ev.load()
        self.i = next(i for i, a in self.answers.items() if a['kind'] == 'positive')
        self.predictions = {i: {k: a[k] for k in ('deliverable', 'owner', 'tier')} | {'case_id': i}
                            for i, a in self.answers.items()}

    def coverage(self):
        return ev.coverage(self.cases, self.answers, self.routes)

    def counts(self):
        return ev.evaluate(self.predictions, self.answers, self.routes)['counts']

    def test_full_coverage(self):
        self.assertGreaterEqual(self.coverage()['cases'], 60)
        self.assertGreaterEqual(self.coverage()['owners'], 19)

    def test_removed_positive_from_both_files(self):
        del self.answers[self.i], self.cases[self.i]
        with self.assertRaisesRegex(ValueError, 'تغطية إيجابية ناقصة'):
            self.coverage()

    def test_corrupt_near_miss(self):
        a = next(a for a in self.answers.values() if a['kind'] == 'near-miss')
        a['contrast_owner'] = a['owner']
        with self.assertRaisesRegex(ValueError, 'مالك التباس غير صالح'):
            self.coverage()

    def test_removed_near_miss_from_both_files(self):
        i = next(i for i, a in self.answers.items() if a['kind'] == 'near-miss')
        del self.answers[i], self.cases[i]
        with self.assertRaisesRegex(ValueError, 'تغطية التباس ناقصة'):
            self.coverage()

    def test_key_registry_disagreement(self):
        self.answers[self.i]['owner'] = 'other'
        with self.assertRaisesRegex(ValueError, 'مفتاح لا يطابق'):
            self.coverage()

    def test_key_input_disagreement(self):
        self.answers['r-999'] = self.answers.pop(self.i)
        with self.assertRaisesRegex(ValueError, 'معرفات ناقصة'):
            self.coverage()

    def test_duplicate_key(self):
        with self.assertRaisesRegex(ValueError, 'مفتاح مكرر'):
            ev.parse('{"cases":{"r-001":{},"r-001":{}}}')

    def test_duplicate_text(self):
        i, j = list(self.cases)[:2]
        self.cases[j]['text'] = self.cases[i]['text']
        with self.assertRaisesRegex(ValueError, 'نص مكرر'):
            self.coverage()

    def test_perfect(self):
        self.assertEqual(self.counts(), dict(deliverable=0, owner_lookup=0, tier=0))

    def test_wrong_output_consistent_lookup(self):
        p = self.predictions[self.i]
        output = next(d for d, owner in self.routes.items() if owner != p['owner'])
        p.update(deliverable=output, owner=self.routes[output])
        self.assertEqual(self.counts(), dict(deliverable=1, owner_lookup=0, tier=0))

    def test_right_output_wrong_lookup(self):
        p = self.predictions[self.i]
        p['owner'] = next(owner for owner in self.routes.values() if owner != p['owner'])
        self.assertEqual(self.counts(), dict(deliverable=0, owner_lookup=1, tier=0))

    def test_null_and_unknown_outputs(self):
        p = self.predictions[self.i]
        p['deliverable'] = None
        self.assertEqual(self.counts(), dict(deliverable=1, owner_lookup=1, tier=0))
        p['deliverable'] = 'unregistered'
        report = ev.evaluate(self.predictions, self.answers, self.routes)
        self.assertEqual(report['lookup_unavailable'], [self.i])
        self.assertEqual(report['counts'], dict(deliverable=1, owner_lookup=0, tier=0))

    def test_tier_only(self):
        self.predictions[self.i]['tier'] = 'fast'
        self.assertEqual(self.counts(), dict(deliverable=0, owner_lookup=0, tier=1))

    def test_prediction_file_duplicate_missing_extra(self):
        rows = list(self.predictions.values())
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'predictions.jsonl'
            for name, data, error in [('duplicate', rows + rows[:1], 'معرف مكرر'),
                                      ('missing', rows[1:], 'معرفات ناقصة'),
                                      ('extra', rows + [rows[0] | {'case_id': 'r-999'}], 'زائدة')]:
                with self.subTest(name=name):
                    path.write_text('\n'.join(map(json.dumps, data)), encoding='utf8')
                    with self.assertRaisesRegex(ValueError, error):
                        ev.validate_predictions(path, self.cases.keys())

    def test_case_file_redaction_and_duplicate(self):
        row = self.cases[self.i]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'cases.jsonl'
            for data, error in [([row, row], 'معرف مكرر'), ([row | {'language': 'en'}], 'حقول غير مطابقة')]:
                with self.subTest(error=error):
                    path.write_text('\n'.join(map(json.dumps, data)), encoding='utf8')
                    with self.assertRaisesRegex(ValueError, error):
                        ev.rows(path, {'case_id', 'text'})
