"""مقارنة على نفس المتن. البارد يعني فهرسًا جديدًا لا تفريغ ذاكرة النظام."""
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from skill_knowledge import search

OWNERS = tuple(json.loads((ROOT / 'config/routes.json').read_text()).values())


def rows(file):
    return [line.split('\t') for line in (HERE / file).read_text().splitlines()]


def p95(times):
    return round(sorted(times)[math.ceil(len(times) * .95) - 1], 3)


def lookup(owner, q, baseline):
    start = time.perf_counter()
    result = search(ROOT, OWNERS, q, owner, 3, baseline=baseline)
    return (time.perf_counter() - start) * 1000, result['evidence']


def measure(baseline):
    pairs, absent = rows('cases.tsv'), rows('negative.tsv')
    if len(set(map(tuple, pairs))) != 30 or len(set(map(tuple, absent))) != 10:
        raise ValueError('عدد الحالات')
    cold, warm = [], []
    out = {'leaks': 0}
    # نفس عينة البدايات لكل مسار، فهرس مستقل لكل بداية.
    for i in range(20):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ['XDG_CACHE_HOME'] = tmp
            owner, ar, en, _ = pairs[(i * 7) % len(pairs)]
            cold.append(lookup(owner, en if i % 2 else ar, baseline)[0])
    with tempfile.TemporaryDirectory() as tmp:
        os.environ['XDG_CACHE_HOME'] = tmp
        lookup('audio-post', 'loudnorm', baseline)
        for lang, column in [('ar', 1), ('en', 2), ('absent', 1)]:
            ranks = []
            for row in (absent if lang == 'absent' else pairs):
                elapsed, hits = lookup(row[0], row[column], baseline)
                warm.append(elapsed)
                out['leaks'] += sum(h['domain'] != row[0] for h in hits)
                if lang == 'absent':
                    ranks.append(int(not hits))
                    continue
                # تحقق من المصطلح في المقطع نفسه، لا من اسم ملف كبير فقط.
                rank = 0
                for i, h in enumerate(hits, 1):
                    if h['domain'] != row[0] or not h['key'].endswith('/'+row[3]):
                        continue
                    if row[2] in h['quote'].casefold():
                        rank = i
                        break
                ranks.append(rank)
            if lang == 'absent':
                out['abstention'] = sum(ranks) / len(ranks)
            else:
                out[lang] = dict(recall3=sum(bool(r) for r in ranks)/len(ranks),
                                 mrr3=sum(1/r for r in ranks if r)/len(ranks))
    return dict(out, cold_p95_ms=p95(cold), warm_p95_ms=p95(warm))


if __name__ == '__main__':
    old, new = measure(True), measure(False)
    print(json.dumps(dict(baseline=old, current=new), indent=2))
    ok = (new['leaks'] == 0 and new['abstention'] == 1
          and all(new['ar'][k] > old['ar'][k] and new['en'][k] >= old['en'][k]
                  for k in ('recall3', 'mrr3')))
    sys.exit(0 if ok else 1)
