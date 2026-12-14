"""اختبار مقفل؛ لا يمرر للمحرك سوى السؤال."""
import hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from expert_search import Expert

def read_questions():
    raw=(HERE/'questions.jsonl').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='6c54aa2496217413dc77fe775cdf9842f3dc98b76bb59ae15109275762f66b02':raise ValueError('تغيّرت الأسئلة')
    return [json.loads(s) for s in raw.splitlines()]

def main(folder):
    questions=read_questions();start=time.perf_counter();engine=Expert();load_ms=1000*(time.perf_counter()-start)
    if engine.key!='c5ff6a9e1c5cbb387a1a1d896eeb794311a8a26d04ffd9df0373c2b25be7a160':raise ValueError('دفعة أخرى')
    if any(q['query'].casefold() in r['quote'].casefold() for q in questions for r in engine.rows):raise ValueError('سؤال منسوخ')
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/'ranking.jsonl').open('x') as out:
        for i,q in enumerate(questions):
            start=time.perf_counter_ns();hits=engine.search(q['query']);ms=(time.perf_counter_ns()-start)/1e6
            row=dict(id=q['id'],ms=round(ms,3),hits=[(h['span_hash'],h['score']) for h in hits])
            print(json.dumps(row),file=out,flush=True)
            if not i%25:print(i,ms,flush=True)
    print('load_ms',load_ms)

if __name__=='__main__':main(Path(sys.argv[1]))
