import unittest
from loop_guard import advance


class Guard(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.step('init', 'اختبار الحدود')

    def step(self, action, value, now=1):
        event = advance(self.events, action, now, value)
        self.events.append(dict(event, time=now))
        return event['state']

    def test_interrupted(self):
        self.step('start', 'أ')
        with self.assertRaises(ValueError):
            self.step('start', 'ب')
        self.assertEqual(self.step('blocked', '1'), 'blocked')

    def test_timeout(self):
        self.assertEqual(self.step('start', 'أ', 1801), 'expired')

    def test_stalls(self):
        for key in '12':
            self.step('start', key)
            state = self.step('stall', 'same')
        self.assertEqual(state, 'limit')

    def test_attempt_cap(self):
        for key in '1234':
            self.step('start', key)
            state = self.step('progress', key)
        self.assertEqual(state, 'limit')

    def test_replay(self):
        self.step('start', 'أ')
        self.step('progress', 'old')
        with self.assertRaises(ValueError):
            self.step('start', 'أ')
        self.step('start', 'ب')
        with self.assertRaises(ValueError):
            self.step('pass', 'old')
        self.assertEqual(self.step('pass', 'new'), 'pending-verification')
        with self.assertRaises(ValueError):
            self.step('start', 'ج')
