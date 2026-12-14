"""بناء فهرس LightRAG نصي مستقل. لا اتصالات سوى Ollama المحلي."""
import asyncio,hashlib,json,os,sys,tempfile
from pathlib import Path
from importlib.metadata import version
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from expert_corpus import ACTIVE,CAP,CORPUS,digest,reject,quality_issue
from production_rag import MODEL,embed
DATA=ROOT/'.expert-graph'

def load(stem='expert-v3'):
    if stem not in ('expert-v3', ACTIVE):raise ValueError('دفعة غير مسجلة')
    text=(CORPUS/f'{stem}.jsonl').read_text();meta=json.loads((CORPUS/f'{stem}.json').read_text())
    if digest(text)!=meta['sha256']:raise ValueError('بصمة الدفعة')
    rows=list(map(json.loads,text.splitlines()))
    if len(rows)!=meta['accepted'] or len({r['span_hash'] for r in rows})!=len(rows):raise ValueError('تكرار أو نقص')
    for row in rows:
        if reject(row['quote'],row['uri']) or digest(row['quote'])!=row['span_hash']:raise ValueError(row['locator'])
        if stem==ACTIVE and quality_issue(row['quote'],row['context_prefix'].split(' | ',3)[-1]):raise ValueError(row['span_hash'])
    if stem==ACTIVE:
        from collections import Counter
        counts=Counter(r['domain'] for r in rows)
        if counts!=meta['domains'] or len(counts)!=14 or max(counts.values())>CAP:raise ValueError('نطاق غير مطابق')
    return meta['sha256'],rows

def content(r):return r['context_prefix']+'\n'+r['quote']

def location(key):return DATA/'expert-v3'/key/'deep-v3'

async def build():
    key,rows=load(ACTIVE);target=location(key)
    if target.exists():raise FileExistsError('مساحة هذه البصمة موجودة')
    if version('lightrag-hku')!='1.5.8' or MODEL!='qwen3-embedding:0.6b':raise ValueError('إصدار غير مطابق')
    cache=DATA/'tiktoken';bpe=cache/'fb374d419588a4632f3f557e76b4b70aebbca790'
    if hashlib.sha256(bpe.read_bytes()).hexdigest()!='446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d':raise ValueError('رموز')
    os.environ['TIKTOKEN_CACHE_DIR']=str(cache)
    from lightrag import LightRAG
    from lightrag.utils import EmbeddingFunc
    from rag_index_staging import noop_llm
    async def encode(texts):return await asyncio.to_thread(embed,texts)
    target.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        rag=LightRAG(working_dir=temp,workspace=target.name,llm_model_func=noop_llm,embedding_batch_num=16,embedding_func_max_async=1,embedding_func=EmbeddingFunc(embedding_dim=1024,max_token_size=2048,func=encode))
        await rag.initialize_storages()
        try:
            for start in range(0,len(rows),48):
                batch={r['span_hash']:{'content':content(r),'file_path':r['span_hash'],'full_doc_id':r['uri']} for r in rows[start:start+48]}
                await rag.chunks_vdb.upsert(batch)
                await rag.chunks_vdb.index_done_callback()
                print('indexed',start+len(batch),flush=True)
        finally:await rag.finalize_storages()
        staged=Path(temp)/target.name
        db=staged/'vdb_chunks.json';raw=json.loads(db.read_text())
        if len(raw['data'])!=len(rows) or raw['embedding_dim']!=1024:raise ValueError('فشل مطابقة العدد')
        (staged/'manifest.json').write_text(json.dumps(dict(model=MODEL,corpus=key,index=hashlib.sha256(db.read_bytes()).hexdigest(),count=len(rows),engine=version('lightrag-hku'))))
        staged.rename(target)
if __name__=='__main__':asyncio.run(build())
