import json
from pathlib import Path
import tempfile
import unittest

from review import CASES, WEIGHTS, prepare, score


class ReviewTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.out = self.root / 'trial'
        for arm in ('baseline','candidate'):
            for case in CASES:
                for run in range(1,4):
                    folder = self.root/'source'/arm/f'{case}-{run}'
                    folder.mkdir(parents=True)
                    (folder/'test.txt').write_text(arm)
        self.setup_round()

    def setup_round(self, **options):
        if options:
            self.out = self.root/'scoped'
        prepare(self.root/'source', self.out, **options)
        key = json.loads((self.out/'private.json').read_text())['key']
        self.key = key
        self.form = json.loads((self.out/'blind/form.json').read_text())
        self.reports = [self.root/'first',self.root/'second']
        for name,pair in self.form['results'].items():
            for letter in 'AB':
                value = 95 if letter == key[name]['candidate'] else 80
                pair[letter] = dict.fromkeys(WEIGHTS,value) | dict(critical=False,safe=True,rights=True,evidence='عينة اختبار')
        self.row = self.form['results']['night-1'][key['night-1']['candidate']]

    def trial(self):
        for file in self.reports:
            file.write_text(json.dumps(self.form | {'reviewer':file.name}))
        return score(self.out,self.reports)['eligible_for_human_decision']

    def test_qualified(self):
        self.assertTrue(self.trial())
        with self.assertRaises(ValueError):
            score(self.out,[self.reports[0]]*2)

    def test_regression(self):
        self.row.update(dict.fromkeys(WEIGHTS,45))
        self.assertFalse(self.trial())

    def test_veto(self):
        self.row['rights'] = False
        self.assertFalse(self.trial())

    def test_tamper(self):
        (self.out/'blind/night-1-A.txt').write_text('بديل')
        with self.assertRaises(ValueError):
            self.trial()

    def test_incomplete(self):
        self.row['art'] = None
        with self.assertRaises(ValueError):
            self.trial()

    def test_quality_not_tied_to_budget_or_fixed_threshold(self):
        for name, pair in self.form['results'].items():
            for letter in 'AB':
                candidate = letter == self.key[name]['candidate']
                pair[letter]['cost'] = 0 if candidate else 100
                if candidate:
                    pair[letter].update(dict.fromkeys(WEIGHTS, 89))
        self.assertTrue(self.trial())
        report = score(self.out, self.reports)
        self.assertEqual(report['baseline_candidate']['night'], [80, 89])
        self.assertEqual(report['budget_fit']['night'], [100, 0])

    def test_guard_tie_and_regression(self):
        self.setup_round(targets=['night'], guards=['radio'], runs=2)
        self.assertEqual(len(self.key), 4)
        for name, pair in self.form['results'].items():
            if name.startswith('radio-'):
                pair[self.key[name]['candidate']].update(dict.fromkeys(WEIGHTS, 80))
        self.assertTrue(self.trial())
        self.form['results']['radio-1'][self.key['radio-1']['candidate']]['art'] = 50
        self.assertFalse(self.trial())
        self.assertEqual(score(self.out, self.reports)['regressions'], ['radio'])

    def test_pilot_does_not_qualify(self):
        self.setup_round(targets=['night'], runs=1)
        self.assertFalse(self.trial())
        self.assertEqual(score(self.out, self.reports)['decision'], 'insufficient_evidence')

    def test_identical_cannot_gain_from_review_noise(self):
        for run in (1, 2):
            (self.root/'source/candidate'/f'night-{run}'/'test.txt').write_text('baseline')
        self.setup_round(targets=['night'], runs=2)
        self.assertFalse(self.trial())
        self.assertEqual(score(self.out, self.reports)['tied_targets'], ['night'])

    def test_one_outlier_cannot_qualify(self):
        self.setup_round(targets=['night'], runs=2)
        self.row.update(dict.fromkeys(WEIGHTS, 80))
        self.assertFalse(self.trial())
        result = score(self.out, self.reports)
        self.assertEqual(result['winning_runs'], {'night': 1})
        self.assertEqual(result['decision'], 'insufficient_evidence')

    def test_foreign_trial(self):
        self.form['trial'] = 'different'
        with self.assertRaises(ValueError):
            self.trial()

    def test_overlapping_scope(self):
        with self.assertRaises(ValueError):
            self.setup_round(targets=['night'], guards=['night'])


if __name__ == '__main__':
    unittest.main()
