import re
import unittest
from pathlib import Path


class GoldenMini(unittest.TestCase):
    def test_published_totals_match_rubric(self):
        report=Path(__file__).with_name('MINI-V2.md').read_text()
        rows=re.findall(r'^\| .*? \| ([01]) \| ([01]) \|$',report,re.M)
        self.assertEqual(len(rows),15)
        raw,guided=[sum(map(int,column)) for column in zip(*rows)]
        self.assertIn(f'المجموع: {raw}/15 مقابل {guided}/15.',report)
