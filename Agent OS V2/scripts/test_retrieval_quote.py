"""Regression coverage for original-character evidence after Unicode normalization."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from skill_knowledge import normalize, search


class RetrievalQuoteTests(unittest.TestCase):
    def test_quoted_match_uses_original_character_positions(self):
        cases = (
            ("ascii", "ordinary " * 180, "rarekeyword"),
            ("casefold expansion", "Straße " * 220, "rarekeyword"),
            ("dotted capital I", "İstanbul " * 160, "rarekeyword"),
            ("Arabic marks", "مُقَدِّمَةٌ " * 160, "rarekeyword"),
            ("mixed expansion and marks", "Straße مُقَدِّمَةٌ " * 120, "rarekeyword"),
            ("Arabic match retains marks", "Straße " * 220, "نَتِيجَةٌ"),
            ("casefolded matching token", "ordinary " * 180, "Maßstab"),
        )
        for label, prefix, original_term in cases:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as temp:
                root = Path(temp).resolve()
                with patch.dict("os.environ", {"XDG_CACHE_HOME": str(root / "cache")}):
                    path = root / "skills" / "example" / "SKILL.md"
                    path.parent.mkdir(parents=True)
                    intro = "# Intro\r\nshort text\r\n"
                    heading = "# Details\r\n"
                    body = heading + prefix + " " + original_term + " " + "tailword " * 70
                    path.write_bytes((intro + body).encode("utf-8"))
                    query = {"Arabic match retains marks": "نتيجة",
                             "casefolded matching token": "massstab"}.get(label, original_term)
                    hits = search(root, ("example",), query, "example", 1)["evidence"]
                    self.assertEqual(len(hits), 1)
                    hit = hits[0]
                    self.assertEqual(hit["offset"], len(intro))
                    self.assertEqual(hit["key"], "example")
                    match_at = body.index(original_term)
                    expected = body[max(0, match_at - 100):max(0, match_at - 100) + 400].strip()
                    self.assertEqual(hit["quote"], expected)
                    self.assertIn(original_term, hit["quote"])
                    self.assertLessEqual(len(hit["quote"]), 400)

    def test_position_mapping_preserves_expansions_and_removals(self):
        from skill_knowledge import original_offset

        # Expansion and mark removal can cancel out in total length.
        text = "ß\u064bİعَـأKﬃ"
        normalized = normalize(text)
        self.assertEqual(normalized, "ssi\u0307عاkffi")
        expected = [0, 0, 2, 2, 3, 6, 7, 8, 8, 8]
        self.assertEqual([original_offset(text, i) for i in range(len(normalized))], expected)

    def test_match_near_beginning(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            with patch.dict("os.environ", {"XDG_CACHE_HOME": str(root / "cache")}):
                path = root / "skills" / "example" / "SKILL.md"
                path.parent.mkdir(parents=True)
                path.write_text("# rarekeyword\nbody", encoding="utf-8")
                hit = search(root, ("example",), "rarekeyword", "example", 1)["evidence"][0]
                self.assertEqual(hit["offset"], 0)
                self.assertEqual(hit["quote"], "# rarekeyword\nbody")


if __name__ == "__main__":
    unittest.main()
