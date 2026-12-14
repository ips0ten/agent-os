import hashlib
import json
import unittest
from collections import Counter
from blind import HERE,blind,cases,read
from score import summarize
from pr13.calibrate import DEV_SHA,cutoff
from pr13.adjudicate import pairs

STUDY=HERE/'pr13'


class PairedStudy(unittest.TestCase):
    def test_independent_development_set_and_fixed_cutoff(self):
        path=STUDY/'development.jsonl'
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),DEV_SHA)
        dev=read(path)
        self.assertEqual(Counter((r['lang'],bool(r['span_hash'])) for r in dev),
                         {(lang,p):14 for lang in ('ar','en') for p in (False,True)})
        questions={q['query'].casefold() for q,r in cases()}
        self.assertTrue(questions.isdisjoint(r['query'].casefold() for r in dev))
        trials=json.loads((STUDY/'calibration.json').read_text())
        self.assertEqual([(r['lang'],bool(r['span_hash'])) for r in dev],[(t['lang'],t['positive']) for t in trials])
        policy=json.loads((HERE.parents[1]/'config/v3-cutoff.json').read_text())
        self.assertEqual(policy['development'],DEV_SHA)
        self.assertEqual(policy['cutoff'],cutoff(trials))
        for q,row in cases(STUDY):
            scores=[s for _,s in row['hits']]
            self.assertEqual(scores,sorted(scores,reverse=True))
            self.assertTrue(all(s>policy['cutoff'] and s>=scores[0]-2 for s in scores),q['id'])
            self.assertGreater(row['ms'],0)

    def test_replay_and_identical_pair_labels(self):
        labels=json.loads((STUDY/'judgments.json').read_text())
        self.assertEqual(len(labels),120)
        for q,prior,ordered,fresh in pairs():
            for i,h in enumerate(ordered,1):
                if h in prior:self.assertEqual(i in labels[q['id']],prior[h])
        self.assertEqual(summarize(STUDY),json.loads((STUDY/'results.json').read_text()))
