# Capacity decisions and physical trade in Croatia

Run `python results/planning_outcomes/verify.py` from the repository root with Python 3.12 or later. This standard-library check reads the files here and [annual costs](../costs/annual_costs.csv). To redraw Fig. 5, install Matplotlib and run `python results/planning_outcomes/figure5.py`. The figure is written here as PNG, PDF and SVG. Arial is preferred, with DejaVu Sans as fallback.

## What was selected

- [capacity.csv](capacity.csv) contains 12 demand models × 5 investment dates × 2 cases. The case `necp` uses solar and wind ceilings derived from Croatia’s National Energy and Climate Plan. The case `uncapped` removes those ceilings and their derived regional limits. Other constraints remain. Solar and wind are installed MW. Additions are decisions at each date. Battery power in service sums model additions still within their 15-year lifetime and excludes pre-existing and committed batteries. Values below solver precision may appear as small nonzero additions.
- [necp_by_asset.csv](necp_by_asset.csv) records the 12 decisions before grouping for every asset and date. The last column is the largest minus the smallest addition across models. Battery energy is internal MWh. Multiply by the square root of 0.92 and divide by four hours to obtain MW AC. The other rows use MW.
- [opening_assets.csv](opening_assets.csv), [generator_options.csv](generator_options.csv) and [limits.csv](limits.csv) summarise the starting fleet, build options and ceilings. The battery allowance includes prior model investments still in service.
- [solver.csv](solver.csv) reports Gurobi planning diagnostics. Status 2 indicates optimality within solver tolerances. Constraint and bound violations are in model units. Neither feasibility nor barrier convergence certifies unique decisions or an economically meaningful rank.

## How to read the comparisons

[planning_trade.csv](planning_trade.csv) reports physical trade in TWh under each model’s **own** planning demand. For Fig. 4, within each NECP year divide exports by calendar exports, subtract one and multiply by 100. These flows include the Croatian allocation from Krško and differ from market settlement. The [cost comparisons](../costs/) instead use shared demand to test fixed portfolios.

For Fig. 5 the upper panels show capacity in service, with the median across models for the case without ceilings. The lower panels show individual 2050 capacities. The 250 MW added in 2045 without ceilings remain in service in 2050.

Discounted costs count 2030–2050 inclusive. The alternative calculation repeats the 2050 annual cost for four more years, with the same 5% discount rate. It checks the weight of the last block only. There are no new investment decisions, dispatch runs or forecasts for 2051–2054.

## Fixed portfolios and shared demand

[dispatch_trade.csv](dispatch_trade.csv) contains the 65 annual physical trade results at reference prices under the main test demand. Each year has one shared NECP portfolio and twelve plans selected without ceilings. These are the data for the comparison of physical exports in 2040.

[dispatch_checks.csv](dispatch_checks.csv) covers all 325 fixed-portfolio runs. Each annualised objective is in 2025 EUR. Net market cost is purchases minus sales revenue. Other costs sum the remaining ledger entries independently. The code checks their sum against the objective to within EUR 0.001. This file includes the 20 shared NECP cost splits omitted in the original annual costs table. Status 2 indicates solver optimality within tolerances. The maximum recorded violation is in model units. These checks do not require access to individual hourly records.
