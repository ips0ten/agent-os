"""راقب استدعاء البحث المحلي دون تغيير كود المحرك أو إعادة تنفيذ شروطه."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from diagnose import ROOT, Retriever, digest, tool_args
from expert_graph.model import Encoder

HERE = Path(__file__).resolve().parent


def observe(engine, args):
    candidates, attempts = [], []
    limit = None

    def capture(frame, event, value):
        nonlocal limit
        if event != 'return':
            return
        if frame.f_code is Encoder.token_count.__code__:
            caller = frame.f_back
            if caller.f_code is not Retriever.search.__code__:
                return
            state = caller.f_locals
            result = state['result']
            if 'contradictions' not in result:  # قياس الحزمة قيد المحاولة، لا قياس بيانات التعارض
                attempts.append((result['packets'][-1]['evidence_id'], value, state['limit']))
        elif frame.f_code is Retriever.search.__code__:
            state = frame.f_locals
            limit = state.get('count')
            grounded = set(state.get('grounded', ()))
            for i in state.get('ranked', ()):
                candidates.append((state['rows'][i]['id'], state['lexical_ranks'].get(i),
                                   state['dense_ranks'].get(i), state['bonuses'].get(i), i in grounded))

    if sys.getprofile() is not None:
        raise RuntimeError('يتطلب التشخيص عملية مستقلة دون profiler آخر')
    sys.setprofile(capture)
    try:
        out, ranked = engine.search(args)
    finally:
        sys.setprofile(None)
    emitted = [p['evidence_id'] for p in out['packets']]
    assert ranked == [c[0] for c in candidates[:10]]
    assert emitted == [e for e, tokens, ceiling in attempts if tokens <= ceiling]
    tried = {e: (tokens, ceiling) for e, tokens, ceiling in attempts}
    assert len(tried) == len(attempts)
    rows = {}
    for rank, (e, lex, dense, bonus, supported) in enumerate(candidates, 1):
        if not supported:
            assert e not in tried
            decision = 'support_rejected'
        elif e in tried:
            decision = 'emitted' if e in emitted else 'budget_rejected'
        elif len(emitted) == limit:
            decision = 'packet_cap'
        else:
            decision = 'unobserved'
        rows[e] = dict(rank=rank, lexical=lex, dense=dense, graph_bonus=bonus, supported=supported,
                       attempt=tried.get(e), decision=decision)
    return out, ranked, rows, limit


def main():
    if not __debug__:
        raise RuntimeError('أعد التشغيل دون -O')
    history_path = HERE / 'results.json'
    assert digest(history_path) == '38302b4e89763a9c4ab80a8f776acca3a46da6a872d026f67dee506af1c06d22'
    history = json.loads(history_path.read_text())
    for name, expected in history['hashes'].items():
        assert digest(ROOT / name) == expected, name
    selected = {r['id']: r for r in history['rows']}
    assets = ROOT / '.expert-graph'
    db = assets / 'knowledge.sqlite'
    wal = db.with_suffix('.sqlite-wal')
    questions = (ROOT / 'expert_graph/data/questions.jsonl').read_text().splitlines()
    counts = {g: Counter() for g in ('positive_errors', 'controls')}
    detail, fingerprints = {}, {}
    with TemporaryDirectory() as tmp:
        clone = Path(tmp) / db.name
        assert not wal.exists() or wal.stat().st_size == 0
        shutil.copyfile(db, clone)
        assert digest(clone) == history['hashes'][str(db.relative_to(ROOT))]
        engine = Retriever(clone, assets / 'model')
        for line in questions:
            q = json.loads(line)
            qid = q['id']
            args = tool_args(q)
            normal, ranking = engine.search(args)
            traced, ranked, rows, cap = observe(engine, args)
            del normal['timing_ms'], traced['timing_ms']
            assert normal == traced and ranking == ranked, qid
            fingerprints[qid] = sha256(json.dumps([normal, ranking], sort_keys=True).encode()).hexdigest()
            if qid not in selected:
                continue
            r = selected[qid]
            emitted = [p['evidence_id'] for p in normal['packets']]
            assert (ranking, emitted, normal['domains'], normal['status']) == (r['top10'], r['packets'], r['domains'], r['status'])
            assert len(rows) == r['candidate_count'] and q['expected_ids'] == r['expected']
            assert {e: rows.get(e, {}).get('rank') for e in q['expected_ids']} == r['ranks']
            group = 'positive_errors' if qid in history['controls'] else 'controls'
            for e in q['expected_ids']:
                counts[group][rows.get(e, {}).get('decision', 'not_ranked')] += 1
            detail[qid] = dict(expected=q['expected_ids'], emitted=emitted, cap=cap, candidates=rows)
        # شاهد منفصل لا يدخل في الأعداد: خفّض ميزانية سؤال معلوم الإصدار، لا عتبة المحرك.
        probe = next(json.loads(line) for line in questions if json.loads(line)['id'] == 'gfx-clearcoat-01')
        probe_out, _, probe_rows, _ = observe(engine, {**tool_args(probe), 'max_context_tokens': 256})
        rejected = probe_rows['gfx-clearcoat']
        assert rejected['decision'] == 'budget_rejected' and rejected['attempt'][0] > rejected['attempt'][1]
        assert probe_out['status'] == 'partial' and not probe_out['packets']
        engine.close()
        assert digest(clone) == digest(db) == history['hashes'][str(db.relative_to(ROOT))]
        assert not wal.exists() or wal.stat().st_size == 0
    assert detail.keys() == selected.keys() and len(fingerprints) == 150
    return dict(expected_decisions=counts, paired_queries=len(fingerprints),
                paired_digest=sha256(json.dumps(fingerprints, sort_keys=True).encode()).hexdigest(), rows=detail)


if __name__ == '__main__':
    print(json.dumps(main(), ensure_ascii=False, indent=2))
