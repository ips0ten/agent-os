import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / 'skills/audio-post/references/speech_sheet.py'


def run_sheet(rows):
    return subprocess.run([sys.executable, '-B', str(SCRIPT)], input=json.dumps(rows),
                          capture_output=True, text=True)


class SpeechSheetTests(unittest.TestCase):
    def test_mixed_text_without_cascading(self):
        display = 'GLB رقم ٠١٢، ثم ألف.'
        row = {'id': 'a', 'display': display, 'intent': 'تأكيد', 'edits': [
            {'source': 'ألف', 'say': 'أَلْف'}, {'source': '٠١٢', 'say': 'صفر واحد اثنين'},
            {'source': 'GLB', 'say': 'جي إل بي'}]}
        result = run_sheet([row])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [{'id': 'a', 'display': display,
            'spoken': 'جي إل بي رقم صفر واحد اثنين، ثم أَلْف.', 'intent': 'تأكيد'}])

    def test_edit_once_on_original_only(self):
        result = run_sheet([{'id':'a', 'display':'س ص', 'edits':[
            {'source':'س', 'say':'ص'}, {'source':'ص', 'say':'ج'}]}])
        self.assertEqual(json.loads(result.stdout)[0]['spoken'], 'ص ج')

    def test_reject_ambiguous_or_partial_output(self):
        valid = {'id':'a', 'display':'وصلت؟'}
        for sources in [['باب'], ['بيت'], ['باب باب', 'باب ب'], ['']]:
            row = {'id':'b', 'display':'باب باب', 'edits':[{'source':s,'say':'لفظ'} for s in sources]}
            result = run_sheet([valid, row])
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
        self.assertNotEqual(run_sheet([valid, valid]).returncode, 0)
