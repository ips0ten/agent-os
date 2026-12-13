import unittest

import numpy as np

from calibration import FEATURES, Model, choose, features, fit
from compare import grouped_folds, metrics, paired_changes, validate, window


class CalibrationTest(unittest.TestCase):
    def test_features_do_not_encode_evidence_identity_or_exact_terms(self):
        def case(identity, noun, verb):
            row = dict(id=identity, claim={'en': f'{verb} {noun}'},
                       conditions={'en': ['under 2.1']}, limits={'en': []})
            return features(f'{verb} {noun}; under 2.1?', 'en', [1], [1], {1: row}, {1: 0.5}, {1: 1}, {1: 1})

        np.testing.assert_array_equal(case('first', 'widget', 'use'), case('second', 'service', 'check'))

    def test_mismatched_numeric_qualifier_lowers_agreement(self):
        rows = {1: dict(claim={'ar': 'اختر الوضع'}, limits={'ar': ['القيمة ٢٫١']}, conditions={'ar': []})}
        vals = [features(f'اختر الوضع للقيمة {number}؟', 'ar', [1], [1], rows, {}, {}, {})
                for number in ('2.1', '2.2')]
        self.assertEqual([v[0, FEATURES.index('numeric_agreement')] for v in vals], [1., 0.])

    def test_regularized_fit_can_accept_and_reject_after_round_trip(self):
        x = np.zeros((12, len(FEATURES)))
        x[6:, 0] = 1
        model = Model.load(fit(x, np.array([0] * 6 + [1] * 6)).json())
        self.assertEqual(choose(['low', 'high'], model.predict(x[[0, -1]]), 0.5), ['high'])
        self.assertEqual(choose(['a', 'b'], [0.5, 0.49], 0.5), ['a'])

    def test_window_preserves_control_candidates_below_rank_four(self):
        state = dict(ranked=[1, 2, 3, 4, 5, 6, 7, 8], grounded=[3, 7, 8])
        self.assertEqual(window(state), [1, 2, 3, 4, 7])

    def test_folds_never_split_shared_source_or_multi_evidence_questions(self):
        seed = {s: dict(uri=f'https://test.invalid/{s}', domain='x', entity=s) for s in 'abcdefghijk'}
        seed['b']['uri'] = seed['a']['uri'] + '#part'
        seed['d']['target'] = seed['c']['entity']
        rows = [dict(expected=[s], pool=[]) for s in seed] + [dict(expected=['b', 'c'], pool=[]),
                                                              dict(expected=[], pool=['a'])]
        folds, _ = grouped_folds(rows, seed)
        self.assertEqual(len(set(folds)), 5)
        self.assertEqual(len({folds[i] for i in (0, 1, 2, 3, 11, 12)}), 1)

    def test_precision_gain_does_not_hide_recall_and_completeness_loss(self):
        rows = [dict(id='p', expected=['a', 'b'], control=['a', 'b'], calibrated=['b']),
                dict(id='n', expected=[], control=['c'], calibrated=[])]
        before, after = (metrics(rows, arm) for arm in ('control', 'calibrated'))
        self.assertGreater(after['precision'], before['precision'])
        self.assertEqual((after['recall'], after['complete'], after['negative_accepted']), (0.5, 0, 0))
        self.assertEqual(paired_changes(rows)[0]['lost'], ['a'])

    def test_normalized_duplicates_are_rejected(self):
        with self.assertRaises(ValueError):
            validate([dict(id='x', query='  Ｈello ', language='en', expected_ids=[])], 1, {}, {'hello'})


if __name__ == '__main__':
    unittest.main()
