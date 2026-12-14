"""واجهة استعلام واحدة لـ CLI وMCP عبر مساحات LightRAG المحلية المعتمدة."""
import hashlib
import argparse
import asyncio
import json
import os
from pathlib import Path
import re
import sys
import tomllib
import urllib.request
from time import monotonic_ns

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from rag.lightrag_adapter import (DOMAIN_MAP, DOMAINS, SCHEMA_PATH, VALIDATORS,
    RetrievalError, ReviewedExcerpt, ScopedRetriever)
CONFIG_PATH=ROOT/'config/rag.toml'


def load_validators():
    return VALIDATORS


def build_unavailable_response(payload,reason):
    return dict(schema_version='1.0',status='unavailable',domains=[],generation_by_scope={},
                packets=[],gaps=[reason],timing_ms=0)


def _ollama_reachable(host):
    try:
        with urllib.request.urlopen(f'http://{host}/api/tags',timeout=1.5) as r:return r.status==200
    except OSError:return False


def _extract_keywords(query):
    words=re.findall(r'[\w.:/-]{2,}',query)
    useful=[w for w in words if w.casefold() not in {'the','and','how','what','why','في','من','على','ما','كيف','هل'}]
    tokens=useful or [query.strip()[:40]]
    return tokens[:4],tokens[:8]


async def _query_live_lightrag(request,*,working_dir,manifest_path,host):
    from lightrag import LightRAG
    from lightrag.utils import EmbeddingFunc
    from scripts.rag_index_staging import ollama_embed,noop_llm
    manifest=json.loads(manifest_path.read_text())
    workspace=manifest['workspace']
    if workspace!=manifest_path.parent.name or manifest['embedding_model']!='qwen3-embedding:0.6b' or manifest['embedding_dim']!=1024:
        raise RetrievalError('فهرس غير متوافق مع Qwen3؛ يلزم إعادة بنائه')
    reviewed={k:ReviewedExcerpt.from_record(v) for k,v in manifest['reviewed'].items()}
    async def embed(texts):
        return await asyncio.to_thread(ollama_embed,texts,model=manifest['embedding_model'],host=host)
    rag=LightRAG(working_dir=str(working_dir),workspace=workspace,llm_model_func=noop_llm,
                 embedding_func=EmbeddingFunc(embedding_dim=1024,max_token_size=512,func=embed))
    await rag.initialize_storages()
    try:
        adapter=ScopedRetriever(rag,workspace=workspace,domain=None,generation=1,reviewed=reviewed)
        return await adapter.query(request,keywords=_extract_keywords(request['query']))
    finally:
        await rag.finalize_storages()


def execute_query(request,*,config_path=CONFIG_PATH,ollama_host='127.0.0.1:11434'):
    request=dict(request)
    hint=request.get('domain_hint')
    if isinstance(hint,str):request['domain_hint']=DOMAIN_MAP.get(hint,hint)
    VALIDATORS['Input'].validate(request)
    started=monotonic_ns()
    cfg=tomllib.loads(config_path.read_text())
    engine=cfg['engine']
    paths=[ROOT/engine['workspace_root']/'v1-staging/reviewed_excerpts.json']
    paths.extend(ROOT/p/'reviewed_excerpts.json' for p in engine.get('extra_workspaces',[]))
    if not _ollama_reachable(ollama_host):
        return build_unavailable_response(request,'شغّل Ollama مؤقتًا عبر scripts/with_ollama.sh.')
    cache=ROOT/'.expert-graph/tiktoken'
    tokenizer=cache/'fb374d419588a4632f3f557e76b4b70aebbca790'
    if not tokenizer.is_file() or hashlib.sha256(tokenizer.read_bytes()).hexdigest()!='446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d':
        return build_unavailable_response(request,'جهّز قاموس tiktoken الموثق قبل الاستعلام.')
    os.environ['TIKTOKEN_CACHE_DIR']=str(cache)
    results=[]
    try:
        for path in paths:
            if not path.is_file():
                if not hint:break
                continue
            if hint:
                rows=json.loads(path.read_text())['reviewed'].values()
                if not any(DOMAIN_MAP.get(row.get('domain'))==request['domain_hint'] for row in rows):continue
            results.append(asyncio.run(_query_live_lightrag(request,working_dir=path.parents[1],manifest_path=path,host=ollama_host)))
            if not hint or results[-1]['packets']:break  # لا نجمع رتبًا من مساحات مختلفة.
    except (RetrievalError,KeyError,ValueError,OSError,RuntimeError) as err:
        return build_unavailable_response(request,'تعذر الاسترجاع أو التحقق من الإسناد: '+type(err).__name__)
    if not results:
        response=build_unavailable_response(request,'لا توجد مساحة مهيأة للمجال.')
        if hint and any(p.is_file() for p in paths):response['status']='no_evidence'
        return response
    # نختار مجموعة واحدة حتى لا نجمع ميزانيات التوكن أو نقارن رتبًا بين فهارس مختلفة.
    response=next((r for r in results if r['packets']),results[0])
    response['timing_ms']=(monotonic_ns()-started)//1_000_000
    VALIDATORS['Output'].validate(response)
    return response


def main(argv=None):
    if (argv if argv is not None else sys.argv[1:])==['--stdin']:
        from jsonschema import ValidationError
        try:print(json.dumps(execute_query(json.load(sys.stdin)),ensure_ascii=False))
        except (ValidationError,ValueError):return 2
        return 0
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--query',required=True)
    parser.add_argument('--mode',choices=('fast','deep'),default='fast')
    parser.add_argument('--domain',choices=sorted(DOMAIN_MAP))
    parser.add_argument('--top-k',type=int,default=4)
    parser.add_argument('--max-tokens',type=int,default=900)
    parser.add_argument('--language',choices=('ar','en'))
    parser.add_argument('--filters',type=json.loads,default={})
    parser.add_argument('--rerank',action='store_true')
    args=parser.parse_args(argv)
    request=dict(query=args.query,mode=args.mode,top_k=args.top_k,max_context_tokens=args.max_tokens,
                 filters=args.filters,rerank=args.rerank)
    if args.domain:request['domain_hint']=DOMAIN_MAP[args.domain]
    if args.language:request['language']=args.language
    if not VALIDATORS['Input'].is_valid(request):parser.error('طلب غير صالح؛ إعادة الترتيب متاحة في deep فقط')
    print(json.dumps(execute_query(request),ensure_ascii=False,indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())
