"""تصحيح ردود مرتبة وفق حالات Promptfoo، دون تشغيل نموذج أو تعليمات خارجية."""
import argparse
import json
from pathlib import Path


def grade(config, responses):
    cases = config['tests']
    if not isinstance(responses, list) or len(responses) != len(cases) or not 2 <= len(cases) <= 3:
        raise ValueError('يلزم رد واحد لكل حالة من حالتين أو ثلاث')
    scores = []
    for case, response in zip(cases, responses):
        rule, = case['assert']
        if rule['type'] != 'equals' or not isinstance(rule['value'], str) or not rule['value']:
            raise ValueError('المصحح المحلي يدعم تطابق النص الصريح فقط')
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
