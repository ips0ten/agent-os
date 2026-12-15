"""اختبارات خط التغذية والاستعلام المرحلي لـ LightRAG."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT / "scripts"))
from rag_ingest import process_jsonl


class RagPipelineTests(unittest.TestCase):
    def test_seed_pilot_passes_ingest_gate_100_percent(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "staging.jsonl"
            summary = process_jsonl(ROOT / "rag/corpus/seed-pilot.jsonl", out, check_only=False)
            self.assertEqual(summary["accepted_count"], 12)
            self.assertEqual(summary["rejected_count"], 0)
            lines = out.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 12)
            first = json.loads(lines[0])
            self.assertIn("[Context] Document=", first["context_prefix"])
            self.assertNotIn("[Context]", first["quote"])

    def test_rag_query_cli_validates_contract_with_venv(self):
        venv_py = ROOT / ".expert-graph/venv/bin/python"
        if not venv_py.exists():
            self.skipTest(".expert-graph/venv not present")
        res = subprocess.run(
            [
                str(venv_py),
                "-B",
                "scripts/rag_query.py",
                "--query",
                "KHR_materials_clearcoat",
                "--mode",
                "deep",
                "--domain",
                "graphics.rendering",
                "--language",
                "en",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(res.stdout)
        self.assertEqual(payload["schema_version"], "1.0")
        self.assertIn(payload["status"], ("ok", "partial", "no_evidence", "needs_scope", "unavailable"))


if __name__ == "__main__":
    unittest.main()
