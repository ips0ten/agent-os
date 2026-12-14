"""تُشتق العتبة من سلبيات التطوير فقط، قبل تشغيل مجموعة المقارنة."""
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
DEV_SHA='0b7b0d44be6f2fa21df02be73b1fb5781d31ba89bf0a6f6e019942167a300f34'


def cutoff(trials):
    scores=[t['best'] for t in trials if not t['positive'] and t['best'] is not None]
    if not scores:raise ValueError('لا توجد سلبيات قابلة للقياس')
    return max(scores)


def main():
    from expert_search import Candidates,REVISION
    raw=(HERE/'development.jsonl').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DEV_SHA:raise ValueError('تغيّرت عينة المعايرة')
    dev=[json.loads(line) for line in raw.splitlines()]
    model=Candidates()
    corpus={row['span_hash'] for row in model.rows}
    trials=[]
    for case in dev:
        target=case['span_hash']
        if target and target not in corpus:raise ValueError('شاهد التطوير غير متاح')
        ranked=model.rank(case['query'])
        trials.append(dict(lang=case['lang'],positive=bool(target),
                           best=max((r['score'] for r in ranked),default=None),
                           target=next((r['score'] for r in ranked if r['span_hash']==target),None)))
    threshold=cutoff(trials)
    policy=dict(corpus=model.key,model_revision=REVISION,development=DEV_SHA,cutoff=threshold)
    for path,data in [(HERE/'calibration.json',trials),(ROOT/'config/v3-cutoff.json',policy)]:
        with path.open('x') as out:print(json.dumps(data,indent=2),file=out)
    print(policy)
    print('dev target within cutoff and margin',sum(t['target'] is not None and t['target']>threshold and t['target']>=t['best']-2 for t in trials))


if __name__=='__main__':main()
