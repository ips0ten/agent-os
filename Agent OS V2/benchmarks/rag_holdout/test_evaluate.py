import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from evaluate import evaluate


class Holdout(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.q = [dict(id=i, query=f'fixture {i}', language=lang)
                  for i, lang in [('a', 'en'), ('b', 'ar'), ('c', 'en')]]
        self.l = [dict(id=i, type=k, expected_ids=ids, reviewer_id='fixture', judgment_ref='mock/' + i)
                  for i, k, ids in [('a', 'single_step', ['x']), ('b', 'multi_step', ['x', 'y']),
                                    ('c', 'out_of_scope', [])]]
        citation = dict(uri='fixture:1', revision='1', locator='p1')
        self.s = [dict(id=i, evidence=' abc ', **citation) for i in ('x', 'y')]
        packet = dict(evidence_id='x', citation=citation | {'span_hash': hashlib.sha256(b'abc').hexdigest()})
        self.p = [dict(id='c', packets=[packet]), dict(id='a', packets=[packet]),
                  dict(id='b', packets=[packet | {'citation': citation}])]

    def run_score(self):
        paths = []
        for i, rows in enumerate((self.q, self.l, self.p, self.s)):
            path = self.root / f'{i}.jsonl'
            path.write_text(''.join(json.dumps(row) + '\n' for row in rows), encoding='utf-8')
            paths.append(path)
        return evaluate(*paths)

    def test_abstention_tradeoff_and_negative(self):
        before = self.run_score()
        self.assertFalse(before['certified'])
        self.assertEqual((before['total']['correct_packets'], before['total']['wrong_packets']), (1, 2))
        self.assertEqual(before['total']['out_of_scope_acceptance'], 1)
        self.p[2]['packets'] = []
        after = self.run_score()
        for name, a, b in [('packet_precision', 1/3, 1/2), ('answerable_coverage', 1, 1/2),
                           ('abstentions', 0, 1), ('correct_packets', 1, 1)]:
            self.assertEqual((before['total'][name], after['total'][name]), (a, b))
        self.assertEqual(after['by_language']['ar']['abstentions'], 1)
        self.assertEqual(after['by_type']['out_of_scope']['wrong_packets'], 1)
        self.assertIsNone(after['by_language_and_type']['ar']['single_step']['packet_precision'])
        self.assertIsNone(after['by_language']['ar']['out_of_scope_acceptance'])
        self.assertIsNone(after['by_type']['out_of_scope']['answerable_coverage'])

    def test_partial_multi_step_not_complete(self):
        packet = self.p[1]['packets'][0]
        self.p[2]['packets'] = [packet, packet]
        partial = self.run_score()['by_type']['multi_step']
        self.assertEqual((partial['covered'], partial['any_correct'], partial['complete']), (1, 1, 0))
        self.assertEqual((partial['correct_packets'], partial['wrong_packets']), (1, 1))
        self.p[2]['packets'] = [packet, packet | {'evidence_id': 'y'}]
        full = self.run_score()
        self.assertEqual(full['by_type']['multi_step']['complete_evidence_coverage'], 1)
        self.assertIsNone(full['by_type']['out_of_scope']['complete_evidence_coverage'])

    def test_duplicate_ids(self):
        for rows in (self.q, self.l, self.p, self.s):
            rows.append(rows[0])
            with self.assertRaisesRegex(ValueError, 'معرّف مكرر'):
                self.run_score()
            rows.pop()

    def test_same_length_different_ids(self):
        self.p[0]['id'] = 'other'
        with self.assertRaisesRegex(ValueError, 'غير متساوية'):
            self.run_score()

    def test_judgment_required(self):
        self.l[0]['judgment_ref'] = ' '
        with self.assertRaisesRegex(ValueError, 'غير موثق'):
            self.run_score()

    def test_leaked_label_rejected(self):
        self.q[0]['expected_ids'] = ['x']
        with self.assertRaisesRegex(ValueError, 'حقول غير مطابقة'):
            self.run_score()

    def test_duplicate_question(self):
        self.q[0]['query'] = self.q[1]['query'].upper()
        with self.assertRaisesRegex(ValueError, 'مكرر أو تاريخي'):
            self.run_score()


if __name__ == '__main__':
    unittest.main()
