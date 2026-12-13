"""اختبارات سلبية للثوابت الآلية الجديدة في scripts/check.py."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import check


class InvariantNegativeTests(unittest.TestCase):
    def test_rejects_dynamic_timestamp_in_agents_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            shutil.copy(check.ROOT / "config/tool-triggers.json", root / "config/tool-triggers.json")
            (root / "INDEX.md").write_text("# INDEX\n", encoding="utf-8")
            (root / "AGENTS.md").write_text("# Agent OS V2\nUpdated: 2026-12-12\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                check.check_kv_cache_and_triggers(root)

    def test_rejects_wrong_rag_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            (root / "contracts").mkdir()
            (root / "contracts/query_expert_graph.schema.json").write_text("{}", encoding="utf-8")
            (root / "config/rag.toml").write_text('[modes]\nfast = "naive"\ndeep = "mix"\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                check.check_rag_config(root)

    def test_rejects_unknown_owner_in_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "coverage").mkdir()
            bad = {"domains": [{"id": "d1", "closest_owner": "nonexistent-skill"}] * 6}
            (root / "coverage/catalog.json").write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                check.check_coverage_catalog({"o": "software-delivery"}, root)


if __name__ == "__main__":
    unittest.main()
