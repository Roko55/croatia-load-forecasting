# Capacity decisions and physical trade in Croatia

Run `python results/planning_outcomes/verify.py` from the repository root with Python 3.12 or later. This standard-library check reads the files here and [annual costs](../costs/annual_costs.csv). To redraw Figs. 4 and 5, install Matplotlib and run `python results/planning_outcomes/capacity_figures.py`. The script writes separate PNG, SVG and PDF files under `figures/`, plus the percentage differences in `Fig5_data.csv`. Use `figure5.py` for a combined capacity chart.

## What was selected

- [capacity.csv](capacity.csv) contains 12 demand models × 5 investment dates × 2 cases. The case `necp` uses solar and wind ceilings derived from Croatia’s National Energy and Climate Plan. The case `uncapped` removes those ceilings and their derived limits on individual projects. Other constraints remain. Solar and wind are installed MW. Additions are decisions at each date. Battery power in service sums model additions still within their 15-year lifetime and excludes pre-existing and committed batteries. Values below solver precision may appear as small nonzero additions.
- [necp_by_asset.csv](necp_by_asset.csv) records the 12 decisions before grouping for every asset and date. The last column is the largest minus the smallest addition across models. Battery energy is internal MWh. Multiply by the square root of 0.92 and divide by four hours to obtain MW AC. The other rows use MW.
- [opening_assets.csv](opening_assets.csv), [generator_options.csv](generator_options.csv) and [limits.csv](limits.csv) summarise the starting fleet, build options and ceilings. The battery allowance includes prior model investments still in service.
- [solver.csv](solver.csv) reports Gurobi planning diagnostics. Status 2 indicates optimality within solver tolerances. Constraint and bound violations are in model units. Neither feasibility nor barrier convergence certifies unique decisions or an economically meaningful rank.

## How to read the comparisons

[planning_trade.csv](planning_trade.csv) reports physical trade in TWh under each model’s **own** planning demand. For Fig. 3, within each NECP year divide exports by calendar exports, subtract one and multiply by 100. These flows include the Croatian allocation from Krško and differ from market settlement. The [cost comparisons](../costs/) instead use shared demand to test fixed portfolios.

Figure 4 shows capacity in service, using the median across models without ceilings. Figure 5 compares individual 2050 capacities without ceilings against the calendar model. Both technologies use the same percentage scale and models are ordered by solar capacity. The 250 MW added in 2045 without ceilings remain in service in 2050.

Discounted costs count 2030–2050 inclusive. The alternative calculation repeats the 2050 annual cost for four more years, with the same 5% discount rate. It checks the weight of the last block only. There are no new investment decisions, dispatch runs or forecasts for 2051–2054.

## Fixed portfolios and shared demand

[dispatch_trade.csv](dispatch_trade.csv) contains the 65 annual physical trade results at reference prices under the alternative sector schedules (`main`). Each year has one shared NECP portfolio and twelve plans selected without ceilings. These are the data for the comparison of physical exports in 2040.

[dispatch_checks.csv](dispatch_checks.csv) covers all 325 archived fixed-portfolio runs, including the 65 outside the symmetric price comparison. Each annualised objective is in 2025 EUR. Net market cost is purchases minus sales revenue. Other costs sum the remaining ledger entries independently. The code checks their sum against the objective to within EUR 0.001. This file includes 20 shared NECP cost splits missing from annual_costs.csv. Status 2 indicates solver optimality within tolerances. The maximum recorded violation is in model units. These checks do not require access to individual hourly records.

## Discounting, ranks and exchange limits

Run `python results/planning_outcomes/comparisons.py` from the repository root with Python 3.12 or newer. It uses the standard library, the planning tables above, [historical peak scores](../retrospective/by-year.csv) and [annual costs](../costs/annual_costs.csv). The price comparisons use only the main schedules and fixed investments. Each percentage compares the calendar path with the cheapest complete path at that price. The additional schedule test exists only at reference prices.

- [annual_components.csv](annual_components.csv) splits each of 325 annual net costs into annual capital payments, fixed operation and maintenance, other operating costs (including fuel, emissions and throughput charges), and market purchases less sales. All amounts use 2025 EUR. Individual annual figures retain full numerical precision.
- [capital_rates.csv](capital_rates.csv) gives annual payments per MW of wind or utility PV or per internal MWh of battery capacity at each commissioning date. The script combines these rates with capacity additions, checks all 65 portfolio-year capital totals and prints the 2045 contributions by investment date. Only these three technologies receive new investments. No model-selected addition retires by 2050.
- [distances.csv](distances.csv) gives the mean absolute hourly difference in MW between each planning profile and the demand used for dispatch under each schedule. A smaller value indicates greater similarity to the scenario, not a more accurate forecast of future demand. Spearman correlations give first rank to the highest historical peak overlap, the smallest distance and the lowest cost, respectively.
- [exchange_hours.csv](exchange_hours.csv) counts hours at a national import or export limit for each of the 130 reference-price dispatches. For each direction we checked the smaller slack across the market transfer bound and the physical net bound including the Croatian share of Krško. An hour counts once when either limit is reached within 0.001 MW. The last column repeats the count with a 1 MW threshold. Shares pool hours across runs within each case and schedule, so repeated calendar hours count separately for each portfolio. A hit does not establish a nonzero shadow price. These aggregates allow verification of the reported shares, not a reconstruction of restricted hourly flows.

## Market settlement and physical exchange

Use positive values for net imports. In each hour let M be market purchases minus sales, K the Croatian allocation from Krško and F the net physical import, all in MW. Then F = M + K. The model applies both the market transfer bounds to M and the physical net bounds to F. K also respects the Slovenian import limit. Electricity from Krško incurs generation costs and is excluded from market purchases.

For example, with 348 MW from Krško and 1,000 MW in net market sales, the physical export is 652 MW. If the market and physical export limits are E and P, respectively, sales net of purchases cannot exceed min(E, P + K). The market transfer limit still applies even when physical exports are lower. These are hourly constraints. Annual imports and exports sum the positive and negative parts of the hourly flows separately.

[Rebuild both shared test profiles](../../docs/h2res-demand.md#rebuild-the-two-shared-demand-profiles) and check their annual consumption, peak and peak hour using [test_demand_checks.json](test_demand_checks.json).
