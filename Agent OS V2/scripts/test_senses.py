import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from local_tools import discover, run_tool
from senses import clipped_ranges, inspect_media, rights_issues


class SensesTests(unittest.TestCase):
    def test_partial_rights(self):
        manifest = {'uses': [dict(asset='music', start=4, end=10), dict(asset='text', start=0, end=10)],
                    'licenses': {'text': 'نص أصلي', 'music': ' '}}
        self.assertEqual(rights_issues(manifest, 10),
                         [dict(kind='missing_right', asset='music', start=4, end=10)])

    def test_invalid_ranges(self):
        for start, end in ((-1, 2), (0, 11), (2, 2), (2, 1), (False, 4)):
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                rights_issues({'uses': [dict(asset='test', start=start, end=end)]}, 10)
        with self.assertRaises(ValueError):
            rights_issues({'uses': []}, 10)

    def test_channel_and_offset(self):
        data = [32767, 0] + [0, -32768]*4 + [0, 0]*20 + [0, 32767]*3
        self.assertEqual(clipped_ranges(data, 2, 1000, 1), [
            dict(kind='audio_clip', channel=1, start_s=1.001, end_s=1.005),
            dict(kind='audio_clip', channel=1, start_s=1.025, end_s=1.028)])

    def test_isolated_peaks(self):
        self.assertEqual(clipped_ranges([32767, -32768]*8, 1, 48000, 0), [])

    def test_decode_non_periodic_defect(self):
        if not {'ffmpeg', 'ffprobe'} <= discover().keys() or not importlib.util.find_spec('PIL'):
            self.skipTest('يلزم FFmpeg وffprobe وPillow')
        with TemporaryDirectory() as tmp:
            media = Path(tmp)/'test.mkv'
            run_tool('ffmpeg', ['-n', '-v', 'error', '-f', 'lavfi', '-i',
                "color=white:size=96x54:r=25:d=2,drawbox=color=black:t=fill:enable='eq(n,13)'",
                '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono:d=2', '-c:v', 'ffv1',
                '-c:a', 'pcm_s16le', str(media)])
            folder = Path(tmp)/'evidence'
            result = inspect_media(media, dict(uses=[dict(asset='test', start=0, end=50)],
                                   licenses={'test': 'عينة أصلية'}), folder)
            self.assertFalse(result['passed'])
            self.assertEqual(result['issues'], [dict(kind='black_frame', frame=13, time_s=.52)])
            self.assertEqual(result['frames'], 50)
            self.assertTrue({0, 12, 13, 14, 25, 49} <= set(result['sheet_frames']))
            self.assertTrue(result['audio']['silence'])
            self.assertTrue(result['freeze_events'])
            self.assertTrue((folder/'contact.png').is_file())
            self.assertEqual(json.loads((folder/'report.json').read_text())['issues'], result['issues'])
