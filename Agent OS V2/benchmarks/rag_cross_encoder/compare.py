"""قارن ضابط GraphRAG بالمصنّف المحلي على SQLite مؤقتة فقط."""
import argparse
import csv
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
from importlib.metadata import version
import inspect
import json
from math import ceil
import os
from pathlib import Path
import platform
import shutil
from statistics import median
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent, indent
from time import perf_counter_ns
import unicodedata

sys.dont_write_bytecode = True
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from expert_graph import retrieval
from expert_graph.model import FILES as E5_FILES
from encoder import ASSETS, MODEL_ID, REVISION, INTRA_THREADS, MAX_BATCH, CrossEncoder, Scores, digest, require

DATA = ROOT / 'expert_graph/data'
DB = ROOT / '.expert-graph/knowledge.sqlite'
E5 = DB.parent / 'model'
DB_SHA = '9d669d18fb4ff879d0d21bb7285792f7412c0f098723c1c6cb1f6e001cfdd509'
SETS = {
    'rag_support_ablation': '5e41ca9c03d3a8ca35690a7b70e7ff8013b5b1522e301dbbb7ab2dd8ec048a90',
    'rag_ranking_ablation': 'e39abd2e4b9860b6ea7ee7202a96ccd43f133c7cd8d6626f6f1621a0f839c60f',
}
ARMS = ('control', 'cross_encoder')
THRESHOLDS = (None, -8, -6, -4, -2, 0, 2, 4, 6, 8)
EXPENSE = ('wrong', 'negative_accepted')
BENEFIT = ('correct', 'positive_emitted', 'any_correct', 'complete')
ROUNDS = 5
BUDGET_MS = 300
HEADER = 'def search(self, args, diagnostic_k=10):'
ANCHOR = '        if not grounded and len(domains) > 1:'
ENDING = '    result["timing_ms"] = round((perf_counter() - started) * 1000)'


