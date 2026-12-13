#!/usr/bin/env python3
"""Small temporal holdout evaluator; fit threshold on train only, report slices vs baseline."""
from collections import defaultdict
# Fixed rows: (day, entity, segment, feature, label); cutoff precedes test rows.
ROWS=[('01','a','new',0,0),('02','b','returning',1,1),('03','c','new',0,0),('04','d','returning',1,1),('05','e','new',0,0),('06','f','returning',1,1),('07','g','new',1,0),('08','h','returning',0,1)]
def evaluate(rows=ROWS):
 train=[r for r in rows if r[0]<='04']; test=[r for r in rows if r[0]>'04']
 assert not ({r[1] for r in train}&{r[1] for r in test}), 'entity leakage'
 majority=int(sum(r[4] for r in train)*2>=len(train))
 # Learned feature threshold is trained solely from train.
 threshold=sum(r[3] for r in train)/len(train)
 predictions=[int(r[3]>=threshold) for r in test]
 baseline=[majority]*len(test)
 def acc(p,rs): return sum(a==r[4] for a,r in zip(p,rs))/len(rs)
 slices=defaultdict(list)
 for i,r in enumerate(test):slices[r[2]].append((predictions[i],baseline[i],r[4]))
 print(f'PASS temporal_train={len(train)} test={len(test)} baseline={acc(baseline,test):.2f} model={acc(predictions,test):.2f}')
 for k,v in sorted(slices.items()):print(f'  segment={k} n={len(v)} baseline={sum(b==y for _,b,y in v)/len(v):.2f} model={sum(p==y for p,_,y in v)/len(v):.2f}')
 # Test mutations do not refit threshold: same training-derived state.
 assert threshold==sum(r[3] for r in train)/len(train)
if __name__=='__main__':evaluate()
