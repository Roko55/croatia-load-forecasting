# What you can reproduce from this repository

Use the [version cited by the study](https://github.com/Roko55/croatia-load-forecasting/tree/f902a845228f6a2918702fb0cdd220aff6519842) for the frozen archives and settings.

| Goal | Start here | What you obtain |
| --- | --- | --- |
| Check the published hourly forecast scores | [Scoring audit](reproduction.md) and [scores by year](../results/retrospective/by-year.csv) | Raw and energy-matched shape errors from the archived predictions and the pinned ENTSO-E observations. |
| Check the recorded forecast replays | `python src/audit.py --check-reproduction` | Coverage, file identity and numerical tolerances for the saved replay report. This check reads the report. |
| Generate the hourly forecasts again | [Benchmark reproduction guide](reproduction.md) | Model outputs from the original fitting or inference workflow. Allow separate time and dependencies for this step. |
| Rebuild the demand inputs for H2RES | [H2RES import and reproduction guide](h2res-demand.md) | Twelve hourly demand inputs per planning year, with shared annual energy and sector additions. |
| Rebuild the paper figures | [Paper figure renderer](../paper/) and the study data release | Six figures and two editable diagrams without running the forecasts or H2RES. |

## Check the archived scores

With Python 3.12 from the repository root:

```sh
python src/audit.py --period retrospective
python src/audit.py --check-reproduction
```

The first command retrieves pinned ENTSO-E observations and recomputes the scores. If those files are already available, pass their directory with `--cache`. Each source file is checked before use. The second command reads the saved replay report without generating forecasts.

## How these inputs relate to the H2RES outputs

The [archived H2RES inputs](../results/planning/h2res/) are hourly demand series. A capacity and dispatch rerun also needs the exact model and solver versions, starting assets and retirement assumptions, scenario settings, aligned generation and hydro traces, and hourly market and exchange inputs. It uses a separate common hourly demand series to compare fixed portfolios. Investment, trade and cost outputs are a separate part of the study's evidence.

For a reproducible results release, archive the numerical tables behind each figure, the corresponding figure-generation commands, and a manifest of inputs and file hashes. Identify which materials can be downloaded directly and give source links and version identifiers for items governed by third-party terms. See the [terms for the benchmark data and checkpoints](../data/README.md).
