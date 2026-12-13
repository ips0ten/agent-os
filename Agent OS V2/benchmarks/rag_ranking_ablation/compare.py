import csv, hashlib, inspect, json, shutil, sys, textwrap, platform
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CASES = HERE / "cases.tsv"
sys.path.insert(0,str(ROOT))
from expert_graph import retrieval
cases=list(csv.DictReader(CASES.open(encoding='utf-8'),delimiter='\t'))
source=textwrap.dedent(inspect.getsource(retrieval.Retriever.search))
old='''for run in (lexical, [rowid for rowid, _ in dense]):
                    for rank, rowid in enumerate(run, 1):
                        scores[rowid] += 30.5 / (60 + rank)'''
new='''for run_index, run in enumerate((lexical, [rowid for rowid, _ in dense])):
                    weight = 45.75 if run_index == 0 else 15.25
                    for rank, rowid in enumerate(run, 1):
                        scores[rowid] += weight / (60 + rank)'''
assert source.count(old)==1
local={}; exec(source.replace(old,new),vars(retrieval).copy(),local)
db=ROOT/'.expert-graph/knowledge.sqlite'
seed={x['id']:x for x in map(json.loads,(ROOT/'expert_graph/data/seed.jsonl').read_text().splitlines())}
history=[json.loads(x) for x in (ROOT/'expert_graph/data/questions.jsonl').read_text().splitlines()]
norm=lambda s:' '.join(s.casefold().split())
assert len(cases)==18 and len(history)==150
assert len({c['id'] for c in cases})==18 and len({norm(c['query']) for c in cases})==18
assert not ({norm(c['query']) for c in cases}&{norm(h['query']) for h in history})
# Explicitly exclude legacy support-development questions, including normalized forms.
legacy=list(csv.DictReader(open(ROOT/'benchmarks/rag_support_ablation/cases.tsv'),delimiter='\t'))
assert not ({norm(c['query']) for c in cases}&{norm(c['query']) for c in legacy})
rows=[]
with TemporaryDirectory(prefix='rag-rank-wave1-') as tmp:
 clone=Path(tmp)/db.name; shutil.copyfile(db,clone)
 engine=retrieval.Retriever(clone,ROOT/'.expert-graph/model')
 for c in cases:
  expected=[] if c['expected']=='-' else c['expected'].split(',')
  assert set(expected)<=seed.keys()
  args=dict(query=c['query'],language=c['language'],mode='deep',top_k=2,max_context_tokens=900)
  row={'id':c['id'],'language':c['language'],'expected':expected}
  for arm,fn in [('control',retrieval.Retriever.search),('lexical_heavy',local['search'])]:
   out,rank=fn(engine,args,diagnostic_k=len(seed)+1)
   ids=[]
   for p in out['packets']:
    eid=p['evidence_id']; s=seed[eid]
    assert p['citation']=={**{k:s[k] for k in ('uri','locator','revision')},'span_hash':hashlib.sha256(s['evidence'].strip().encode()).hexdigest()}
    ids.append(eid)
   assert len(ids)<=2 and engine.encoder.token_count(json.dumps(out,ensure_ascii=False,separators=(',',':')))<=900
   row[arm]=ids
  rows.append(row)
 engine.close()
def metrics(rows,arm):
 pos=[r for r in rows if r['expected']]
 correct=sum(len(set(r[arm])&set(r['expected'])) for r in rows)
 emitted=sum(len(r[arm]) for r in rows)
 wrong=emitted-correct
 return {'n':len(rows),'positive':len(pos),'negative':len(rows)-len(pos),'correct_packets':correct,'emitted_packets':emitted,'wrong_packets':wrong,'packet_precision':correct/emitted if emitted else None,'positive_coverage_n':sum(bool(r[arm]) for r in pos),'positive_coverage':sum(bool(r[arm]) for r in pos)/len(pos) if pos else None,'any_correct_n':sum(bool(set(r[arm])&set(r['expected'])) for r in pos),'complete_evidence_n':sum(set(r['expected'])<=set(r[arm]) for r in pos),'outside_accepted_n':sum(bool(r[arm]) for r in rows if not r['expected'])}
slices={'all':rows,'ar':[r for r in rows if r['language']=='ar'],'en':[r for r in rows if r['language']=='en'],'single':[r for r in rows if len(r['expected'])==1],'multi':[r for r in rows if len(r['expected'])>1],'out_of_scope':[r for r in rows if not r['expected']]}
print(json.dumps({'design':{'hypothesis':'Increase lexical RRF contribution to 75% and decrease dense RRF contribution to 25%; keep routing, candidates, support predicate, expansion and budget fixed.','alternative':'weights lexical=45.75,dense=15.25 vs control 30.5/30.5','synthetic_seed_derived_exploratory':True,'set':'18 newly phrased queries, absent from historical 150 and prior support-ablation queries; labels mapped to seed evidence IDs','inputs_sha256':hashlib.sha256(CASES.read_bytes()).hexdigest(),'retrieval_sha256':hashlib.sha256((ROOT/'expert_graph/retrieval.py').read_bytes()).hexdigest(),'seed_sha256':hashlib.sha256((ROOT/'expert_graph/data/seed.jsonl').read_bytes()).hexdigest(),'python':platform.python_version()},'metrics':{k:{a:metrics(v,a) for a in ('control','lexical_heavy')} for k,v in slices.items()},'rows':rows},ensure_ascii=False,indent=2))
