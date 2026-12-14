"""اختبار مقفل؛ لا يمرر للمحرك سوى السؤال."""
import hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from expert_search import Baseline,Expert

def read_questions():
    raw=(HERE/'questions.jsonl').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='6c54aa2496217413dc77fe775cdf9842f3dc98b76bb59ae15109275762f66b02':raise ValueError('تغيّرت الأسئلة')
    return [json.loads(s) for s in raw.splitlines()]

def main(folder,hybrid=False):
    questions=read_questions();start=time.perf_counter();engine=Expert() if hybrid else Baseline();load_ms=1000*(time.perf_counter()-start)
    expected='e80dc5f06c68240a6c5d94c463abd4b45e863c50357e4ad4abf905657868b3d4' if hybrid else 'c5ff6a9e1c5cbb387a1a1d896eeb794311a8a26d04ffd9df0373c2b25be7a160'
    if engine.key!=expected:raise ValueError('دفعة أخرى')
    if any(q['query'].casefold() in r['quote'].casefold() for q in questions for r in engine.rows):raise ValueError('سؤال منسوخ')
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/'ranking.jsonl').open('x') as out:
        for i,q in enumerate(questions):
            start=time.perf_counter_ns();hits=engine.search(q['query']);ms=(time.perf_counter_ns()-start)/1e6
            row=dict(id=q['id'],ms=round(ms,3),hits=[(h['span_hash'],h['score']) for h in hits])
            print(json.dumps(row),file=out,flush=True)
            if not i%25:print(i,ms,flush=True)
    print('load_ms',load_ms)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--hybrid',action='store_true')
    args=parser.parse_args()
    main(args.folder,args.hybrid)
