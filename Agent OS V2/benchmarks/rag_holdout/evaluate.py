"""حساب وصفي محلي، لا يصدر شهادة استقلال للعينة."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


HISTORY = Path(__file__).resolve().parents[2] / 'expert_graph/data/questions.jsonl'
LANGS = ('ar', 'en')
TYPES = ('single_step', 'multi_step', 'out_of_scope')
CITE = ('uri', 'locator', 'revision')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'حقل JSON مكرر: {key}')
        result[key] = value
    return result


def load(path, fields=None):
    raw = path.read_bytes()
    rows = {}
    for line_no, line in enumerate(raw.decode('utf-8').splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line, object_pairs_hook=unique_keys)
        require(isinstance(row, dict) and text(row.get('id')), f'{path}:{line_no}: يلزم id')
        key = row['id']
        require(key not in rows, f'{path}:{line_no}: معرّف مكرر {key}')
        require(fields is None or set(row) == fields, f'{path}:{line_no}: حقول غير مطابقة')
        rows[key] = row
    require(rows, f'ملف فارغ: {path}')
    return rows, hashlib.sha256(raw).hexdigest()


def summarize(c):
    def rate(a, b):
        return a / b if b else None
    correct, wrong = c['correct_packets'], c['wrong_packets']
    return {k: c[k] for k in ('questions', 'abstentions', 'correct_packets', 'wrong_packets',
                              'answerable', 'covered', 'any_correct', 'complete', 'negative', 'accepted_negative')} | {
        'packet_precision': rate(correct, correct + wrong),
        'answerable_coverage': rate(c['covered'], c['answerable']),
        'correct_evidence_coverage': rate(c['any_correct'], c['answerable']),
        'complete_evidence_coverage': rate(c['complete'], c['answerable']),
        'out_of_scope_acceptance': rate(c['accepted_negative'], c['negative'])}


def evaluate(questions, labels, predictions, sources):
    q, qhash = load(questions, {'id', 'query', 'language'})
    labels, lhash = load(labels, {'id', 'type', 'expected_ids', 'reviewer_id', 'judgment_ref'})
    predictions, phash = load(predictions, {'id', 'packets'})
    sources, shash = load(sources)
    require(q.keys() == labels.keys() == predictions.keys(), 'مجموعات المعرفات غير متساوية')
    provenance = {}
    for key, row in sources.items():
        require(all(text(row.get(k)) for k in (*CITE, 'evidence')), f'مصدر ناقص: {key}')
        provenance[key] = {k: row[k] for k in CITE} | {
            'span_hash': hashlib.sha256(row['evidence'].strip().encode()).hexdigest()}

    def normalized(query):
        return ' '.join(query.casefold().split())
    history, _ = load(HISTORY)
    seen = {normalized(row['query']) for row in history.values()}
    total = Counter()
    langs = {k: Counter() for k in LANGS}
    types = {k: Counter() for k in TYPES}
    cross = {lang: {k: Counter() for k in TYPES} for lang in LANGS}
    for key, question in q.items():
        lang, query = question['language'], question['query']
        require(lang in LANGS and text(query), f'سؤال غير صالح: {key}')
        require(normalized(query) not in seen, f'نص مكرر أو تاريخي: {key}')
        seen.add(normalized(query))
        label = labels[key]
        kind, expected = label['type'], label['expected_ids']
        require(text(label['reviewer_id']) and text(label['judgment_ref']), f'حكم غير موثق: {key}')
        require(kind in TYPES and isinstance(expected, list) and all(text(e) for e in expected),
                f'ملصق غير صالح: {key}')
        require(len(set(expected)) == len(expected) and set(expected) <= provenance.keys(),
                f'دليل متوقع مكرر أو مجهول: {key}')
        require(bool(expected) == (kind != 'out_of_scope'), f'تعارض نوع السؤال مع ملصقه: {key}')
        packets = predictions[key]['packets']
        require(isinstance(packets, list), f'يلزم مصفوفة packets: {key}')
        matched = set()
        for packet in packets:
            require(isinstance(packet, dict) and text(packet.get('evidence_id')), f'حزمة غير صالحة: {key}')
            eid = packet['evidence_id']
            citation = packet.get('citation', {})
            if (eid in expected and isinstance(citation, dict) and
                    all(citation.get(k) == v for k, v in provenance[eid].items())):
                matched.add(eid)
        correct = len(matched)
        delta = Counter(questions=1, abstentions=not packets, correct_packets=correct,
                        wrong_packets=len(packets) - correct, answerable=bool(expected),
                        covered=bool(expected and packets), any_correct=bool(matched),
                        complete=bool(expected) and matched == set(expected), negative=not expected,
                        accepted_negative=bool(not expected and packets))
        for counts in (total, langs[lang], types[kind], cross[lang][kind]):
            counts.update(delta)
    return {'certified': False, 'sha256': dict(questions=qhash, labels=lhash, predictions=phash, sources=shash),
            'total': summarize(total), 'by_language': {k: summarize(v) for k, v in langs.items()},
            'by_type': {k: summarize(v) for k, v in types.items()},
            'by_language_and_type': {lang: {k: summarize(v) for k, v in groups.items()} for lang, groups in cross.items()}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('questions', 'labels', 'predictions', 'sources'):
        parser.add_argument('--' + name, type=Path, required=True)
    try:
        print(json.dumps(evaluate(**vars(parser.parse_args())), ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, OSError) as exc:
        parser.exit(2, f'تعذر التقييم: {exc}\n')
