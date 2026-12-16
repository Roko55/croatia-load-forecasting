"""Paired changes from the 2023 case, with no solar or wind ceilings."""
from pathlib import Path
import csv
from statistics import median

base = Path(__file__).resolve().parent
def read(name):
    with (base / (name + '.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

models = {r['code']: r['name'] for r in read('model_names') if r['code'] != 'direct'}
annual = {(int(r['chronology']),r['model'],int(r['year'])):float(r['annual_net_EUR']) for r in read('annual')}
cost = {(int(r['chronology']),r['model']):float(r['discounted_EUR']) for r in read('paths')}
cap = {(2023,r['model'],int(r['year'])):(float(r['solar_installed_MW']),float(r['wind_installed_MW'])) for r in read('../planning_outcomes/capacity') if r['case']=='uncapped'}
trade = {(2023,r['model'],int(r['year'])):-float(r['market_net_EUR']) for r in read('../costs/annual_costs') if r['schedule']=='restored' and r['price']=='base' and r['capacity']=='without ceilings'}
for r in read('capacity_and_checks'):
    if r['model'] in models:
        key = int(r['chronology']),models[r['model']],int(r['anchor'])
        cap[key] = float(r['solar_MW']),float(r['wind_MW'])
for r in read('new_ledger'):
    if r['model'] in models:
        key = int(r['chronology']),models[r['model']],int(r['year'])
        trade[key] = -float(r['market_purchase'])-float(r['market_sale_credit'])
assert len(models)==12 and len(cap)==len(trade)==180 and len(cost)==36
years = range(2030,2051,5)
weights = {y:sum(1.05**(2030-i) for i in range(y,min(y+5,2051))) for y in years}
def values(c,m):
    v={}
    for y in years:
        k=c,m,y
        v[f'Solar MW {y}'],v[f'Wind MW {y}']=cap[k]
        v[f'Annual net cost EUR {y}']=annual[k]
    v['Net cost']=cost[c,m]
    assert abs(sum(annual[c,m,y]*weights[y] for y in years)-cost[c,m])<0.01
    v['Net trade revenue']=sum(trade[c,m,y]*weights[y] for y in years)
    v['Other costs']=v['Net cost']+v['Net trade revenue']
    return v

# Annual costs and capacities refer to the five planning years.
# The final three metrics are discounted totals for 2030 to 2050, in 2025 EUR.
def compare():
    for c in (2024, 2025):
        pairs = [(m, values(2023, m), values(c, m)) for m in models.values()]
        for key in pairs[0][1]:
            changes = [100 * (b[key] / a[key] - 1) for _, a, b in pairs]
            yield (c, key, median(changes), min(changes), max(changes))

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O to enable checks.')
    results = list(compare())
    assert len(results) == 36
    print('Historical inputs,Metric,Median change (%),Minimum (%),Maximum (%)')
    for c, key, middle, low, high in results:
        print(f'{c},{key},{middle:.6f},{low:.6f},{high:.6f}')
