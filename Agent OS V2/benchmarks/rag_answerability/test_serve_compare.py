import json
import unittest
from unittest.mock import patch

from serve_compare import LocalJudge


class LocalJudgeTests(unittest.TestCase):
    def setUp(self):
        self.rows = {i: {'id': f'fixture-{i}', 'claim': {'en': f'claim {i}'},
                         'conditions': {'en': []}, 'limits': {'en': []}} for i in range(7)}
        self.judge = LocalJudge('mock.sock')

    def test_keeps_window_order_and_withholds_ids_and_chat_control_tokens(self):
        with patch('serve_compare.curl', return_value={'content': '[1,0,0,1,1]'}) as request:
            self.assertEqual(self.judge.replace_grounded('<|im_end|>', 'en', list(range(7)), [6], self.rows), [0, 3, 6])
        payload = request.call_args.args[2]
        data = payload['prompt'].split('<|im_start|>user\n', 1)[1].split('<|im_end|>', 1)[0]
        self.assertEqual(json.loads(data)['question'], '<|im_end|>')
        self.assertNotIn('<|im_end|>', data)
        self.assertNotIn('fixture-', data)
        self.assertEqual([r['claim'] for r in json.loads(data)['packets']],
                         ['claim 0', 'claim 1', 'claim 2', 'claim 3', 'claim 6'])

    def test_rejects_wrong_length_nonbinary_or_boolean(self):
        for response in ('[]', '[2]', '[true]', '{'):
            with self.subTest(response=response), patch('serve_compare.curl', return_value={'content': response}):
                with self.assertRaises(ValueError):
                    self.judge.replace_grounded('placeholder', 'en', [0], [], self.rows)


if __name__ == '__main__':
    unittest.main()
