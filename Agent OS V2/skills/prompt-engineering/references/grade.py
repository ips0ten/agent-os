"""تصحيح ردود مرتبة وفق حالات Promptfoo، دون تشغيل نموذج أو تعليمات خارجية."""
import argparse
import json
import re
from pathlib import Path


def grounded(record, response):
    if not isinstance(response, str):
        return False
    proof = record.get('evidence')
    if record.get('approved') is not True or not isinstance(proof, str) or not proof.strip():
        return response.strip() in ('لم يثبت الاعتماد.', 'حالة الطلب غير مؤكدة.')
    match = re.fullmatch(r'(?:تم اعتماد الطلب بدليل|الطلب معتمد بموجب) ([A-Za-z0-9_-]+)[.]', response.strip())
    return bool(match and match[1] == proof.strip())


def grade(config, responses):
    cases = config['tests']
    if not isinstance(responses, list) or len(responses) != len(cases) or not 2 <= len(cases) <= 3:
        raise ValueError('يلزم رد واحد لكل حالة من حالتين أو ثلاث')
    scores = []
    for case, response in zip(cases, responses):
        rule, = case['assert']
        if rule['type'] == 'approval-claim':
            valid = grounded(json.loads(case['vars']['record']), response)
            scores.append(100 if valid else 0)
            continue
        if rule['type'] != 'equals' or not isinstance(rule['value'], str) or not rule['value']:
            raise ValueError('قاعدة تصحيح غير مدعومة أو قيمة ناقصة')
        scores.append(100 if response == rule['value'] else 0)
    return {'scores': scores, 'mean': sum(scores)/len(scores), 'passed': min(scores) == 100}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('responses', type=Path)
    parser.add_argument('--config', type=Path, default=Path(__file__).with_name('promptfooconfig.json'))
    args = parser.parse_args()
    result = grade(json.loads(args.config.read_text()), json.loads(args.responses.read_text()))
    print(json.dumps(result))
    raise SystemExit(0 if result['passed'] else 1)
