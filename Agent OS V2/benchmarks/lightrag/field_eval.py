"""تشخيص تطوير على أسئلة مشتقة من مقاطع محددة، لا عينة قبول مستقلة."""
import asyncio, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'scripts'))
from field_query import retrieve, verified, ROOT

CASES = [
 ([35], 'What per-client retry ratio does Google SRE use for overload?', 'ما نسبة طلبات إعادة المحاولة المسموحة لكل عميل عند الحمل الزائد في Google SRE؟'),
 ([63], 'Why did restoring GitHub MySQL backups from remote storage take hours?', 'لماذا استغرقت استعادة نسخ GitHub MySQL الاحتياطية من التخزين البعيد ساعات؟'),
 ([68,70], 'How did a gap in the staged rollout affect Cloudflare MCP locations?', 'لماذا لم تكتشف مراحل النشر الأولى مشكلة مراكز Cloudflare MCP؟'),
 ([105], 'How should a Kubernetes startup probe accommodate slow container startup?', 'كيف نضبط startup probe في Kubernetes لحاوية تتأخر في بدء التشغيل؟'),
 ([175], 'Can the local Android offline-first store lag behind the network and vice versa?', 'لماذا قد تتأخر البيانات المحلية عن الشبكة أو العكس في تطبيق Android offline-first؟')]

async def main():
    records = list(map(json.loads,(ROOT/'rag/corpus/field-01-staging.jsonl').read_text().splitlines()))
    assert all(verified(x) for x in records)
    questions = [(q,[records[i]['span_hash'] for i in ids]) for ids,en,ar in CASES for q in (en,ar)]
    questions.extend((q['query'],[]) for q in map(json.loads,(HERE/'holdout_batch1_160.jsonl').read_text().splitlines()) if q['domain']=='out_of_scope')
    runs = [hits async for hits in retrieve([q for q,_ in questions],0)]
    assert len(runs)==len(questions)==45
    report = {'source_verified':len(records),'development_only':True,'results':[]}
    for threshold in (0.2,0.5):
        rows=[]
        for (q,expected),hits in zip(questions,runs):
            returned=[h['span_hash'] for h in hits if h['similarity']>=threshold]
            rows.append(dict(query=q,expected=expected,returned=returned))
        positives=[r for r in rows if r['expected']]
        stats=dict(threshold=threshold,answered=sum(bool(r['returned']) for r in positives),correct_top1=sum(bool(set(r['expected'])&set(r['returned'][:1])) for r in positives),recall_hits=sum(bool(set(r['expected'])&set(r['returned'][:10])) for r in positives),leaks=sum(bool(r['returned']) for r in rows if not r['expected']))
        print(stats)
        report['results'].append(dict(stats=stats,rows=rows))
    with (HERE/'field-01-results.json').open('x') as f:
        json.dump(report,f,ensure_ascii=False,indent=2)

if __name__=='__main__':
    asyncio.run(main())
