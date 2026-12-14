import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
import collections,json,re,unittest
from expert_corpus import CORPUS,DOM,OWNERS,reject
from expert_index import load,content

class ExpertV3(unittest.TestCase):
    def test_manifest(self):
        key,rows=load()
        meta=json.loads((CORPUS/'expert-v3.json').read_text())
        self.assertEqual(collections.Counter(x['domain'] for x in rows),meta['domains'])
        self.assertLessEqual(max(meta['domains'].values()),48)
        for owner in OWNERS:
            self.assertEqual({x['source_type'] for x in rows if x['domain']==DOM[owner]},{'local','upstream'})
        for r in rows:
            self.assertNotRegex(json.dumps(r),r'(?i)rfc[ -]?9110|ardge-hf')
            self.assertTrue(content(r).startswith(r['domain']+' | '))
            self.assertEqual(content(r).split('\n',1)[1],r['quote'])

    def test_normative_words_not_a_signal(self):
        self.assertIsNotNone(reject('This specification MUST NOT be replaced by any other document under the provisions of this document.','https://example.org'))
        self.assertIsNotNone(reject('When you review the new configuration, check all inputs before you start a permitted operation.','https://example.org/rfc9110.txt'))
