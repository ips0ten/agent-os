import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import disclosure


class DisclosureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "skills/example/references").mkdir(parents=True)
        (self.root / "INDEX.md").write_text(
            "| `sample` | [example](skills/example/SKILL.md) |\n", encoding="utf-8"
        )
        (self.root / "skills/example/SKILL.md").write_text("skill", encoding="utf-8")
        (self.root / "skills/example/references/needed.md").write_text("needed", encoding="utf-8")
        (self.root / "skills/example/references/unused.md").write_text("unused", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_ceiling_and_output_owner_control_disclosure(self):
        self.assertEqual(disclosure.disclosure("sample", "0", self.root)["files"], [])
        self.assertEqual(disclosure.disclosure("unknown", "2", self.root)["files"], ["INDEX.md"])
        self.assertEqual(disclosure.disclosure("sample", "1", self.root)["files"], ["INDEX.md"])
        self.assertEqual(disclosure.disclosure("sample", "2", self.root)["files"], [
            "INDEX.md", "skills/example/SKILL.md"
        ])
        with self.assertRaises(ValueError):
            disclosure.open_resource("sample", "references/needed.md", "1", self.root)

    def test_reads_only_explicitly_requested_resource(self):
        reads = []
        original = Path.read_text

        def observed(path, *args, **kwargs):
            reads.append(path.resolve())
            return original(path, *args, **kwargs)

        with patch.object(Path, "read_text", observed):
            self.assertEqual(disclosure.open_resource("sample", "references/needed.md", root=self.root), "needed")
        self.assertIn((self.root / "skills/example/references/needed.md").resolve(), reads)
        self.assertNotIn((self.root / "skills/example/references/unused.md").resolve(), reads)

    def test_rejects_traversal_and_symlink_outside_skill(self):
        outside = Path(self.temp.name).parent / "outside-disclosure-test.txt"
        outside.write_text("secret", encoding="utf-8")
        try:
            with self.assertRaises(ValueError):
                disclosure.open_resource("sample", "../../../../outside-disclosure-test.txt", root=self.root)
            (self.root / "skills/example/references/escape.md").symlink_to(outside)
            with self.assertRaises(ValueError):
                disclosure.open_resource("sample", "references/escape.md", root=self.root)
        finally:
            outside.unlink(missing_ok=True)

    def test_rejects_skill_symlink_outside_package(self):
        outside = Path(self.temp.name).parent / "outside-skill-test"
        outside.mkdir(exist_ok=True)
        try:
            (self.root / "skills/example").rename(self.root / "skills/example.saved")
            (self.root / "skills/example").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError):
                disclosure.disclosure("sample", root=self.root)
        finally:
            import shutil
            shutil.rmtree(outside, ignore_errors=True)

    def test_invalid_ceiling_rejected(self):
        with self.assertRaises(ValueError):
            disclosure.disclosure("sample", "3", self.root)


if __name__ == "__main__":
    unittest.main()
