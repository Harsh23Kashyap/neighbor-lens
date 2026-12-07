"""Exact constructed-set study. No molecular model or upstream code is executed."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,time
ROOT=Path(__file__).resolve().parents[1]
def pack(x):
 if isinstance(x,F):return str(x.numerator)+'/'+str(x.denominator)
 if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [pack(v) for v in x]
 return x
def similarity(a,b):
 a,b=set(a),set(b)
 if not a or not b:raise ValueError('Every fingerprint must be nonempty')
 return F(len(a&b),len(a|b))
def metrics(train,test):
 if not train or not test:raise ValueError('Train and test sets must be nonempty')
 matrix=[[similarity(a,b) for a in train] for b in test]
 maxima=[max(row) for row in matrix]
 return dict(matrix=matrix,cso=sum(map(sum,matrix),F())/len(train)/len(test),maxima=maxima,mean_max=sum(maxima,F())/len(test),max_similarity=max(maxima))
def run(inputs,protocol):
 rows=[]
 for c in inputs['cases']:
  v=metrics(c['train'],c['test']);receipts=[]
  for ts in protocol['thresholds']:
   tau=F(ts);remove=[i for i in range(len(c['train'])) if any(row[i]>tau for row in v['matrix'])]
   kept=[i for i in range(len(c['train'])) if i not in remove]
   after=metrics([c['train'][i] for i in kept],c['test']) if kept else None
   exposed=sum(x>tau for x in v['maxima'])
   receipts.append(dict(tau=tau,exposed_count=exposed,coverage=F(exposed,len(c['test'])),removed=remove,kept=kept,retained_fraction=F(len(kept),len(c['train'])),certificate=after is not None and after['max_similarity']<=tau,after=after,decisions=[dict(budget=F(b),low_average=v['cso']<=F(b),low_average_with_exposure=v['cso']<=F(b) and exposed>0) for b in protocol['average_budgets']]))
  rows.append(dict(id=c['id'],metrics=v,receipts=receipts))
 contexts=sum(len(x['decisions']) for r in rows for x in r['receipts'])
 summary=dict(cases=len(rows),threshold_receipts=sum(len(r['receipts']) for r in rows),contexts=contexts,low_average=sum(d['low_average'] for r in rows for x in r['receipts'] for d in x['decisions']),low_average_with_exposure=sum(d['low_average_with_exposure'] for r in rows for x in r['receipts'] for d in x['decisions']),exposed_receipts=sum(x['exposed_count']>0 for r in rows for x in r['receipts']),infeasible_receipts=sum(not x['kept'] for r in rows for x in r['receipts']))
 return pack(dict(schema=1,summary=summary,cases=rows))
def main():
 seal=json.loads((ROOT/'analysis/protocol-seal.json').read_text())
 for name in ['inputs','protocol']:
  assert hashlib.sha256((ROOT/f'study/{name}.json').read_bytes()).hexdigest()==seal[name+'_sha256']
 inputs=json.loads((ROOT/'study/inputs.json').read_text());protocol=json.loads((ROOT/'study/protocol.json').read_text())
 start=time.perf_counter();out=run(inputs,protocol);b=(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n').encode()
 (ROOT/'results').mkdir(exist_ok=True);(ROOT/'results/study.json').write_bytes(b)
 print(json.dumps(dict(**out['summary'],sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),elapsed_seconds=time.perf_counter()-start),indent=2))
if __name__=='__main__':main()
