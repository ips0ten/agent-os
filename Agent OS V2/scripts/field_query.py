"""استرجاع مرحلي من LightRAG مع مطابقة الفقرة بلقطة المصدر المحلية."""
import argparse
import asyncio
import json
import re
from functools import lru_cache
from pathlib import Path
from field_batch import CACHE, ROOT, digest, extract
from rag_index_staging import LightRAG, EmbeddingFunc, ollama_embed, noop_llm
from lightrag import QueryParam

WORK = ROOT/'.expert-graph/field-01'
SPACE = 'field-01'


@lru_cache(maxsize=80)
def paragraphs(uri, revision):
    data = (CACHE/digest(uri.encode())).read_bytes()
    if digest(data) != revision:
        raise ValueError('تغيّرت بصمة المصدر')
    return list(extract(uri, data))


def verified(entry):
    label, number = entry['locator'].split(':')
    if label != 'paragraph' or not number.isdecimal():
        return False
    rows = paragraphs(entry['uri'], entry['revision'])
    return int(number) < len(rows) and rows[int(number)][1] == entry['quote']


async def retrieve(queries, threshold=0.50):
    manifest = json.loads((WORK/SPACE/'reviewed_excerpts.json').read_text())
    async def embed(texts):
        return await asyncio.to_thread(ollama_embed, texts, model=manifest['embedding_model'], host='127.0.0.1:11434')
    rag = LightRAG(working_dir=str(WORK),workspace=SPACE,llm_model_func=noop_llm,
        embedding_func=EmbeddingFunc(embedding_dim=manifest['embedding_dim'],max_token_size=512,func=embed))
    await rag.initialize_storages()
    try:
        for query in queries:
            raw = await rag.aquery_data(query, QueryParam(mode='mix',top_k=10,chunk_top_k=10,
                max_total_tokens=6000,hl_keywords=[query],ll_keywords=[query],enable_rerank=False))
            if raw.get('metadata', {}).get('failure_reason') == 'no_results':
                yield []
                continue
            if raw.get('status') != 'success':
                raise RuntimeError(raw.get('message','تعذر الاسترجاع'))
            hits = await rag.chunks_vdb.query(query,top_k=10)
            scores = {h['id']:float(h['distance']) for h in hits}
            data = raw['data']
            refs = {r['reference_id']:r['file_path'] for r in data.get('references',[])}
            candidates = []
            for chunk in data.get('chunks',[]):
                path = chunk.get('file_path')
                item = manifest['reviewed'].get(path)
                if not item or refs.get(chunk.get('reference_id')) != path or chunk['content'] != item['quote']:
                    continue
                if verified(item):
                    score = scores.get(chunk['chunk_id'])
                    if score is not None:
                        candidates.append(dict(item,similarity=score,span_hash=digest(item['quote'].encode())))
            candidates.sort(key=lambda x:-x['similarity'])
            yield [x for x in candidates if x['similarity'] >= threshold]
    finally:
        await rag.finalize_storages()


def select_evidence(query, hits):
    if not hits or not re.search(r'^(?:كيف|how (?:can|do|should|to|would)\b)', query.strip(), re.I):
        return hits[:3]
    # بين أقرب ثلاثة أدلة فقط، قدّم الإجراء المشروط على وصف المفهوم.
    def actionable(hit):
        text = hit['quote']
        return bool(re.search(r'\b(?:if|when|unless)\b', text, re.I) and
                    re.search(r'\b(?:should|must|set|configure|use|avoid)\b', text, re.I))
    return sorted(hits[:3], key=actionable, reverse=True)


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query')
    args = parser.parse_args()
    lessons = json.loads((ROOT/'rag/corpus/field-01-lessons.json').read_text())
    async for hits in retrieve([args.query]):
        for hit in hits:
            if hit['span_hash'] in lessons:
                hit['local_application'] = lessons[hit['span_hash']]
        print(json.dumps({'evidence':select_evidence(args.query, hits),'abstained':not hits},ensure_ascii=False))

if __name__ == '__main__':
    asyncio.run(main())
