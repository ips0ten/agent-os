import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from check import check_index_description_budget


class IndexDescriptionBudgetTests(unittest.TestCase):
    def test_accepts_exactly_35_visible_words(self):
        description = " ".join(f"word{i}" for i in range(35))
        index = f"| `sample` | [{description}](skills/sample/SKILL.md) |\n"
        check_index_description_budget(index)

    def test_rejects_36_visible_words(self):
        description = " ".join(f"word{i}" for i in range(36))
        index = f"| `sample` | [{description}](skills/sample/SKILL.md) |\n"
        with self.assertRaisesRegex(ValueError, "يتجاوز 35 كلمة"):
            check_index_description_budget(index)

    def test_does_not_count_link_path_or_routing_table(self):
        description = " ".join(f"word{i}" for i in range(35))
        index = (
            f"| `sample` | [{description}](skills/sample/" + "long-path/" * 20 + "SKILL.md) |\n"
            "\n## خطوط سير\n"
            "| " + "outside " * 50 + "|\n"
        )
        check_index_description_budget(index)


if __name__ == "__main__":
    unittest.main()
