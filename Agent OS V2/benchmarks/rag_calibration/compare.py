"""مقارنة تطوير ثم نقل لمعايرة دعم GraphRAG. تعمل على نسخة SQLite مؤقتة."""
import argparse
import cProfile
from collections import Counter
from contextlib import contextmanager
import copy
import csv
from dataclasses import dataclass
from hashlib import file_digest, sha256
import inspect
import json
from math import ceil
from pathlib import Path
import platform
import pstats
import shutil
import sqlite3
from statistics import median
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent
from time import perf_counter_ns
import unicodedata
from urllib.parse import urldefrag
from importlib.metadata import version

import numpy as np
from calibration import FEATURES, L2, Model, THRESHOLDS, choose, features, fit

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from expert_graph import retrieval
from expert_graph.model import FILES

SETS = ('rag_support_ablation', 'rag_ranking_ablation')
HISTORICAL = ROOT / 'expert_graph/data/questions.jsonl'
SEEDS = HISTORICAL.with_name('seed.jsonl')
HISTORY_SIZE = 150
STATE_DIR = ROOT / '.expert-graph'
DB = STATE_DIR / 'knowledge.sqlite'
MODEL_DIR = STATE_DIR / 'model'
DB_SHA = '9d669d18fb4ff879d0d21bb7285792f7412c0f098723c1c6cb1f6e001cfdd509'
FIT_PATH = HERE / 'development.json'
ARMS = ('control', 'calibrated')
GAIN_KEYS = ('correct', 'positive_emitted', 'any_correct', 'complete')
COST_KEYS = ('wrong', 'negative_accepted')
ANCHOR = '        if not grounded and len(domains) > 1:'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def hashes(paths):
    return {str(p.relative_to(ROOT)): digest(p) for p in paths}


def common_paths():
    return [HISTORICAL, SEEDS, DB, HERE / 'PLAN.md', HERE / 'compare.py', HERE / 'calibration.py',
            *(MODEL_DIR / name for name in FILES),
            *(ROOT / 'expert_graph' / name for name in ('retrieval.py', 'db.py', 'model.py', 'contract.py')),
            ROOT / 'contracts/query_expert_graph.schema.json']


@contextmanager
def engine_snapshot():
    def stable():
        wal = DB.with_suffix('.sqlite-wal')
        require(not wal.exists() or not wal.stat().st_size, 'WAL المصدر غير فارغ')
        require(digest(DB) == DB_SHA, 'الفهرس مختلف عن لقطة Wave 1')

    stable()
    with TemporaryDirectory(dir=HERE, prefix='run-') as folder:
        snapshot = Path(folder) / DB.name
        shutil.copyfile(DB, snapshot)
        require(digest(snapshot) == DB_SHA, 'نسخ الفهرس لم يحفظ البصمة')
        stable()
        engine = retrieval.Retriever(snapshot, MODEL_DIR, strategy='control')
        try:
            yield engine
        finally:
            engine.close()
            stable()
            require(digest(snapshot) == DB_SHA, 'تغيّرت قاعدة التجربة')


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def validate(cases, expected_count, seed, seen):
    require(len(cases) == expected_count and len({c['id'] for c in cases}) == expected_count,
            'عدد الأسئلة أو المعرّفات غير مطابق')
    for case in cases:
        key, ids = normalized(case['query']), case['expected_ids']
        require(key and key not in seen and case['language'] in ('ar', 'en'), 'سؤال فارغ، أو مكرر، أو لغة غير صالحة')
        require(set(ids) <= seed.keys() and len(set(ids)) == len(ids) <= 2, 'ملصق أدلة غير صالح')
        seen.add(key)


def load_transfer(paths, historical, seed):
    seen = {normalized(case['query']) for case in historical}
    groups = {}
    for name, path in zip(SETS, paths, strict=True):
        with path.open(encoding='utf-8', newline='') as f:
            cases = list(csv.DictReader(f, delimiter='\t'))
        for case in cases:
            case['expected_ids'] = [] if case['expected'] == '-' else case['expected'].split(',')
        validate(cases, 18, seed, seen)
        groups[name] = cases
    return groups


