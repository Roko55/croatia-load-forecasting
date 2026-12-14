"""Audit annual planning outputs and the weighting of the last block. No solver required."""
import csv
from math import fsum, sqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O to enable all checks.")

ROOT = Path(__file__).resolve().parent
YEARS = range(2030, 2051, 5)
CAL = "Calendar baseline"


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def audit():
    decisions = read("necp_by_asset.csv")
    models = list(decisions[0])[3:-1]
    assert len(set(models)) == 12
    assets = {r["asset"] for r in read("generator_options.csv")} | {"Liion_storage"}
    groups = {(int(r["year"]), r["asset"]): r for r in decisions}
    assert len(groups) == len(decisions) == 155
    for y in YEARS:
        for unit in assets:
            row = groups[y, unit]
            values = [float(row[m]) for m in models]
            assert max(values) - min(values) == float(row["max_spread"]) == 0
    plans = read("capacity.csv")
    cap = {(r["case"], int(r["year"]), r["model"]): r for r in plans}
    trade = read("planning_trade.csv")
    flows = {(r["Scenario"], int(r["Year"]), r["Workflow"]): r for r in trade}
    checks = read("solver.csv")
    assert len(cap) == len(plans) == len(flows) == len(trade) == len(checks) == 120
    assert set(cap) == set(flows) == {(r["case"], int(r["year"]), r["model"]) for r in checks}
    assert all(r["status"] == "2" and float(r["bar_conv_tol"]) == 1e-9 and
               max(float(r["constraint"]), float(r["bound"])) < 1e-10 for r in checks)
    limits = {int(r["Year"]): r for r in read("limits.csv")}
    for y in YEARS:
        for m in models:
            plan = cap["necp", y, m]
            for tech in ("wind", "solar"):
                installed = float(plan[tech + "_installed_MW"])
                ceiling = float(limits[y][tech.title() + " ceiling (GW)"]) * 1000
                assert installed <= ceiling + 1e-5
                assert (abs(installed - ceiling) > 1e-5) == (tech == "solar" and y == 2035)
            for field, prefix in [("wind_added_MW", "HR_Wind_"), ("utility_solar_added_MW", "HR_Solar_")]:
                assert abs(float(plan[field]) - sum(float(groups[y,u][m]) for u in assets if u.startswith(prefix))) < 1e-5
            battery = float(groups[y, "Liion_storage"][m]) * sqrt(.92) / 4
            assert abs(float(plan["battery_added_MW_AC"]) - battery) < 1e-5
            for case in ("necp", "uncapped"):
                active = sum(float(cap[case,t,m]["battery_added_MW_AC"]) for t in YEARS if 0 <= y-t < 15)
                assert abs(active - float(cap[case,y,m]["battery_in_service_MW_AC"])) < 1e-5
                assert abs(active - (250 if y >= (2050 if case == "necp" else 2045) else 0)) < 1e-5
    paths = {tuple(round(float(cap["uncapped",y,m][tech+"_installed_MW"]), 5)
                   for y in YEARS for tech in ("solar", "wind")) for m in models}
    assert len(paths) == 12
    print("PASS: 155 groups, 120 plans, 12 distinct paths without ceilings.")
    print("Fig. 4: physical exports relative to calendar (%)")
    for m in models:
        print(m, [round(100*(float(flows["necp",y,m]["Physical exports (TWh)"]) /
                            float(flows["necp",y,CAL]["Physical exports (TWh)"])-1), 3) for y in YEARS])
    data = read("../costs/annual_costs.csv")
    dispatch = read("dispatch_checks.csv")
    def key(r):
        return r["schedule"], r["price"], r["year"], r["model"]
    reference = {key(r): float(r["annual_net_EUR"]) for r in data}
    assert len(reference) == len(dispatch) == len(set(map(key,dispatch))) == 325
    for row in dispatch:
        objective = float(row["objective_annual_EUR"])
        assert abs(objective - reference[key(row)]) < .001
        assert row["status"] == "2" and float(row["max_violation"]) < 1e-10
        assert abs(objective - float(row["market_net_EUR"]) - float(row["other_EUR"])) < .001
    tests = read("dispatch_trade.csv")
    trade = {(int(r["year"]),r["model"]):r for r in tests}
    assert len(tests) == len(trade) == 65
    for y in YEARS:
        for field in ("physical_export_TWh","physical_import_TWh"):
            necp = float(trade[y,"Shared NECP"][field])
            vals = [float(trade[y,m][field]) for m in models]
            if field == "physical_export_TWh":
                assert min(vals) > necp
                if y == 2040:
                    print("2040 exports (TWh), NECP and range without ceilings:", necp, min(vals), max(vals))
            else:
                assert max(vals) < necp
    print("PASS: 325 dispatch objectives and 65 shared-demand trade records.")
    for schedule in ("main", "restored"):
        annual = {(int(r["year"]),r["model"]):float(r["annual_net_EUR"]) for r in data
                  if r["price"] == "base" and r["schedule"] == schedule and r["capacity"] == "without ceilings"}
        assert len(annual) == 60
        for end in (2050, 2054):
            pv = {m:fsum(annual[2030+5*((t-2030)//5),m]/1.05**(t-2030) for t in range(2030,end+1)) for m in models}
            best = min(pv,key=pv.get)
            premium = 100*(pv[CAL]/pv[best]-1)
            print(schedule, end, best, "calendar premium (%)", round(premium, 4))
            if end == 2054:
                assert best == "Chronos-2" and round(premium,4) == (0.0222 if schedule=="main" else 0.0228)


if __name__ == "__main__":
    audit()
