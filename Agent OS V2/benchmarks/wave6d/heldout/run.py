import hashlib, json, sys, tempfile, os
from pathlib import Path
HERE=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
from skill_knowledge import search
owners=tuple(json.loads((root/'config/routes.json').read_text()).values())
rows=[line.split('\t') for line in (HERE/'panel.tsv').read_text().splitlines()]
out={}
for label,baseline in [('historical_fallback',True),('current_scoped',False)]:
 with tempfile.TemporaryDirectory() as tmp:
  os.environ['XDG_CACHE_HOME']=tmp
  records=[]
  for owner,lang,q,suffix,anchor in rows:
   result=search(root,owners,q,owner,3,baseline=baseline); hits=result['evidence']
   rank=0 if lang=='negative' else next((i for i,h in enumerate(hits,1) if h['domain']==owner and h['key'].endswith('/'+suffix) and anchor.casefold() in h['quote'].casefold()),0)
   file_rank=0 if lang=='negative' else next((i for i,h in enumerate(hits,1) if h['domain']==owner and h['key'].endswith('/'+suffix)),0)
   records.append(dict(owner=owner,language=lang,query=q,expected_suffix=suffix,anchor=anchor,rank=rank,file_rank=file_rank,abstained=result['abstained'],fallback=result['fallback'],hits=[dict(key=h['key'],domain=h['domain'],offset=h['offset'],quote_sha256=hashlib.sha256(h['quote'].encode()).hexdigest()) for h in hits]))
  out[label]=records
def metrics(records,lang):
 r=[c for c in records if c['language']==lang]
 if lang=='negative':return {'abstain':sum(x['abstained'] for x in r),'n':len(r)}
 return {'exact_quote_recall3':sum(bool(c['rank']) for c in r),'file_recall3':sum(bool(c['file_rank']) for c in r),'MRR3':sum(1/c['rank'] for c in r if c['rank'])/len(r),'n':len(r)}
print(json.dumps({'panel_sha256':hashlib.sha256((HERE/'panel.tsv').read_bytes()).hexdigest(),'records':out,'metrics':{label:{**{lang:metrics(r,lang) for lang in ['ar','en','negative']},'leaks':sum(h['domain']!=c['owner'] for c in r for h in c['hits'])} for label,r in out.items()}},ensure_ascii=False,indent=2))
