"""قراءة جدول مقاطع LightRAG المثبت دون بناء رسم أو استدعاء مولّد."""
from collections import Counter
import hashlib,json,math,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from expert_index import ACTIVE,ROOT,load,location,MODEL,content,embed
from hybrid_gate import Lexical,fuse,select,response,tokens,unsupported_identifier
from expert_reranker import Reranker,REVISION
from production_rag import normalize
import numpy as np
from nano_vectordb.dbs import load_storage

BASELINE_THRESHOLD=.48

def terms(text):
    return set(re.findall(r'[\w]{3,}',normalize(text)))-set('what for how when and the are with should why can from this have you that هل عند على الى بين كيف هذا التي وما لماذا'.split())

class Matrix:
    def __init__(self,stem):
        self.key,rows=load(stem);folder=location(self.key);path=folder/'vdb_chunks.json'
        manifest=json.loads((folder/'manifest.json').read_text())
        if manifest!=dict(model=MODEL,engine='1.5.8',count=len(rows),corpus=self.key,index=hashlib.sha256(path.read_bytes()).hexdigest()):raise ValueError('عدم تطابق الفهرس')
        db=load_storage(str(path));by_id={r['span_hash']:r for r in rows}
        self.rows=[by_id[item['__id__']] for item in db['data']]
        if len(set(r['span_hash'] for r in self.rows))!=len(rows) or any(item['content']!=content(r) for item,r in zip(db['data'],self.rows)):raise ValueError('محتوى غير مطابق')
        vectors=db['matrix'];norm=np.linalg.norm(vectors,axis=1,keepdims=True)
        if vectors.shape!=(len(rows),1024) or not np.isfinite(vectors).all() or (norm==0).any():raise ValueError('أبعاد أو قيم غير صالحة')
        self.vectors=vectors/norm


class Baseline(Matrix):
    """إعادة تشغيل خط أساس 61af19e فقط؛ لا يستدعيه مسار الإنتاج."""
    def __init__(self):
        super().__init__('expert-v3')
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
        if ranked[0][0]<BASELINE_THRESHOLD:return []
        return [dict(self.rows[i],score=round(score,5)) for score,i in ranked[:k]]

class Candidates(Matrix):
    """قائمة ما قبل قرار القبول؛ لا تُعرض مباشرةً كأدلة."""
    def __init__(self):
        super().__init__(ACTIVE)
        texts=[content(row) for row in self.rows]
        self.lexical=Lexical(texts)
        self.words=[set(tokens(text)) for text in texts]
        counts=Counter(t for words in self.words for t in words)
        self.idf={w:math.log((1+len(texts))/(1+n)) for w,n in counts.items()}
        self.model=Reranker()

    def rank(self,q):
        if not 2<=len(q.strip())<=500 or '\x00' in q:raise ValueError('حدود الاستعلام')
        words=set(tokens(q))
        if not words or unsupported_identifier(q,self.idf):return []
        vec=embed([q])[0]
        norm=np.linalg.norm(vec)
        if not norm:raise ValueError('متجه صفري')
        cosine=self.vectors @ (vec/norm)
        dense=np.argsort(-cosine,kind='stable')[:64].tolist()
        sparse=self.lexical.rank(q)
        ids=fuse(dense,sparse)[:18]
        logits=self.model.score(q,[self.rows[i]['quote'] for i in ids])
        total=sum(self.idf.get(w,5) for w in sorted(words)) or 1
        results=[]
        for i,logit in zip(ids,logits,strict=True):
            coverage=sum(self.idf[w] for w in sorted(self.words[i] & words))/total
            score=logit + 24*(float(cosine[i])-.55) + 3*coverage
            results.append(dict(self.rows[i],score=round(score,5),logit=round(logit,5),
                                cosine=round(float(cosine[i]),5),coverage=round(coverage,5)))
        return results


class Expert(Candidates):
    def __init__(self):
        super().__init__()
        policy=json.loads((ROOT/'config/v3-cutoff.json').read_text())
        if policy['corpus']!=self.key or policy['model_revision']!=REVISION:
            raise ValueError('تحتاج هذه النسخة معايرة مستقلة')
        self.cutoff=policy['cutoff']
        if not math.isfinite(self.cutoff):raise ValueError('عتبة غير صالحة')

    def search(self,q,k=10):
        if not 1<=k<=10:raise ValueError('حدود النتائج')
        return select(self.rank(q),self.cutoff,k)


if __name__=='__main__':
    print(json.dumps(response(Expert().search(sys.stdin.read(501),3)),ensure_ascii=False))
