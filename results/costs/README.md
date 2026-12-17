# Annual net system costs for Croatian electricity planning

For the manuscript use only low, base and high. The other 65 dispatches are retained for archival reproducibility and excluded from manuscript comparisons.

From this directory, run `python verify.py` with Python 3.12 or newer and assertions enabled. The script uses the standard library. The files report aggregate model outputs in constant 2025 EUR. These data allow checks of the cost comparisons, not a reconstruction of hourly dispatch.

## Annual costs

[annual_costs.csv](annual_costs.csv) contains one row per fixed-portfolio dispatch. For each year and price setting within each schedule there are twelve plans without solar and wind ceilings and one shared portfolio subject to ceilings derived from Croatia’s National Energy and Climate Plan (NECP). All plans were selected at reference prices. The main test uses alternative passenger charging and thermal schedules. The restored test uses the planning schedules. Both use a residual based on measured 2023 demand. Price codes base, low and high mean 100%, 85% and 115% of the reference series for purchases and sales. The `half` case reduces only sales prices to 50%.

Net market cost is purchases minus sales revenue. Other costs are the remaining annual charges. Blank components for the shared NECP portfolio in the main test are omitted, not zero.

## Discounted costs

[discounted_paths.csv](discounted_paths.csv) compares the twelve paths without ceilings at reference prices within each schedule. Each path keeps the same model. Costs for each date apply for five years except 2050, which contributes once. Each year is discounted to 2030 at 5%. Differences use the least costly path within the same schedule as denominator. Rankings here refer to paths, not individual dispatch years.
