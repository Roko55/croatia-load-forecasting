# Demand model accuracy and investment costs

From the repository root run `python results/model_comparison/compare.py` with Python 3.11 or later. This standard-library calculation reproduces the inputs for Figure 6 and Table 4. To draw the chart run `python results/model_comparison/figure6.py` with Matplotlib installed. The optional argument `--check-leap data/cache` to compare.py verifies the 2024 ranking without 29 February using the ENTSO-E file and forecast archive described in the main repository.

## Original 2023 case — Figure 6

[Model results](base_models.csv) join the equally weighted retrospective mean errors for 2023–2025 to the original 2023 planning experiment without solar and wind ceilings. Raw MAE uses unscaled forecasts. Shape MAE first matches each year's measured annual energy. The 2030 profile distance compares the transformed planning and test profiles after end uses have been replaced.

The 12 plans serve identical demand at reference prices under the planned schedules (restored). Costs are expressed in 2025 euros, discounted to 2030 at 5%. Each five-year block enters once, with only 2050 counted in the last block. The reference plan uses the test demand to choose capacity. Figure 6 shows mean shape MAE as a percentage of calendar-model MAE (100% = the same error). Extra cost is 100 times the difference from the reference plan divided by the reference cost. The 0.014% spread instead compares the most and least expensive model plans relative to the least expensive. The plot uses separate scales. Both bar scales start at zero. The code reconciles costs with the earlier [paths](../historical_inputs/paths.csv) and separates net trade revenue from other costs.

## Matched historical inputs — Table 4

[Yearly comparisons](year_ranks.csv) pair each year's shape MAE with its own recalculated plan costs from [matched_years](../matched_years/). The 2023 solar series in this comparison differs from Figure 6. The extra cost in Table 4 is the cost of the lowest-error model minus the lowest cost among the twelve plans, divided by that lowest cost and multiplied by 100. The euro difference is retained for audit. The spread is the highest minus lowest model cost relative to the lowest. Spearman correlations are descriptive. The sensitivity column excludes the two pretrained models.

The script also prints the proportions of plan-hours at a physical or market exchange limit at reference prices with planned schedules. These are counts at modelled limits, not estimates of transmission value. No optimisation or model fitting is performed.
