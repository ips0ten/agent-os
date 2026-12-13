import json
from pathlib import Path
import tempfile
import unittest

from collect_predictions import collect, questions


class CollectionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.rows = [{'id': '1', 'language': 'ar', 'query': 'مثال'},
                     {'id': '2', 'language': 'en', 'query': 'example'}]
        self.options = dict(mode='deep', top_k=2, max_context_tokens=900)

    def test_all_packets_and_abstentions_preserved(self):
        packets = [{'evidence_id': 'abc'}, {'evidence_id': 'def'}]
        def search(args, diagnostic_k):
            self.assertEqual(set(args), {'language', 'query', *self.options})
            self.assertEqual(diagnostic_k, 10)
            return {'packets': packets if args['language'] == 'ar' else []}, []
        dest = self.root/'out'
        collect(self.rows, search, self.options, dest)
        self.assertEqual([json.loads(x)['packets'] for x in (dest/'P.jsonl').read_text().splitlines()], [packets, []])
        with self.assertRaises(FileExistsError):
            collect(self.rows, search, self.options, dest)

    def test_transport_failure_no_predictions(self):
        def search(args, diagnostic_k):
            if args['language'] == 'en':
                raise OSError('انقطاع اصطناعي')
            return {'packets': []}, []
        dest = self.root/'out'
        with self.assertRaises(OSError):
            collect(self.rows, search, self.options, dest)
        self.assertTrue((dest/'responses.jsonl').is_file())
        self.assertFalse((dest/'P.jsonl').exists())

    def test_question_input(self):
        path = self.root/'Q.jsonl'
        for rows in ([self.rows[0], self.rows[0]], [dict(self.rows[0], expected_ids=[])], []):
            path.write_text('\n'.join(map(json.dumps, rows)))
            with self.assertRaises(ValueError):
                questions(path)
        path.write_text('\n'.join(map(json.dumps,self.rows)))
        self.assertEqual(questions(path), self.rows)


if __name__ == '__main__':
    unittest.main()
