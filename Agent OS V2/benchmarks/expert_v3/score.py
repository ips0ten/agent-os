"""حساب المقاييس من نتائج محفوظة وتحكيم معمى، بلا تشغيل نموذج."""
from blind import HERE,read,cases,blind
from collections import Counter
from statistics import median
from math import ceil
import json

def summarize(folder=HERE):
    domains=json.loads((HERE.parents[1]/'config/domains.json').read_text())['skills']
    corpus='expert-v3-hybrid.jsonl' if folder==HERE/'pr13' else 'expert-v3.jsonl'
    source={x['span_hash']:x for x in read(HERE.parents[1]/'rag/corpus'/corpus)}
    judged=json.loads((folder/'judgments.json').read_text())
    tally=[]
    for q,row in cases(folder):
        expected=domains.get(q['domain'],q['domain']);hits=[h for h,s in row['hits']]
        if len(hits)>10 or len(set(hits))!=len(hits) or not all(h in source for h in hits):raise ValueError(q['id'])
        choices=judged[q['id']] if expected else []
        if len(set(choices))!=len(choices) or any(type(i)!=int or not 1<=i<=len(hits) for i in choices):raise ValueError(q['id'])
        useful={blind(q,row)[i-1] for i in choices}
        tally.append(dict(id=q['id'],lang=q['lang'],domain=q['domain'],ms=row['ms'],positive=int(bool(expected)),hit=int(bool(useful)),
                          route=int(bool(hits) and source[hits[0]]['domain']==expected),leak=int(not expected and bool(hits)),
                          returned=min(3,len(hits)),supported=len(useful.intersection(hits[:3])),first=int(bool(hits) and hits[0] in useful)))
    def group(rows):
        ms=sorted(x['ms'] for x in rows);n=len(ms)
        return dict(n=n,**{key:sum(x[key] for x in rows) for key in ('positive','hit','route','leak','returned','supported','first')},median=median(ms),p95=ms[ceil(.95*n)-1])
    return {'all':group(tally),**{s:group([x for x in tally if s in (x['domain'],x['lang'])]) for s in sorted({x['domain'] for x in tally if x['domain']}|{'ar','en'})},'misses':[r['id'] for r in tally if r['positive'] and not r['hit']]}

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--hybrid',action='store_true')
    print(json.dumps(summarize(HERE/'pr13' if parser.parse_args().hybrid else HERE),indent=2))
