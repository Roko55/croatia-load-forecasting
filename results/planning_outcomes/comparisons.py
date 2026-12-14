"""Recalculate the manuscript comparisons from archived annual aggregates."""
from math import fsum, sqrt
from statistics import correlation, mean
from verify import read, YEARS, CAL

names = dict(zip(
    "calendar_recent sarimax gam_thermal lightgbm_thermal random_forest ffn tcn_median lstm nhits tft chronos2 timesfm3".split(),
    [CAL, "SARIMAX", "GAM", "LightGBM", "Random Forest", "MLP", "TCN", "LSTM",
     "N-HiTS", "TFT", "Chronos-2", "TimesFM-3"], strict=True))
models = list(names.values())
shared = "Shared NECP"


def key(r):
    return r["schedule"], r["price"], int(r["year"]), r["model"]


costs = {key(r): float(r["annual_net_EUR"]) for r in read("../costs/annual_costs.csv")}
parts = read("annual_components.csv")
assert len(parts) == len(costs) == 325 and set(map(key, parts)) == set(costs)
charges = {}
for r in parts:
    s, k, y, m = key(r)
    cap, fixed, variable, market = (float(r[f]) for f in
        ("annual_capital_EUR", "fixed_OM_EUR", "variable_and_other_EUR", "net_market_EUR"))
    assert abs(fsum([cap, fixed, variable, market]) - costs[key(r)]) < .001
    assert abs(charges.setdefault((y,m),cap) - cap) < .001

rates = {(int(r["year"]), r["technology"]): float(r["annual_per_unit_EUR"])
         for r in read("capital_rates.csv")}
add = {}
for r in read("capacity.csv"):
    m = shared if r["case"] == "necp" else r["model"]
    y = int(r["year"])
    assert abs(float(r["new_ccgt_MW"])) + abs(float(r["rooftop_added_MW"])) < .00001
    payment = (float(r["wind_added_MW"]) * rates[y,"wind"]
               + float(r["utility_solar_added_MW"]) * rates[y,"utility_pv"]
               + float(r["battery_added_MW_AC"]) * 4 / sqrt(.92) * rates[y,"battery"])
    assert abs(add.setdefault((y,m),payment)-payment) < .001

for (y,m), capital in charges.items():
    # The earliest new battery comes online in 2045. No new asset retires by 2050.
    by_date = [add[t,m] for t in YEARS if t <= y]
    assert abs(fsum(by_date) - capital) < .01
    if y == 2045 and m in (CAL,"LightGBM"):
        print("2045 capital by investment date (EUR)", m, by_date)

for price in ("base","low","high","half"):
    pv = {m:fsum(costs["main",price,2030+5*((t-2030)//5),m]/1.05**(t-2030)
                 for t in range(2030,2051)) for m in models}
    best = min(pv,key=pv.get)
    gap = pv[CAL]-pv[best]
    print(price, best, "calendar excess (EUR, %)", round(gap,2), round(100*gap/pv[best],4))
    assert round(100*gap/pv[best],4) == dict(base=.0047,low=.0376,high=.1795,half=.0721)[price]

scores = read("../retrospective/by-year.csv")
peak = {names[m]:mean(float(r["top_5pct_overlap_pct"]) for r in scores if r["model"]==m)
        for m in names}
dist = {(r["schedule"],int(r["year"]),r["model"]):float(r["mean_absolute_distance_MW"])
        for r in read("distances.csv")}
assert len(dist)==120
for s in ("main","restored"):
    for y in YEARS:
        annual = [costs[s,"base",y,m] for m in models]
        assert min(b-a for a,b in zip(sorted(annual),sorted(annual)[1:])) > 1
        # Negative overlap ranks the highest overlap first. Costs and distances rank lowest first.
        rho = correlation([-peak[m] for m in models],annual,method="ranked")
        distance_rho = correlation([dist[s,y,m] for m in models],annual,method="ranked")
        reduction = 100*(1-dist[s,y,"LightGBM"]/dist[s,y,CAL])
        print(s,y,"peak rho, distance rho, distance reduction (%)",
              round(rho,2),round(distance_rho,2),round(reduction,2))
        if s=="main":
            assert round(rho,2)==[-.25,.27,.26,-.32,-.36][(y-2030)//5]

hits = read("exchange_hours.csv")
assert len(hits)==130 and set(map(key,hits)) == {k for k in costs if k[1]=="base"}
for r in hits:
    assert int(r["hours"])==8760
    assert 0 <= int(r["import_limit_hours"])+int(r["export_limit_hours"]) == int(r["either_limit_hours"]) <= int(r["either_limit_hours_at_1MW"]) <= 8760
for s in ("main","restored"):
    for necp in (True,False):
        group = [r for r in hits if r["schedule"]==s and (r["model"]==shared)==necp]
        n = len(group)*8760
        count = sum(int(r["either_limit_hours"]) for r in group)
        print(s,"NECP" if necp else "without ceilings","hours at a limit",count,n,round(100*count/n,2))
        assert round(100*count/n,1)=={("main",True):1.6,("main",False):21.6,
                                    ("restored",True):1.3,("restored",False):21.1}[s,necp]
print("PASS: annual costs, capital payments, discounted comparisons, ranks and exchange counts.")
