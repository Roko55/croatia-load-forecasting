# Reproduce the Applied Energy figures

The figure renderer reads the full-precision CSV files from the paper's data release. It runs without a H2RES installation, solver, or forecast training. The forecast benchmark and its hourly planning inputs are available through the [study reproduction guide](../docs/study-reproducibility.md).

## Run from the data release

The paper data DOI will be linked here when the release is available. Use the version of the repository cited by that data record. Extract its `figure_data` directory and run these commands from the repository root with Python 3.12:

```sh
python -m pip install -r paper/requirements.txt
python paper/build_figures.py --data-dir path/to/figure_data --output-dir paper-figures
```

The script writes `Fig1` through `Fig6` as PDF, SVG and PNG, and writes the two diagrams as editable draw.io files. Use Arial or DejaVu Sans for the closest match to the manuscript. Font availability and versions can affect layout across platforms. The renderer uses the data as supplied and does not change the source CSVs.

| Figure | Source | Data used |
|---|---|---|
| 1. Constructing planning demand | Diagram defined in the renderer | Forecast, subtraction of historical sector loads, scaling and addition of future sector loads |
| 2. Experiment design | Diagram defined in the renderer and `corrected_planning_provenance.json` | Planning and fixed-portfolio dispatch in the two scenarios, with dispatch counts from the verified portfolio groups |
| 3. Seasonal hourly demand | `profiles.csv` | 2030 winter and summer minima, medians and maxima by UTC hour |
| 4. Installed capacity and battery additions | `solar.csv`, `wind.csv`, `battery.csv` | NECP outcome and median over twelve sensitivity portfolios per year |
| 5. Retrospective error and annual cost | `forecast.csv`, `cost_detail.csv` | Raw and shape MAE, plus each portfolio's annual net cost above its year's minimum |
| 6. When dispatch differs | `dispatch_timing.csv` | Market exports and battery charging by hour of day, year, workflow and price case |

Stored costs are annual values in million euros at 2025 prices. Figure 5 expresses small differences in thousands of euros per year to preserve their resolution. Figures 5 and 6 use the portfolios selected after lifting the wind and solar ceilings and dispatched under common hourly demand. Figure 5 reports the baseline costs and Fig. 6 compares the two export tariffs. The data release records the absolute cost and the premium above the annual minimum as separate columns.

The data release also includes the full-precision tables behind the paper, together with a data dictionary and run manifest. [Reproducing the forecast benchmark](../docs/study-reproducibility.md) and rerunning the H2RES investment and dispatch model are separate steps. The latter requires the pinned model implementation, compatible solver and case-specific inputs.
