import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import agent_os_mcp as mcp


class SkillsKnowledge(unittest.TestCase):
    def test_wave4c_evidence(self):
        for owner,count,arabic,query,suffix in (
            ('seo',8,'الرابط الأساسي','Lighthouse canonical links audit fails','/canonical/index.md'),
            ('localization',9,'العزل ثنائي الاتجاه','bidirectional isolate element','/bdi/index.md'),
        ):
            with self.subTest(owner=owner):
                self.assertEqual(mcp.agent_os_read(owner)['upstream_count'],count)
                local=mcp.agent_os_search(arabic,owner)
                self.assertFalse(local['fallback'])
                self.assertTrue(any(h['key'].endswith('/composition-map.md') for h in local['evidence']))
                result=mcp.agent_os_search(query,owner)
                self.assertFalse(result['fallback'])
                hit=next(h for h in result['evidence'] if h['key'].endswith(suffix))
                page=mcp.agent_os_read(hit['key'],hit['offset'])
                self.assertTrue(page['external_data'])
                text=(mcp.ROOT/hit['key']).read_bytes().decode()
                self.assertTrue(page['text'])
                self.assertTrue(text.startswith(page['text'],hit['offset']))

    def test_real_heading_jump(self):
        result=mcp.agent_os_search('loudnorm',skill='audio-post',top_k=1)
        self.assertEqual(len(result['evidence']),1)
        hit=result['evidence'][0]
        self.assertTrue(hit['key'].endswith('/ffmpeg/doc/filters.texi'))
        self.assertLessEqual(len(hit['quote']),400)
        raw=(mcp.ROOT/hit['key']).read_bytes()
        self.assertEqual(hit['offset'],raw.decode().index('@section loudnorm'))
        page=mcp.agent_os_read(hit['key'],hit['offset'])
        self.assertEqual(page['sha256'],hashlib.sha256(raw).hexdigest())
        self.assertTrue(page['text'].startswith('@section loudnorm'))
        self.assertNotIn('@section lowpass',page['text'])
        self.assertTrue(page['external_data'])

    def test_bilingual_and_publisher_skill_directories(self):
        hit=mcp.agent_os_search('تطبيع الجهارة loudnorm','audio-post',1)['evidence'][0]
        self.assertTrue(hit['key'].endswith('filters.texi'))
        self.assertIn('EBU R128',hit['quote'])
        key='skills/blender-production/references/upstream/arjun988/.claude/skills/lighting/references/horror-lighting-setups.md'
        self.assertTrue(mcp.agent_os_read(key)['external_data'])
        self.assertEqual(mcp.agent_os_search('horror lighting','blender-production')['evidence'][0]['key'],key)
        for owner in mcp.inventory()[0].values():
            lock=mcp.ROOT/'skills'/owner/'references/sources.lock.json'
            entries=json.loads(lock.read_text()) if lock.exists() else {}
            expected=sum(len(source['files']) for source in entries.values())
            self.assertEqual(mcp.agent_os_read(owner)['upstream_count'],expected,owner)
        wave4a=mcp.agent_os_search('Insecure Direct Object Reference','defensive-review',1)['evidence'][0]
        self.assertTrue(wave4a['key'].endswith('Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.md'))
        page4a=mcp.agent_os_read(wave4a['key'],wave4a['offset'])
        self.assertTrue(page4a['external_data'])
        self.assertIn('Insecure Direct Object Reference',page4a['text'])
        api4a=mcp.agent_os_search('response_model exclude','backend-and-database',1)['evidence'][0]
        self.assertTrue(api4a['key'].endswith('response-model.md'))
        api_page=mcp.agent_os_read(api4a['key'],api4a['offset'])
        self.assertGreater(api4a['offset'],0)
        self.assertTrue(api_page['external_data'])
        ai4b=mcp.agent_os_search('RunContext dependency','ai-agent-engineering',1)['evidence'][0]
        self.assertTrue(ai4b['key'].endswith('dependencies.md'))
        self.assertGreater(ai4b['offset'],0)
        self.assertTrue(mcp.agent_os_read(ai4b['key'],ai4b['offset'])['external_data'])
        de4b=mcp.agent_os_search('model contract columns data_type','data-engineering',1)['evidence'][0]
        self.assertTrue(de4b['key'].endswith('model-contracts.md'))
        self.assertGreater(de4b['offset'],0)
        self.assertTrue(mcp.agent_os_read(de4b['key'],de4b['offset'])['external_data'])

    def test_compact_document_owner(self):
        page=mcp.agent_os_read('office-document')
        self.assertEqual(page['upstream_count'],184)
        self.assertEqual({Path(k).name for k in page['references']},
                         {'composition-map.md','local-additions.md','conflict-resolution.md'})
        self.assertTrue(all('/upstream/' not in k for k in page['references']))

    def test_no_default_model(self):
        with patch('subprocess.run',side_effect=AssertionError('unexpected subprocess')):
            brief=mcp.agent_os_brief('إعلان فيديو موشن لواجهة تطبيق')
            self.assertEqual(brief['retrieval']['mode'],'fts5-bm25')
            self.assertEqual(brief['retrieval']['skill'],'video-production')
            self.assertTrue(brief['retrieval']['evidence'])
            self.assertEqual(mcp.agent_os_search('" ) * NEAR(')['mode'],'fts5-bm25')
        for args in ({'top_k':0},{'top_k':True},{'skill':'../private'},{'top_k':101}):
            with self.assertRaises(ValueError):mcp.agent_os_search('filters',**args)

    def test_incremental_scope_fallback_and_symlinks(self):
        with tempfile.TemporaryDirectory() as d,patch.object(mcp,'ROOT',Path(d).resolve()):
            root=mcp.ROOT
            with patch.dict('os.environ',{'XDG_CACHE_HOME':str(root/'cache')}):
                (root/'config').mkdir()
                (root/'config/routes.json').write_text(json.dumps({'one':'a','two':'b'}))
                for owner in ('a','b'):
                    p=root/'skills'/owner/'SKILL.md';p.parent.mkdir(parents=True);p.write_text('# needle')
                key='skills/b/references/section.md';p=root/key;p.parent.mkdir()
                p.write_bytes('مقدمة\r\n# دَقِيق\r\nx'.encode())
                def find(q):return mcp.agent_os_search(q,'a')['evidence']
                self.assertEqual([r['key'] for r in find('needle')],['a'])
                self.assertFalse(find('دقيق'))
                self.assertEqual(mcp.agent_os_search('دقيق')['evidence'][0]['key'], key)
                hit=mcp.agent_os_search('دقيق','b')['evidence'][0]
                self.assertEqual((hit['key'],hit['offset']),(key,len('مقدمة\r\n')))
                self.assertTrue(mcp.agent_os_read(key,hit['offset'])['text'].startswith('# دَقِيق'))
                p.write_text('replacement')
                self.assertFalse(mcp.agent_os_search('دقيق','b')['evidence'])
                self.assertTrue(mcp.agent_os_search('replacement','b')['evidence'])
                private=root/'private';private.write_text('confidential')
                p.unlink();p.symlink_to(private)
                self.assertFalse(mcp.agent_os_search('replacement','b')['evidence'])
                self.assertFalse(mcp.agent_os_search('confidential','b')['evidence'])
                with self.assertRaises(ValueError):mcp.agent_os_read(key)
                (p.parent/'upstream').symlink_to(root)
                self.assertFalse(mcp.agent_os_search('confidential','b')['evidence'])
