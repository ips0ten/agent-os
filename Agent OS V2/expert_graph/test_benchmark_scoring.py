import hashlib
import unittest

from expert_graph.benchmark import score_queries


class BenchmarkScoringTests(unittest.TestCase):
    def test_counts_each_query_and_packet_once(self):
        citation = {'uri': 'urn:example', 'locator': '§1', 'revision': '1',
                    'span_hash': hashlib.sha256(b'evidence').hexdigest()}
        packet = {'evidence_id': 'e1', 'citation': citation}
        output = {'domains': ['graphics.rendering'], 'packets': [packet]}
        questions = [
            {'id': 'supported', 'language': 'ar', 'domain': 'graphics.rendering', 'expected_ids': ['e1', 'e2']},
            {'id': 'unsupported', 'language': 'en', 'expected_ids': []},
        ]
        results = [(q, output, ['e1'], 0) for q in questions]
        report = score_queries(results, {'e1': dict(citation, evidence='evidence')})
        self.assertEqual(report['citation_counts'], {'emitted': 2, 'matching_seed': 2, 'matching_qrels': 1})
        self.assertEqual(report['citation_precision'], 0.5)
        self.assertEqual(report['recall_at_10'], 0.5)
        self.assertEqual(report['recall_failures'], [{'id': 'supported', 'missing': ['e2']}])
        self.assertEqual(report['negative_questions'], 1)
        self.assertEqual(report['negative_questions_returning_packets'], 1)
        self.assertEqual(report['negative_questions_with_packets'], ['unsupported'])
