import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch
import wave
import zipfile

import agent_os_mcp as mcp
from asset_ledger import audit
import creative_sources
import isolated_tools as tools
from senses import inspect_media, rights_issues


class Search(unittest.TestCase):
    def test_retry_and_abstain(self):
        hit = mcp.agent_os_search('كيف أكشف تَجمُّد الفيديو؟', 'video-production', 3)
        self.assertTrue(hit['fallback'])
        self.assertEqual(hit['retry'], 'freezedetect')
        self.assertIn('freezedetect', hit['evidence'][0]['quote'])
        self.assertTrue(mcp.agent_os_search('freezedetect', 'contract-review')['abstained'])
        self.assertFalse(mcp.agent_os_search('freezedetect', 'video-production')['fallback'])
        self.assertTrue(mcp.agent_os_search('تجمد المريخ', 'video-production')['abstained'])


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, XDG_CACHE_HOME=tmp.name, XDG_DATA_HOME=tmp.name)
        env.start()
        self.addCleanup(env.stop)

    def file(self, name):
        data = name.encode()
        (self.root/name).write_bytes(data)
        return dict(file=name, sha256=hashlib.sha256(data).hexdigest())


class Sources(Workspace):
    def test_copy_and_tamper(self):
        old = self.root/'.expert-graph/creative-sources'
        old.mkdir(parents=True)
        (old/'a.md').write_bytes(b'one')
        (self.root/'production').mkdir()
        lock = {'a.md': dict(size=3, sha256=hashlib.sha256(b'one').hexdigest())}
        (self.root/'production/sources.lock.json').write_text(json.dumps(lock))
        for _ in range(2):
            self.assertEqual(creative_sources.migrate(self.root), 1)
        self.assertEqual((old/'a.md').read_bytes(), b'one')
        old.rename(self.root/'backup')
        self.assertEqual(next(creative_sources.sources(self.root))[2], 'one')
        (creative_sources.directory(self.root)/'a.md').write_bytes(b'two')
        with self.assertRaises(ValueError):
            list(creative_sources.sources(self.root))


class Ledger(Workspace):
    def setUp(self):
        super().setUp()
        self.assets = {}
        for name, parents in [('raw', []), ('edit', ['raw']), ('final', ['edit']), ('other', [])]:
            self.assets[name] = dict(self.file(name), url='local://studio/'+name, author='فريق',
                                     license='أصلي', version='1', retrieved='2025-01-01',
                                     attribution='فريق', restrictions='داخلي', cleared=True, parents=parents)
        masters = {m: dict(self.file(m), frames=30, uses=[dict(asset=a, start=2, end=30)])
                   for m, a in [('A', 'final'), ('B', 'edit'), ('C', 'other')]}
        self.ledger = dict(assets=self.assets, masters=masters)

    def check(self):
        return audit(self.root, self.ledger)

    def test_missing_parent(self):
        self.assertTrue(self.check()['passed'])
        self.assertFalse(rights_issues(self.check()['manifests']['A'], 30))
        del self.assets['raw']
        self.assertEqual(self.check()['affected'], {'A': ['raw'], 'B': ['raw']})
        self.assertEqual(list(self.check()['manifests']), ['C'])

    def test_wrong_master_rejected_before_decode(self):
        manifest = self.check()['manifests']['A']
        with patch('senses.run_tool') as tool, self.assertRaises(ValueError):
            inspect_media(self.root/'B', manifest, self.root/'report')
        tool.assert_not_called()

    def test_cycle_and_hash(self):
        self.assets['raw']['parents'] = ['edit']
        self.assertEqual(set(self.check()['affected']), {'A', 'B'})
        self.assets['raw']['parents'] = []
        (self.root/'raw').write_bytes(b'changed')
        self.assertEqual(set(self.check()['affected']), {'A', 'B'})

    def test_missing_right_and_unsafe_path(self):
        for key, value in [('license', ' '), ('cleared', False), ('file', '../file'), ('url', 'file:///tmp')]:
            with patch.dict(self.assets['raw'], {key: value}):
                self.assertFalse(self.check()['passed'])


class Isolation(Workspace):
    def test_denials(self):
        self.file('input')
        path = self.root/'input'
        link = self.root/'alias'
        link.symlink_to(path)
        with patch.object(tools.subprocess, 'run') as run:
            for recipe, item in [('bash', path), ('media', link), ('archive', self.root)]:
                with self.assertRaises(ValueError):
                    tools.run(recipe, item)
            run.assert_not_called()
        result = tools.run('isolation', path)
        self.assertEqual(result['data'], dict(write_denied=True, network_denied=True))
        self.assertEqual(path.read_bytes(), b'input')
        self.assertEqual(tools.capabilities()['isolation']['status'], 'ok')
        with patch.object(tools.time, 'time', return_value=result['tested_at']+3601):
            self.assertEqual(tools.capabilities()['isolation']['status'], 'expired')

    def test_media(self):
        path = self.root/'اختبار.wav'
        with wave.open(str(path), 'wb') as w:
            w.setparams((1, 2, 8000, 0, 'NONE', ''))
            w.writeframes(bytes(16000))
        report = tools.run('media', path)
        self.assertEqual(report['data']['streams'][0]['codec_type'], 'audio')

    def test_archive(self):
        path = self.root/'file.zip'
        with zipfile.ZipFile(path, 'w') as z:
            z.writestr('folder/file.png', b'fixture')
        self.assertEqual(tools.run('archive', path)['data']['members'], 1)
        for name, mode, data in [('../bad.txt', 0, b''), ('a.exe', 0, b''),
                                 ('a.png', 0, b'MZ01'), ('a.txt', stat.S_IFLNK, b'file'),
                                 ('a.txt', 0o755, b''), ('/bad.png', 0, b'')]:
            with self.subTest(name=name), zipfile.ZipFile(path, 'w') as z:
                info = zipfile.ZipInfo(name)
                info.external_attr = mode << 16
                z.writestr(info, data)
            with self.assertRaises(ValueError):
                tools.run('archive', path)
