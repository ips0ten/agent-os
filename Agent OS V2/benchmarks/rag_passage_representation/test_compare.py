"""اختبارات خفيفة بلا تحميل نموذج أو تشغيل استعلامات التطوير."""

from contextlib import closing
from hashlib import sha256
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
import unittest

from benchmarks.rag_passage_representation.compare import (
    HERE, SEED, SETS, build_snapshots, load_cases, metrics, passage_first, verify_inputs,
)
from expert_graph.db import TABLES, connect
from expert_graph.gate import assess
from expert_graph.ingest import _json_records, _passage


class PassageComparisonTest(unittest.TestCase):
    def test_representation_has_primary_text_and_aliases_last(self):
        record = {"evidence": "original span", "entity": "entity", "target": "target",
                  "aliases": ["synonym", "مرادف"], "claim": {"en": "claim", "ar": "ادعاء"},
                  "conditions": {"en": ["condition"], "ar": ["شرط"]},
                  "limits": {"en": ["limit"], "ar": ["حد"]}}
        expected = "original span entity target claim condition limit ادعاء شرط حد synonym مرادف"
        self.assertEqual(passage_first(record), expected)
        del record["target"]
        record["aliases"] = []
        self.assertEqual(passage_first(record), "original span entity claim condition limit ادعاء شرط حد")

    def test_snapshots_keep_graph_and_fts_but_encode_different_text(self):
        records = list({raw["domain"]: assess(raw, editorial=True)
                        for raw in _json_records(SEED)}.values())
        calls = []

        def encode(texts):
            calls.append(texts)
            return [fake_vector(text) for text in texts]

        def fake_vector(text):
            return pack("<384f", *(sha256(text.encode()).digest() * 12))

        with TemporaryDirectory(prefix="passage-test-", dir=HERE) as tmp:
            control, candidate = (Path(tmp) / f"{arm}.sqlite" for arm in ("control", "candidate"))
            self.assertEqual(build_snapshots(control, candidate, records, encode),
                             {"records": len(records), "changed_vectors": len(records), "non_vector_rows_equal": True})
            with closing(connect(control, readonly=True)) as first, closing(connect(candidate, readonly=True)) as second:
                for record in records:
                    fts, vec = TABLES[record["domain"]]
                    sql = "SELECT rowid, entity, relation, target, payload FROM evidence WHERE id=?"
                    entry = first.execute(sql, (record["id"],)).fetchone()
                    self.assertIsNotNone(entry)
                    self.assertEqual(entry, second.execute(sql, (record["id"],)).fetchone())
                    rowid = (entry[0],)
                    sql = f"SELECT rowid, rank FROM {fts} WHERE {fts} MATCH ? ORDER BY rank"
                    term = next(word for word in record["entity"].replace("-", " ").split() if word.isalnum())
                    # Normal lexical queries agree, and the entity's evidence is still searchable.
                    hits = first.execute(sql, (f'"{term}"',)).fetchall()
                    self.assertIn(entry[0], [identifier for identifier, _ in hits])
                    self.assertEqual(hits, second.execute(sql, (f'"{term}"',)).fetchall())
                    sql = f"SELECT embedding FROM {vec} WHERE rowid=?"
                    self.assertEqual(first.execute(sql, rowid).fetchone()[0], fake_vector(_passage(record)))
                    self.assertEqual(second.execute(sql, rowid).fetchone()[0], fake_vector(passage_first(record)))
        self.assertEqual(calls, [[_passage(record) for record in records],
                                 [passage_first(record) for record in records]])

    def test_metrics_separate_coverage_wrong_packets_and_rank_recall(self):
        rows = [
            {"expected": ["a", "b"], "control": {"packets": ["a", "x"], "ranked_at_10": ["a"]}},
            {"expected": ["c"], "control": {"packets": [], "ranked_at_10": ["c"]}},
            {"expected": [], "control": {"packets": ["x"], "ranked_at_10": ["x"]}},
        ]
        report = metrics(rows, "control")
        for key, expected in {"correct_packets": 1, "wrong_packets": 2, "positive_covered": 1,
                              "positive_with_correct": 1, "positive_complete": 0,
                              "negatives_accepted": 1, "negatives_abstained": 0,
                              "recall_at_10": 0.75}.items():
            self.assertEqual(report[key], expected, key)
        self.assertIsNone(metrics(rows[2:], "control")["recall_at_10"])
        beyond_top_ten = {"expected": ["z"], "control": {"packets": ["z"], "ranked_at_10": [*range(10), "z"]}}
        self.assertEqual(metrics([beyond_top_ten], "control")["recall_at_10"], 0)

    def test_only_the_two_pinned_development_sets(self):
        self.assertEqual(len(verify_inputs()), 64)
        ids = {raw["id"] for raw in _json_records(SEED)}
        self.assertEqual(SETS, ("rag_support_ablation", "rag_ranking_ablation"))
        first, second = (load_cases(name, ids) for name in SETS)
        self.assertEqual((len(first[0]), len(second[0])), (18, 18))
        self.assertFalse(first[1] & second[1])


if __name__ == "__main__":
    unittest.main()
