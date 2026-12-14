import hashlib,json,unittest
from blind import cases,HERE
from score import summarize

class FrozenStudy(unittest.TestCase):
    def test_design_and_replay(self):
        data=list(cases())
        self.assertEqual(len({q['query'] for q,r in data}),150)
        self.assertEqual(hashlib.sha256((HERE/'questions.jsonl').read_bytes()).hexdigest(),'6c54aa2496217413dc77fe775cdf9842f3dc98b76bb59ae15109275762f66b02')
        for lang in ('ar','en'):
            self.assertEqual(sum(q['lang']==lang for q,r in data),75)
            self.assertEqual(sum(q['lang']==lang and q['domain'] is None for q,r in data),15)
        self.assertEqual(summarize(),json.loads((HERE/'results.json').read_text()))
