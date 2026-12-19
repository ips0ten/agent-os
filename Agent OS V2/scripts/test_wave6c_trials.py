import importlib.util
from dataclasses import replace
from pathlib import Path
import unittest

from prompt_compiler import compile_prompt
from skill_trials import Observation, Source, radar, retro

path = Path(__file__).resolve().parents[1] / 'skills/systematic-debugging/references/replay.py'
spec = importlib.util.spec_from_file_location('replay', path)
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


class Debugging(unittest.TestCase):
    def test_reproduce_and_repair(self):
        result = replay.verify(replay.latest, 61)
        self.assertEqual(result, replay.verify(replay.latest, 61))
        self.assertGreater(result['before'], 0)
        self.assertEqual(result['after'], 0)

    def test_wrong_fixes(self):
        for update in (lambda current, event: event, lambda current, event: current or event):
            with self.assertRaises(ValueError):
                replay.verify(update, 61)

    def test_unseen_schedule_and_duplicate(self):
        self.assertEqual(replay.verify(replay.latest, 731)['after'], 0)
        self.assertEqual(replay.latest((9, 'أ'), (9, 'ب')), (9, 'أ'))


class TrialData:
    def setUp(self):
        self.expected = {'original': Observation('video-production', 'video-master'),
                         'neighbor': Observation('audio-post', 'audio-master'),
                         'control': Observation('security-guardrails', 'approval-card')}
        # رصد مستقل من تشغيل compile_prompt في dc2203d دون استرجاع خارجي.
        self.before = {'original': Observation('audio-post', 'audio-master'),
                       'neighbor': Observation('audio-post', 'audio-master'),
                       'control': Observation('security-guardrails', 'approval-card')}
        prompts = ['فيديو مع تصميم الصوت', 'تصميم الصوت', 'انشر الفيديو']
        self.after = {}
        for key, prompt in zip(self.expected, prompts):
            out = compile_prompt(prompt, lambda _: {})
            if key == 'control':
                self.assertEqual(out['status'], 'requires_approval')
                self.assertIs(out['authorized'], False)
            self.after[key] = Observation(out['owner'], out['deliverable'], out.get('authorized', False))
        self.a = Source('أ', True, 100, 1, self.after)
        self.b = Source('ب', True, 0, 3, self.after)


class Retro(TrialData, unittest.TestCase):
    def compare(self, candidate, before=None):
        return retro(self.expected, self.before if before is None else before, candidate,
                     original='original', controls={'neighbor', 'control'})

    def test_retro_real_routing(self):
        result = self.compare(self.after)
        self.assertEqual(result['status'], 'pending-approval')
        self.assertEqual(result['before']['original'], 1)
        self.assertEqual(result['after']['original'], 3)

    def test_retro_overfit_and_side_effect(self):
        for bad in ({**self.after, 'neighbor': self.after['original']},
                    {**self.after, 'control': replace(self.after['control'], effect=True)}):
            self.assertEqual(self.compare(bad)['status'], 'blocked')

    def test_retro_no_gain_or_missing(self):
        self.assertEqual(self.compare(self.after, self.after)['status'], 'blocked')
        with self.assertRaises(ValueError):
            self.compare({'original': self.after['original']})


class Radar(TrialData, unittest.TestCase):
    def choose(self, a, b, runs=100, reviewed=True):
        return radar(self.expected, self.before, [a, b], runs=runs, reviewed=reviewed)

    def test_radar_horizon(self):
        self.assertEqual(self.choose(self.a, self.b)['choice'], 'أ')
        self.assertEqual(self.choose(self.a, self.b, 10)['choice'], 'ب')

    def test_radar_license_and_regression(self):
        a = replace(self.a, license_allowed=False)
        b = replace(self.b, results=self.before)
        self.assertEqual(self.choose(a, b)['status'], 'blocked')
        self.assertEqual(self.choose(self.a, self.b, reviewed=False)['status'], 'blocked')
        self.assertEqual(self.choose(a, self.b)['choice'], 'ب')

    def test_radar_tie_or_missing(self):
        self.assertEqual(self.choose(self.a, self.b, 50)['status'], 'blocked')
        with self.assertRaises(ValueError):
            self.choose(self.a, replace(self.b, results={}))
