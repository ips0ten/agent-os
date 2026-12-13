"""قارن المسارين على نسخة مؤقتة، ولا تفتح الفهرس الأصلي عبر SQLite."""
from contextlib import nullcontext
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import platform
import shutil
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from freeze import HERE, ROOT, DATA, lines, sample

sys.path.insert(0, str(ROOT))
from expert_graph.model import MODEL_VERSION
from expert_graph.retrieval import Retriever, _dot


def two_domains(engine, terms, vector, hint):
    if hint:
        return [hint]
    scores = {d: _dot(vector, center) + min(5, len(terms & engine.route_terms[d])) * 0.028
              for d, center in engine.centers.items()}
    return sorted(scores, key=scores.get, reverse=True)[:2]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def observe(r, case, seed):
    out, _ = r.search(dict(query=case['query'], language=case['language'], mode='fast'))
    ids = []
    for p in out['packets']:
        s = seed[p['evidence_id']]
        reference = {k: s[k] for k in ('uri', 'locator', 'revision')}
        reference['span_hash'] = sha256(s['evidence'].strip().encode()).hexdigest()
        if reference != p['citation']:
            raise ValueError('عدم تطابق إسناد مع البذور')
        ids.append(s['id'])
    return dict(status=out['status'], domains=out['domains'], packets=ids)


def score(rows, arm):
    pos = [r for r in rows if r['expected']]
    neg = [r for r in rows if not r['expected']]
    answered = sum(bool(r[arm]['packets']) for r in pos)
    outside = sum(bool(r[arm]['packets']) for r in neg)
    correct = sum(r['expected'] in r[arm]['packets'] for r in pos)
    return dict(positive=len(pos), covered=answered, positive_abstentions=len(pos)-answered,
                negative=len(neg), accepted_outside=outside, negative_abstentions=len(neg)-outside,
                correct=correct, emitted=sum(len(r[arm]['packets']) for r in rows),
                expected_domain_searched=sum(r['domain'] in r[arm]['domains'] for r in pos))


def main():
    file = HERE / 'development.json'
    if digest(file) != '689fde3499ca1f48552fd683c8af66a4f8e847da558840527c98b7bc19e0aa8a' or file.read_text() != sample():
        raise ValueError('العينة لا تطابق التثبيت المسبق')
    seed = {s['id']: s for s in lines(DATA / 'seed.jsonl')}
    assets = ROOT / '.expert-graph'
    origin = assets / 'knowledge.sqlite'
    wal = assets / 'knowledge.sqlite-wal'
    expected_db = '9d669d18fb4ff879d0d21bb7285792f7412c0f098723c1c6cb1f6e001cfdd509'
    if wal.exists() and wal.stat().st_size:
        raise ValueError('لا تستخدم نسخة فيها WAL غير فارغ')
    rows = []
    with TemporaryDirectory() as tmp:
        db = Path(tmp) / origin.name
        shutil.copyfile(origin, db)
        if digest(db) != expected_db:
            raise ValueError('بصمة الفهرس غير مطابقة')
        engine = Retriever(db, assets / 'model')
        for c in json.loads(file.read_text()):
            row = {k: c[k] for k in ('id', 'expected', 'domain')}
            for arm in ('baseline', 'top_two'):
                override = patch.object(engine, '_route', side_effect=lambda *a: two_domains(engine, *a))
                with override if arm == 'top_two' else nullcontext():
                    row[arm] = observe(engine, c, seed)
            old, new = (row[k]['domains'] for k in ('baseline', 'top_two'))
            if old != new[:len(old)]:
                raise ValueError('اختلاف ترتيب المجالات بين الذراعين')
            rows.append(row)
    hashes = {str(p.relative_to(ROOT)): digest(p) for p in [origin, file, DATA/'seed.jsonl', DATA/'questions.jsonl',
              ROOT/'expert_graph/retrieval.py', ROOT/'expert_graph/benchmark.py', HERE/'freeze.py', HERE/'compare.py', HERE/'PLAN.md', HERE/'AMENDMENT.md']}
    if hashes[str(origin.relative_to(ROOT))] != expected_db or (wal.exists() and wal.stat().st_size):
        raise ValueError('تغير الفهرس أثناء التشغيل')
    print(json.dumps(dict(sha256=hashes, model=MODEL_VERSION, python=platform.python_version(),
          libraries={k:version(k) for k in ('onnxruntime','numpy','tokenizers','sqlite-vec')},
          metrics={k:score(rows,k) for k in ('baseline','top_two')}, rows=rows), indent=2))


if __name__ == '__main__':
    main()
