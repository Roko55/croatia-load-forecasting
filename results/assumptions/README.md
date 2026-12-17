# H2RES inputs and the solar profile comparison

Run `python results/assumptions/verify.py` from the repository root with Python 3.12 or later. This checks annual capital charges, selected bounds and the solar comparison using published aggregates. It does not solve an optimisation problem.

## Which comparison answers which question?

* The original 2023 case uses Renewables.ninja solar profiles. Compare demand models within each investment regime in [planning outcomes](../planning_outcomes/) and [operating costs](../costs/).
* To compare historical years, use only [matched years](../matched_years/). Recalculate 2023 with the same solar method as 2024 and 2025. Demand, wind and solar follow the selected year. Annual targets, prices and hydrology stay fixed. For each year, the twelve models and one reference plan each have five investment decisions and five fixed-investment dispatch results. The reference plan uses the test demand during planning. All these comparisons remove the national wind and solar ceilings.
* To examine sensitivity to the solar method, compare each year with itself. Use the original uncapped 2023 results and [2024 Renewables.ninja results](../historical_inputs/) alongside the matched runs below. The 2025 demand-only case retains 2023 wind and solar and cannot isolate the solar method.

## Solar profiles

For each site divide the sum of its 2023 Renewables.ninja hourly capacity factors by the sum of 2023 ERA5 hourly irradiance on a south-facing plane tilted at 35 degrees. Multiply each year's hourly irradiance by this site-specific factor. This is a linear proxy for solar availability. The 2023 annual yield matches by construction. The 2024 comparison checks agreement with another modelled series, not measured output. No comparable 2025 series was verified. [Site checks](../matched_years/solar_validation.csv) give the factors, equivalent full-load hours and hourly correlations. The annual bias is relative to Renewables.ninja.

| Historical inputs | Median installed PV in 2030 (GW) | Median installed PV in 2050 (GW) | Median discounted cost (billion EUR) |
|---|---:|---:|---:|
| 2023 Renewables.ninja | 1.373 | 9.851 | 6.244 |
| 2023 ERA5 | 1.373 | 10.032 | 6.302 |
| 2024 Renewables.ninja | 3.025 | 10.450 | 7.351 |
| 2024 ERA5 | 1.483 | 10.811 | 7.405 |

Each cell is the median across twelve forecast-based plans excluding the reference. The script compares the two medians within each year. Table 3 instead takes the median of twelve model-specific percentage changes between years. Similar annual solar yields can mask differences in availability when demand is high or wind output is low. These results do not isolate any individual hour or prove either solar series is more accurate.

## Planning inputs

All monetary amounts use 2025 euros. These are scenario assumptions, not observed future prices. The series were compiled from the archived finance controls, national capacity configuration and model settings. The national configuration sets investment costs for solar, wind and storage.

* [Investment](investment.csv) covers all five options, including unselected ones. Wind, solar and four-hour battery capital costs use Croatian NECP inputs converted from EUR 2020 per kW by multiplying by 1.2562405446293496 and 1,000. Gas capital and non-storage operating rates use the study finance controls. Fixed operation and maintenance follows the operating year. Each vintage retains its annual capital payment computed as investment times 0.05 divided by (1 minus 1.05 raised to the negative financial lifetime). The model considers two consecutive blocks, commits only the first and stops in 2050. The cost comparison counts 2030–2049 in five-year blocks and 2050 once, discounted to 2030.
* Battery cost per internal MWh equals cost per MW of AC output times sqrt(0.92) divided by four. Each direction has efficiency sqrt(0.92). Variable costs apply on charging and internal discharge. The rooftop objective includes a separate EUR 0.01 per MWh penalty on unused grid offers. The offer basis is 882.606 MWh per MW per year. This penalty is outside the capital rate.
* [Prices](prices.csv) gives annual means of the regional TYNDP trade schedule, the NECP With Additional Measures carbon path and study fuel assumptions in EUR per thermal MWh. The model uses hourly trade prices. For fossil generation, divide fuel cost by electrical efficiency, then add carbon price times emissions per electrical MWh and variable operating cost. The new combined-cycle gas option has 58% efficiency, 0.348276 t CO2 per electrical MWh and a 500 MW addition limit per decision date.
* [Limits](limits.csv) records the national NECP scenario, storage stock and the physical exchange envelope. Solar starts at 1,372.582 MW and wind at 1,281.85 MW. Reference headroom subtracts opening capacity only. Rooftop and utility solar share one national ceiling. The bounds on individual wind and utility solar options derive from national maxima. There are no independent regional quotas. The uncapped case removes these bounds along with the two national ceilings. Battery and trade constraints remain. The exchange sums integrate hourly physical limits, not realised imports or exports.

The checks compare fifteen capital rates with published planning records. The remaining inputs document model settings. They cannot independently establish solver behaviour for unselected options or reconstruct restricted hourly data. Full optimisation requires the study implementation, source inputs and a compatible solver.

## Which runs enter the comparisons?

| Analysis | Planning runs | Operating runs | Contents |
|---|---:|---:|---|
| 2023 base case, schedules and prices | 125 | 330 | Two sets of 12 forecast models and one uncapped reference, each at five dates. Operating checks use the shared NECP portfolio, 12 uncapped plans and the reference as described in the [cost archive](../costs/). |
| Matched years | 195 | 195 | Three historical years × 13 plans × five dates. Includes the 2024 ERA5 records below. |
| Additional 2024 solar records | 60 | 60 | Renewables.ninja only, 12 forecast models × five dates. Neither solar median includes the reference plan. |

Run `python results/assumptions/examples.py` from the repository root. This checks that the 60 [Renewables.ninja records](../historical_inputs/capacity_and_checks.csv) and their [ERA5 counterparts](../matched_years/annual.csv) match on model, date, test demand and price identifiers, with distinct planning and operating receipts. Only the Renewables.ninja records add to the matched-year sample for this comparison. The script checks their archived maximum violations. The [matched-year diagnostics](../decision_checks/quality.csv) cover the 195 pairs separately. Run `python results/historical_inputs/recompute.py` to reconcile annual costs with the component ledger.

The same script checks the two alternative demand calculations in Section 4.1. It reconstructs the annual scaling factor from the published energy bias and compares each profile with the corresponding H2RES input. It also reports calendar-model additions in the uncapped case and computes 2050 fuel plus carbon cost for new combined-cycle gas capacity. The latter excludes operating and capital charges.
