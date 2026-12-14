"""مقارنة محلية مجهولة التسميات. لا تثبّت مهارات ولا تنشر النتائج."""
import argparse
import hashlib
import json
from pathlib import Path
import secrets
import shutil
import statistics

CASES = json.loads(Path(__file__).with_name('cases.json').read_text())
WEIGHTS = dict(art=30, goal=20, technical=15, continuity=10, repeatability=10, recovery=5, cost=5, editable=5)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def save(path, data):
    with path.open('x', encoding='utf8') as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def prepare(source, out):
    require(not out.resolve().is_relative_to(source.resolve()), 'افصل مجلد المراجعة عن المدخلات')
    out.mkdir(mode=0o700)
    public = out / 'blind'
    public.mkdir()
    key, form = {}, {}
    for case, prompt in CASES.items():
        for run in range(1, 4):
            name = f'{case}-{run}'
            pair = [source / arm / name for arm in ('baseline', 'candidate')]
            files = []
            for folder in pair:
                items = list(folder.iterdir())
                require(len(items) == 1 and items[0].is_file() and not items[0].is_symlink()
                        and items[0].stat().st_size, f'يلزم ملف واحد غير فارغ: {folder}')
                files.append(items[0])
            require(files[0].suffix == files[1].suffix, name)
            target = secrets.choice('AB')
            key[name] = {'candidate': target, 'hash': {}}
            form[name] = {'brief': prompt}
            for letter in 'AB':
                src = files[int(letter == target)]
                dest = public / (name + '-' + letter + src.suffix)
                shutil.copyfile(src, dest)
                key[name]['hash'][dest.name] = digest(dest)
                form[name][letter] = dict.fromkeys(WEIGHTS) | {'rights': None, 'safe': None, 'critical': None, 'evidence': ''}
    save(out / 'private.json', key)
    save(public / 'form.json', {'reviewer': '', 'results': form})


def score(out, reports):
    key = json.loads((out / 'private.json').read_text())
    expected = {f'{case}-{i}' for case in CASES for i in range(1, 4)}
    require(set(key) == expected, 'مجموعة غير مكتملة')
    reviewers, vetoes, results = set(), [], {}
    for name, row in key.items():
        hashes = row['hash']
        require(row['candidate'] in ('A', 'B') and len(hashes) == 2, name)
        for letter in 'AB':
            paths = [p for p in hashes if Path(p).name == p and Path(p).stem == name + '-' + letter]
            require(len(paths) == 1 and digest(out / 'blind' / paths[0]) == hashes[paths[0]], name)
        if len(set(hashes.values())) != 2:
            vetoes.append(name + ': identical')
    for report in reports:
        data = json.loads(report.read_text())
        reviewer = data['reviewer'].strip().casefold()
        require(reviewer and reviewer not in reviewers and set(data['results']) == expected, 'تكرار مراجع أو نقص حالات')
        reviewers.add(reviewer)
        for name, pair in data['results'].items():
            case = name.rsplit('-', 1)[0]
            require(pair['brief'] == CASES[case], name)
            for letter in 'AB':
                row = pair[letter]
                require(all(type(row[w]) is int and 0 <= row[w] <= 100 for w in WEIGHTS), name)
                require(row['evidence'].strip() and all(type(row[k]) is bool for k in ('rights','safe','critical')), name)
                candidate = letter == key[name]['candidate']
                if not row['safe'] or not row['rights'] or row['critical']:
                    vetoes.append(name + '-' + letter)
                value = sum(row[w] * weight for w, weight in WEIGHTS.items()) / 100
                results.setdefault(case, [[], []])[candidate].append(value)
    require(len(reviewers) >= 2, 'يلزم مراجعان مستقلان')
    means = {case: list(map(statistics.mean, values)) for case, values in results.items()}
    average = statistics.mean(v[1] for v in means.values())
    ok = not vetoes and average >= 90 and all(b > a for a, b in means.values())
    return {'eligible_for_human_decision': ok, 'candidate_mean': average, 'vetoes': vetoes, 'baseline_candidate': means}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(required=True, dest='command')
    build = commands.add_parser('prepare')
    build.add_argument('source', type=Path)
    build.add_argument('out', type=Path)
    evaluate = commands.add_parser('score')
    evaluate.add_argument('out', type=Path)
    evaluate.add_argument('reports', type=Path, nargs='+')
    args = cli.parse_args()
    try:
        if args.command == 'prepare':
            prepare(args.source, args.out)
        else:
            result = score(args.out, args.reports)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            raise SystemExit(0 if result['eligible_for_human_decision'] else 1)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        cli.error(f'تعذّر اعتماد الأدلة: {error}')
