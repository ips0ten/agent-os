"""مقارنة مزدوجة على نسخة محلية؛ لا كتابة في وحدات المحرك."""
import csv
import inspect
import json
import platform
import shutil
import sys
import textwrap
import unicodedata
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from expert_graph import retrieval


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def norm(q):
    return ' '.join(unicodedata.normalize('NFKC', q).casefold().split())


def measure(rows, arm):
    pos = [r for r in rows if r['expected']]
    return dict(questions=len(rows), positive=len(pos), negative=len(rows)-len(pos),
                correct=sum(len(set(r[arm]) & set(r['expected'])) for r in rows),
                wrong=sum(len(set(r[arm]) - set(r['expected'])) for r in rows),
                covered=sum(bool(r[arm]) for r in pos),
                relevant=sum(bool(set(r[arm]) & set(r['expected'])) for r in pos),
                complete=sum(set(r['expected']) <= set(r[arm]) for r in pos),
                outside=sum(bool(r[arm]) for r in rows if not r['expected']))


def main():
    if not __debug__:
        raise RuntimeError('لا تستخدم -O')
    manifest = HERE/'inputs.sha256'
    for line in manifest.read_text().splitlines():
        h, name = line.split('  ', 1)
        assert digest(ROOT/name) == h, name
    db = ROOT/'.expert-graph/knowledge.sqlite'
    wal = db.with_suffix('.sqlite-wal')
    def stable():
        assert not wal.exists() or not wal.stat().st_size
        assert digest(db) == '9d669d18fb4ff879d0d21bb7285792f7412c0f098723c1c6cb1f6e001cfdd509'
    stable()
    source = textwrap.dedent(inspect.getsource(retrieval.Retriever.search))
    anchor = 'or (dense_rank == 1 and distance <= 0.52)'
    assert source.count(anchor) == 1
    local = {}
    exec(source.replace(anchor, anchor+' or (lexical_rank <= 4 and dense_rank <= 4 and distance <= 0.59 and exact_terms >= 2)'), vars(retrieval).copy(), local)
    with (HERE/'cases.tsv').open() as f:
        cases = list(csv.DictReader(f, delimiter='\t'))
    history = [json.loads(l) for l in (ROOT/'expert_graph/data/questions.jsonl').read_text().splitlines()]
    seeds = {r['id']:r for r in map(json.loads,(ROOT/'expert_graph/data/seed.jsonl').read_text().splitlines())}
    assert len(history)==150 and len({norm(c['query']) for c in cases})==len({c['id'] for c in cases})==len(cases)
    assert not ({norm(c['query']) for c in cases} & {norm(r['query']) for r in history})
    rows = []
    with TemporaryDirectory(dir=HERE) as tmp:
        clone = Path(tmp)/db.name
        shutil.copyfile(db,clone)
        assert digest(db)==digest(clone)
        engine = retrieval.Retriever(clone,ROOT/'.expert-graph/model')
        for c in cases:
            expected = [] if c['expected']=='-' else c['expected'].split(',')
            assert set(expected)<=seeds.keys() and len(set(expected))==len(expected)
            args = dict(query=c['query'],language=c['language'],mode='deep',top_k=2,max_context_tokens=900)
            row = dict(id=c['id'],language=c['language'],expected=expected)
            for arm, search in [('control',retrieval.Retriever.search),('alternative',local['search'])]:
                out,ranked = search(engine,args,diagnostic_k=len(seeds)+1)
                if arm=='control':
                    old=(out['domains'],ranked)
                else:
                    assert old==(out['domains'],ranked)
                ids=[]
                for p in out['packets']:
                    eid=p['evidence_id']; s=seeds[eid]
                    assert p['citation']=={**{k:s[k] for k in ('uri','revision','locator')}, 'span_hash':sha256(s['evidence'].strip().encode()).hexdigest()}
                    ids.append(eid)
                assert len(set(ids))==len(ids)<=2
                assert engine.encoder.token_count(json.dumps(out,ensure_ascii=False,separators=(',',':')))<=900
                row[arm]=ids
            rows.append(row)
        engine.close()
    stable()
    slices={'all':rows, **{l:[r for r in rows if r['language']==l] for l in ('ar','en')},
            **{k:[r for r in rows if len(r['expected'])==n] for n,k in enumerate(('outside','single','multi'))}}
    metrics={k:{a:measure(v,a) for a in ('control','alternative')} for k,v in slices.items()}
    regressions=[]
    for group,arms in metrics.items():
        for k in ('correct','wrong','covered','relevant','complete','outside'):
            diff=arms['alternative'][k]-arms['control'][k]
            if (diff if k in ('wrong','outside') else -diff)>0:
                regressions.append([group,k])
    gains=metrics['all']['alternative']['correct']>metrics['all']['control']['correct']
    print(json.dumps(dict(manifest_sha256=digest(manifest),runner_sha256=digest(Path(__file__)),python=platform.python_version(),libraries={k:version(k) for k in ('onnxruntime','numpy','sqlite-vec','tokenizers')},metrics=metrics,regressions=regressions,advance=gains and not regressions,rows=rows),indent=2))


if __name__=='__main__':
    main()
