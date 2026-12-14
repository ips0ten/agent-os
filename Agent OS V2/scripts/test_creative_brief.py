import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import creative_brief
import production_rag
from agent_os_mcp import dispatch


class Production(unittest.TestCase):
    def call(self,name,**args):
        r=dispatch('tools/call',{'name':name,'arguments':args})
        self.assertNotIn('isError',r)
        return json.loads(r['content'][0]['text'])

    def test_live_protocol(self):
        messages=[{'id':1,'method':'initialize','params':{}},{'id':2,'method':'tools/list'}]
        p=subprocess.run([sys.executable,'-I','-B',str(Path(__file__).with_name('agent_os_mcp.py'))],input=''.join(json.dumps(m)+'\n' for m in messages),text=True,capture_output=True,timeout=12,check=True)
        init,tools=map(json.loads,p.stdout.splitlines())
        self.assertIn('agent_os_brief',init['result']['instructions'])
        self.assertTrue({'query_expert_graph','agent_os_brief','agent_os_reference'}<={t['name'] for t in tools['result']['tools']})

    def test_missing_context_then_answers(self):
        request='بدي فيديو موشن لواجهة تطبيق'
        first=self.call('agent_os_brief',request=request)
        self.assertEqual(first['owner'],'video-production')
        self.assertTrue(first['questions'])
        again=self.call('agent_os_brief',request=request,goal='شرح البحث',audience='مصممون',format_hint='12 ثانية 9:16',assets='تجريبية')
        self.assertEqual(again['status'],'draft')
        self.assertIn('شرح البحث',again['prompt'])
        self.assertIn('مصممون',again['prompt'])
        self.assertIn('SKILL.md',again['references'])
        for row in again['retrieval']['evidence']:
            self.assertIn(row['uri'],again['prompt'])

    def test_vague_and_arabic_numerals(self):
        self.assertIsNone(self.call('agent_os_brief',request='اعمل إشي رهيب')['prompt'])
        self.assertEqual(creative_brief.identify(production_rag.normalize('إعلان عطر مدته ١٥ ثانية عمودي')),'video-master')

    def test_no_model(self):
        with patch.object(creative_brief,'INDEX',Path('/missing-agent-os-test-index')):
            result=self.call('agent_os_search',query='كيف أضبط الإضاءة في Blender؟')
            self.assertEqual(result['mode'],'concept-fallback')
            self.assertTrue(any(x['domain']=='blender-production' for x in result['evidence']))
            self.assertTrue(self.call('agent_os_search',query='ما عاصمة اليابان؟')['abstained'])

    def test_no_benchmark_prompts_in_index(self):
        rows=list(production_rag.records())
        self.assertTrue(rows)
        self.assertFalse(any('huggingface.co/datasets/' in x['uri'] and ('3DCodeBench' in x['uri'] or 'vibevideobench' in x['uri']) for x in rows))
        self.assertTrue(dispatch('tools/call',{'name':'agent_os_reference','arguments':{'name':'../../.ssh/id_rsa'}})['isError'])

    @unittest.skipUnless(production_rag.INDEX.exists(),'الفهرس المحلي غير مثبت')
    def test_installed_retrieval(self):
        reply=self.call('agent_os_search',query='كيف أصنع فيديو موشن احترافي لمنتج ثلاثي الأبعاد؟')
        self.assertEqual(reply['mode'],'qwen3-embedding:0.6b+terms')
        self.assertTrue(any(x['domain']=='video-production' for x in reply['evidence']))
        self.assertEqual(self.call('agent_os_search',query='كم عدد أقمار المشتري؟')['evidence'],[])

if __name__=='__main__':unittest.main()