def probe_search():
    source = dedent(inspect.getsource(retrieval.Retriever.search))
    original = 'def search(self, args, diagnostic_k=10):'
    end = '    result["timing_ms"] = round((perf_counter() - started) * 1000)'
    for anchor in (original, ANCHOR, end):
        require(source.count(anchor) == 1, 'تغيّر موضع الربط التجريبي في المحرك')
    head, tail = source.split(ANCHOR, maxsplit=1)
    block = (ANCHOR + tail).split(end, maxsplit=1)[0]
    pack = 'def pack(self, args, grounded, rows, scores, language, domains, budget, result):\n'
    pack += ''.join('    ' + line for line in dedent(block).splitlines(keepends=True)) + '    return result\n'
    instrumented = head.replace(original, 'def search(self, args, policy, diagnostic_k=10):')
    instrumented += '        grounded = policy(locals())\n' + ANCHOR + tail
    scope = dict(vars(retrieval))
    exec(compile(instrumented + '\n\n' + pack, '<rag_calibration probe>', 'exec'), scope)
    return scope['search'], scope['pack']


def window(state):
    allowed = set(state['ranked'][:4]) | set(state['grounded'][:2])
    return [i for i in state['ranked'] if i in allowed]


def candidate_ids(pool, state):
    return [state['rows'][i]['id'] for i in pool]


def matrix(state, pool):
    return features(state['query'], state['language'], state['ranked'], pool, state['rows'],
                    state['distances'], state['lexical_ranks'], state['dense_ranks'])


def args_for(case):
    return dict(query=case['query'], language=case['language'], mode='deep', top_k=2, max_context_tokens=900)


def packet_ids(output, engine, seed):
    ids = []
    for packet in output['packets']:
        eid = packet['evidence_id']
        require(packet['citation'] == seed[eid]['benchmark_citation'], f'استشهاد مختلف: {eid}')
        ids.append(eid)
    require(len(ids) == len(set(ids)) <= 2, 'تجاوز حد الحزم أو تكرارها')
    encoded = json.dumps(output, ensure_ascii=False, separators=(',', ':'))
    require(engine.encoder.token_count(encoded) <= 900, 'تجاوز ميزانية السياق')
    return ids


def row_for(case, rank, pool):
    return dict(id=case['id'], language=case['language'], expected=case['expected_ids'],
                rank10=rank[:10], pool=pool)


@dataclass
class Capture:
    context: dict
    pool: list
    x: np.ndarray
    y: np.ndarray
    row: dict

    def replay(self, engine, pack, accepted, seed):
        if not self.context:
            return []
        kwargs = dict(self.context, grounded=accepted, result=copy.deepcopy(self.context['result']))
        return packet_ids(pack(engine, **kwargs), engine, seed)


def collect(engine, case, seed, search, pack):
    context, pool, ids, x, control = {}, [], [], None, []

    def capture(state):
        nonlocal pool, ids, x, control
        keys = ('args', 'rows', 'scores', 'language', 'domains', 'budget', 'result')
        context.update({key: state[key] for key in keys})
        context['result'] = copy.deepcopy(state['result'])
        pool = window(state)
        ids, x = candidate_ids(pool, state), matrix(state, pool)
        control = [i for i in state['grounded'] if i in pool]
        return state['grounded']

    out, ranked = search(engine, args_for(case), capture)
    row = dict(row_for(case, ranked, ids), control=packet_ids(out, engine, seed))
    if x is None:
        x = np.empty((0, len(FEATURES)))
    item = Capture(context, pool, x, np.asarray([int(i in row['expected']) for i in ids]), row)
    require(item.replay(engine, pack, control, seed) == row['control'], 'ضاق نطاق الضابط عند توحيد النافذة')
    return item


