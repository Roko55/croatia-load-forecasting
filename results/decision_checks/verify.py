"""Rebuild decision comparisons and Figure 7 from existing results. No solver required."""
import csv
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent

def read(name):
    with (HERE.parent / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save(name, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def key(r):
    return r["chronology"], r["model"], r["anchor"]

annual = read("matched_years/annual.csv")
quality = read("decision_checks/quality.csv")
assert len(annual) == len(quality) == len(set(map(key, quality))) == 195
assert set(map(key, quality)) == set(map(key, annual))
for r in quality:
    for phase in ["plan", "dispatch"]:
        assert r[phase + "_status_checked"] == "2"
        for metric in ["bound", "constraint"]:
            assert 0 <= float(r[phase+"_"+metric]) <= 1e-6

development = read("summary.csv")
choice = min(development, key=lambda r: float(r["shape_mae_mw"]))["model"]
assert choice == "lightgbm_thermal"
scores = read("retrospective/by-year.csv")
paths = read("matched_years/paths.csv")
decisions = []
for y in ["2023", "2024", "2025"]:
    costs = {r["model"]: float(r["discounted_EUR"]) for r in paths if r["chronology"] == y}
    errors = {r["model"]: float(r["shape_mae_mw"]) for r in scores if r["year"] == y}
    assert len(costs) == 12 and costs.keys() == errors.keys()
    ten = sorted(costs.keys() - {"timesfm3", "chronos2"})
    values = [costs[m] for m in ten]
    delta = costs[choice] - costs["calendar_recent"]
    decisions.append(dict(year=y,selected=choice,vs_calendar_EUR=delta,
                          vs_calendar_pct=100*delta/costs["calendar_recent"],
                          ten_lowest_error=min(ten,key=errors.get),
                          ten_lowest_cost=min(ten,key=costs.get),
                          ten_spread_pct=100*(max(values)/min(values)-1)))
save("decisions.csv", decisions)

results = {r["model"]: r for r in read("matched_years/model_values.csv") if r["chronology"] == "2024"}
diff = {k:float(results["TimesFM-3"][k])-float(results["Chronos-2"][k])
        for k in ["Solar MW 2030","Wind MW 2030","Other costs","Net trade revenue","Net cost"]}
assert abs(diff["Other costs"]-diff["Net trade revenue"]-diff["Net cost"]) < .01
save("timesfm_minus_chronos_2024.csv", [diff])

operating = read("costs/annual_costs.csv")
prices = []
for case in ["low","base","high","half"]:
    for y in range(2030,2051,5):
        group = [r for r in operating if r["schedule"]=="main" and r["price"]==case and int(r["year"])==y]
        base, = [float(r["annual_net_EUR"]) for r in group if r["capacity"]=="NECP"]
        values = [float(r["annual_net_EUR"]) for r in group if r["capacity"]=="without ceilings"]
        assert len(values)==12 and base>0
        assert min(values)>base if case=="half" else max(values)<base
        prices.append(dict(price_case=case,year=y,NECP_million_EUR=base/1e6,
                           median_no_ceilings_million_EUR=median(values)/1e6,
                           savings_pct=100*(1-median(values)/base)))
save("Fig7_data.csv",prices)
print("Checked 195 planning/dispatch pairs, three decision comparisons and 20 price cases by year.")
