"""Compare discounted costs under two settlement rules, holding capacity fixed."""
from pathlib import Path
import csv
from math import fsum
from statistics import median

root = Path(__file__).resolve().parent

def read(path):
    with (root/path).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def key(r):
    return r["price"], int(r["year"]), r["model"]

def selected(rows):
    return [r for r in rows if r["schedule"]=="main" and r["price"] in {"base","half"}]

rows = selected(read("annual_costs.csv"))
checks = selected(read("../planning_outcomes/dispatch_checks.csv"))
costs = {key(r):float(r["annual_net_EUR"]) for r in rows}
assert len(rows)==len(checks)==len(costs)==len(set(map(key,checks)))==130
for r in checks:
    assert int(r["status"])==2 and float(r["max_violation"])<=1e-6
    cost = costs[key(r)]
    assert abs(cost-float(r["objective_annual_EUR"]))<0.01
    assert abs(cost-float(r["market_net_EUR"])-float(r["other_EUR"]))<0.01

names = sorted({r["model"] for r in rows if r["capacity"]=="without ceilings"})
assert len(names)==12
summary = []
for case in ("base","half"):
    for year in [2030,2035,2040,2045,2050,None]:
        def value(model):
            if year is not None:
                return costs[case,year,model]
            return fsum(costs[case,y-y%5,model]/1.05**(y-2030) for y in range(2030,2051))
        necp = value("Shared NECP")
        plans = [value(m) for m in names]
        assert necp>0 and min(plans)>0
        assert min(plans)>necp if case=="half" else max(plans)<necp
        summary.append(dict(case=case,period=year or "2030-2050 discounted",
                            NECP_EUR=necp,median_no_ceilings_EUR=median(plans),
                            median_difference_pct=100*(median(plans)/necp-1),
                            spread_within_twelve_pct=100*(max(plans)/min(plans)-1)))
    print(case,summary[-1])
with (root/"export_price.csv").open("w",newline="",encoding="utf-8") as f:
    writer=csv.DictWriter(f,summary[0].keys(),lineterminator="\n")
    writer.writeheader()
    writer.writerows(summary)
