import csv
from math import fsum
from pathlib import Path
from statistics import median
if not __debug__:
    raise RuntimeError("Run without -O so all checks are enabled.")


def read(name):
    with Path(__file__).with_name(name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
rows=read('annual_costs.csv')
cost={(r['schedule'],r['price'],int(r['year']),r['model']):float(r['annual_net_EUR']) for r in rows}
assert len(rows)==len(cost)==325
models=sorted({r['model'] for r in rows if r['capacity']=='without ceilings'})
assert len(models)==12
paths=read('discounted_paths.csv')
assert len(paths)==24
diff=[]
for schedule in ('main','restored'):
    totals={m:fsum(cost[schedule,'base',2030+5*((t-2030)//5),m]/1.05**(t-2030) for t in range(2030,2051)) for m in models}
    for rank,m in enumerate(sorted(models,key=totals.get),1):
        row,=[r for r in paths if r['model']==m and r['schedule']==schedule]
        assert int(row['rank'])==rank and abs(float(row['discounted_EUR'])-totals[m])<.01
        excess=100*(totals[m]/min(totals.values())-1)
        assert abs(float(row['above_minimum_pct'])-excess)<1e-8 and excess<.018
        if m=='Calendar baseline':
            assert excess<.008
            print(schedule,'minimum:',min(totals,key=totals.get),'calendar premium (%):',excess)
    for k in (['low','base','high','half'] if schedule=='main' else ['base']):
        for y in range(2030,2051,5):
            necp=cost[schedule,k,y,'Shared NECP']
            vals=[cost[schedule,k,y,m] for m in models]
            assert min(vals)>necp if k=='half' else max(vals)<necp
            if k=='half':diff.extend(v-necp for v in vals)
assert len(diff)==60
print('Export stress test, excess over NECP (million EUR):',min(diff)/1e6,max(diff)/1e6)
components={(r['year'],r['price'],r['model']):[float(r[k]) for k in ('market_net_EUR','other_EUR','annual_net_EUR')] for r in rows if r['schedule']=='main' and r['capacity']=='without ceilings'}
d=[]
for (y,k,m),v in components.items():
    assert abs(sum(v[:2])-v[2])<.01
    if m=='Calendar baseline':continue
    base=components[y,k,'Calendar baseline']
    delta=[100*(a-b)/base[2] for a,b in zip(v,base)]
    assert delta[0]*delta[1]<0
    d.append(delta)
assert len(d)==220
print('Median absolute differences (%):',[median(map(abs,c)) for c in zip(*d)])
print("PASS: 325 dispatches, 24 discounted paths and 220 cost decompositions.")
