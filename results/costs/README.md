# Fixed-investment costs

Run `python results/costs/verify.py` from the repository root with Python 3.12+. It checks the archive without a solver.

[Annual costs](annual_costs.csv) cover one shared NECP plan and twelve plans without ceilings at five dates. Investments stay fixed. The study uses all 325 records and five [reference plan records](../historical_inputs/). All plans were selected at the reference price. Dispatch is reoptimised separately at each price.

## Common wholesale price

The planned schedules (`restored`) give 65 reference-price records. With alternative schedules (`main`), Figure 7 uses 195 records at 85%, 100% and 115% of the reference price. The price applies to purchases and sales. Positive savings in Figure 7 mean lower annual cost without ceilings.

## Export price stress test

Run `python results/costs/export_price.py` from the repository root to rebuild [export_price.csv](export_price.csv). The script compares the same 65 `main/base` records with 65 `main/half` records. It reconciles annual totals with dispatch diagnostics and checks the direction of all 60 annual comparisons in each case. Imports remain at the reference price. Only export receipts per MWh fall by half.

For each plan, discount the annual net cost to 2030 at 5%, representing five years per block and counting 2050 once. Then take the median across the twelve plans without ceilings. Compare this with the shared NECP plan at the same prices. This is a signed cost difference, so positive means more expensive without ceilings. The median changes from −25.1% to +14.3%. The result applies to fixed capacity. It does not identify optimal investments at lower export prices.

Net market cost is purchases minus sales revenue. Other costs are the remaining annual charges. For missing NECP components in `main`, see [dispatch checks](../planning_outcomes/dispatch_checks.csv).

## Discounted costs

[discounted_paths.csv](discounted_paths.csv) compares the twelve paths without ceilings at reference prices within each schedule. Each path keeps the same model. Costs for each date apply for five years except 2050, which contributes once. Each year is discounted to 2030 at 5%. Differences use the least costly path within the same schedule as denominator. Rankings here refer to paths, not individual dispatch years.
