"""تجهيز حزمة قياس منفصلة: المشغّل لا يستلم الملصقات أو سجل الأحكام."""
import argparse
from collections import Counter
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOLDOUT = ROOT/'benchmarks/rag_holdout'
sys.path.insert(0, str(HOLDOUT))
from evaluate import load, require
from freeze_manifest import create


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inputs(args):
    questions, _ = load(args.questions, {'id','query','language'})
    require(Counter(q['language'] for q in questions.values())=={'ar':36,'en':36}, 'لا يطابق Q العدد أو توازن اللغة في الخطة')
    old, _ = load(args.control_labels)
    new, _ = load(args.pilot_labels)
    base, _ = load(args.control_sources)
    more, _ = load(args.pilot_sources)
    require(questions.keys()==old.keys()==new.keys(), 'مجموعات الملصقات والأسئلة مختلفة')
    require(base.keys() < more.keys() and all(base[k]==more[k] for k in base), 'تغيّر مصدر من مخزون الضابط أو لم تُضف أية وحدة')
    for labels, sources in ((old,base),(new,more)):
        for row in labels.values():
            ids = row['expected_ids']
            require(set(ids) <= sources.keys() and len(ids)==len(set(ids))<=2, 'معرّف دليل لا يطابق مخزون ذراعه')
            require(row['type']==('out_of_scope' if not ids else 'single_step' if len(ids)==1 else 'multi_step'),
                    'النوع لا يطابق عدد الأدلة')
    require(all(not old[k]['expected_ids'] or new[k]['expected_ids'] for k in old),
            'راجع فقد دعم سؤال مع بقاء المصادر السابقة دون تغيير؛ لم تبدأ القياسات')
    stage = json.loads((args.stage/'stage.json').read_text())
    for variant in ('control','pilot'):
        require(digest(args.stage/f'{variant}.sqlite')==stage[f'{variant}_sha256'], 'تغيّر ملف SQLite المرحلي')
        wal=args.stage/f'{variant}.sqlite-wal'
        require(not wal.exists() or wal.stat().st_size==0, 'اجعل نسخة SQLite متسقة قبل التجربة')


def seal(args):
    inputs(args)
    root=Path(tempfile.mkdtemp(prefix='agent-os-pilot-sealed-',dir='/tmp'))
    operator, keeper = root/'operator', root/'keeper'
    for directory in (operator, keeper, operator/'expert_graph', operator/'contracts', operator/'benchmarks',
                      operator/'benchmarks/rag_holdout',keeper/'control',keeper/'pilot'):
        directory.mkdir(mode=0o700)
    for name in ('__init__.py','retrieval.py','db.py','model.py','contract.py'):
        shutil.copyfile(ROOT/'expert_graph'/name,operator/'expert_graph'/name)
    shutil.copyfile(ROOT/'contracts/query_expert_graph.schema.json',operator/'contracts/query_expert_graph.schema.json')
    shutil.copyfile(HOLDOUT/'collect_predictions.py',operator/'benchmarks/rag_holdout/collect_predictions.py')
    shutil.copytree(ROOT/'.expert-graph/model',operator/'model')
    shutil.copyfile(args.questions,operator/'Q.jsonl')
    groups={'Q':['operator/Q.jsonl'], 'model':['operator/model'],
            'runtime':['operator/expert_graph','operator/contracts','operator/benchmarks'],
            'stage_receipt':['keeper/stage.json']}
    shutil.copyfile(args.stage/'stage.json',keeper/'stage.json')
    for arm in ('control','pilot'):
        files = dict(L=getattr(args,f'{arm}_labels'), S=getattr(args,f'{arm}_sources'),
                     judgments=getattr(args,f'{arm}_judgments'))
        for name, source in files.items():
            target=keeper/arm/f'{name}.jsonl'
            shutil.copyfile(source,target)
            groups[f'{arm}_{name}']=[str(target.relative_to(root))]
        target=operator/f'{arm}.sqlite'
        shutil.copyfile(args.stage/f'{arm}.sqlite',target)
        groups[f'{arm}_snapshot']=[str(target.relative_to(root))]
    setup = dict(purpose='public primary-source pilot; model reviews; not certified',
                 mode='deep',top_k=2,max_context_tokens=900, filters={},domain_hint=None,
                 retry=False,concurrency=1,range='72 cases',python=sys.version.split()[0],
                 dependencies={m:version(m) for m in ('onnxruntime','tokenizers','numpy','sqlite-vec','jsonschema')},
                 policy='separate cohorts for changed support; no post-run labels or runtime tuning')
    spec=keeper/'spec.json'
    spec.write_text(json.dumps(dict(configuration=setup,groups=groups),ensure_ascii=False,indent=2)+'\n')
    pin=create(root,spec,keeper/'freeze.json')
    return root,pin


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stage', required=True,type=Path)
    p.add_argument('--questions', required=True,type=Path)
    for arm in ('control','pilot'):
        for f in ('labels','sources','judgments'):
            p.add_argument(f'--{arm}-{f}',required=True,type=Path)
    root,pin=seal(p.parse_args())
    print(json.dumps(dict(root=str(root), freeze_sha256=pin, predictions=0),ensure_ascii=False))


if __name__=='__main__':
    main()