def grouped_folds(rows, seed):
    parent = {eid: eid for eid in seed}

    def root(eid):
        while parent[eid] != eid:
            eid = parent[eid]
        return eid

    def link(left, right):
        parent[root(left)] = root(right)

    by_source, by_concept = {}, {}
    for eid, record in sorted(seed.items()):
        uri = urldefrag(record['uri']).url
        link(eid, by_source.setdefault(uri, eid))
        for name in ('entity', 'target'):
            if record.get(name):
                key = (record['domain'], normalized(record[name]))
                link(eid, by_concept.setdefault(key, eid))
    for row in rows:
        for left, right in zip(row['expected'], row['expected'][1:]):
            link(left, right)
    keys = [root((r['expected'] or r['pool'])[0]) if r['expected'] or r['pool'] else None for r in rows]
    counts = Counter(keys)
    assignment, loads = {}, [0] * 5
    require(len(counts) >= len(loads), 'المكوّنات غير كافية لخمس طيّات')
    for key in sorted(counts, key=lambda key: (-counts[key], key or '')):
        fold = min(range(len(loads)), key=loads.__getitem__)
        assignment[key] = fold
        loads[fold] += counts[key]
    return [assignment[key] for key in keys], counts


def ratio(a, b):
    return a / b if b else None


def metrics(rows, arm):
    total = Counter({key: 0 for key in (*GAIN_KEYS, *COST_KEYS, 'positive', 'negative', 'expected', 'abstained')})
    for row in rows:
        expected, emitted = set(row['expected']), set(row[arm])
        correct = len(expected & emitted)
        total.update(dict(correct=correct, wrong=len(emitted) - correct, expected=len(expected),
                          positive=bool(expected), negative=not expected, abstained=not emitted,
                          positive_emitted=bool(expected and emitted), any_correct=bool(correct),
                          complete=bool(expected and expected <= emitted), negative_accepted=bool(emitted and not expected)))
    return dict(total, n=len(rows), emitted=total['correct'] + total['wrong'],
                precision=ratio(total['correct'], total['correct'] + total['wrong']),
                recall=ratio(total['correct'], total['expected']), complete_rate=ratio(total['complete'], total['positive']),
                negative_accept_rate=ratio(total['negative_accepted'], total['negative']))


def paired_changes(rows, alternative='calibrated'):
    changes = []
    for row in rows:
        expected, before, after = (set(row[k]) for k in ('expected', 'control', alternative))
        lost, gained = sorted((expected & before) - after), sorted((expected & after) - before)
        if lost or gained or bool(before) != bool(after):
            changes.append(dict(dataset=row.get('dataset'), id=row['id'], lost=lost, gained=gained,
                                control_emitted=bool(before), calibrated_emitted=bool(after)))
    return changes


def regressions(before, after):
    return [key for key in GAIN_KEYS if after[key] < before[key]] + [key for key in COST_KEYS if after[key] > before[key]]


def train(engine, cases, seed, search, pack):
    captured = [collect(engine, case, seed, search, pack) for case in cases]
    rows = [item.row for item in captured]
    folds, groups = grouped_folds(rows, seed)
    scores = [None] * len(rows)
    fold_info = []

    def fit_on(items):
        return fit(np.vstack([item.x for item in items]), np.concatenate([item.y for item in items]))

    for fold in range(5):
        train_rows = [item for item, k in zip(captured, folds, strict=True) if k != fold]
        model = fit_on(train_rows)
        test_idx = [i for i, k in enumerate(folds) if k == fold]
        for i in test_idx:
            scores[i] = model.predict(captured[i].x)
        fold_info.append(dict(questions=len(test_idx), candidates=sum(len(captured[i].y) for i in test_idx),
                              positive_candidates=sum(int(captured[i].y.sum()) for i in test_idx)))
    before = metrics(rows, 'control')
    grid = []
    for cutoff in THRESHOLDS:
        scored = [dict(item.row, calibrated=item.replay(engine, pack, choose(item.pool, score, cutoff), seed))
                  for item, score in zip(captured, scores, strict=True)]
        after = metrics(scored, 'calibrated')
        failures = regressions(before, after)
        lost = sum(bool(change['lost']) for change in paired_changes(scored))
        grid.append(dict(threshold=cutoff, eligible=not (failures or lost), regressions=failures,
                         paired_loss_count=lost, **after))
    eligible = [trial for trial in grid if trial['eligible']]
    if eligible:
        selected = min(eligible, key=lambda a: (a['wrong'], a['negative_accepted'], -a['complete'],
                                                -a['correct'], -a['threshold']))
    else:
        selected = min(grid, key=lambda a: (-a['correct'], -a['complete'], a['wrong'],
                                            a['negative_accepted'], -a['threshold']))
    cutoff = selected['threshold']
    for item, score in zip(captured, scores, strict=True):
        accepted = choose(item.pool, score, cutoff)
        item.row.update(calibrated=item.replay(engine, pack, accepted, seed))
    model = fit_on(captured)
    report = dict(design=dict(features=FEATURES, l2=L2), threshold=cutoff, development_eligible=bool(eligible),
                  fit=model.json(), folds=fold_info, groups=sorted(groups.values(), reverse=True),
                  fold_by_case={r['id']: k for r, k in zip(rows, folds, strict=True)}, threshold_grid=grid,
                  oof=summary(rows), rows=rows)
    return report, model


