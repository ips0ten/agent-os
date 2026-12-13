"""أعد تشغيل الأسئلة التاريخية فقط، على نسخة مؤقتة من الفهرس."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from expert_graph.benchmark import tool_args
from expert_graph.retrieval import Retriever


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    assets = ROOT / '.expert-graph'
    db = assets / 'knowledge.sqlite'
    wal = assets / 'knowledge.sqlite-wal'
    def frozen():
        assert not wal.exists() or wal.stat().st_size == 0
        assert digest(db) == '9d669d18fb4ff879d0d21bb7285792f7412c0f098723c1c6cb1f6e001cfdd509'
    frozen()
    data = ROOT / 'expert_graph/data'
    def records(name):
        return list(map(json.loads, (data / name).read_text().splitlines()))
    sources = {s['id']: s for s in records('seed.jsonl')}
    questions = records('questions.jsonl')
    audit = ROOT / '.ai/rag-audit/CITATION-MISMATCHES.json'
    history = json.loads(audit.read_text())
    rows = {}
    errors = Counter()
    emitted = 0
    with TemporaryDirectory() as tmp:
        clone = Path(tmp) / db.name
        shutil.copyfile(db, clone)
        assert digest(clone) == digest(db)
        engine = Retriever(clone, assets / 'model')
        for q in questions:
            expected = q['expected_ids']
            args = tool_args(q)
            out, ranked = engine.search(args, diagnostic_k=len(sources)+1)
            assert len(ranked) == len(set(ranked)) and set(ranked) <= sources.keys()
            packets = []
            for p in out['packets']:
                eid = p['evidence_id']
                s = sources[eid]
                assert p['citation'] == {**{k:s[k] for k in ('uri','revision','locator')}, 'span_hash':sha256(s['evidence'].strip().encode()).hexdigest()}
                assert eid in ranked
                packets.append(eid)
                emitted += 1
                if eid not in expected:
                    errors[q['id'], eid] += 1
            rows[q['id']] = dict(id=q['id'], language=q['language'], mode=args['mode'], expected=expected,
                expected_domains=sorted({sources[e]['domain'] for e in expected}), domains=out['domains'], status=out['status'],
                ranks={e:ranked.index(e)+1 if e in ranked else None for e in expected},
                candidate_count=len(ranked), top10=ranked[:10], packets=packets)
        engine.close()
    frozen()
    assert len(rows) == len(questions) == history['questions'] == 150
    assert emitted == history['packets'] == 135
    assert errors == Counter((r['question_id'],r['returned']) for r in history['mismatch_details'])
    assert sum(errors.values()) == history['mismatches'] == 21
    cases = sorted({qid for qid,_ in errors})
    pairs = {}
    for qid in cases:
        r = rows[qid]
        if not r['expected']:
            continue
        pool = [s for s in rows.values() if s['expected_domains']==r['expected_domains'] and s['language']==r['language'] and len(s['expected'])==len(r['expected']) and sorted(s['packets'])==sorted(s['expected'])]
        pairs[qid] = min(pool,key=lambda s:(-len(set(s['expected']) & set(r['expected'])), s['id']))['id'] if pool else None
    selected = set(cases) | {k for k in pairs.values() if k}
    neg = [r for r in rows.values() if not r['expected']]
    return dict(hashes={str(f.relative_to(ROOT)):digest(f) for f in [db,data/'questions.jsonl',data/'seed.jsonl',audit,ROOT/'expert_graph/retrieval.py',ROOT/'expert_graph/benchmark.py']},
        totals=dict(questions=len(rows),packets=emitted,wrong_packets=sum(errors.values()),wrong_questions=len(cases),negative=len(neg),negative_accepted=sum(bool(r['packets']) for r in neg)),
        controls=pairs, rows=[rows[k] for k in sorted(selected)])


if __name__ == '__main__':
    print(json.dumps(main(),ensure_ascii=False,indent=2))
