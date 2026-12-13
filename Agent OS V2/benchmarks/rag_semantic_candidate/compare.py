"""تشغيل مزدوج محلي على لقطات تطوير مثبتة؛ لا يفتح SQLite الأصلي."""
import argparse
import csv
from hashlib import sha256, file_digest
from importlib.metadata import version
import json
from math import ceil
import os
from pathlib import Path
import platform
from shutil import copyfile
from statistics import median
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from expert_graph.retrieval import Retriever

ARMS = ('control', 'semantic_facets')
SETS = {'development': 'rag_support_ablation', 'transfer': 'rag_ranking_ablation'}
REPEATS = 5


def digest(path):
    with path.open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def read_cases(folder):
    with (folder/'cases.tsv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def metrics(rows, arm):
    pos = [r for r in rows if r['expected']]
    matched = sum(len(set(r[arm]) & set(r['expected'])) for r in rows)
    emitted = sum(len(r[arm]) for r in rows)
    return {'positive': len(pos), 'negative': len(rows)-len(pos), 'correct': matched,
            'emitted': emitted, 'wrong': emitted-matched, 'precision': matched/emitted if emitted else None,
            'covered': sum(bool(r[arm]) for r in pos),
            'relevant': sum(bool(set(r['expected']) & set(r[arm])) for r in pos),
            'complete': sum(set(r['expected']) <= set(r[arm]) for r in pos),
            'outside': sum(bool(r[arm]) for r in rows if not r['expected'])}


def evaluate(rows, timing):
    slices = {'all': rows, **{lang: [r for r in rows if r['language'] == lang] for lang in ('ar','en')}}
    slices.update({name: [r for r in group if len(r['expected']) > 1]
                   for name, group in [(f'{k}_multi', v) for k,v in slices.items()]})
    scores = {k: {a: metrics(v,a) for a in ARMS} for k,v in slices.items()}
    failures = []
    for k, arms in scores.items():
        control, candidate = (arms[a] for a in ARMS)
        for metric in ('covered', 'relevant', 'complete', 'outside'):
            delta = candidate[metric] - control[metric]
            if (delta if metric == 'outside' else -delta) > 0:
                failures.append(f'{k}:{metric}')
    c,s = (scores['all'][a] for a in ARMS)
    if s['precision'] is None or s['precision'] < .95:
        failures.append('precision<95%')
    if s['correct'] < c['correct'] or (s['correct'] == c['correct'] and s['wrong'] >= c['wrong']):
        failures.append('no_quality_gain')
    if timing[ARMS[1]]['median_p95_ms'] > 300:
        failures.append('median_p95>300ms')
    return scores, failures


def summarize(times):
    cycles = []
    for sample in times:
        ordered = sorted(sample)
        cycles.append({'p50_ms': round(median(sample),3),
                       'p95_ms': round(ordered[ceil(.95*len(ordered))-1],3)})
    tails = [c['p95_ms'] for c in cycles]
    return {'cycles': cycles, 'median_p95_ms': median(tails), 'range_p95_ms': [min(tails),max(tails)]}


def run(split):
    if not __debug__:
        raise RuntimeError('لا تستخدم -O')
    folder = ROOT/'benchmarks'/SETS[split]
    source_db = ROOT/'.expert-graph/knowledge.sqlite'
    def stable():
        wal = Path(str(source_db)+'-wal')
        assert not wal.exists() or wal.stat().st_size == 0, 'WAL'
        assert digest(source_db) == '9d669d18fb4ff879d0d21bb7285792f7412c0f098723c1c6cb1f6e001cfdd509'
    stable()
    manifest = HERE/'inputs.sha256'
    for line in manifest.read_text().splitlines():
        expected, name = line.split('  ', 1)
        if split == 'development' and 'rag_ranking_ablation/' in name:
            continue
        assert digest(ROOT/name) == expected, name
    cases = read_cases(folder)
    queries = {normalized(c['query']) for c in cases}
    assert len(cases) == len(queries) == len({c['id'] for c in cases}) == 18
    if split == 'transfer':
        assert not queries.intersection(normalized(c['query']) for c in read_cases(ROOT/'benchmarks'/SETS['development']))
    historical = {r['id']: r['control'] for r in json.loads((folder/'results.json').read_text())['rows']}
    seeds = {r['id']: r for r in map(json.loads,(ROOT/'expert_graph/data/seed.jsonl').read_text().splitlines())}
    timings = {a: [[] for _ in range(REPEATS)] for a in ARMS}
    rows = []
    with TemporaryDirectory(prefix='semantic-pair-') as tmp:
        db = Path(tmp)/source_db.name
        copyfile(source_db, db)
        assert digest(db) == digest(source_db)
        engines = {a: Retriever(db, ROOT/'.expert-graph/model', strategy=a) for a in ARMS}
        for engine in engines.values():
            engine.search({'query':'assess system constraints; examine stability measures', 'mode':'deep'})
        for cycle in range(REPEATS):
            for i,c in enumerate(cases):
                expected = c['expected'].split(',') if c['expected'] != '-' else []
                assert len(set(expected)) == len(expected) and set(expected) <= seeds.keys()
                args = dict(query=c['query'], language=c['language'], mode='deep', top_k=2, max_context_tokens=900)
                row = dict(id=c['id'], language=c['language'], expected=expected, status={})
                for a in (ARMS if (cycle+i)%2 == 0 else reversed(ARMS)):
                    start = perf_counter_ns()
                    out, ranking = engines[a].search(args)
                    timings[a][cycle].append((perf_counter_ns()-start)/1e6)
                    assert engines[a].encoder.token_count(json.dumps(out, ensure_ascii=False,separators=(',',':'))) <= 900
                    ids = [p['evidence_id'] for p in out['packets']]
                    assert len(set(ids)) == len(ids) <= 2
                    assert (out['status'] == 'ok') == bool(ids)
                    for p in out['packets']:
                        s = seeds[p['evidence_id']]
                        citation = {k:s[k] for k in ('uri','locator','revision')}
                        citation['span_hash'] = sha256(s['evidence'].strip().encode()).hexdigest()
                        assert p['citation'] == citation and p['claim'] == s['claim'][c['language']]
                    if a == 'control':
                        assert ids == historical[c['id']], c['id']
                    else:
                        assert [eid for eid in ranking if eid in ids] == ids
                    row[a] = ids
                    row['status'][a] = out['status']
                    if 'domains' in row:
                        assert row['domains'] == out['domains']
                    row['domains'] = out['domains']
                if cycle:
                    assert rows[i] == row
                else:
                    rows.append(row)
        for engine in engines.values():
            engine.close()
        assert digest(db) == digest(source_db)
    stable()
    timing = {a:summarize(t) for a,t in timings.items()}
    scores, failures = evaluate(rows, timing)
    return dict(split=split, manifest_sha256=digest(manifest), repeats=REPEATS,
                environment={'python':platform.python_version(), 'cpu_affinity':len(os.sched_getaffinity(0)),
                             'libraries':{n:version(n) for n in ('onnxruntime','sqlite-vec','numpy','tokenizers')}},
                timing_scope='warm search, concurrency=1', metrics=scores, timing=timing,
                changed_pairs=sum(r[ARMS[0]] != r[ARMS[1]] for r in rows),
                failures=failures, advance=not failures, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--set', required=True, choices=SETS)
    args = parser.parse_args()
    print(json.dumps(run(args.set), ensure_ascii=False, indent=2))
