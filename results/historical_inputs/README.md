# Croatia · Cost comparison under three sets of hourly inputs

For the current Table 3 use the [matched-year analysis](../matched_years/). The files below describe the earlier experiment.
These aggregate results extend the original [cost archive](../costs/). The files allow numerical checks without distributing the H2RES implementation or restricted hourly data.

From the repository root, run `python results/historical_inputs/recompute.py` with Python 3.12+ to check all 195 annual observations and 36 discounted differences. No network or solver is needed for the checks.

All tests use reference prices, no national solar and wind ceilings or derived limits on individual projects, and unchanged sector schedules between planning and dispatch. All share the original hydropower assumptions and annual targets. Dates in 2030–2050 denote investment decisions. The chronology column identifies historical source years, not the dates of investment.

- 2023 uses the base inputs. The 60 model-specific observations already existed.
- 2024 changes demand, wind and solar. The UTC leap day is excluded only for planning and operation. Historical error retains the full leap year.
- 2025 changes demand only, using the wind and solar profiles of 2023. Thermal and charging schedules are built on the demand-year calendar. Annual historical sector deduction budgets use 2023 estimates throughout.
- Each direct plan uses its own test profile during investment selection. It is not a forecast or a lower bound. Every result uses rolling planning. Negative differences are retained.

annual.csv contains annual net cost in 2025 EUR. The 135 new pairs (270 optimisations) each have a plan and a fixed-investment dispatch. Their receipt hashes, installed capacities in MW and numerical checks appear in capacity_and_checks.csv. The new_ledger entries sum to annual net cost and new_annual contains annual energy flows in MWh. hourly_checks reports the maximum balance residual and exchange in the peak hour. Period is a one-based model-hour index after calendar harmonisation. model_names maps native codes to display names. The source of the original 60 rows is the restored schedule in the original cost archive. Direct plan in the data denotes the reference plan in the manuscript. The within-year comparison uses minimum_model and spread_pct in summary.csv. For each set of historical inputs, spread_pct equals 100 times the difference between the highest and lowest discounted cost among the 12 forecast-based plans divided by the lowest. The reference plan is excluded from that spread. The separate columns lo_pct and hi_pct measure signed deviations from the reference cost. Annual costs are discounted to 2030 at 5%. Each of the first four planning years represents five years, while 2050 contributes only once. No claims of independent weather-year replication are made.


## Changes from 2023 in the earlier tests

Run `python results/historical_inputs/compare_years.py` from the repository root. This requires only the standard library. For each of the 12 models, divide the value with alternative historical inputs by its value with 2023 inputs, subtract one and multiply by 100. The earlier comparison uses the median of those twelve changes. A positive change in net cost means a more expensive system. A negative change in net trade revenue means smaller receipts after paying for imports. Percentages have different denominators and should not be added.

The script reports all five planning years for solar and wind capacity and annual cost. The table shows the first and last capacity years and discounted net cost and net trade revenue over 2030–2050. The calculation uses the original uncapped capacity and restored-schedule costs from the adjacent planning_outcomes and costs folders, plus capacity_and_checks.csv, new_ledger.csv and paths.csv in this folder. Net trade revenue is sales minus purchases. Other costs are net system cost plus net trade revenue. The large early solar change uses a small initial installed capacity as its baseline. The 2024 test jointly changes demand, wind and solar. Only the demand profile changes for 2025. Neither comparison is an estimate of a typical weather-year effect.
