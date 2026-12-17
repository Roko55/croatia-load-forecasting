"""Reproduce Fig. 6, Table 4 and the cost decomposition from published results."""
from pathlib import Path
import argparse
import csv
import math
import statistics

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT.parent

def rows(path):
    with (RESULTS / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def write(path, records):
    with path.open("w", encoding="utf-8", newline="") as stream:
        out = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(records)

def ranks(values, keys, tol=0):
    order = sorted(keys, key=values.get)
    result = {}
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]]-values[order[i]] <= tol:
            j += 1
        for m in order[i:j]:
            result[m] = (i+1+j)/2
        i = j
    return [result[m] for m in keys]

def rho(errors, costs):
    names = sorted(errors)
    return statistics.correlation(ranks(errors, names), ranks(costs, names, 1))

def main():
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT)
    parser.add_argument("--check-leap", type=Path, metavar="CACHE", help="ENTSO-E source cache for optional 2024 check")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    performance = {x["model"]:x for x in rows("retrospective/summary.csv")}
    names = {m:x["label"] for m,x in performance.items()}
    development = {x["model"]:float(x["shape_mae_mw"]) for x in rows("summary.csv")}
    base = {r["model"]:r for r in rows("historical_inputs/paths.csv") if r["chronology"]=="2023"}
    distance = {x["model"]:float(x["mean_absolute_distance_MW"]) for x in rows("planning_outcomes/distances.csv") if x["schedule"]=="restored" and x["year"]=="2030"}
    annual = [r for r in rows("costs/annual_costs.csv") if r["schedule"]=="restored" and r["price"]=="base" and r["capacity"]=="without ceilings"]
    assert len(annual)==60 and len(names)==12 and set(names.values())==set(base)
    means = {k:float(r["shape_mae_mw"]) for k,r in performance.items()}
    detail = []
    for m in sorted(means,key=means.get):
        name = names[m]
        r = base[name]
        plan = {int(x["year"]):x for x in annual if x["model"]==name}
        assert sorted(plan)==list(range(2030,2051,5))
        def pv(field):
            return math.fsum(float(plan[t-t%5][field])/1.05**(t-2030) for t in range(2030,2051))
        cost = pv("annual_net_EUR")
        revenue = -pv("market_net_EUR")
        other = pv("other_EUR")
        assert abs(cost-float(r["discounted_EUR"]))<.01 and abs(cost-other+revenue)<.01
        detail.append(dict(model=name,raw_MAE_MW=performance[m]["mae_mw"],shape_MAE_MW=means[m],
                           distance_2030_MW=distance[name],cost_EUR=cost,reference_EUR=r["direct_EUR"],
                           excess_EUR=cost-float(r["direct_EUR"]),excess_pct=r["difference_pct"],
                           net_trade_revenue_EUR=revenue,other_costs_EUR=other))
    cal_error = next(v["shape_MAE_MW"] for v in detail if v["model"] == "Calendar baseline")
    for v in detail:
        v["shape_pct_calendar"] = 100*v["shape_MAE_MW"]/cal_error
        assert abs(float(v["excess_pct"])-100*v["excess_EUR"]/float(v["reference_EUR"]))<1e-8
    write(args.out/"base_models.csv",detail)
    costs = {r["model"]:r["cost_EUR"] for r in detail}
    other = {r["model"]:r["other_costs_EUR"] for r in detail}
    revenue = {r["model"]:r["net_trade_revenue_EUR"] for r in detail}
    cal = names["calendar_recent"]
    assert all((other[m]-other[cal])*(revenue[m]-revenue[cal])>0 for m in costs if m!=cal)
    print("LSTM minus calendar (EUR):",*[v["LSTM"]-v[cal] for v in [other,revenue,costs]])
    print("Lowest development shape MAE:",names[min(development,key=development.get)])
    print("Base case rho (three-year error, 2030 profile distance):",rho({names[k]:v for k,v in means.items()},costs),rho(distance,costs))
    for necp in [True,False]:
        sample = [x for x in rows("planning_outcomes/exchange_hours.csv") if x["schedule"]=="restored" and x["price"]=="base" and (x["model"]=="Shared NECP")==necp]
        assert len(sample)==(5 if necp else 60)
        num = sum(int(x["either_limit_hours"]) for x in sample)
        den = sum(int(x["hours"]) for x in sample)
        print("With ceilings" if necp else "Without ceilings",num,den,100*num/den)
    comparison = []
    for year in ("2023","2024","2025"):
        a = {x["model"]:float(x["shape_mae_mw"]) for x in rows("retrospective/by-year.csv") if x["year"]==year}
        b = {x["model"]:float(x["discounted_EUR"]) for x in rows("matched_years/paths.csv") if x["chronology"]==year}
        assert len(a)==12 and set(a)==set(b)==set(names)
        best = min(a,key=a.get)
        cheapest = min(b,key=b.get)
        reduced = {m:v for m,v in a.items() if m not in ("chronos2","timesfm3")}
        comparison.append(dict(year=year,lowest_shape_MAE=names[best],lowest_cost=names[cheapest],
                               spearman=rho(a,b),accuracy_winner_gap_EUR=b[best]-b[cheapest],
                               accuracy_winner_gap_pct=100*(b[best]/b[cheapest]-1),
                               spread_pct=100*(max(b.values())/min(b.values())-1),
                               rho_without_pretrained=rho(reduced,b)))
        if year=="2023":
            print("Base case rho (2023):",rho({names[k]:v for k,v in a.items()},costs))
        if year=="2024" and args.check_leap:
            import sys
            sys.path.insert(0,str(RESULTS.parent/"src"))
            import audit
            cfg=audit.read_json(RESULTS.parent/"configs/protocol.json")
            actual=audit.observed(2024,audit.read_json(RESULTS.parent/"data/entsoe-sources.json")[year],args.check_leap)
            predicted=audit.predictions(2024,cfg["retrospective"][year],cfg["models"])
            keep=[i for i,t in enumerate(audit.hours(2024)) if not t.startswith("2024-02-29")]
            assert len(keep)==8760
            def score(v):
                scale=math.fsum(actual[i] for i in keep)/math.fsum(v[i] for i in keep)
                return math.fsum(abs(actual[i]-scale*v[i]) for i in keep)/len(keep)
            short={m:score(v) for m,v in predicted.items()}
            assert sorted(short,key=short.get)==sorted(a,key=a.get)
            print("2024 shape ranking unchanged after removing 29 February")
    write(args.out/"year_ranks.csv",comparison)

if __name__=="__main__":
    main()
