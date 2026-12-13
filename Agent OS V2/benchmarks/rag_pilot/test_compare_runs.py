import json
from pathlib import Path
import tempfile
import unittest

from compare_runs import compare, sha256


class PilotComparisonTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.questions = self.root/'Q.jsonl'
        self.write(self.questions, [dict(id=k, query=f'Local pilot synthetic case {k}.', language='en') for k in ('1','2','3')])
        self.arms = {}
        for name in ('control','pilot'):
            d = self.root/name
            d.mkdir()
            self.arms[name] = d
            source = {k: dict(id=k, domain='graphics.rendering', locator=f'part {k}', uri='urn:example',
                              evidence=f'local synthetic excerpt {k}', revision='fixture') for k in ('a','b')}
            def label(k, expected):
                return dict(id=k,type='single_step' if expected else 'out_of_scope', expected_ids=expected,
                            reviewer_id='fixture',judgment_ref=f'case/{k}')
            def packet(k):
                p=source[k]
                return dict(evidence_id=k,citation={**{f:p[f] for f in ('uri','locator','revision')},
                                                    'span_hash':sha256(p['evidence'].encode()).hexdigest()})
            is_new = name == 'pilot'
            self.write(d/'S.jsonl', [source['a'], source['b']] if is_new else [source['a']])
            self.write(d/'L.jsonl', [label('1',['a']),label('2',['b'] if is_new else []),label('3',[])])
            packets = [dict(id='1',packets=[packet('a')]),dict(id='2',packets=[packet('b')] if is_new else [packet('a')]),dict(id='3',packets=[])]
            self.write(d/'P.jsonl', packets)
            self.write(d/'responses.jsonl',[dict(id=x['id'],response=dict(domains=['graphics.rendering'],packets=x['packets']),
                                                 ranked_ids=[p['evidence_id'] for p in x['packets']]) for x in packets])

    @staticmethod
    def write(path, rows):
        path.write_text(''.join(json.dumps(row)+'\n' for row in rows),encoding='utf-8')

    def report(self):
        return compare(self.questions,self.arms['control'],self.arms['pilot'])

    def test_new_coverage_is_not_combined_with_common_answerability(self):
        r = self.report()['paired_cohorts']
        self.assertEqual(r['newly_answerable']['control']['accepted_negative'],1)
        self.assertIsNone(r['newly_answerable']['control']['recall_at_10'])
        self.assertEqual(r['newly_answerable']['pilot']['complete'],1)
        self.assertEqual(r['both_answerable']['pilot']['recall_at_10'],1)
        self.assertEqual(r['lost_support']['pilot']['questions'],0)
        self.assertEqual(r['all']['pilot']['questions'],3)

    def test_rejects_prediction_raw_response_drift(self):
        p=self.arms['pilot']/'P.jsonl'
        rows=[json.loads(line) for line in p.read_text().splitlines()]
        rows[1]['packets']=[]
        self.write(p,rows)
        with self.assertRaisesRegex(ValueError,'لا يطابق استجابته'):
            self.report()


if __name__ == '__main__':
    unittest.main()
