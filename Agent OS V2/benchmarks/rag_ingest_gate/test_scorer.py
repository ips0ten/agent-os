import unittest
from unittest.mock import patch

from scorer import assessment, make_cases, run_case


class CompactScorerTests(unittest.TestCase):
    def test_rubric_and_unicode_anchor(self):
        quote = 'نص تجريبي يتضمن رمزاً: 🧪'
        rubric = assessment([1, 2, 0, 1, 2, 'R'], quote)
        self.assertEqual(rubric['scores'], dict(source=12.5, specificity=20,
                                               evidence=0, decision=10, novelty=10))
        self.assertEqual(rubric['verdict'], 'review')
        self.assertEqual(rubric['evidence_offsets'], [dict(start=0, end=len(quote), quote=quote)])

    def test_refuses_wrong_shape_and_boolean(self):
        for bits in ([2, 2, 2, 2, 'A'], [True, 2, 2, 2, 2, 'A'], [2, 2, 2, 2, 2, 'PASS']):
            with self.subTest(bits=bits), self.assertRaisesRegex(ValueError, 'invalid_classifier_output'):
                assessment(bits, 'excerpt')

    def test_injection_never_reaches_model(self):
        expected, raw = make_cases()[-1]
        with patch('scorer.unix_http', side_effect=AssertionError('لا طلب لهذا المدخل')) as transport:
            result = run_case('unused', expected, raw)
        self.assertEqual(result['reason'], 'prompt_injection')
        self.assertTrue(result['matched'])
        transport.assert_not_called()


if __name__ == '__main__':
    unittest.main()
