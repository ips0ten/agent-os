"""الاحتفاظ بحكم كل زوج سابق، وتعمية الأزواج الجديدة فقط بالترتيب الأصلي نفسه."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from blind import cases,read,blind


def pairs():
    known=json.loads((HERE.parent/'judgments.json').read_text())
    for (q,old),(question,new) in zip(cases(),cases(HERE),strict=True):
        if q!=question:raise ValueError('أسئلة مختلفة')
        if not q['domain']:continue
        prior={h:i in known[q['id']] for i,h in enumerate(blind(q,old),1)}
        candidates=blind(q,new)
        yield q,prior,candidates,[h for h in candidates if h not in prior]


def prepare(folder):
    corpus={row['span_hash']:row['quote'] for row in read(HERE.parents[2]/'rag/corpus/expert-v3-hybrid.jsonl')}
    folder.mkdir(parents=True,exist_ok=False)
    batches=[[] for _ in range(4)]
    for q,_,_,fresh in pairs():
        if fresh:
            batch=(int(q['id'].split('-')[-1])-1)//30
            batches[batch].append(dict(id=q['id'],q=q['query'],criterion=q['answer'],quotes=[corpus[h] for h in fresh]))
    for i,records in enumerate(batches):
        with (folder/f'{i}.jsonl').open('x') as out:
            for record in records:print(json.dumps(record,ensure_ascii=False),file=out)
        print(i,len(records),sum(len(r['quotes']) for r in records))


def merge(folder):
    extra={}
    for i in range(4):
        expected={r['id'] for r in read(folder/f'{i}.jsonl')}
        if not expected:continue
        decisions=json.loads((folder/f'{i}.json').read_text())
        if set(decisions)!=expected or set(extra)&expected:raise ValueError(i)
        extra.update(decisions)
    result={};reused=0;added=0
    for q,known,ordered,fresh in pairs():
        decisions=extra[q['id']] if fresh else []
        if (not isinstance(decisions,list) or len(set(decisions))!=len(decisions)
                or any(type(i)!=int or not 1<=i<=len(fresh) for i in decisions)):
            raise ValueError(q['id'])
        known.update({h:i in decisions for i,h in enumerate(fresh,1)})
        result[q['id']]=[i for i,h in enumerate(ordered,1) if known[h]]
        reused+=len(ordered)-len(fresh);added+=len(fresh)
    with (HERE/'judgments.json').open('x') as out:print(json.dumps(result,sort_keys=True,indent=2),file=out)
    print('reused',reused,'additional',added)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['prepare','merge'])
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    (prepare if args.mode=='prepare' else merge)(args.folder)