def live_pair(engine, case, seed, search, model, cutoff, reverse):
    args, pool, judge_ms, evaluated = args_for(case), [], None, 0

    def policy(state):
        nonlocal pool, judge_ms, evaluated
        start = perf_counter_ns()
        entries = window(state)
        accepted = choose(entries, model.predict(matrix(state, entries)), cutoff)
        judge_ms = (perf_counter_ns() - start) / 1e6
        pool = candidate_ids(entries, state)
        evaluated = len(entries)
        return accepted

    observations, outputs, elapsed = {}, {}, {}
    for arm in reversed(ARMS) if reverse else ARMS:
        start = perf_counter_ns()
        out, rank = engine.search(args) if arm == 'control' else search(engine, args, policy)
        elapsed[arm] = (perf_counter_ns() - start) / 1e6
        observations[arm] = (out['domains'], rank, out['generation_by_scope'])
        outputs[arm] = packet_ids(out, engine, seed)
    require(observations['control'] == observations['calibrated'], 'تغيّر التوجيه أو الترتيب أو الجيل بين الذراعين')
    require(evaluated == len(pool) and all(set(ids) <= set(pool) for ids in outputs.values()),
            'اختلفت نافذة المرشحين أو لم تعمل البوابة على كامل النافذة')
    return dict(row_for(case, observations['control'][1], pool), **outputs, elapsed_ms=elapsed,
                judge_ms=judge_ms, judged=evaluated)


def latency(values):
    if not values:
        return None
    values = sorted(values)
    return {key: round(val, 4) for key, val in dict(n=len(values), p50=median(values),
                p95=values[ceil(len(values) * 0.95) - 1], min=values[0], max=values[-1]).items()}


def timing(rows):
    return dict(arms={arm: latency([r['elapsed_ms'][arm] for r in rows]) for arm in ARMS},
                gate=latency([r['judge_ms'] for r in rows if r['judge_ms'] is not None]),
                gate_calls=sum(r['judge_ms'] is not None for r in rows),
                classified_candidates=sum(r['judged'] for r in rows), operational_errors=0)


def summary(rows):
    table = {arm: metrics(rows, arm) for arm in (*ARMS, 'rank10', 'pool')}
    table['regressions'] = regressions(*(table[a] for a in ARMS))
    return dict(metrics=table, paired_changes=paired_changes(rows))


def development_timing(engine, cases, seed, search, model, cutoff):
    by_hash = sorted(cases, key=lambda c: sha256(c['id'].encode()).digest())
    sample, profile_sample = by_hash[:24], by_hash[24:32]
    rounds = []
    for case in sample[:4]:
        live_pair(engine, case, seed, search, model, cutoff, False)
    for run in range(5):
        measurements = [live_pair(engine, c, seed, search, model, cutoff, (i + run) % 2)
                        for i, c in enumerate(sample)]
        rounds.append(timing(measurements))
    profile = cProfile.Profile()
    with profile:
        for i, case in enumerate(profile_sample):
            live_pair(engine, case, seed, search, model, cutoff, i % 2)
    stats = pstats.Stats(profile).strip_dirs().sort_stats('tottime')
    hotspots = [dict(file=file, line=line, name=name, self_ms=round(stats.stats[key][2] * 1000, 3))
                for key in stats.fcn_list[:10] for file, line, name in [key]]
    return dict(rounds=rounds, profile_pairs=len(profile_sample), profile_total_ms=round(stats.total_tt * 1000, 3),
                hotspots=hotspots)


