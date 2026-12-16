from pathlib import Path
import csv,math
if not __debug__:
 raise RuntimeError("Run Python without -O so validation checks are enabled.")
base=Path(__file__).resolve().parent
def read(name):
 with (base/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
codes={r['code']:r['name'] for r in read('model_names')}
a=read('annual')
annual={(int(r['chronology']),r['model'],int(r['year'])):float(r['annual_net_EUR']) for r in a}
assert len(annual)==len(a)==195
ledger=read('new_ledger');assert len(ledger)==135
for r in ledger:
 y=int(r.pop('year'));c=int(r.pop('chronology'));m=codes[r.pop('model')]
 assert abs(math.fsum(map(float,r.values()))-annual[c,m,y])<.01
rho=read('paths')
assert len(rho)==36
for c in [2023,2024,2025]:
 costs={}
 for m in codes.values():
  costs[m]=math.fsum(annual[c,m,anchor]*sum(1/(1.05**i) for i in range(anchor-2030,min(21,anchor-2030+5))) for anchor in range(2030,2051,5))
 direct=costs.pop('Direct plan')
 for m,v in costs.items():
  r,=[r for r in rho if r['model']==m and int(r['chronology'])==c]
  assert abs(float(r['direct_EUR'])-direct)<.01
  assert abs(float(r['discounted_EUR'])-v)<.01
  assert abs(float(r['difference_EUR'])-(v-direct))<.01
  assert abs(float(r['difference_pct'])-100*(v/direct-1))<1e-9
 lo=min(costs.values());hi=max(costs.values())
 r,=[r for r in read('summary') if int(r['chronology'])==c]
 assert abs(float(r['spread_pct'])-100*(hi/lo-1))<1e-9
 assert r['minimum_model']==min(costs,key=costs.get)
 for key,value in [('direct_EUR',direct),('min_EUR',lo),('max_EUR',hi)]:
  assert abs(float(r[key])-value)<.01
 for key,value in [('lo_pct',lo),('hi_pct',hi)]:
  assert abs(float(r[key])-100*(value/direct-1))<1e-9
 print(c, r['minimum_model'], f"{100*(hi/lo-1):.3f}% spread")


def record(row):
 return int(row['chronology']),codes[row['model']],int(row.get('year') or row['anchor'])

original={k for k in annual if k[0]==2023 and k[1]!='Direct plan'}
assert len(original)==60
extra=set(annual)-original
for table in ['new_ledger','new_annual','hourly_checks','capacity_and_checks']:
 rows=read(table)
 assert len(rows)==len(extra) and set(map(record,rows))==extra
for row in read('capacity_and_checks'):
 assert abs(float(row['annual_net_EUR'])-annual[record(row)])<.01
archive=base.parent/'costs'/'annual_costs.csv'
if archive.exists():
 with archive.open(encoding='utf-8-sig') as file:
  prior={(2023,r['model'],int(r['year'])):float(r['annual_net_EUR']) for r in csv.DictReader(file)
         if r['schedule']=='restored' and r['price']=='base' and r['capacity']=='without ceilings'}
 assert set(prior)==original and all(abs(annual[k]-v)<.01 for k,v in prior.items())
 print('60 original costs verified against the cost archive')
print('195 annual costs, 135 additional ledgers and 36 discounted comparisons verified')
