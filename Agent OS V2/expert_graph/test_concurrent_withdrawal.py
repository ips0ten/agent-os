"""بوابة اتساق جيل القراءة مع سحب دليل ثم إعادة إدخاله."""

from contextlib import closing
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .db import check_model_version, connect, init_db
from .gate import assess
from .ingest import publish
from .retrieval import Retriever
from .test_ingest import fixture
from .test_runtime import FixedEncoder


class ConcurrentWithdrawalTests(unittest.TestCase):
    def test_reader_generation_across_withdrawal_and_republication(self):
        record = assess(fixture(), editorial=True)
        identifier = record['id']
        citation = {key: record[key] for key in ('uri', 'locator', 'revision', 'span_hash')}
        args = {'query': 'roughness green channel', 'domain_hint': record['domain'], 'mode': 'deep'}
        with TemporaryDirectory() as tmp, patch('expert_graph.retrieval.Encoder', FixedEncoder):
            db = Path(tmp) / 'test.sqlite'
            with closing(connect(db)) as writer:
                init_db(writer)
                check_model_version(writer, init=True)
                self.assertEqual(publish(writer, [record], '', FixedEncoder().encode_passages)['generation'], 1)

            reader = Retriever(db)
            candidates = reader._candidates

            def overlap(commit):
                # قُرئ رقم الجيل بالفعل. لا تبدأ قراءة الفهارس حتى يعتمد الكاتب تغييره.
                def at_candidates(*params):
                    commit()
                    return candidates(*params)

                with patch.object(reader, '_candidates', side_effect=at_candidates) as checkpoint:
                    old = reader.search(args)
                checkpoint.assert_called_once()
                return old, reader.search(args)

            def withdraw():
                run = subprocess.run(
                    [sys.executable, '-B', '-m', 'expert_graph.ingest', '--db', str(db), '--retract', identifier],
                    cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=30,
                )
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(json.loads(run.stdout), {'withdrawn': 1, 'generation': 2})

            def republish():
                with closing(connect(db)) as writer:
                    counts = publish(writer, [record], '', FixedEncoder().encode_passages)
                self.assertEqual((counts['inserted'], counts['generation']), (1, 3))

            for commit, expectations in (
                (withdraw, ((1, True), (2, False))),
                (republish, ((2, False), (3, True))),
            ):
                with self.subTest(writer=commit.__name__):
                    for (result, ids), (generation, visible) in zip(overlap(commit), expectations, strict=True):
                        self.assertEqual(result['generation_by_scope'], {'default': generation})
                        self.assertEqual(result['status'], 'ok' if visible else 'no_evidence')
                        self.assertEqual(ids, [identifier] if visible else [])
                        self.assertEqual([(p['evidence_id'], p['citation']) for p in result['packets']],
                                         [(identifier, citation)] if visible else [])
