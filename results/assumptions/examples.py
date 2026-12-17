"""Reproduce the demand transformations, solar cohort and cost examples without optimisation."""
from pathlib import Path
from statistics import median
from math import fsum
import csv
import gzip

root = Path(__file__).resolve().parents[1]

def read(name):
    file = root / name
    with (gzip.open(file, "rt") if file.suffix == ".gz" else file.open(encoding="utf-8-sig")) as f:
        return list(csv.DictReader(f))

def demand():
    ref = read("planning/h2res/reference-2023.csv.gz")
    forecasts = read("profiles/2023.csv.gz")
    bias = {r["model"]: float(r["energy_bias_pct"]) for r in read("retrospective/by-year.csv")
            if r["year"] == "2023"}
    assert len(bias) == 12 and len(ref) == len(forecasts) == 8760
    stamps = [r["reference_timestamp_utc"] for r in ref]
    assert stamps == [r["timestamp_utc"] for r in forecasts]
    deduction = [fsum(float(v) for k,v in r.items() if k.startswith("deducted_")) for r in ref]
    order, whole = [], []
    for y in range(2030, 2051, 5):
        rows = read(f"planning/h2res/{y}.csv.gz")
        assert stamps == [r["reference_timestamp_utc"] for r in rows]
        for m, error in bias.items():
            raw = [float(r[m]) for r in forecasts]
            target = [float(r[m+"__total_mw"]) for r in rows]
            baseline = [float(r[m+"__baseline_mw"]) for r in rows]
            residual = [v/(1+error/100)-d for v,d in zip(raw,deduction)]
            scale = fsum(baseline)/fsum(residual)
            order.append(fsum(abs(v*scale-b) for v,b in zip(residual,baseline))/8760)
            scale = fsum(target)/fsum(raw)
            whole.append(fsum(abs(v*scale-t) for v,t in zip(raw,target))/8760)
    assert len(order) == len(whole) == 60
    assert round(median(order),1)==6.4 and round(median(whole),1)==168.4
    print("Median absolute hourly differences (MW), energy first and whole profile:",
          median(order),median(whole))

def solar():
    def key(r):
        return r["model"], r["anchor"]
    def select(path):
        rows = [r for r in read(path) if r["chronology"]=="2024" and r["model"]!="direct"]
        assert len(rows)==len(set(map(key,rows)))==60
        return {key(r): r for r in rows}
    old = select("historical_inputs/capacity_and_checks.csv")
    era = select("matched_years/annual.csv")
    assert set(old)==set(era)
    assert all(r["plan_hash"]!=era[k]["plan_hash"] and r["operation_hash"]!=era[k]["operation_hash"]
               for k,r in old.items())
    print("2024 comparison, Renewables.ninja and ERA5:",len(old),len(era))
    for k in ("plan_max_violation","operation_max_violation"):
        print(k,max(abs(float(r[k])) for r in old.values()))
        assert max(abs(float(r[k])) for r in old.values()) < 1e-6
    for field in ("price_hash","profile_hash"):
        assert all(r[field] and r[field]==era[k][field] for k,r in old.items())
    print("Matched demand and price identifiers for all 60 pairs.")

def economics():
    for r in read("planning_outcomes/capacity.csv"):
        if r["case"]=="uncapped" and r["model"]=="Calendar baseline" and r["year"] in ("2030","2040"):
            print(r["year"],"wind and utility PV additions (GW):",
                  float(r["wind_added_MW"])/1000,float(r["utility_solar_added_MW"])/1000)
    for r in read("assumptions/prices.csv"):
        if r["year"]=="2050":
            print("2050 CCGT fuel plus carbon (EUR/MWh):",
                  float(r["Gas"])/0.58+float(r["CO2_EUR_per_t"])*0.348276)

if __name__=="__main__":
    demand()
    solar()
    economics()
