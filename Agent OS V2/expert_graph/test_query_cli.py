"""Behavioral tests for the local query CLI boundary."""

import io
import json
import unittest
from unittest.mock import Mock

from .query_cli import run


class QueryCliTests(unittest.TestCase):
    def setUp(self):
        self.retriever = Mock()
        self.output = {"schema_version": "1.0", "status": "no_evidence", "packets": []}
        self.retriever.search.return_value = (self.output, [])

    def test_forwards_contract_arguments_and_returns_retriever_result(self):
        arguments = {"query": "اختبار", "mode": "deep", "top_k": 2}
        stdout = io.StringIO()
        status = run(self.retriever, io.StringIO(json.dumps(arguments)), stdout)
        self.assertEqual(status, 0)
        self.retriever.search.assert_called_once_with(arguments)
        self.assertEqual(json.loads(stdout.getvalue()), self.output)

    def test_rejects_invalid_json_and_non_object(self):
        for text in ("{", "[]", "null"):
            with self.subTest(text=text):
                stdout = io.StringIO()
                self.assertNotEqual(run(self.retriever, io.StringIO(text), stdout), 0)
                self.assertEqual(stdout.getvalue(), "")
        self.retriever.search.assert_not_called()

    def test_invalid_contract_is_nonzero_without_traceback_or_output(self):
        from jsonschema import ValidationError
        import contextlib
        import sys
        errors = io.StringIO()
        stdout = io.StringIO()
        with contextlib.redirect_stderr(errors):
            self.retriever.search.side_effect = ValidationError("invalid")
            status = run(self.retriever, io.StringIO('{"query":"x","unknown":true}'), stdout)
        self.assertEqual(status, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertNotIn("Traceback", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
