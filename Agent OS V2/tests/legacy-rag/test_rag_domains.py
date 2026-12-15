import json
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
try:
    from jsonschema import ValidationError
except ImportError:
    raise unittest.SkipTest('شغّل الاختبار ببيئة الاسترجاع')
from rag.lightrag_adapter import DOMAIN_MAP,DOMAINS,ReviewedExcerpt,ScopedRetriever,RetrievalError,VALIDATORS


class DomainContract(unittest.TestCase):
    def test_independent(self):
        for domain in ['business.growth_pricing','education.academics','growth.social_media','security.defensive']:
            self.assertEqual(DOMAIN_MAP[domain],domain)
        self.assertEqual(len(set(json.loads((ROOT/'config/routes.json').read_text()).values())-set(DOMAIN_MAP)),0)
        self.assertTrue(all(VALIDATORS['Input'].is_valid(dict(query='x',domain_hint=d)) for d in DOMAINS))
        self.assertFalse(VALIDATORS['Input'].is_valid(dict(query='x',domain_hint='unknown')))
        with self.assertRaises(KeyError):ReviewedExcerpt.from_record({'domain':'unknown'})

    def test_interval_and_missing(self):
        source=ReviewedExcerpt('uri','loc','rev','quote','candidate','today',metadata={'platform':'Web','valid_from':'2025-01-01T00:00:00Z','valid_to':'2026-01-01T00:00:00Z'})
        self.assertTrue(source.matches({'platform':'web','as_of':'2025-01-01T00:00:00Z'}))
        self.assertFalse(source.matches({'as_of':'2026-01-01T00:00:00Z'}))
        self.assertFalse(source.matches({'version':'1'}))
        self.assertFalse(VALIDATORS['Input'].is_valid({'query':'x','filters':{'bogus':1}}))


class Adapter(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.calls=[]
        self.rows={}
        for i,(domain,text,platform) in enumerate([
            ('business.growth_pricing','pricing conversion checkout','web'),
            ('education.academics','pricing conversion checkout','mobile'),
            ('education.academics','course design','web'),
            ('education.academics','pricing conversion exercise','web')]):
            self.rows[str(i)]=ReviewedExcerpt(f'https://example.org/{i}','p:1','v1',text,'candidate','2026-01-01',domain,{'platform':platform})
        async def query(q,param):
            self.calls.append(param)
            return {'status':'success','metadata':{'query_mode':param.mode},'data':{
                'references':[dict(reference_id=k,file_path=k) for k in self.rows],
                'chunks':[dict(file_path=k,reference_id=k,chunk_id='c'+k,content=v.quote) for k,v in self.rows.items()]}}
        self.adapter=object.__new__(ScopedRetriever)
        self.adapter._reviewed=dict(self.rows);self.adapter._domain=None;self.adapter._generations={'fixture':1}
        self.adapter._rag=SimpleNamespace(aquery_data=query,tokenizer=SimpleNamespace(encode=str.split))
        self.args=dict(query='pricing conversion',domain_hint='education.academics',mode='deep',top_k=1,filters={'platform':'web'})
        try:import lightrag
        except ImportError:self.skipTest('يتطلب SDK LightRAG')

    async def test_filters_then_optional_rerank(self):
        first=await self.adapter.query(self.args)
        self.assertEqual(first['packets'][0]['claim'],'course design')
        reranked=await self.adapter.query(self.args|{'rerank':True})
        self.assertEqual(reranked['domains'],['education.academics'])
        self.assertEqual(reranked['packets'][0]['claim'],'pricing conversion exercise')
        with self.assertRaises(ValidationError):await self.adapter.query(self.args|{'mode':'fast','rerank':True})

    async def test_fail_closed(self):
        for filters in [{'platform':'missing'},{'as_of':'2025-10-10T00:00:00Z'}]:
            result=await self.adapter.query(self.args|{'filters':filters})
            self.assertFalse(result['packets'])
        self.assertFalse(self.calls)
        self.adapter._domain='infra.reliability'
        self.assertEqual((await self.adapter.query(self.args))['status'],'needs_scope')
        self.assertFalse(self.calls)

    async def test_invalid_quote_rejected(self):
        self.rows['2']=self.rows['3']
        with self.assertRaises(RetrievalError):await self.adapter.query(self.args)
