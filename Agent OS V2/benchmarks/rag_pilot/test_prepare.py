import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from prepare import anchored, documents, judged_batch
from expert_graph.gate import input_sha256
from expert_graph.test_ingest import fixture, judgment


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.record = fixture() | {'id':'pilot-gfx-test', 'locator':'Test section L2-L2'}
        self.doc = ({k:self.record[k] for k in ('domain','revision','uri')},
                    ['heading\n', self.record['evidence']+'\n'])
        self.item = dict(source_id='gfx-transform', line_start=2, line_end=2, record=self.record)
        self.review = dict(id=self.record['id'], input_sha256=input_sha256(self.record),
                           reviewer_id='fixture-independent', judgment_ref='fixture/1',
                           assessment=judgment(self.record['evidence']))

    def test_exact_anchor_and_review_are_required(self):
        record = anchored(self.item, self.doc)
        eligible, evaluations, rejected = judged_batch({record['id']:record}, [self.review])
        self.assertEqual(list(eligible), [record['id']])
        self.assertEqual(list(evaluations), [input_sha256(record)])
        self.assertFalse(rejected)

    def test_subset_or_unconfirmed_review_cannot_stage_batch(self):
        records = {self.record['id']:self.record}
        for reviews in ([], [self.review | {'input_sha256':'0'*64}], [self.review | {'assessment':None}]):
            with self.subTest(reviews=reviews), self.assertRaises(ValueError):
                judged_batch(records, reviews)

    def test_wrong_excerpt_range_domain_and_boolean_fail(self):
        for item in (self.item | {'line_start':1, 'line_end':1}, self.item | {'line_start':True},
                     self.item | {'record':self.record | {'evidence':'A different passage with enough words.'}},
                     self.item | {'record':self.record | {'revision':'not-the-source'}}):
            with self.subTest(item=item), self.assertRaises(ValueError):
                anchored(item, self.doc)

    def test_doc_sha_tamper_fails(self):
        from prepare import SOURCES
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            sha = 'a'*40
            manifest = []
            for key,domain,repo,path in SOURCES:
                file = key + Path(path).suffix
                (root/file).write_bytes(b'excerpt\n')
                manifest.append(dict(id=key, domain=domain, repository=repo, revision=sha, path=path,
                                     bytes=8, file=file, uri=f'https://github.com/{repo}/blob/{sha}/{path}',
                                     sha256=hashlib.sha256(b'excerpt\n').hexdigest()))
            (root/'manifest.json').write_text(json.dumps(manifest))
            self.assertEqual(len(documents(root)), 12)
            (root/manifest[7]['file']).write_bytes(b'changed\n')
            with self.assertRaisesRegex(ValueError, 'تغير ملف'):
                documents(root)


if __name__ == '__main__':
    unittest.main()
