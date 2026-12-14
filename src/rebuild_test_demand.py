"""Rebuild both shared hourly demand tests from metered load and sector schedules."""
import argparse
import csv
import gzip
from math import fsum
from pathlib import Path

from audit import ROOT, digest, hours, observed, read_json, require

PLAN = ROOT / "results" / "planning"
FIELDS = ("road_charging_mw", "heating_and_hot_water_mw", "cooling_mw")
YEARS = range(2030, 2051, 5)
CLOCK = hours(2023)


def hourly(path, expected):
    require(digest(path) == expected, f"Planning file changed: {path}")
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require([r["reference_timestamp_utc"] for r in rows] == CLOCK, f"Clock mismatch: {path}")
    return rows


def rebuild(cache):
    entry = read_json(ROOT / "data" / "entsoe-sources.json")["2023"]
    load = observed(2023, entry, cache)
    manifests = {folder: read_json(folder / "manifest.json") for folder in (PLAN, PLAN / "h2res")}
    ref_hash = manifests[PLAN]["reference_sha256"]
    require(manifests[PLAN / "h2res"]["reference_sha256"] == ref_hash, "Deductions differ")
    ref = hourly(PLAN / "reference-2023.csv.gz", ref_hash)
    residual = [mw - fsum(float(row["deducted_" + k]) for k in FIELDS)
                for mw, row in zip(load, ref, strict=True)]
    require(min(residual) >= 0 and fsum(residual) > 0, "Invalid residual demand")
    expected = read_json(ROOT / "results" / "planning_outcomes" / "test_demand_checks.json")
    for year in YEARS:
        budgets = [m["years"][str(year)]["annual_mwh"] for m in manifests.values()]
        require(budgets[0] == budgets[1], f"Annual budgets differ in {year}")
        scale = budgets[0]["baseline"] / fsum(residual)
        series = {}
        for label, folder in (("main", PLAN), ("restored", PLAN / "h2res")):
            info = manifests[folder]["years"][str(year)]
            rows = hourly(folder / f"{year}.csv.gz", info["sha256"])
            demand = [mw * scale + fsum(float(row[k]) for k in FIELDS)
                      for mw, row in zip(residual, rows, strict=True)]
            result = expected[str(year)][label]
            require(abs(fsum(demand) - budgets[0]["total"]) < 0.001, "Energy budget mismatch")
            require(abs(fsum(demand) - result["annual_MWh"]) < 0.001, "Annual check failed")
            require(abs(max(demand) - result["peak_MW"]) < 1e-6, "Peak check failed")
            require(CLOCK[demand.index(max(demand))] == result["peak_utc"], "Peak hour mismatch")
            series[label] = demand
        yield year, series


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT / "data" / "cache",
                        help="Folder containing the pinned ENTSO-E file. Download it if absent.")
    parser.add_argument("--write", action="store_true", help="Write local hourly files in work/test-demand")
    args = parser.parse_args()
    for year, values in rebuild(args.cache):
        print(year, "main and restored peaks (MW):", *(f"{max(v):.3f}" for v in values.values()))
        if args.write:
            folder = ROOT / "work" / "test-demand"
            folder.mkdir(parents=True, exist_ok=True)
            with (folder / f"{year}.csv").open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(("reference_timestamp_utc", "main_MW", "restored_MW"))
                writer.writerows(zip(CLOCK, values["main"], values["restored"], strict=True))
    print("PASS: annual energy, peak demand and peak hour for ten shared demand profiles.")


if __name__ == "__main__":
    main()
