"""إعادة تشغيل الاستبدال المجمد بإشارات فعلية بدلاً من قيم مفقودة."""
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

from fusion import replace_conservatively

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'rag_cross_encoder'))
import compare as ce


def fingerprint(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def scope_set(state, identifier):
    row = state['rows'][identifier]
    return row['domain'] in state['domains'] and ce.retrieval._matches(row, state['filters'])


def run_query(case, engine, encoder, search, pack, citations):
    args = ce.args_for(case)
    baseline, baseline_rank = engine.search(args)
    before = ce.verified_packets(baseline, engine, citations)
    if not before:
        return dict(control=[], replacement=[], candidate_count=0, supported_count=0,
                    emit_blocked=0, candidate_relations=[], latency_ms=0.0)

    traces = {}

    def observe(state):
        traces.update(state)
        return state['grounded']

    start = perf_counter()
    observed, rank = search(engine, args, observe)
    ce.require(ce.stable_reply(baseline) == ce.stable_reply(observed) and baseline_rank == rank,
               'خطاف التشخيص غيّر الضابط')
    emitted = []
    candidates = ce.score_candidates(traces, encoder)
    position = {i: n for n, i in enumerate(traces['ranked'], 1)}
    for rowid, evidence, logit in zip(candidates.ids, candidates.evidence, candidates.scores.logits, strict=True):
        lexical_rank = traces['lexical_ranks'].get(rowid)
        dense_rank = traces['dense_ranks'].get(rowid)
        emitted.append(dict(id=evidence, rank=position[rowid], logit=logit,
                            lexical_rank=lexical_rank, dense_rank=dense_rank,
                            ds_supported=bool(lexical_rank and dense_rank and lexical_rank <= 3 and dense_rank <= 3),
                            scope_compatible=scope_set(traces, rowid)))
    selected = replace_conservatively(before, emitted)
    blocked = 0
    if selected != before:
        rows = traces['rows']
        by_id = {r['id']: i for i, r in rows.items()}
        root = dict(baseline, status='no_evidence', gaps=[], packets=[])
        root.pop('contradictions', None)
        replacement = pack(engine, args, [by_id[key] for key in selected], rows,
                           traces['scores'], traces['language'], traces['domains'], traces['budget'], root)
        packed = ce.verified_packets(replacement, engine, citations)
        if len(packed) != len(before) or packed != selected:
            selected, blocked = before, 1
    return dict(control=before, replacement=selected, candidate_count=len(emitted),
                supported_count=sum(row['ds_supported'] for row in emitted), emit_blocked=blocked,
                candidate_relations=emitted, latency_ms=round((perf_counter()-start) * 1000, 3))


def main():
    seed_path = ce.DATA / 'seed.jsonl'
    seed = ce.jsonlines(seed_path)
    citations = {s['id']: {**{k:s[k] for k in ('uri','locator','revision')},
                           'span_hash': hashlib.sha256(s['evidence'].strip().encode()).hexdigest()} for s in seed}
    cases = ce.load_transfer(set(), citations)
    pins = {f.name: fingerprint(f) for f in (HERE/'LIVE-PLAN.md', HERE/'fusion.py', Path(__file__), seed_path)}
    encoder = ce.CrossEncoder()
    search, pack = ce.probe()
    rows = []
    with ce.temporary_engine() as (engine, _):
        for case in cases:
            raw = run_query({k:case[k] for k in ('query','language')}, engine, encoder, search, pack, citations)
            rows.append(dict(id=case['id'], language=case['language'], dataset=case['dataset'],
                             expected=case['expected_ids'], **raw))
    groups = {'all': rows, **{name:[r for r in rows if r['dataset']==name] for name in ce.SETS},
              **{lang:[r for r in rows if r['language']==lang] for lang in ('ar', 'en')},
              'multi':[r for r in rows if len(r['expected'])>1]}
    metrics = {g:{arm: ce.quality(v, arm) for arm in ('control','replacement')} for g,v in groups.items()}
    changed = sum(r['control'] != r['replacement'] for r in rows)
    print(json.dumps(dict(pins=pins, source=ce.provenance(), changed=changed, metrics=metrics, rows=rows),
                     ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
