"""تتبّع الملفات والمشتقات حتى الماستر. لا تنزيل ولا تقرير قانوني."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

FIELDS = ('url', 'author', 'license', 'version', 'retrieved', 'attribution', 'restrictions')


def check_file(root, row):
    name = row['file']
    if not isinstance(name, str) or not name or Path(name).is_absolute() or '..' in Path(name).parts:
        raise ValueError('مسار غير صالح')
    path = root/name
    if path.resolve() != path or not path.is_file():
        raise ValueError('ملف مفقود أو مرتبط')
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != row['sha256']:
            raise ValueError('بصمة مختلفة')


def check_asset(root, row):
    check_file(root, row)
    if not all(isinstance(row.get(k), str) and row[k].strip() for k in FIELDS):
        raise ValueError('بيانات الأصل غير مكتملة')
    url = urlsplit(row['url'])
    if url.scheme not in ('https', 'local') or not url.hostname or url.username or url.password:
        raise ValueError('عنوان غير صالح')
    if date.fromisoformat(row['retrieved']) > date.today() or row['cleared'] is not True:
        raise ValueError('تاريخ أو تصريح غير مقبول')
    parents = row['parents']
    if (not isinstance(parents, list) or any(not isinstance(p, str) or not p for p in parents)
            or len(set(parents)) != len(parents)):
        raise ValueError('سلسلة غير صالحة')


def audit(root, ledger):
    root = Path(root).resolve(strict=True)
    assets, masters = ledger['assets'], ledger['masters']
    if not isinstance(assets, dict) or not isinstance(masters, dict) or not masters:
        raise ValueError('دفتر غير صالح')
    if any(not isinstance(k, str) or not k.strip() for k in (*assets, *masters)):
        raise ValueError('معرّف فارغ')
    invalid, affected, manifests = {}, {}, {}
    for name, row in assets.items():
        try:
            check_asset(root, row)
        except (ValueError, KeyError, OSError, TypeError):
            invalid[name] = 'ملف أو بيانات أو تصريح'

    def lineage(name, stack):
        if name in stack or name not in assets:
            invalid[name] = 'حلقة أو أصل مفقود'
        if name in invalid:
            return {name}
        if name not in memo:
            errors = set()
            for parent in assets[name]['parents']:
                errors.update(lineage(parent, stack | {name}))
            memo[name] = errors
        return memo[name]

    memo = {}
    for name in assets:
        lineage(name, set())
    for master, row in masters.items():
        errors = set()
        try:
            check_file(root, row)
        except (ValueError, KeyError, OSError, TypeError):
            errors.add('master')
        frames, uses = row['frames'], row['uses']
        if type(frames) is not int or frames <= 0 or not isinstance(uses, list) or not uses:
            raise ValueError('ماستر دون مواضع')
        licenses = {}
        for use in uses:
            key, start, end = use['asset'], use['start'], use['end']
            if (not isinstance(key, str) or not key.strip() or type(start) is not int
                    or type(end) is not int or not 0 <= start < end <= frames):
                raise ValueError('موضع غير صالح')
            errors.update(lineage(key, set()))
            if not errors:
                asset = assets[key]
                licenses[key] = asset['license'] + ' ' + asset['version']
        if errors:
            affected[master] = sorted(errors)
        else:
            manifests[master] = dict(uses=uses, licenses=licenses, media_sha256=row['sha256'], frames=frames)
    return dict(passed=not invalid and not affected, invalid=invalid, affected=affected, manifests=manifests)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger', type=Path)
    args = parser.parse_args()
    result = audit(args.ledger.parent, json.loads(args.ledger.read_text()))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
