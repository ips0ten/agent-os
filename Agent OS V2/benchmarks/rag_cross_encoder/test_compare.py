"""تحقق من حد المرشحين ومن أن اختيار العتبة لا يكافئ خسارة التغطية."""
import unittest

from compare import THRESHOLDS, quality, score_candidates, sweep
from encoder import Scores


class ComparisonTests(unittest.TestCase):
    def test_top_four_with_at_most_two_grounded_and_no_metadata(self):
        class FixtureEncoder:
            def score(self, query, passages):
                if query != 'query' or passages != ['claim\ncondition\ncondition 2\nlimit'] * 6:
                    raise ValueError('expected six packet texts without labels or metadata')
                return Scores((0., 3., 0., -1., 0., 2.), (9,) * 6, (False,) * 6, 9, 0., 0.)

        state = dict(query='query', language='ar', ranked=list(range(12)), grounded=[6, 8, 10], rows={})
        for i in state['ranked']:
            state['rows'][i] = dict(id=f'e{i}', claim={'ar': 'claim'},
                                    conditions={'ar': ['condition', 'condition 2']},
                                    limits={'ar': ['limit']}, private_field='must not be sent')
        candidate = score_candidates(state, FixtureEncoder())
        self.assertEqual(candidate.evidence, ('e0', 'e1', 'e2', 'e3', 'e6', 'e8'))
        self.assertEqual(candidate.select(0), [1, 8, 0, 2, 6])
        self.assertEqual(candidate.select(4), [])

    def test_sweep_prefers_coverage_over_perfect_precision_by_abstention(self):
        rows = [
            dict(id='p1', expected=['one', 'two'], control=['one', 'two'],
                 alternatives=[['one', 'two'], ['one']] + [[]] * (len(THRESHOLDS) - 2)),
            dict(id='n1', expected=[], control=['noise'],
                 alternatives=[['noise']] + [[]] * (len(THRESHOLDS) - 1)),
        ]
        trials, threshold = sweep(rows)
        self.assertIsNone(threshold)
        self.assertEqual(trials[1]['metrics']['precision'], 1.)
        self.assertEqual(trials[1]['coverage_losses'], ['p1'])
        self.assertEqual(trials[0]['metrics']['complete'], 1)
        self.assertEqual(quality(rows, 'control')['negative_accepted'], 1)


if __name__ == '__main__':
    unittest.main()
