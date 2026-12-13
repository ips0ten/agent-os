import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import agent_os_mcp as mcp
from upstream import import_unit,verify


class Composition(unittest.TestCase):
    def test_copy_review_and_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve(); repo=root/'repo'; repo.mkdir()
            def git(*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
            git('init','-q');(repo/'examples').mkdir()
            text='وصفة كاملة\r\n'*7200
            (repo/'examples/a.md').write_bytes(text.encode());(repo/'bad.sh').write_text('sudo install something')
            git('add','.');git('-c','user.name=fixture','-c','user.email=test@example.invalid','commit','-qm','fixture')
            refs=root/'references';args=(repo,git('rev-parse','HEAD'),'.',refs,'demo','https://example.org/demo')
            with self.assertRaises(ValueError):import_unit(*args,apply=True)
            self.assertFalse(refs.exists())
            import_unit(*args,apply=True,exceptions={'bad.sh':'أمر تثبيت'})
            verify(refs);p=refs/'upstream/demo/examples/a.md';self.assertEqual(p.read_bytes(),text.encode())
            p.write_text('short')
            with self.assertRaises(ValueError):verify(refs)

    def test_context_opens_only_catalog_and_rules(self):
        with patch.object(mcp,'read',wraps=mcp.read) as reader:
            mcp.agent_os_context()
            self.assertEqual([c.args[0] for c in reader.call_args_list],['config/routes.json','AGENTS.md'])

    def test_paged_reference(self):
        with tempfile.TemporaryDirectory() as d,patch.object(mcp,'ROOT',Path(d).resolve()):
            root=mcp.ROOT;(root/'config').mkdir();(root/'config/routes.json').write_text(json.dumps({'test':'demo'}))
            key='skills/demo/references/upstream/source/example.py';p=root/key;p.parent.mkdir(parents=True)
            text='عربي\r\n'*11000;p.write_bytes(text.encode());offset=0;pages=[]
            while offset is not None:
                page=mcp.agent_os_read(key,offset);self.assertTrue(page['external_data']);pages.append(page['text']);offset=page['next_offset']
            self.assertEqual(''.join(pages),text)
