# Fixed-investment costs

Run `python results/costs/verify.py` from the repository root with Python 3.12+. It checks the archive without a solver.

[Annual costs](annual_costs.csv) cover one shared NECP plan and twelve plans without ceilings at five dates. Investments stay fixed. The paper compares 260 records with a common hourly purchase and sale price, plus five [reference plan records](../historical_inputs/).

| Schedule | Price codes | Records | Use |
|---|---|---:|---|
| `restored` | `base` | 65 | Planned sector schedules |
| `main` | `low`, `base`, `high` | 195 | Alternative schedules at 85%, 100% and 115% of the reference price |
| `main` | `half` | 65 | Separate archive case with unequal purchase and sale prices |

The archive case halves the sale price alone. It reverses the cost comparison between capacity regimes in all five years. It is excluded from Figure 7 because that figure varies a single wholesale price for both directions. No investment decision is reoptimised.

Net market cost is purchases minus sales revenue. Other costs are the remaining annual charges. For missing NECP components in `main`, see [dispatch checks](../planning_outcomes/dispatch_checks.csv).

## Discounted costs

[discounted_paths.csv](discounted_paths.csv) compares the twelve paths without ceilings at reference prices within each schedule. Each path keeps the same model. Costs for each date apply for five years except 2050, which contributes once. Each year is discounted to 2030 at 5%. Differences use the least costly path within the same schedule as denominator. Rankings here refer to paths, not individual dispatch years.
