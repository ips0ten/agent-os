import hashlib
import unittest

from expert_graph.diagnose_citations import diagnose


class DiagnoseCitationsTests(unittest.TestCase):
    def test_reports_wrong_label_and_bad_provenance_with_question_context(self):
        source = {"uri": "urn:test", "locator": "§1", "revision": "r1",
                  "evidence": "quoted text"}
        source["span_hash"] = hashlib.sha256(source["evidence"].encode()).hexdigest()
        questions = [
            ({"id": "q1", "query": "سؤال؟", "language": "ar", "expected_ids": ["wanted"]},
             {"packets": [{"evidence_id": "other", "citation": source}]}, [], 0),
            ({"id": "q2", "query": "Question?", "language": "en", "expected_ids": ["other"]},
             {"packets": [{"evidence_id": "other", "citation": {**source, "locator": "wrong"}}]}, [], 0),
        ]
        failures, totals = diagnose(questions, {"other": source})
        self.assertEqual((totals["packets"], totals["matching"]), (2, 0))
        self.assertEqual([(row["question"], row["language"], row["rank"])
                          for row in failures], [("سؤال؟", "ar", 1), ("Question?", "en", 1)])
        self.assertEqual([row["expected"] for row in failures], [["wanted"], ["other"]])
        self.assertEqual([row["provenance_match"] for row in failures], [True, False])

    def test_accepts_expected_packet_with_matching_source(self):
        source = {"uri": "urn:test", "locator": "§1", "revision": "r1", "evidence": "text"}
        source["span_hash"] = hashlib.sha256(source["evidence"].encode()).hexdigest()
        result = [({"id": "q", "query": "Q", "language": "en", "expected_ids": ["e"]},
                   {"packets": [{"evidence_id": "e", "citation": source}]}, [], 0)]
        failures, totals = diagnose(result, {"e": source})
        self.assertEqual(failures, [])
        self.assertEqual((totals["packets"], totals["matching"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
