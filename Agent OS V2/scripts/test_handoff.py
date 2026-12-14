"""اختبار الحزمة بعد النقل والتلف المتعمد لنسخ اختبار مؤقتة."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HandoffTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.copy = Path(tmp.name) / 'حزمة منقولة'
        shutil.copytree(ROOT, self.copy, ignore=shutil.ignore_patterns('.expert-graph', '__pycache__', '.git'))

    def run_cli(self, script, *args):
        return subprocess.run([sys.executable, '-B', self.copy / 'scripts' / script, *args],
                              cwd=self.copy.parent, capture_output=True, text=True)

    def reject(self, reason):
        result = self.run_cli('check.py')
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(reason, result.stderr)

    def test_relocated(self):
        result = self.run_cli('check.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        for host, role, model, scope in [('t3-pi', 'scout', 'fast', 'read-only'),
                                        ('t3-omp', 'builder', 'deep', 'owned-files-only')]:
            result = self.run_cli('handoff.py', host, role)
            self.assertEqual(result.returncode, 0, result.stderr)
            packet = json.loads(result.stdout)
            self.assertIs(packet['live_verified'], False)
            self.assertEqual((packet['knowledge'],packet['entry'],packet['fallback']),
                             ('agent-os-v2','agent_os_context','ROUTING.md'))
            self.assertEqual((packet['host'], packet['delivery'], packet['role_file'], packet['model_budget'],
                              packet['tool_ceiling']), (host, 'manual-files', f'agents/{role}.md', model, scope))

    def test_native_mismatch(self):
        p = self.copy / '.codex/agents/agent-os-v2-fast.toml'
        p.write_text(p.read_text().replace('model = "', 'model = "drift-'))
        self.reject('ربط النموذج مختلف')

    def test_two_maps(self):
        (self.copy / 'config/model-tiers.toml').touch()
        self.reject('مصدر خريطة النماذج القديم')

    def test_duplicate(self):
        p = self.copy / 'config/model-tiers.yaml'
        p.write_text('{"fast": {}, "fast": {}}')
        self.reject('مفتاح مكرر')

    def test_no_silent_switch(self):
        p = self.copy / 'adapters/t3-omp/adapter.json'
        p.write_text(p.read_text().replace('t3-omp', 't3-pi'))
        self.reject('عقد التسليم المحلي غير مطابق')
        result = self.run_cli('handoff.py', 't3-omp', 'scout')
        self.assertEqual((result.returncode, result.stdout), (1, ''))

    def test_no_live_claim(self):
        p = self.copy / 'adapters/t3-pi/adapter.json'
        p.write_text(p.read_text().replace('false', 'true'))
        self.reject('عقد التسليم المحلي غير مطابق')


if __name__ == '__main__':
    unittest.main()
