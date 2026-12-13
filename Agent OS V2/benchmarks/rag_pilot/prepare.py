"""تحقق من حرفية وحدات الدفعة ثم جهّز إدخالاً راجعه مقيم منفصل؛ لا فهرسة."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import sys

from fetch_sources import SOURCES

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from expert_graph.gate import GateRejected, _normalize, assess, input_sha256
from expert_graph.ingest import _json_records


UID_PREFIX = {'graphics.rendering':'pilot-gfx-', 'infra.reliability':'pilot-infra-',
              'design.accessibility':'pilot-a11y-'}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def documents(directory):
    manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf-8'))
    expected = {key:(domain, repo, path) for key, domain, repo, path in SOURCES}
    sources = {}
    for item in manifest:
        code, revision = item['id'], item['revision']
        domain, repo, path = expected[code]
        require(code not in sources and item['domain'] == domain and item['repository'] == repo and item['path'] == path,
                'هوية وثيقة مكررة أو انتساب مخالف')
        require(re.fullmatch('[a-f0-9]{40}', revision), 'إصدار غير مثبت')
        filename = code + Path(path).suffix
        require(filename == item['file'] and item['uri'] == f'https://github.com/{repo}/blob/{revision}/{path}',
                'مسار المصدر أو الرابط غير مطابق')
        data = (directory / filename).read_bytes()
        require(len(data) == item['bytes'] and sha(data) == item['sha256'], 'تغير ملف المصدر المثبت')
        sources[code] = (item, data.decode('utf-8').splitlines(keepends=True))
    require(sources.keys() == expected.keys(), 'لا بد من الوثائق الـ12 المثبتة دون إضافات')
    return sources


def anchored(item, document):
    require(set(item) == {'source_id','line_start','line_end','record'}, 'غلاف وحدة غير معروف')
    info, lines = document
    record = item['record']
    normalized = _normalize(record)
    first, last = (item[k] for k in ('line_start','line_end'))
    require(type(first) is type(last) is int and 1 <= first <= last <= len(lines), 'محدد أسطر غير صالح')
    require(normalized['domain'] == info['domain'] and normalized['id'].startswith(UID_PREFIX[info['domain']])
            and normalized['revision'] == info['revision'] and normalized['uri'] == info['uri'], 'الانتساب إلى المصدر غير مطابق')
    require(re.search(rf'(?<![\w])L{first}-L{last}(?![\w])', normalized['locator']), 'المحدد لا يطابق السطور')
    require(normalized['evidence'] in ''.join(lines[first-1:last]), 'الاقتباس ليس حرفياً داخل محدد السطور')
    return record


def candidate_batch(paths, sources):
    rows = {}
    counts = Counter()
    for path in paths:
        for item in _json_records(path):
            source = item['source_id']
            try:
                record = anchored(item, sources[source])
            except ValueError as error:
                raise ValueError(f'{source}/{item.get("record", {}).get("id", "?")}: {error}') from error
            key = record['id']
            require(key not in rows, 'معرّف وحدة مكرر')
            rows[key] = record
            counts[source] += 1
    require(counts.keys() == sources.keys() and all(1 <= n <= 8 for n in counts.values()), 'العدد خارج حدود الوثائق المثبتة')
    return rows, counts


def judged_batch(rows, judgments):
    seen = set()
    eligible, receipts, rejected = {}, {}, Counter()
    for entry in judgments:
        require(set(entry) == {'id','input_sha256','reviewer_id','judgment_ref','assessment'}, 'غلاف حكم غير معروف')
        key = entry['id']
        require(key in rows and key not in seen, 'حكم مكرر أو مجهول')
        seen.add(key)
        require(all(isinstance(entry[k],str) and entry[k].strip() for k in ('reviewer_id','judgment_ref')), 'حكم بلا مرجع')
        record = rows[key]
        fingerprint = input_sha256(record)
        require(entry['input_sha256'] == fingerprint, 'الحكم لا يطابق بصمة الوحدة')
        try:
            assess(record, evaluator=lambda _: entry['assessment'])
        except GateRejected as error:
            reason = str(error)
            require(reason in {'low_signal', 'needs_review'}, f'حكم غير قابل للاستخدام: {reason}')
            rejected[reason] += 1
            continue
        eligible[key] = record
        receipts[fingerprint] = entry['assessment']
    require(seen == rows.keys(), 'حكم ناقص لمرشّح واحد على الأقل')
    require(eligible, 'لم يصدر أي قبول قابل للفحص')
    return eligible, receipts, rejected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', required=True, type=Path)
    parser.add_argument('--candidates', required=True, type=Path, nargs='+')
    parser.add_argument('--judgments', type=Path)
    parser.add_argument('--destination', type=Path)
    opts = parser.parse_args()
    require(bool(opts.destination) == bool(opts.judgments), 'مرّر الأحكام ومجلد الإخراج معاً، أو لا تمرّر أياً منهما')
    rows, counts = candidate_batch(opts.candidates, documents(opts.sources))
    report = {'anchored': len(rows), 'per_source': counts}
    if opts.judgments:
        eligible, receipts, rejected = judged_batch(rows, _json_records(opts.judgments))
        os.umask(0o077)
        opts.destination.mkdir(mode=0o700)
        (opts.destination/'input.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in eligible.values()), encoding='utf-8')
        (opts.destination/'evaluations.json').write_text(json.dumps(receipts, ensure_ascii=False)+'\n', encoding='utf-8')
        report.update(eligible=len(eligible), rejected=rejected, published=0,
                      judgments_sha256=sha(opts.judgments.read_bytes()))
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f'تعذر فحص دفعة الوثائق: {exc}')
