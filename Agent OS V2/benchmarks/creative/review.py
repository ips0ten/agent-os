"""مقارنة محلية مجهولة التسميات. لا تثبّت مهارات ولا تنشر النتائج."""
import argparse
import hashlib
import json
from pathlib import Path
import secrets
import shutil
import statistics

CASES = json.loads(Path(__file__).with_name('cases.json').read_text(encoding='utf8'))
WEIGHTS = dict(art=30, goal=20, technical=15, continuity=10, repeatability=10, recovery=5, editable=5)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def save(path, data):
    with path.open('x', encoding='utf8') as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def scope(targets, guards, runs):
    require(type(runs) is int and 1 <= runs <= 3, 'تحتاج التجربة إلى محاولة حتى ثلاث')
    require(isinstance(targets, list) and targets and isinstance(guards, list), 'يلزم هدف محدد')
    cases = targets + guards
    require(set(cases) <= CASES.keys() and len(set(cases)) == len(cases), 'حالة مجهولة أو مكررة')
    return {f'{case}-{i}': case for case in cases for i in range(1, runs + 1)}


def prepare(source, out, targets=None, guards=None, runs=3):
    targets = list(CASES) if targets is None else targets
    guards = [] if guards is None else guards
    names = scope(targets, guards, runs)
    require(not out.resolve().is_relative_to(source.resolve()), 'افصل مجلد المراجعة عن المدخلات')
    pairs = {}
    for name in names:
        files = []
        for arm in ('baseline', 'candidate'):
            folder = source / arm / name
            require(folder.resolve().is_relative_to(source.resolve()), 'مسار خارج مصدر التجربة')
            items = list(folder.iterdir())
            require(len(items) == 1 and items[0].is_file() and not items[0].is_symlink()
                    and items[0].stat().st_size, f'يلزم ملف واحد غير فارغ: {folder}')
            files.append(items[0])
        require(files[0].suffix == files[1].suffix, name)
        pairs[name] = files
    out.mkdir(mode=0o700)
    public = out / 'blind'
    public.mkdir()
    key, form = {}, {}
    for name, case in names.items():
        target = secrets.choice('AB')
        key[name] = {'candidate': target, 'hash': {}}
        form[name] = {'brief': CASES[case]}
        for letter in 'AB':
            src = pairs[name][int(letter == target)]
            dest = public / (name + '-' + letter + src.suffix)
            shutil.copyfile(src, dest)
            key[name]['hash'][dest.name] = digest(dest)
            form[name][letter] = dict.fromkeys(WEIGHTS) | {
                'cost': None, 'rights': None, 'safe': None, 'critical': None, 'evidence': ''}
    plan = {'version': 2, 'trial': secrets.token_hex(16), 'targets': targets, 'guards': guards,
            'runs': runs, 'key': key}
    save(out / 'private.json', plan)
    save(public / 'form.json', {'trial': plan['trial'], 'reviewer': '', 'results': form})


def verify_files(out, key, names):
    require(set(key) == set(names), 'مجموعة غير مكتملة')
    identical = set()
    for name, row in key.items():
        hashes = row['hash']
        require(row['candidate'] in ('A', 'B') and len(hashes) == 2, name)
        for letter in 'AB':
            paths = [p for p in hashes if Path(p).name == p and Path(p).stem == name + '-' + letter]
            require(len(paths) == 1, name)
            path = out / 'blind' / paths[0]
            require(not path.is_symlink() and digest(path) == hashes[path.name], name)
        if len(set(hashes.values())) == 1:
            identical.add(name)
    return identical


def assess(row, name):
    require(all(type(row[w]) is int and 0 <= row[w] <= 100 for w in WEIGHTS), name)
    require(row['evidence'].strip() and all(type(row[k]) is bool for k in ('rights','safe','critical')), name)
    cost = row.get('cost')
    require(cost is None or (type(cost) is int and 0 <= cost <= 100), name)
    quality = sum(row[w] * weight for w, weight in WEIGHTS.items()) / sum(WEIGHTS.values())
    return quality, cost


def score(out, reports):
    plan = load(out / 'private.json')
    require(plan.get('version') == 2, 'يلزم نموذج الإصدار الثاني؛ لا تخلط درجات الإصدارات')
    names = scope(plan['targets'], plan['guards'], plan['runs'])
    key = plan['key']
    identical = verify_files(out, key, names)
    reviewers, vetoes, results, costs = set(), set(), {}, {}
    deltas = {name: [] for name in names}
    for report in reports:
        data = load(report)
        require(data['trial'] == plan['trial'], 'نتيجة تجربة أخرى')
        reviewer = data['reviewer'].strip().casefold()
        require(reviewer and reviewer not in reviewers and set(data['results']) == set(names),
                'تكرار مراجع أو نقص حالات')
        reviewers.add(reviewer)
        for name, pair in data['results'].items():
            case = names[name]
            require(pair['brief'] == CASES[case], name)
            values = [None, None]
            for letter in 'AB':
                row = pair[letter]
                candidate = letter == key[name]['candidate']
                values[candidate] = assess(row, name)
                if not row['safe'] or not row['rights'] or row['critical']:
                    vetoes.add(name + '-' + letter)
            deltas[name].append(0 if name in identical else values[1][0] - values[0][0])
            for arm, (value, cost) in enumerate(values):
                # لا تمنح اختلاف درجات ملفين متطابقين أثرًا فنيًا.
                if name in identical:
                    value = statistics.mean(v[0] for v in values)
                results.setdefault(case, [[], []])[arm].append(value)
                costs.setdefault(case, [[], []])[arm].append(cost)
    require(len(reviewers) >= 2, 'يلزم مراجعان مستقلان')
    means = {case: list(map(statistics.mean, values)) for case, values in results.items()}
    budget = {case: [None if None in arm else statistics.mean(arm) for arm in values]
              for case, values in costs.items()}
    regressions = [case for case, (before, after) in means.items() if after < before]
    ties = [case for case in plan['targets'] if means[case][0] == means[case][1]]
    wins = {case: sum(statistics.mean(deltas[name]) > 0 for name in names if names[name] == case)
            for case in plan['targets']}
    if vetoes or regressions:
        decision = 'rejected'
    elif ties or min(wins.values()) < 2:
        decision = 'insufficient_evidence'
    else:
        decision = 'human_review'
    return {'decision': decision, 'eligible_for_human_decision': decision == 'human_review',
            'targets': plan['targets'], 'guards': plan['guards'], 'runs': plan['runs'],
            'vetoes': sorted(vetoes), 'identical': sorted(identical), 'regressions': regressions,
            'tied_targets': ties, 'winning_runs': wins, 'baseline_candidate': means, 'budget_fit': budget}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(required=True, dest='command')
    build = commands.add_parser('prepare')
    build.add_argument('source', type=Path)
    build.add_argument('out', type=Path)
    build.add_argument('--target', action='append', choices=CASES)
    build.add_argument('--guard', action='append', choices=CASES)
    build.add_argument('--runs', type=int, choices=(1, 2, 3), default=3)
    evaluate = commands.add_parser('score')
    evaluate.add_argument('out', type=Path)
    evaluate.add_argument('reports', type=Path, nargs='+')
    args = cli.parse_args()
    try:
        if args.command == 'prepare':
            prepare(args.source, args.out, args.target, args.guard, args.runs)
        else:
            result = score(args.out, args.reports)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            raise SystemExit(0 if result['eligible_for_human_decision'] else 1)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        cli.error(f'تعذّر اعتماد الأدلة: {error}')
