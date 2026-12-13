"""شواهد حدود المدخل وعقد ONNX بالأوزان الرسمية المحلية."""
import json
import unittest

from encoder import CrossEncoder


class RealEncoderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.encoder = CrossEncoder()
        print(json.dumps(cls.encoder.interface(), ensure_ascii=False))

    def test_real_multilingual_logits_preserve_input_order(self):
        examples = (
            ('Which keyboard key closes an accessible modal dialog?',
             'Press Escape to close an open modal dialog.', 'Maple trees lose their leaves in autumn.'),
            ('أي مفتاح يغلق مربع الحوار المفتوح؟',
             'اضغط مفتاح Escape لإغلاق مربع الحوار المفتوح.', 'تسقط أوراق أشجار القيقب في الخريف.'),
        )
        for question, match, unrelated in examples:
            with self.subTest(question=question):
                first = self.encoder.score(question, [match, unrelated])
                second = self.encoder.score(question, [unrelated, match])
                single = self.encoder.score(question, [match])
                self.assertGreater(*first.logits)
                self.assertLess(*second.logits)
                self.assertEqual(len(single.logits), 1)
                self.assertGreater(single.logits[0], first.logits[1])
                self.assertEqual(first.truncated, (False, False))
                print(json.dumps({'multilingual_logits': first.logits, 'reversed_logits': second.logits}))

    def test_actual_padding_and_truncation_at_maximum_batch(self):
        question = ' '.join(['the'] * 128)
        long_passage = (' keyboard accessibility Escape modal dialog' * 90).strip()
        scores = self.encoder.score(question, ['short passage', long_passage] * 3)
        self.assertEqual(len(scores.logits), 6)
        self.assertEqual(scores.padded_width, 256)
        self.assertEqual(scores.tokens[1::2], (256, 256, 256))
        self.assertTrue(all(128 < n < 256 for n in scores.tokens[::2]))
        self.assertEqual(scores.truncated, (False, True) * 3)
        print(json.dumps({'bounded_batch': len(scores.logits), 'nonpadding_tokens': scores.tokens,
                          'truncated': scores.truncated, 'width': scores.padded_width}))
        with self.assertRaises(ValueError):
            self.encoder.score(question + ' the', ['short passage'])

    def test_rejects_invalid_inputs_and_accepts_character_boundary(self):
        passage = ' ' * 4095 + 'a'
        self.assertEqual(len(self.encoder.score('keyboard', [passage]).logits), 1)
        for question, passages in (
            ('', ['valid']), ('valid', [' ']), ('valid', []), ('valid', ['valid'] * 7),
            ('valid', [passage + ' ']), ('q' * 4097, ['valid']), ('valid', [None]),
            (None, ['valid']), ('valid', 'not a batch'),
        ):
            with self.subTest(q=type(question), batch=type(passages)), self.assertRaises(ValueError):
                self.encoder.score(question, passages)


if __name__ == '__main__':
    unittest.main()
