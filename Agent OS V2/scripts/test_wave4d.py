import importlib.util
import json
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import check
import agent_os_mcp as mcp
import review_hooks
from prompt_compiler import compile_prompt

ROOT = Path(__file__).resolve().parents[1]


class Wave4D(unittest.TestCase):
    def test_card_boundary_and_invocation(self):
        def card(n, flag):
            return '---\nname: skill\ndescription: '+'س'*n+'\ncomposition: upstream-first\ndisable-model-invocation: '+flag+'\n---\n'
        check.check_card(card(1024,'true'),'skill')
        check.check_card(card(1,'false'),'skill')
        for n, flag in [(1025,'true'), (0,'false'), (4,'yes')]:
            with self.assertRaises(ValueError):
                check.check_card(card(n,flag),'skill')

    def test_owner_boundaries(self):
        for phrase, owner in [('اكتب برومبت فيديو','prompt-engineering'), ('Design a system prompt for an agent','prompt-engineering'),
                              ('خطة بنية سحابية','cloud-and-iac'), ('Power BI dashboard','data-analytics-and-bi'),
                              ('اختبر تكامل واجهة الدفع','api-and-integration-testing'),('privacy impact','privacy-and-compliance')]:
            with self.subTest(phrase=phrase):
                result=compile_prompt(phrase,search=lambda _: {'evidence':[]})
                self.assertEqual(result['owner'],owner)
                self.assertTrue(2 <= len(result['questions']) <= 4)
                if owner=='prompt-engineering':
                    self.assertIn('What Bad Looks Like',result['prompt'])
                    self.assertEqual([x['status'] for x in result['test_cases']],['not_run']*3)

    def test_explicit_route_precedes_prompt_keywords(self):
        for phrase in ('software-change: Fix caching of the system prompt','software-delivery: إصلاح محرر البرومبت'):
            self.assertEqual(compile_prompt(phrase,search=lambda _: {})['owner'],'software-delivery')

    def test_trusted_hook_copy_uses_only_configured_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'approved project'
            (root/'scripts').mkdir(parents=True)
            (root/'scripts/check.py').write_text('from pathlib import Path\nPath("checked").touch()\n')
            (root/'scripts/test_checked.py').write_text('import unittest, pathlib\nclass Checks(unittest.TestCase):\n    def test_marker(self): self.assertTrue(pathlib.Path("checked").exists())\n')
            hook=Path(tmp)/'hook.py'
            hook.write_bytes((ROOT/'scripts/review_hooks.py').read_bytes())
            for cwd,expected in [(tmp,2),(str(root),0)]:
                result=subprocess.run([sys.executable,'-I','-B',hook,'--project-root',root],
                    input=json.dumps(dict(hook_event_name='PostToolUse',tool_name='Write',cwd=cwd)),text=True,capture_output=True)
                self.assertEqual(result.returncode,expected,result.stderr)
                self.assertEqual((root/'checked').exists(),expected==0)

    def test_prompt_references(self):
        for term,suffix in [('Self-Consistency','consistency.en.mdx'),('Deterministic metrics','deterministic.md')]:
            result=mcp.agent_os_search(term,'prompt-engineering',10)
            self.assertFalse(result['fallback'])
            hit=next(row for row in result['evidence'] if row['key'].endswith(suffix))
            page=mcp.agent_os_read(hit['key'],hit['offset'])
            self.assertTrue(page['external_data'])
            self.assertTrue((ROOT/hit['key']).read_bytes().decode().startswith(page['text'],hit['offset']))

    def test_prompt_grading(self):
        folder=ROOT/'skills/prompt-engineering/references'
        spec=importlib.util.spec_from_file_location('grader',folder/'grade.py')
        grader=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(grader)
        config=json.loads((folder/'promptfooconfig.json').read_text())
        # مدخلات اصطناعية لاختبار المصحح لا لقياس نموذج.
        good=['VERIFIED','UNKNOWN','UNKNOWN']
        self.assertTrue(grader.grade(config,good)['passed'])
        self.assertFalse(grader.grade(config,good[:2]+['VERIFIED'])['passed'])
        with self.assertRaises(ValueError):
            grader.grade(config,good[:2])

    def test_pre_tool_use(self):
        def allowed(tool, **args):
            return review_hooks.pre({'tool_name':tool,'tool_input':args})
        self.assertTrue(allowed('compose_message', action='draft', subject='s',body='b'))
        self.assertFalse(allowed('compose_message', action='send', subject='s',body='b'))
        self.assertFalse(allowed('compose_message', action='draft', subject='s',body='b',send=True))
        self.assertTrue(allowed('Bash',command='pwd'))
        for command in ['rm -rf some-path','git reset --hard','pwd; echo bad','pwd\necho bad']:
            self.assertFalse(allowed('Bash',command=command))

    def test_post_tool_use(self):
        with patch.object(review_hooks.subprocess,'run') as run:
            run.side_effect=[subprocess.CompletedProcess([],rc,b'') for rc in (1,0,0)]
            self.assertFalse(review_hooks.post())
            self.assertEqual(run.call_count,3)
            self.assertIn('unittest',run.call_args.args[0])

    def test_last_wave(self):
        owners='contract-review finance-operations sales-proposals spec-and-critique project-operations customer-ops-and-onboarding cloud-and-iac api-and-integration-testing privacy-and-compliance data-analytics-and-bi prompt-engineering'
        for owner in owners.split():
            folder=ROOT/'skills'/owner
            text=(folder/'SKILL.md').read_text()
            self.assertEqual(next(x for x in text.splitlines() if x.startswith('## ')),'## Gotchas',owner)
            self.assertTrue(60<=len(text.splitlines())<=80,owner)
            self.assertTrue(20<=len((folder/'references/local-additions.md').read_text().splitlines())<=50,owner)
            for file in (folder/'references/upstream').rglob('*'):
                if file.is_file():
                    self.assertFalse(file.name.lower().startswith('readme'),file)
                    self.assertFalse(file.stat().st_mode & 0o111,file)
