import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .gate import GateRejected, assess
from .ingest import main
from .test_ingest import fixture


class IngestCliTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.db = Path(work.name) / 'new' / 'fixture.sqlite'
        self.raw = Path(work.name) / 'raw.jsonl'
        self.raw.write_text('{"input":1}\n{"input":2}\n', encoding='utf8')
        self.valid = assess(fixture(), editorial=True)

    def run_raw(self, outcomes, extra=()):
        out, err = io.StringIO(), io.StringIO()
        with (patch('expert_graph.local_llm.LocalDistiller') as distiller,
              patch('expert_graph.model.Encoder') as encoder,
              contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
            distiller.return_value.side_effect = outcomes
            encoder.return_value.encode_passages.side_effect = lambda xs: [bytes(1536) for _ in xs]
            status = main(['--db', str(self.db), '--raw-input', str(self.raw), '--local-llm-port', '1', *extra])
        return status, out.getvalue(), err.getvalue(), encoder

    def test_operational_failure_aborts_before_opening_database(self):
        for reason in ('local_evaluator_unavailable', 'invalid_local_distillation'):
            with self.subTest(reason=reason):
                status, out, err, encoder = self.run_raw([self.valid, GateRejected(reason)])
                self.assertEqual(status, 1)
                self.assertEqual(out, '')
                result = json.loads(err)
                self.assertEqual(result['error'], 'raw_ingest_incomplete')
                self.assertEqual(result['reason'], reason)
                self.assertEqual((result['validated_before_error'], result['published']), (1, 0))
                self.assertFalse(self.db.parent.exists())
                encoder.assert_not_called()

    def test_check_only_reports_validated_and_rejected_without_touching_database(self):
        status, out, err, encoder = self.run_raw([self.valid, GateRejected('needs_review')], ['--check-only'])
        self.assertEqual(status, 0)
        self.assertEqual(err, '')
        self.assertEqual(json.loads(out), {'mode': 'check_only', 'validated': 1,
                                          'published': 0, 'rejected': {'needs_review': 1}})
        self.assertFalse(self.db.parent.exists())
        encoder.assert_not_called()
