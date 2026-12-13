import json
from pathlib import Path
import tempfile
import unittest

from freeze_manifest import create, verify


class FreezeManifestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "snapshot").mkdir()
        (self.root / "snapshot" / "index.db").write_bytes(b"synthetic db")
        (self.root / "snapshot" / "index.db-wal").write_bytes(b"synthetic wal")
        for name, data in (("Q", b"synthetic questions"), ("L", b"synthetic labels"),
                           ("S", b"synthetic sources"), ("code", b"synthetic code")):
            (self.root / name).write_bytes(data)
        self.spec = self.root / "spec.json"
        self.record = self.root / "freeze.json"
        self.write_spec()

    def write_spec(self, config=None):
        spec = {"groups": {"Q": ["Q"], "L": ["L"], "S": ["S"],
                            "snapshot+attachments": ["snapshot"], "code": ["code"]},
                "configuration": config or {"threshold": 0.95, "command": "synthetic"}}
        self.spec.write_text(json.dumps(spec), encoding="utf-8")

    def test_matching_input_and_snapshot_attachments_verify(self):
        pinned = create(self.root, self.spec, self.record)
        self.assertTrue(verify(self.root, self.spec, self.record, pinned))

    def test_create_is_once(self):
        create(self.root, self.spec, self.record)
        with self.assertRaises(FileExistsError):
            create(self.root, self.spec, self.record)

    def test_missing_and_changed_snapshot_files_fail(self):
        pinned = create(self.root, self.spec, self.record)
        (self.root / "snapshot" / "index.db-wal").unlink()
        with self.assertRaisesRegex(ValueError, "changed, missing"):
            verify(self.root, self.spec, self.record, pinned)

    def test_swapping_snapshot_members_fails(self):
        pinned = create(self.root, self.spec, self.record)
        db = self.root / 'snapshot' / 'index.db'
        wal = self.root / 'snapshot' / 'index.db-wal'
        db_content, wal_content = db.read_bytes(), wal.read_bytes()
        db.write_bytes(wal_content)
        wal.write_bytes(db_content)
        with self.assertRaisesRegex(ValueError, 'changed, missing'):
            verify(self.root, self.spec, self.record, pinned)

    def test_changed_configuration_fails(self):
        pinned = create(self.root, self.spec, self.record)
        self.write_spec({"threshold": 0.9, "command": "synthetic"})
        with self.assertRaisesRegex(ValueError, "changed, missing"):
            verify(self.root, self.spec, self.record, pinned)

    def test_external_digest_is_required_and_checked(self):
        create(self.root, self.spec, self.record)
        with self.assertRaisesRegex(ValueError, "external record digest"):
            verify(self.root, self.spec, self.record, "0" * 64)

    def test_changed_input_fails(self):
        pinned = create(self.root, self.spec, self.record)
        (self.root / "Q").write_bytes(b"changed synthetic questions")
        with self.assertRaisesRegex(ValueError, "changed, missing"):
            verify(self.root, self.spec, self.record, pinned)


if __name__ == "__main__":
    unittest.main()