def transfer(engine, historical, seed, search, frozen):
    cutoff, model = frozen['threshold'], Model.load(frozen['fit'])
    require(cutoff in THRESHOLDS and frozen['design'] == dict(features=list(FEATURES), l2=L2), 'ملاءمة غير متوافقة')
    paths = [HERE.parent / name / 'cases.tsv' for name in SETS]
    pins = hashes(paths)
    groups = load_transfer(paths, historical, seed)
    rows, per_set = [], {}
    for name, cases in groups.items():
        subset = [dict(live_pair(engine, c, seed, search, model, cutoff, (i + len(rows)) % 2), dataset=name)
                  for i, c in enumerate(cases)]
        rows.extend(subset)
        per_set[name] = dict(summary(subset), timing=timing(subset))
    require(hashes(paths) == pins, 'تغيّرت بيانات النقل')
    slices = dict(all=rows, **{lang: [r for r in rows if r['language'] == lang] for lang in ('ar', 'en')},
                  multi=[r for r in rows if len(r['expected']) > 1])
    results = dict(per_set, **{name: summary(group) for name, group in slices.items()})
    totals = results['all']['metrics']
    measured = timing(rows)
    no_loss = not any(c['lost'] for c in results['all']['paired_changes'])
    before, after = (totals[arm]['precision'] for arm in ARMS)
    higher = before is not None and after is not None and after > before
    within_limit = measured['arms']['calibrated']['p95'] <= 300
    decision = dict(development_eligible=frozen['development_eligible'], precision_increased=higher,
                    no_slice_regressions=not any(r['metrics']['regressions'] for r in results.values()),
                    no_paired_loss=no_loss, within_initial_serial_latency=within_limit)
    return dict(transfer_inputs_sha256=pins, threshold=cutoff, groups=results, timing=measured,
                decision=decision, advance=all(decision.values()), rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('train', 'transfer'))
    phase = parser.parse_args().phase
    paths = common_paths()
    pinned = hashes(paths)
    historical = read_jsonl(HISTORICAL)
    seed = {r['id']: r for r in read_jsonl(SEEDS)}
    validate(historical, HISTORY_SIZE, seed, set())
    for row in seed.values():
        row['benchmark_citation'] = dict({k: row[k] for k in ('uri', 'locator', 'revision')},
                                         span_hash=sha256(row['evidence'].strip().encode()).hexdigest())
    search, pack = probe_search()
    versions = dict(python=platform.python_version(), sqlite=sqlite3.sqlite_version,
                    **{k: version(k) for k in ('numpy', 'onnxruntime', 'sqlite-vec', 'tokenizers', 'jsonschema')})
    if phase == 'transfer':
        fit_hash = digest(FIT_PATH)
        frozen = json.loads(FIT_PATH.read_text(encoding='utf-8'))
        require(frozen['phase'] == 'train' and frozen['common_inputs_sha256'] == pinned
                and frozen['versions'] == versions, 'لا تطابق الملاءمة المجمدة المدخلات أو البيئة')
        require(digest(FIT_PATH) == fit_hash, 'تغيّرت الملاءمة عند قراءتها')
    with engine_snapshot() as engine:
        if phase == 'train':
            report, model = train(engine, historical, seed, search, pack)
            report['repeated_timing'] = development_timing(engine, historical, seed, search, model, report['threshold'])
        else:
            report = transfer(engine, historical, seed, search, frozen)
            require(digest(FIT_PATH) == fit_hash, 'تغيّرت الملاءمة أثناء النقل')
            report['frozen_fit_sha256'] = fit_hash
    require(hashes(paths) == pinned, 'تغيّرت المدخلات المشتركة أثناء التشغيل')
    print(json.dumps(dict(phase=phase, versions=versions, common_inputs_sha256=pinned, **report),
                     ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
