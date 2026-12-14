"""قراءة جدول مقاطع LightRAG المثبت دون بناء رسم أو استدعاء مولّد."""
from collections import Counter
import hashlib,json,math,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from expert_index import load,location,MODEL,content,embed
from production_rag import normalize
import numpy as np
from nano_vectordb.dbs import load_storage

THRESHOLD=.48

def terms(text):
    return set(re.findall(r'[\w]{3,}',normalize(text)))-set('what for how when and the are with should why can from this have you that هل عند على الى بين كيف هذا التي وما لماذا'.split())

class Expert:
    def __init__(self):
        self.key,rows=load();folder=location(self.key);path=folder/'vdb_chunks.json'
        manifest=json.loads((folder/'manifest.json').read_text())
        if manifest!=dict(model=MODEL,engine='1.5.8',count=len(rows),corpus=self.key,index=hashlib.sha256(path.read_bytes()).hexdigest()):raise ValueError('عدم تطابق الفهرس')
        db=load_storage(str(path));by_id={r['span_hash']:r for r in rows}
        self.rows=[by_id[item['__id__']] for item in db['data']]
        if len(set(r['span_hash'] for r in self.rows))!=len(rows) or any(item['content']!=content(r) for item,r in zip(db['data'],self.rows)):raise ValueError('محتوى غير مطابق')
        vectors=db['matrix'];norm=np.linalg.norm(vectors,axis=1,keepdims=True)
        if vectors.shape!=(len(rows),1024) or not np.isfinite(vectors).all() or (norm==0).any():raise ValueError('أبعاد أو قيم غير صالحة')
        self.vectors=vectors/norm
        self.tokens=[terms(content(r)) for r in self.rows]
        self.idf={t:math.log((len(rows)+1)/(n+1)) for t,n in Counter(t for ts in self.tokens for t in ts).items()}

    def search(self,q,k=10):
        if not 2<=len(q.strip())<=500 or not 1<=k<=10:raise ValueError('حدود الاستعلام')
        vec=embed([q])[0];scores=self.vectors @ (vec/np.linalg.norm(vec))
        words=terms(q);total=sum(self.idf.get(t,4) for t in words) or 1
        ranked=[]
        for i,ts in enumerate(self.tokens):
            coverage=sum(self.idf[t] for t in words & ts)/total
            ranked.append((float(scores[i])+.13*coverage,i))
        ranked.sort(reverse=True)
        if ranked[0][0]<THRESHOLD:return []
        return [dict(self.rows[i],score=round(score,5)) for score,i in ranked[:k]]

if __name__=='__main__':
    q=sys.stdin.read(501);hits=Expert().search(q,3)
    print(json.dumps({'mode':'lightrag-v3','evidence':hits,'abstained':not hits},ensure_ascii=False))
