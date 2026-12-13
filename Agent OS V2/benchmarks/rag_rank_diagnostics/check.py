"""تحقق مستقل من أعداد التقرير المثبت."""
import json
from pathlib import Path

x = json.loads(Path(__file__).with_name('results.json').read_text())
rows = {r['id']: r for r in x['rows']}
cases = [rows[k] for k in x['controls']]
controls = [rows[k] for k in set(x['controls'].values())]
neg = [r for r in rows.values() if not r['expected']]
assert len(cases) == 16 and len(controls) == 12 and len(neg) == 3
for r in cases:
    c = rows[x['controls'][r['id']]]
    assert all(r[k] == c[k] for k in ('language', 'expected_domains', 'mode'))
    assert len(c['expected']) == len(r['expected']) and sorted(c['expected']) == sorted(c['packets'])
for r in rows.values():
    for e, rank in r['ranks'].items():
        if e in r['top10']:
            assert rank == r['top10'].index(e)+1
        else:
            assert rank is None or 10 < rank <= r['candidate_count']
def stages(group):
    return (sum(set(r['expected_domains']) <= set(r['domains']) for r in group),
            sum(v is not None for r in group for v in r['ranks'].values()),
            sum(len(set(r['expected']) & set(r['top10'])) for r in group),
            sum(len(set(r['expected']) & set(r['packets'])) for r in group))
assert stages(cases) == (15, 21, 20, 3)
assert stages(controls) == (12, 17, 17, 17)
assert sum(len(set(r['packets']) - set(r['expected'])) for r in cases+neg) == 21
print('المخالفات: 19 سؤالاً، 21 حزمة؛ الحالات الإيجابية: 15/16 مجالاً، 21/23 مرشحاً، 20/23 أعلى عشرة، 3/23 صادرة. الضوابط: 17/17 صادرة.')
