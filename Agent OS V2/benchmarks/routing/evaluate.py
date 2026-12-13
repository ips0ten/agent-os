#!/usr/bin/env python3
"""تدقيق تغطية حالات التوجيه وتقييم تنبؤات محفوظة محلياً."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
FIELDS = {'case_id', 'deliverable', 'owner', 'tier'}
SPECIAL = {'greeting', 'simple-question', 'greeting-plus-request'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'مفتاح مكرر: {key}')
        result[key] = value
    return result


def parse(text):
    return json.loads(text, object_pairs_hook=unique)


def rows(path, fields):
    result = {}
    for n, line in enumerate(Path(path).read_text(encoding='utf8').splitlines(), 1):
        row = parse(line)
        require(isinstance(row, dict) and row.keys() == fields, f'حقول غير مطابقة في {path}:{n}')
        i = row['case_id']
        require(isinstance(i, str) and re.fullmatch(r'r-[0-9]{3,}', i), f'معرف غير محايد: {i}')
        require(i not in result, f'معرف مكرر: {i}')
        result[i] = row
    return result


def same_ids(actual, expected):
    require(actual == expected, f'معرفات ناقصة: {sorted(expected-actual)}؛ زائدة: {sorted(actual-expected)}')


def coverage(cases, answers, routes):
    same_ids(cases.keys(), answers.keys())
    owners = {row['owner'] for row in answers.values() if row['kind'] == 'positive'}
    texts, positives, contrasts, near_miss_owners = set(), set(), set(), set()
    counts = Counter()
    for i, row in answers.items():
        kind, language = row['kind'], row['language']
        output, owner = row['deliverable'], row['owner']
        text = cases[i]['text']
        require(isinstance(text, str) and text.strip(), f'نص فارغ: {i}')
        normalized = ' '.join(text.casefold().split())
        require(normalized not in texts, f'نص مكرر: {i}')
        texts.add(normalized)
        require(language in ('ar', 'en'), f'لغة غير صالحة: {i}')
        require(re.search('[ء-ي]' if language == 'ar' else '[A-Za-z]', text), f'لغة لا تطابق النص: {i}')
        require(kind in SPECIAL | {'positive', 'near-miss'}, f'نوع غير معروف: {i}')
        require(row['tier'] == ('fast' if kind == 'greeting' else 'deep'), f'مسار غير متطابق: {i}')
        if kind in ('greeting', 'simple-question'):
            require(output is None and owner is None, f'يجب ألا يكون للحالة مالك: {i}')
        else:
            require(output in routes and owner == routes[output], f'مفتاح لا يطابق سجل الملاك: {i}')
        if kind == 'positive':
            positives.add((owner, language))
        if kind == 'near-miss':
            contrast = row.get('contrast_owner')
            require(contrast in set(routes.values()) and contrast != owner, f'مالك التباس غير صالح: {i}')
            contrasts.add(contrast)
            near_miss_owners.add(owner)
        counts[kind] += 1
    missing = {(o, lang) for o in owners for lang in ('ar', 'en')} - positives
    require(not missing, f'تغطية إيجابية ناقصة: {sorted(missing)}')
    require(owners <= near_miss_owners, f'تغطية التباس ناقصة للملاك الصحيحين: {sorted(owners-near_miss_owners)}')
    require(owners <= contrasts, f'تغطية التباس ناقصة للملاك البدلاء: {sorted(owners-contrasts)}')
    require(SPECIAL <= counts.keys(), 'حالات المسار الخاصة ناقصة')
    return {'cases': len(cases), 'owners': len(owners), 'counts': dict(sorted(counts.items())),
            'positive_owners_ar': sum(lang == 'ar' for _, lang in positives),
            'positive_owners_en': sum(lang == 'en' for _, lang in positives), 'contrast_owners': len(contrasts)}


def load(cases_path=None, answers_path=None):
    routes = parse((HERE.parents[1] / 'config/routes.json').read_text(encoding='utf8'))
    cases = rows(Path(cases_path) if cases_path else HERE / 'cases.jsonl', {'case_id', 'text'})
    answers_file = Path(answers_path) if answers_path else HERE / 'answers.json'
    answers = parse(answers_file.read_text(encoding='utf8'))['cases']
    return cases, answers, routes


def validate_predictions(path, case_ids):
    predictions = rows(path, FIELDS)
    same_ids(predictions.keys(), case_ids)
    for i, row in predictions.items():
        require(row['tier'] in ('fast', 'deep'), f'مسار غير صالح: {i}')
        for field in ('deliverable', 'owner'):
            require(row[field] is None or isinstance(row[field], str), f'{field} غير صالح: {i}')
    return predictions


def evaluate(predictions, answers, routes):
    wrong = {'deliverable': [], 'owner_lookup': [], 'tier': []}
    unknown = []
    for i, expected in answers.items():
        actual = predictions[i]
        for field in ('deliverable', 'tier'):
            if actual[field] != expected[field]:
                wrong[field].append({'case_id': i, 'expected': expected[field], 'actual': actual[field]})
        output = actual['deliverable']
        if output is not None and output not in routes:
            unknown.append(i)
        elif actual['owner'] != routes.get(output):
            wrong['owner_lookup'].append({'case_id': i, 'deliverable': output,
                                         'registered_owner': routes.get(output), 'predicted_owner': actual['owner']})
    return {'cases': len(answers), 'errors': wrong, 'counts': {k: len(v) for k, v in wrong.items()},
            'lookup_unavailable': unknown, 'interpretation': 'مطابقة حالات اصطناعية فقط؛ لا قياس لنموذج.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--predictions', help='ملف التنبؤات JSONL')
    mode.add_argument('--coverage', action='store_true', help='تحقق من تغطية السجل واعرض الأعداد')
    mode.add_argument('--self-test', action='store_true', help='تحقق من التغطية وشغّل الاختبارات المحلية')
    parser.add_argument('--cases', help='ملف حالات مستقل؛ الافتراضي cases.jsonl')
    parser.add_argument('--answers', help='مفتاح مستقل؛ الافتراضي answers.json')
    args = parser.parse_args()
    try:
        cases, answers, routes = load(args.cases, args.answers)
        summary = coverage(cases, answers, routes)
        if args.predictions:
            summary = evaluate(validate_predictions(args.predictions, cases.keys()), answers, routes)
        print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
        if args.self_test:
            import unittest
            return int(not unittest.TextTestRunner(verbosity=2).run(
                unittest.defaultTestLoader.loadTestsFromName('test_routing')).wasSuccessful())
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f'رفض التقييم: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
