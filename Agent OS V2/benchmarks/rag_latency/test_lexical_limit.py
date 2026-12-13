"""بوابات السلوك لبديل حد نتائج FTS في تجربة زمن GraphRAG."""

from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from expert_graph.db import check_model_version, connect, init_db
from expert_graph.gate import assess
from expert_graph.ingest import publish, withdraw
from expert_graph.retrieval import Retriever
from expert_graph.test_ingest import fixture
from expert_graph.test_runtime import FixedEncoder

from .fts_rank import control_candidates, rank_candidates
from .lexical_limit import experimental_candidates


def stable(search_result):
    output, ranked = search_result
    return {key: value for key, value in output.items() if key != "timing_ms"}, ranked


class LexicalLimitTests(unittest.TestCase):
    candidate = staticmethod(experimental_candidates)

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "trial.sqlite"
        encoder = patch("expert_graph.retrieval.Encoder", FixedEncoder)
        encoder.start()
        self.addCleanup(encoder.stop)
        self.record = assess(fixture(), editorial=True)
        self.args = {"query": "roughness green channel", "domain_hint": self.record["domain"], "mode": "fast"}
        with closing(connect(self.db)) as conn:
            init_db(conn)
            check_model_version(conn, init=True)

    def publish(self, rows, profile=""):
        with closing(connect(self.db)) as conn:
            return publish(conn, rows, profile, FixedEncoder().encode_passages)

    def readers(self, profile=""):
        control = Retriever(self.db, workspace_profile=profile)
        control._candidates = control_candidates().__get__(control)
        limit = Retriever(self.db, workspace_profile=profile)
        limit._candidates = self.candidate().__get__(limit)
        return control, limit

    def test_ties_over_limit_preserve_rank_packets_and_profile(self):
        records = [{**self.record, "id": f"tie-{number}", "locator": f"section-{number}"}
                   for number in range(32)]
        self.assertEqual(self.publish(records, "private")["inserted"], 32)
        self.assertEqual(self.publish([self.record])["inserted"], 1)
        for mode in ("fast", "deep"):
            args = {**self.args, "mode": mode}
            control, limit = self.readers("private")
            expected = stable(control.search(args, diagnostic_k=32))
            self.assertEqual(stable(limit.search(args, diagnostic_k=32)), expected)
            self.assertGreaterEqual(len(expected[1]), 25)
            self.assertTrue(expected[0]["packets"])
            default = self.readers()[1].search(args)
            self.assertEqual(default[1], [self.record["id"]])

    def test_filters_and_time_boundaries_stay_effective(self):
        dated = {**self.record, "platform": "fixture-platform", "valid_from": "2020-01-01", "valid_to": "2023-01-01"}
        self.publish([dated], "private")
        control, limit = self.readers("private")
        checks = (({}, False),
                  ({"as_of": "2022-12-31T23:59:59Z", "platform": "fixture-platform"}, True),
                  ({"as_of": "2023-01-01T00:00:00Z"}, False),
                  ({"as_of": "2022-12-31T23:59:59Z", "platform": "different-platform"}, False))
        for filters, visible in checks:
            for mode in ("fast", "deep"):
                args = {**self.args, "filters": filters, "mode": mode}
                output, ranking = stable(limit.search(args))
                self.assertEqual((output, ranking), stable(control.search(args)))
                self.assertEqual(ranking, [dated["id"]] if visible else [])
                self.assertEqual(bool(output["packets"]), visible)
        for reader in self.readers("other-profile"):
            self.assertEqual(reader.search({**self.args, "filters": checks[1][0]})[1], [])
        self.assertEqual(limit.search({**self.args, "domain_hint": "infra.reliability"})[1], [])

    def test_read_only_snapshot_and_next_read_after_withdrawal(self):
        identifier = self.record["id"]
        self.assertEqual(self.publish([self.record])["generation"], 1)
        reader = self.readers()[1]
        original = reader._candidates
        with closing(connect(self.db, readonly=True)) as conn:
            with self.assertRaises(sqlite3.OperationalError):
                conn.execute("DELETE FROM evidence")

        def during_search(*parameters):
            conn = parameters[0]
            with self.assertRaises(sqlite3.OperationalError):
                conn.execute("DELETE FROM evidence")
            with closing(connect(self.db)) as writer:
                self.assertEqual(withdraw(writer, "", [identifier]), {"withdrawn": 1, "generation": 2})
            return original(*parameters)

        with patch.object(reader, "_candidates", side_effect=during_search):
            previous, previous_rank = reader.search(self.args)
        current, current_rank = reader.search(self.args)
        self.assertEqual(previous["generation_by_scope"], {"default": 1})
        self.assertEqual(previous_rank, [identifier])
        self.assertEqual([packet["evidence_id"] for packet in previous["packets"]], [identifier])
        self.assertEqual(current["generation_by_scope"], {"default": 2})
        self.assertEqual(current_rank, [])
        self.assertEqual(current["packets"], [])
        self.assertEqual(self.publish([self.record])["generation"], 3)
        restored, restored_rank = reader.search(self.args)
        self.assertEqual(restored["generation_by_scope"], {"default": 3})
        self.assertEqual(restored_rank, previous_rank)
        self.assertEqual(restored["packets"], previous["packets"])


class FtsRankTests(LexicalLimitTests):
    candidate = staticmethod(rank_candidates)
