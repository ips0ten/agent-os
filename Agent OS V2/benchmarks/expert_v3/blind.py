"""تعمية المصدر والمجال والترتيب والدرجات قبل فحص الإسناد."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent

def read(path):return [json.loads(line) for line in path.read_text().splitlines()]

def blind(q,row):
    return sorted([h for h,_ in row['hits']],key=lambda h:hashlib.sha256((q['id']+h).encode()).digest())

def cases(folder=HERE):
    questions=read(HERE/'questions.jsonl');rank=read(folder/'ranking.jsonl')
    if len(questions)!=len(rank) or len(rank)!=150:raise ValueError('الناتج ناقص')
    for q,row in zip(questions,rank):
        if row['id']!=q['id']:raise ValueError('المعرف')
        yield q,row

if __name__=='__main__':
    folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True)
    rows={r['span_hash']:r['quote'] for r in read(HERE.parents[1]/'rag/corpus/expert-v3.jsonl')}
    for i,(q,row) in enumerate(cases()):
        record=dict(id=q['id'],q=q['query'],criterion=q['answer'],quotes=[rows[h] for h in blind(q,row)])
        with (folder/f'{i//30}.jsonl').open('a') as f:print(json.dumps(record,ensure_ascii=False),file=f)
