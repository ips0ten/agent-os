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
        prepare(self.root/'source',self.out)
        key = json.loads((self.out/'private.json').read_text())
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

    def test_threshold(self):
        for pair in self.form['results'].values():
            for letter in 'AB':
                if pair[letter]['art'] == 95:
                    pair[letter].update(dict.fromkeys(WEIGHTS,89))
        self.assertFalse(self.trial())


if __name__ == '__main__':
    unittest.main()