def serialize(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def stable_source():
    wal = DB.with_suffix('.sqlite-wal')
    require(not wal.exists() or wal.stat().st_size == 0, 'WAL الأصل غير فارغ')
    require(digest(DB) == DB_SHA, 'لقطة Wave 1 لا تطابق البصمة المثبتة')


@contextmanager
def temporary_engine():
    stable_source()
    with TemporaryDirectory(dir=HERE, prefix='sqlite-') as directory:
        copy = Path(directory) / DB.name
        shutil.copyfile(DB, copy)
        require(digest(copy) == DB_SHA, 'بصمة نسخة SQLite غير مطابقة')
        started = perf_counter_ns()
        engine = retrieval.Retriever(copy, E5, strategy='control')
        init_ms = (perf_counter_ns() - started) / 1e6
        try:
            yield engine, init_ms
        finally:
            engine.close()
            stable_source()
            require(digest(copy) == DB_SHA, 'تغيّرت قاعدة التجربة')


def provenance():
    paths = [HERE / name for name in ('PLAN.md', 'encoder.py', 'compare.py')]
    paths += [DATA / name for name in ('seed.jsonl', 'questions.jsonl')]
    paths += [ROOT / 'expert_graph' / name for name in ('retrieval.py', 'db.py', 'model.py', 'contract.py')]
    paths += [ROOT / 'contracts/query_expert_graph.schema.json', DB, *(E5 / name for name in E5_FILES)]
    return {
        'sha256': {str(p.relative_to(ROOT)): digest(p) for p in paths},
        'model': dict(id=MODEL_ID, revision=REVISION, sha256=ASSETS, intra_threads=INTRA_THREADS, inter_threads=1),
        'python': platform.python_version(), 'platform': platform.platform(),
        'libraries': {name: version(name) for name in ('onnxruntime', 'tokenizers', 'numpy', 'sqlite-vec', 'jsonschema')},
    }


def jsonlines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def normalized(query):
    return ' '.join(unicodedata.normalize('NFKC', query).casefold().split())


def validate_cases(cases, n, seen, citations):
    require(len(cases) == len({r['id'] for r in cases}) == n, 'عدد الأسئلة أو المعرّفات غير مطابق')
    for case in cases:
        norm, ids = normalized(case['query']), case['expected_ids']
        require(norm and norm not in seen and case['language'] in ('ar', 'en'), 'سؤال مكرر أو فارغ أو لغة غير صالحة')
        require(set(ids) <= citations.keys() and len(set(ids)) == len(ids) <= 2, 'ملصق غير صالح')
        seen.add(norm)


def load_transfer(seen, citations):
    cases = []
    for name, expected_hash in SETS.items():
        path = ROOT / 'benchmarks' / name / 'cases.tsv'
        require(digest(path) == expected_hash, f'بصمة مجموعة النقل غير مطابقة: {name}')
        with path.open(encoding='utf-8', newline='') as file:
            group = list(csv.DictReader(file, delimiter='\t'))
        require(digest(path) == expected_hash, f'تغيّر ملف مجموعة النقل أثناء القراءة: {name}')
        for case in group:
            case['expected_ids'] = [] if case['expected'] == '-' else case['expected'].split(',')
            case['dataset'] = name
        validate_cases(group, 18, seen, citations)
        cases.extend(group)
    return cases


def args_for(case):
    return dict(query=case['query'], language=case['language'], mode='deep', top_k=2, max_context_tokens=900)


def probe():
    source = dedent(inspect.getsource(retrieval.Retriever.search))
    require(all(source.count(mark) == 1 for mark in (HEADER, ANCHOR, ENDING)), 'تغيّر موضع الربط التجريبي')
    block = source[source.index(ANCHOR):source.index(ENDING)]
    pack = 'def pack(self, args, grounded, rows, scores, language, domains, budget, result):\n'
    pack += indent(dedent(block), '    ') + '    OUTPUT.validate(result)\n    return result\n'
    search = source.replace(HEADER, 'def search(self, args, choose, diagnostic_k=10):', 1)
    search = search.replace(ANCHOR, '        grounded = choose(locals())\n' + ANCHOR, 1)
    scope = vars(retrieval).copy()
    exec(compile(search + '\n' + pack, '<rag_cross_encoder probe>', 'exec'), scope)
    return scope['search'], scope['pack']


@dataclass(frozen=True)
class Candidates:
    ids: tuple[int, ...]
    evidence: tuple[str, ...]
    scores: Scores | None

    def select(self, threshold):
        if not self.scores:
            return []
        reverse = sorted(range(len(self.ids)), key=lambda i: -self.scores.logits[i])
        return [self.ids[i] for i in reverse if threshold is None or self.scores.logits[i] >= threshold]

    def report(self):
        if not self.scores:
            return dict(ids=[], logits=[], tokens=[], truncated=[], padded_width=0)
        out = asdict(self.scores)
        del out['tokenize_ms'], out['infer_ms']
        return dict(ids=self.evidence, **out)


EMPTY = Candidates((), (), None)


def score_candidates(state, encoder):
    ranked, grounded, rows, language = (state[k] for k in ('ranked', 'grounded', 'rows', 'language'))
    allowed = set(ranked[:4]) | set(grounded[:2])
    ids = tuple(i for i in ranked if i in allowed)
    require(len(ids) == len(allowed) <= MAX_BATCH, 'نافذة المرشحين غير صالحة')
    if not ids:
        return EMPTY
    packets = ['\n'.join((rows[i]['claim'][language], *rows[i]['conditions'][language], *rows[i]['limits'][language]))
               for i in ids]
    evidence = tuple(rows[i]['id'] for i in ids)
    return Candidates(ids, evidence, encoder.score(state['query'], packets))


def verified_packets(output, engine, citations):
    ids = [p['evidence_id'] for p in output['packets']]
    require(len(ids) == len(set(ids)) <= 2, 'تجاوز حد عدد الحزم أو تكرارها')
    require(all(p['citation'] == citations[p['evidence_id']] for p in output['packets']), 'استشهاد لا يطابق البذور')
    require(engine.encoder.token_count(serialize(output)) <= 900, 'تجاوز حد توكنات الرد')
    return ids


def stable_reply(output):
    return {key: value for key, value in output.items() if key != 'timing_ms'}


def capture_history(case, engine, encoder, search, pack, citations):
    args = args_for(case)
    candidates, context = EMPTY, {}

    def observe(state):
        nonlocal candidates
        candidates = score_candidates(state, encoder)
        context.update({k: state[k] for k in ('args', 'rows', 'scores', 'language', 'domains', 'budget')})
        context['result'] = json.loads(serialize(state['result']))
        return state['grounded']

    actual, ranked = type(engine).search(engine, args)
    observed, observed_rank = search(engine, args, observe)
    require(ranked == observed_rank and stable_reply(actual) == stable_reply(observed), 'خطاف القياس غيّر الضابط')
    baseline = verified_packets(actual, engine, citations)
    alternatives = []
    for threshold in THRESHOLDS:
        if not context:
            alternatives.append(baseline)
            continue
        replay = dict(context, result=json.loads(serialize(context['result'])), grounded=candidates.select(threshold))
        alternatives.append(verified_packets(pack(engine, **replay), engine, citations))
    return dict(id=case['id'], language=case['language'], expected=case['expected_ids'], control=baseline,
                candidates=candidates.report(), rank10=ranked, alternatives=alternatives)


def fraction(a, b):
    return a / b if b else None


def quality(rows, arm):
    counts = dict.fromkeys((*EXPENSE, *BENEFIT, 'positive', 'negative', 'expected', 'abstained'), 0)
    for row in rows:
        expected, emitted = set(row['expected']), set(row[arm])
        correct = len(expected & emitted)
        counts['correct'] += correct
        counts['wrong'] += len(emitted) - correct
        counts['positive'] += bool(expected)
        counts['negative'] += not expected
        counts['expected'] += len(expected)
        counts['abstained'] += not emitted
        counts['positive_emitted'] += bool(expected and emitted)
        counts['any_correct'] += bool(correct)
        counts['complete'] += bool(expected and expected <= emitted)
        counts['negative_accepted'] += bool(emitted and not expected)
    emitted = counts['correct'] + counts['wrong']
    return dict(counts, n=len(rows), emitted=emitted, precision=fraction(counts['correct'], emitted),
                evidence_recall=fraction(counts['correct'], counts['expected']),
                positive_coverage=fraction(counts['positive_emitted'], counts['positive']),
                correct_coverage=fraction(counts['any_correct'], counts['positive']),
                completeness=fraction(counts['complete'], counts['positive']),
                negative_acceptance=fraction(counts['negative_accepted'], counts['negative']))


def coverage_loss(row):
    expected = set(row['expected'])
    if not expected:
        return False
    before, after = (set(row[arm]) for arm in ARMS)
    return bool((before and not after) or (before & expected and not after & expected)
                or (expected <= before and not expected <= after))


def sweep(history):
    trials = []
    for i, threshold in enumerate(THRESHOLDS):
        rows = [dict(row, cross_encoder=row['alternatives'][i]) for row in history]
        metrics = quality(rows, 'cross_encoder')
        losses = [row['id'] for row in rows if coverage_loss(row)]
        objective = [len(losses), -metrics['correct'], -metrics['complete'], metrics['wrong'],
                     metrics['negative_accepted'], i]
        trials.append(dict(threshold=threshold, metrics=metrics, coverage_losses=losses, objective=objective))
    return trials, min(trials, key=lambda trial: trial['objective'])['threshold']


def run_one(engine, args, search, encoder, threshold, arm):
    candidates = EMPTY

    def choose(state):
        nonlocal candidates
        candidates = score_candidates(state, encoder)
        return candidates.select(threshold)

    start = perf_counter_ns()
    if arm == 'control':
        response, rank = engine.search(args)
    else:
        response, rank = search(engine, args, choose)
    serialize(response).encode('utf-8')
    elapsed = (perf_counter_ns() - start) / 1e6
    timing = dict(request_ms=elapsed)
    if arm == 'cross_encoder' and candidates.scores:
        timing.update(tokenize_ms=candidates.scores.tokenize_ms, infer_ms=candidates.scores.infer_ms)
    return response, rank, candidates, timing


def distribution(times):
    ordered = sorted(times)
    return dict(n=len(times), median=median(ordered), p95=ordered[ceil(.95 * len(times)) - 1],
                min=ordered[0], max=ordered[-1])


def timing_summary(rows):
    report = {}
    for arm in ARMS:
        per_round = [distribution([row['time'][arm][i]['request_ms'] for row in rows]) for i in range(ROUNDS)]
        p95s = [r['p95'] for r in per_round]
        report[arm] = dict(rounds=per_round, median_p95=median(p95s), min_p95=min(p95s), max_p95=max(p95s),
                           pooled=distribution([t['request_ms'] for row in rows for t in row['time'][arm]]))
    return report


def transfer(cases, history, engine, encoder, search, threshold, citations):
    warmups = []
    for case in [c for c in history if c['expected_ids']][:2]:
        timing = {}
        for arm in ARMS:
            _, _, candidates, info = run_one(engine, args_for(case), search, encoder, threshold, arm)
            if arm == 'cross_encoder':
                require(candidates.scores is not None, 'الطلب التمهيدي لم يصل إلى ONNX')
            timing[arm] = info
        warmups.append(dict(id=case['id'], time=timing))
    rows = [dict(id=c['id'], dataset=c['dataset'], language=c['language'], expected=c['expected_ids'],
                 time={arm: [] for arm in ARMS}) for c in cases]
    loads = []
    for round_index in range(ROUNDS):
        load_before = os.getloadavg()
        for case_index, (case, row) in enumerate(zip(cases, rows, strict=True)):
            args = args_for(case)
            before = {}
            order = ARMS if (round_index + case_index) % 2 == 0 else ARMS[::-1]
            for arm in order:
                out, rank, candidates, timings = run_one(engine, args, search, encoder, threshold, arm)
                ids = verified_packets(out, engine, citations)
                checksum = sha256(serialize(stable_reply(out)).encode()).hexdigest()
                row['time'][arm].append(timings)
                key = f'{arm}_reply_sha256'
                if round_index == 0:
                    row[arm], row[key] = ids, checksum
                    if arm == 'cross_encoder':
                        row['candidates'] = candidates.report()
                        row['eligible'] = [dict(zip(candidates.ids, candidates.evidence, strict=True))[i]
                                           for i in candidates.select(threshold)]
                else:
                    require(row[key] == checksum, f'رد غير ثابت: {case["id"]}/{arm}')
                    if arm == 'cross_encoder':
                        require(row['candidates'] == candidates.report(), f'درجات غير ثابتة: {case["id"]}')
                before[arm] = (out['domains'], rank, out['generation_by_scope'])
            require(before[ARMS[0]] == before[ARMS[1]], f'تغيّر الاسترجاع أو التوجيه: {case["id"]}')
            if round_index == 0:
                row['domains'], row['rank10'], _ = before['control']
            else:
                require((row['domains'], row['rank10']) == before['control'][:2], f'ترتيب غير ثابت: {case["id"]}')
        loads.append(dict(before=load_before, after=os.getloadavg()))
    groups = {'all': rows}
    groups.update({name: [r for r in rows if r['dataset'] == name] for name in SETS})
    groups.update({lang: [r for r in rows if r['language'] == lang] for lang in ('ar', 'en')})
    groups['multi'] = [r for r in rows if len(r['expected']) > 1]
    table = {name: {arm: quality(subset, arm) for arm in ARMS} for name, subset in groups.items()}
    time = {name: timing_summary(groups[name]) for name in ('all', *SETS)}
    losses = [dict(dataset=row['dataset'], id=row['id']) for row in rows if coverage_loss(row)]
    regressions = []
    for name, metrics in table.items():
        for key in (*EXPENSE, *BENEFIT):
            delta = metrics['cross_encoder'][key] - metrics['control'][key]
            if (delta if key in EXPENSE else -delta) > 0:
                regressions.append(dict(group=name, metric=key, delta=delta))
    control, candidate = (table['all'][a]['precision'] for a in ARMS)
    within_budget = all(t['cross_encoder']['max_p95'] <= BUDGET_MS for t in time.values())
    advance = control is not None and candidate is not None and candidate > control and not (
        losses or regressions) and within_budget
    calls = [t for row in rows for t in row['time']['cross_encoder'] if 'infer_ms' in t]
    work = dict(requests_per_arm=len(rows) * ROUNDS, errors=0, encoder_calls=len(calls),
                encoder_pairs=ROUNDS * sum(len(r['candidates']['ids']) for r in rows),
                truncated_pairs=ROUNDS * sum(sum(r['candidates']['truncated']) for r in rows),
                max_pair_tokens=max(r['candidates']['padded_width'] for r in rows),
                encoder_time={key: distribution([call[key] for call in calls]) for key in ('tokenize_ms', 'infer_ms')})
    return dict(rows=rows, metrics=table, latency_ms=time, warmups=warmups, load_average=loads,
                work=work, coverage_losses=losses, regressions=regressions, deep_p95_budget_ms=BUDGET_MS,
                within_local_budget=within_budget, advance=advance)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('develop', 'transfer'))
    parser.add_argument('--development-sha256', help='بصمة مرحلة التطوير المجمدة، مطلوبة للنقل')
    opts = parser.parse_args()
    fit_path = HERE / 'development.json'
    target = fit_path if opts.phase == 'develop' else HERE / 'results.json'
    require(not target.exists(), f'رفض استبدال سجل موجود: {target.name}')
    record = provenance()
    seed = jsonlines(DATA / 'seed.jsonl')
    citations = {
        r['id']: {**{k: r[k] for k in ('uri', 'revision', 'locator')},
                  'span_hash': sha256(r['evidence'].strip().encode()).hexdigest()} for r in seed
    }
    require(len(seed) == len(citations) == 36, 'عدد البذور غير مطابق')
    history = jsonlines(DATA / 'questions.jsonl')
    seen = set()
    validate_cases(history, 150, seen, citations)
    if opts.phase == 'transfer':
        require(opts.development_sha256 and digest(fit_path) == opts.development_sha256,
                'سجل التطوير لا يطابق البصمة المجمدة')
        fit = json.loads(fit_path.read_text(encoding='utf-8'))
        require(digest(fit_path) == opts.development_sha256 and fit['provenance'] == record,
                'تغيّر سجل التطوير أو مدخلاته')
        threshold = fit['selected_threshold']
        require(threshold in THRESHOLDS, 'العتبة المجمدة غير صالحة')
        cases = load_transfer(seen, citations)
    search, pack = probe()
    started = perf_counter_ns()
    encoder = CrossEncoder()
    init_ms = (perf_counter_ns() - started) / 1e6
    with temporary_engine() as (engine, e5_init_ms):
        if opts.phase == 'develop':
            rows = [capture_history(c, engine, encoder, search, pack, citations) for c in history]
            trials, selected = sweep(rows)
            result = dict(selected_threshold=selected, trials=trials, control=quality(rows, 'control'), rows=rows)
        else:
            result = transfer(cases, history, engine, encoder, search, threshold, citations)
            result.update(selected_threshold=threshold, development_sha256=opts.development_sha256, transfer_sha256=SETS)
    require(provenance() == record, 'تغيّرت المدخلات أثناء التجربة')
    result.update(provenance=record, interface=encoder.interface(), logical_cpus=len(os.sched_getaffinity(0)),
                  startup_ms=dict(cross_encoder=init_ms, retrieval=e5_init_ms))
    rendered = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    with target.open('x', encoding='utf-8') as file:
        file.write(rendered)
    print(f'{target.name} SHA-256 {digest(target)}')


if __name__ == '__main__':
    main()
