"""Independent bit-mask, graph-certificate and exhaustive anchor-subset checks."""
from pathlib import Path
from fractions import Fraction
import json,itertools,copy,hashlib,time
ROOT=Path(__file__).resolve().parents[1]
Q=Fraction
def mask(bits):
 assert bits and len(set(bits))==len(bits) and all(type(b) is int and b>=0 for b in bits)
 return sum(1<<b for b in bits)
def matrix_of(train,test):
 if not train or not test:raise ValueError('Nonempty splits required')
 a=list(map(mask,train));b=list(map(mask,test))
 return [[Q((x&y).bit_count(),(x|y).bit_count()) for x in a] for y in b]
def expect_metrics(train,test,saved):
 matrix=matrix_of(train,test);values=[x for row in matrix for x in row]; maxima=list(map(max,matrix))
 assert [[Q(v) for v in row] for row in saved['matrix']]==matrix
 assert Q(saved['cso'])==sum(values)/len(values)
 assert list(map(Q,saved['maxima']))==maxima
 assert Q(saved['mean_max'])==sum(maxima)/len(maxima)
 assert Q(saved['max_similarity'])==max(maxima)
 return matrix,maxima

def check(inputs,protocol,out,controls=False):
 assert out['schema']==1 and len(inputs['cases'])==len(out['cases'])==384
 totals=dict(cases=384,threshold_receipts=0,contexts=0,low_average=0,low_average_with_exposure=0,exposed_receipts=0,infeasible_receipts=0)
 pairs=0;subsets=0; invariants=0
 for c,r in zip(inputs['cases'],out['cases']):
  assert r['id']==c['id'];assert len(c['train'])==c['training_size'] and len(c['test'])==c['test_size']
  grid,maxima=expect_metrics(c['train'],c['test'],r['metrics']); pairs+=len(c['train'])*len(c['test'])
  known=Q(c['near_quarters'],4)*Q(c['shared_bits'],8-c['shared_bits'])
  assert Q(r['metrics']['cso'])==known/len(c['train'])
  assert Q(r['metrics']['mean_max'])==known
  assert len(r['receipts'])==len(protocol['thresholds'])
  for receipt,ts in zip(r['receipts'],protocol['thresholds']):
   totals['threshold_receipts']+=1;tau=Q(ts);assert Q(receipt['tau'])==tau
   bad_edges={(i,j) for j,row in enumerate(grid) for i,value in enumerate(row) if value>tau}
   necessary={i for i,j in bad_edges};retained=sorted(set(range(len(c['train'])))-necessary)
   assert receipt['removed']==sorted(necessary) and receipt['kept']==retained
   assert all(i<4 for i in necessary), 'Only anchors can be related in this cohort'
   assert Q(receipt['retained_fraction'])==Q(len(retained),len(c['train']))
   exposed=sum(x>tau for x in maxima)
   assert receipt['exposed_count']==exposed and Q(receipt['coverage'])==Q(exposed,len(maxima))
   assert receipt['certificate']==bool(retained)
   totals['exposed_receipts']+=exposed>0;totals['infeasible_receipts']+=not retained
   if retained:
    post,_=expect_metrics([c['train'][i] for i in retained],c['test'],receipt['after'])
    assert max(v for row in post for v in row)<=tau
   else:assert receipt['after'] is None
   # Exhaust the only useful deletion endpoints. Unrelated decoys never repair a bad edge.
   candidates=[]
   for flags in itertools.product([0,1],repeat=4):
    deleted={i for i,flag in enumerate(flags) if flag};keep=set(range(len(c['train'])))-deleted
    safe=bool(keep) and not any(i in keep for i,j in bad_edges)
    if safe:candidates.append(len(deleted))
    subsets+=1
   assert (min(candidates) if candidates else None)==(len(necessary) if retained else None)
   assert len(receipt['decisions'])==len(protocol['average_budgets'])
   for d,bs in zip(receipt['decisions'],protocol['average_budgets']):
    assert Q(d['budget'])==Q(bs);low=sum(v for row in grid for v in row)/len(grid)/len(grid[0])<=Q(bs)
    assert d['low_average']==low and d['low_average_with_exposure']==(low and exposed>0)
    totals['contexts']+=1;totals['low_average']+=low;totals['low_average_with_exposure']+=low and exposed>0
  if controls:
   relabeled=matrix_of([[7*b+11 for b in a] for a in c['train']],[[7*b+11 for b in a] for a in c['test']])
   assert relabeled==grid
   reversed_grid=matrix_of(c['train'][::-1],c['test'][::-1]);assert reversed_grid==[x[::-1] for x in grid[::-1]]
   invariants+=2
 assert totals==out['summary']
 return dict(pairwise_values=pairs,anchor_subsets=subsets,invariance_controls=invariants,**totals)
def main():
 start=time.perf_counter();i=json.loads((ROOT/'study/inputs.json').read_text());p=json.loads((ROOT/'study/protocol.json').read_text());raw=(ROOT/'results/study.json').read_bytes();o=json.loads(raw)
 counts=check(i,p,o,True)
 assert matrix_of([[0,1]],[[0,1]])==[[Q(1)]]
 assert matrix_of([[0,1]],[[2,3]])==[[Q(0)]]
 invalid=0
 for a,b in [([],[[1]]),([[1]],[]),([[]],[[1]])]:
  try:matrix_of(a,b)
  except (ValueError,AssertionError):invalid+=1
 assert invalid==3
 mutants=[]
 for kind in ['cso','nearest','deletion','decision']:
  m=copy.deepcopy(o)
  if kind=='cso':m['cases'][0]['metrics']['cso']='1/7'
  elif kind=='nearest':m['cases'][0]['metrics']['maxima'][0]='1/7'
  elif kind=='deletion':m['cases'][0]['receipts'][0]['removed']=[0]
  else:m['cases'][0]['receipts'][0]['decisions'][0]['low_average']=False
  try:check(i,p,m)
  except AssertionError:mutants.append(kind)
  else:raise AssertionError('Corruption was not rejected: '+kind)
 report=dict(status='passed',study_sha256=hashlib.sha256(raw).hexdigest(),counts=counts,known_answer_controls=2,invalid_input_controls=invalid,rejected_mutants=mutants,elapsed_seconds=time.perf_counter()-start)
 (ROOT/'results/validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
