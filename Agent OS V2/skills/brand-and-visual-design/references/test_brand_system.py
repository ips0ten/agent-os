import unittest
from check_brand_system import validate_brand_system


class BrandSystemTests(unittest.TestCase):
    def test_valid_tokens_contrast_and_svg(self):
        tokens = {
            "primitive": {"navy": {"$value": "#0F172A", "$type": "color"}},
            "semantic": {"bg": {"$value": "{primitive.navy}", "$type": "color"}},
        }
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 40"><rect width="40" height="40"/></svg>'
        ok, errs = validate_brand_system(tokens, [("#FFFFFF", "#0F172A", 4.5)], svg)
        self.assertTrue(ok, errs)

    def test_rejects_low_contrast_and_dirty_svg(self):
        ok, errs = validate_brand_system(
            {"semantic": {}},
            [("#AAAAAA", "#FFFFFF", 4.5)],
            '<svg inkscape:version="1.3"></svg>',
        )
        self.assertFalse(ok)
        self.assertEqual(len(errs), 4)


if __name__ == "__main__":
    unittest.main()
