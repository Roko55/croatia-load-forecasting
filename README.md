# Croatian electricity demand and capacity planning

Does a more accurate hourly demand forecast lead to a cheaper investment plan? We compared twelve demand models in H2RES. Each model distributes the same annual electricity use across hours. After planning, we fix each portfolio and operate all plans under identical hourly demand and prices.

With solar and wind targets treated as ceilings, all models selected the same assets in the 2023 case. Without ceilings, investments differed, but the spread in discounted net cost for 2030–2050 was **0.014%**. The spread stayed below **0.1%** within each of three historical years.

## Data and results

| Question | Where to look |
|---|---|
| How accurate were the forecasts? | [Scores by year](docs/retrospective.md) · [Hourly forecasts](results/profiles/) · [Methods](docs/methodology.md) |
| How was demand built for 2030–2050? | [Hourly inputs](results/planning/h2res/) · [Import guide](docs/h2res-demand.md) · [Sources](docs/planning.md) |
| What did H2RES build? | [Capacity and trade](results/planning_outcomes/) · [Costs and limits](results/assumptions/) |
| Did accuracy reduce cost? | [Figure 6 and Table 4](results/model_comparison/) · [Model selection](results/decision_checks/decisions.csv) |
| Did the historical year matter? | [Table 3](results/matched_years/) · [Wind availability](results/decision_checks/wind_availability.csv) |
| What if wholesale prices change? | [Figure 7](results/decision_checks/Fig7_data.csv) · [Cost archive](results/costs/) |
| What if exports alone earn less? | [Separate export price test](results/costs/export_price.csv) |

The base case uses 2023 demand and weather with Renewables.ninja solar profiles. To compare years, we use the same ERA5 solar method for 2023, 2024 and 2025 and select investments separately for each year. Use the recalculated 2023 baseline for Tables 3 and 4.

## Reproduce the comparisons

From the repository root, use Python 3.12 or later. These commands check published results without a solver.

```sh
python results/model_comparison/compare.py
python results/matched_years/reproduce.py
python results/decision_checks/verify.py
python results/costs/export_price.py
```

See the [forecast reproduction guide](docs/reproduction.md), [development scores](docs/results.md), [model settings](configs/model-settings.json) and [operating checks](results/decision_checks/). Repeating the optimisations requires the study implementation of H2RES, source inputs and a compatible solver.

[MIT licence](LICENSE) · [Data and model terms](data/README.md)
