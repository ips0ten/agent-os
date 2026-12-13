"""جمع تنبؤات تجربة محلية منفصلة؛ لا مدخل للملصقات أو عدد الأدلة المتوقعة."""
import argparse
import json
from pathlib import Path
import sys


def questions(path):
    rows = []
    seen = set()
    for line in path.read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        if (not isinstance(row, dict) or set(row) != {'id', 'language', 'query'}
                or not all(isinstance(v, str) and v.strip() for v in row.values())
                or row['language'] not in ('ar', 'en') or row['id'] in seen):
            raise ValueError('ملف الأسئلة ليس Q صالحاً أو فيه معرّف مكرر')
        seen.add(row['id'])
        rows.append(row)
    if not rows:
        raise ValueError('ملف أسئلة فارغ')
    return rows


def collect(rows, search, args, destination):
    # فتح ملف التنبؤات النهائي حصراً بعد نجاح الدفعة وحفظ الاستجابات الخام.
    destination.mkdir(mode=0o700, exist_ok=False)
    completed = []
    with (destination / 'responses.jsonl').open('x', encoding='utf-8') as raw:
        for q in rows:
            response, ranked = search(dict(args, query=q['query'], language=q['language']), diagnostic_k=10)
            if not isinstance(response.get('packets'), list):
                raise ValueError('استجابة بلا قائمة حزم؛ لا تُسجل كامتناع')
            raw.write(json.dumps({'id': q['id'], 'response': response, 'ranked_ids': ranked}, ensure_ascii=False) + '\n')
            completed.append({'id': q['id'], 'packets': response['packets']})
    with (destination / 'P.jsonl').open('x', encoding='utf-8') as predictions:
        for row in completed:
            predictions.write(json.dumps(row, ensure_ascii=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('db', 'model-dir', 'questions', 'destination'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--mode', choices=('fast', 'deep'), required=True)
    parser.add_argument('--top-k', type=int, required=True)
    parser.add_argument('--max-context-tokens', type=int, required=True)
    values = parser.parse_args()
    rows = questions(values.questions)
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from expert_graph.retrieval import Retriever
    engine = Retriever(values.db, values.model_dir)
    try:
        collect(rows, engine.search, {'mode': values.mode, 'top_k': values.top_k,
                'max_context_tokens': values.max_context_tokens}, values.destination)
    finally:
        engine.close()
    print(f'تم حفظ {len(rows)} استجابة؛ لا قياس قبل فصل الملصقات وقفل التنبؤات.')


if __name__ == '__main__':
    main()
