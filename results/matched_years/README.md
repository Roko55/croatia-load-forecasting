# Demand, wind and solar by historical year

Run `python results/matched_years/reproduce.py` from the repository root with Python 3.11+. The script verifies 195 annual cost records and rebuilds [Table 3](table3.csv), [model values](model_values.csv) and [changes by planning year](comparison.csv) without H2RES.

## Experiment

For each of 2023, 2024 and 2025 we select twelve forecast-based plans and one reference plan (`direct`) without solar or wind ceilings. We operate each plan at five investment dates using the same test demand within each date and historical year. Hydrology, prices, annual targets and sector scheduling rules stay fixed. Schedules follow the historical calendar. The 2024 planning inputs omit 29 February UTC. Forecast scores retain it.

All years use [ERA5 solar profiles](../assumptions/) calibrated to 2023. [Site checks](solar_validation.csv) report annual yields and hourly agreement. The [input guide](../decision_checks/) describes weather alignment, regional wind weights and numerical checks.

## Interpretation

- Table 3 takes the median of twelve model-specific percentage changes from the recalculated 2023 case. The reference plan is excluded.
- [Table 4](../model_comparison/) compares models within a single historical year.
- Monetary amounts use 2025 euros. In `annual.csv`, signed components beginning with `cost_` include negative sales credits. Discount each five-year block to 2030 at 5% and count 2050 once.
- Each year, model and investment date has one completed record. Hashes identify the archived inputs and solver receipts. Restricted hourly series and the study implementation are not included.
