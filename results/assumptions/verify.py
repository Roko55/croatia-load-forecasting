"""Audit published assumptions and compare solar methods without invoking H2RES."""
import csv
from math import isclose
from pathlib import Path
from statistics import median

base = Path(__file__).resolve().parent

def read(path):
    with (base / (path + ".csv")).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

years = {str(y) for y in range(2030, 2051, 5)}
rates = {(r["year"], r["technology"]): r for r in read("investment")}
assert set(rates) == {(y, k) for y in years for k in
                      ("utility_pv", "rooftop_pv", "wind", "ccgt", "battery")}
for r in rates.values():
    payment = float(r["upfront_EUR_per_unit"]) * .05 / (1 - 1.05 ** -float(r["life_years"]))
    assert isclose(payment, float(r["annual_capital_EUR_per_unit"]))
old = read("../planning_outcomes/capital_rates")
assert len(old) == 15
for r in old:
    new = rates[r["year"], r["technology"]]
    assert new["unit"] == r["unit"]
    assert isclose(float(new["annual_capital_EUR_per_unit"]), float(r["annual_per_unit_EUR"]))
for name in ["limits", "prices"]:
    assert {r["year"] for r in read(name)} == years
for r in read("limits"):
    for kind, start in [("solar", 1372.582), ("wind", 1281.85)]:
        assert isclose(float(r[kind+"_reference_headroom_mw"]) + start,
                       float(r[kind+"_total_ceiling_mw"]))
    for side in ["import", "export"]:
        mean = float(r[side+"_sum_MWh"]) / 8760
        assert float(r[side+"_min_MW"]) <= mean <= float(r[side+"_max_MW"])
solar = read("../matched_years/solar_validation")
assert len(solar) == 9
for zone in {r["zone"] for r in solar}:
    series = {r["year"]: r for r in solar if r["zone"] == zone}
    assert len({r["scale"] for r in series.values()}) == 1
    assert not series["2025"]["reference_hours"]
    for year in ["2023", "2024"]:
        row = series[year]
        bias = 100 * (float(row["proxy_hours"]) / float(row["reference_hours"]) - 1)
        assert isclose(bias, float(row["bias_pct"]), abs_tol=1e-8)
        assert abs(bias) < (1e-8 if year == "2023" else 1)

def compare(year, anchor, field):
    values = []
    for folder, annual in [("historical_inputs","capacity_and_checks"), ("matched_years","annual")]:
        rows = read("../" + folder + "/" + (annual if anchor else "paths"))
        subset = [r for r in rows if r["chronology"] == year and r["model"] != "direct"
                  and (not anchor or r["anchor"] == anchor)]
        if year == "2023" and anchor and folder == "historical_inputs":
            subset = [dict(r, solar_MW=r["solar_installed_MW"])
                      for r in read("../planning_outcomes/capacity")
                      if r["case"] == "uncapped" and r["year"] == anchor]
        assert len(subset) == len({r["model"] for r in subset}) == 12
        values.append(median(float(r[field]) for r in subset))
    a, b = values
    print(year, anchor or "2030-2050", field, f"{a:.3f}", f"{b:.3f}", f"{100*(b/a-1):+.3f}%")

print("Source year, period, metric, Renewables.ninja median, ERA5 median, relative change")
for year in ["2023", "2024"]:
    for anchor in ["2030", "2050"]:
        compare(year, anchor, "solar_MW")
    compare(year, None, "discounted_EUR")
