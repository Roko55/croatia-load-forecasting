# Reference plans and solar comparisons

Use the 2023 reference plan here with the 60 forecast-based results from the [cost archive](../costs/). The 2024 records also support the [solar method comparison](../assumptions/). For Table 3 use [matched years](../matched_years/) instead.

| Input year | Demand | Wind and solar |
|---|---|---|
| 2023 | 2023 | 2023 |
| 2024 | 2024 | 2024 |
| 2025 | 2025 | 2023 |

Each row uses the planned sector schedules, reference prices and no solar or wind ceilings. The historical sector deductions use 2023 annual estimates. Remove 29 February UTC for planning only. The reference plan (`direct`) uses the test demand to choose investments. Rolling planning means its cost is not a guaranteed minimum.

## Checks

From the repository root run `python results/historical_inputs/recompute.py` to verify 195 annual records and 36 discounted differences. Run `python results/historical_inputs/compare_years.py` to calculate changes from 2023 within each model. These checks require Python 3.12+ and no solver.

- `annual.csv` reports annual net costs in 2025 euros. Discount to 2030 at 5%, counting five years per block and 2050 once.
- `capacity_and_checks.csv` contains capacity and receipt checks for 135 pairs. The [planning results](../planning_outcomes/) and [cost archive](../costs/) supply the other 60.
- `new_ledger.csv`, `new_annual.csv` and `hourly_checks.csv` document cost components, energy flows and balance checks. Hour indices start at one.
- `paths.csv` and `summary.csv` compare discounted costs. The spread divides the difference between the highest and lowest model costs by the lowest. The reference plan is excluded. The low and high deviations use the reference plan as denominator.
