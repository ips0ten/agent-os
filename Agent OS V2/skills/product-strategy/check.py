import json
from pathlib import Path

case = json.loads(Path(__file__).with_name('decision.json').read_text())

def rank(weights):
    return sorted(((sum(o[k]*w for k,w in weights.items()) / sum(weights.values()), o['name'])
                   for o in case['options'] if o['cost'] <= case['budget']), reverse=True)

weights = case['weights']
base = rank(weights)
sensitive = rank({**weights, 'speed': 4})
assert base == [(4.25, 'المسح'), (3.5, 'الكشف')]
assert len(sensitive) == 2 and sensitive[0][1] == 'الكشف'
print(f'الأساس: {base}؛ بعد تغيير وزن السرعة: {sensitive}')
