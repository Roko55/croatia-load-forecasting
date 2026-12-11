"""Render the Applied Energy study figures from the released source CSVs."""

import argparse
import csv
import math
from pathlib import Path
from xml.etree import ElementTree as ET

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
import numpy as np

YEARS = (2030, 2035, 2040, 2045, 2050)
BLUE, RUST, GRAY = "#286b8d", "#b4653a", "#62717a"


def save(fig, out, number):
    for ext in ("pdf", "svg", "png"):
        fig.savefig(out / f"Fig{number}.{ext}", dpi=360)
    plt.close(fig)


def schematic(out, number, width, height, nodes, edges, headings=()):
    root = ET.Element("mxfile", {"host": "app.diagrams.net"})
    graph = ET.SubElement(ET.SubElement(root, "diagram", {"name": f"Figure {number}"}), "mxGraphModel")
    cells = ET.SubElement(graph, "root")
    ET.SubElement(cells, "mxCell", {"id": "0"})
    ET.SubElement(cells, "mxCell", {"id": "1", "parent": "0"})
    fig = plt.figure(figsize=(170/25.4, 170/25.4*height/width))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, width), ylim=(height, 0))
    ax.axis("off")
    for index, (x, y, w, h, label, fill) in enumerate(nodes + list(headings), 2):
        style = (f"rounded=0;html=0;whiteSpace=wrap;fontFamily=Arial;fontSize=17;"
                 f"fontColor=#243746;strokeColor=#84939D;fillColor={fill};")
        if fill == "none":
            style += "strokeColor=none;fontStyle=1;"
        cell = ET.SubElement(cells, "mxCell", {"id": str(index), "value": label, "parent": "1",
                                              "vertex": "1", "style": style})
        ET.SubElement(cell, "mxGeometry", {"x": str(x*2), "y": str(y*2), "width": str(w*2),
                                          "height": str(h*2), "as": "geometry"})
        if fill != "none":
            ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor="#84939D", linewidth=.65))
        ax.text(x+w/2, y+h/2, label, ha="center", va="center", fontsize=8.6,
                fontweight="bold" if fill == "none" else "normal", linespacing=1.2)

    for index, (source, target) in enumerate(edges):
        cell = ET.SubElement(cells, "mxCell", {"id": f"e{index}", "source": str(source+2),
                             "target": str(target+2), "edge": "1", "parent": "1",
                             "style": "endArrow=block;endFill=1;strokeColor=#62717A;"
                                      "exitX=1;exitY=.5;entryX=0;entryY=.5;"})
        ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
        x, y, w, h, _, _ = nodes[source]
        u, v, _, j, _, _ = nodes[target]
        assert y+h/2 == v+j/2 and u > x+w
        ax.annotate("", (u-2, v+j/2), (x+w+2, y+h/2),
                    arrowprops={"arrowstyle": "-|>", "lw": .8, "color": GRAY,
                                "shrinkA": 0, "shrinkB": 0})
    ET.ElementTree(root).write(out / f"Fig{number}.drawio", encoding="utf-8", xml_declaration=True)
    save(fig, out, number)
    svg_path = out / f"Fig{number}.svg"
    declaration, _, remainder = svg_path.read_text(encoding="utf-8").partition("<!DOCTYPE svg")
    if remainder:
        svg_path.write_text(declaration + remainder.split(">", 1)[1], encoding="utf-8")


def workflow(out):
    pale = "#F3F5F6"
    schematic(out, 1, 400, 47, [
        (3, 5, 87, 36, "Archived 2023\nhourly forecast", pale),
        (105, 5, 87, 36, "Subtract 2023\nsector loads", pale),
        (207, 5, 87, 36, "Scale the remainder\nto its future budget", pale),
        (309, 5, 88, 36, "Add future\nsector loads", "#EAE0F1"),
    ], [(0, 1), (1, 2), (2, 3)])

    schematic(out, 2, 400, 95, [
        (92, 23, 137, 29, "Apply national ceilings\n60 planning runs", "#E6EFF3"),
        (249, 23, 148, 29, "Fix the shared portfolio\n5 dispatch runs", "#E6EFF3"),
        (92, 59, 137, 29, "Lift solar and wind ceilings\n60 planning runs", "#F5EBE3"),
        (249, 59, 148, 29, "Fix each portfolio\n60 dispatch runs", "#F5EBE3"),
    ], [(0, 1), (2, 3)], headings=[
        (92, 1, 137, 18, "Planning\nWorkflow-specific hourly load", "none"),
        (249, 1, 148, 18, "Dispatch\nCommon hourly load by year", "none"),
        (3, 23, 80, 29, "NECP", "none"),
        (3, 59, 80, 29, "Sensitivity", "none"),
    ])


def figures(out, forecast, profiles, invest, cost_detail):
    fig, ax = plt.subplots(figsize=(170/25.4, 57/25.4), layout="constrained")
    for name, color in (("Dec–Feb", BLUE), ("Jun–Aug", RUST)):
        subset = [r[1:5] for r in profiles if r[0] == name]
        hour, low, median, high = zip(*subset)
        ax.fill_between(hour, low, high, color=color, alpha=.17, lw=0)
        ax.plot(hour, median, color=color, lw=1.45, label=name)
    ax.set(xlabel="Hour of day (UTC)", ylabel="2030 demand (GW)",
           xticks=(0, 4, 8, 12, 16, 20, 23), xlim=(0, 23))
    ax.grid(axis="y")
    fig.legend(loc="outside upper center", ncol=2)
    save(fig, out, 3)

    fig, axes = plt.subplots(1, 3, figsize=(170/25.4, 76/25.4), layout="constrained")
    for ax, key, title, ymax in zip(axes, ("solar", "wind", "battery"),
                                   ("(a) Solar (GW)", "(b) Wind (GW)", "(c) Battery build (MW AC)"), (22, 8, 280)):
        years, necp, *series = zip(*invest[key])
        x = np.arange(len(years))
        ax.bar(x - .18, necp, .34, color=BLUE)
        sensitivity = np.median(series, axis=0)
        ax.bar(x + .18, sensitivity, .34, color=RUST)
        high = max(max(necp), sensitivity.max())
        ax.set(ylim=(0, max(ymax, high * 1.08)), xticks=x, xticklabels=years)
        ax.set_title(title, loc="left")
        ax.tick_params(axis="x", length=0)
        ax.set_axisbelow(True)
        ax.grid(axis="y")
    handles = [Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, RUST)]
    fig.legend(handles, ["NECP", "Sensitivity median"], ncol=2, loc="outside lower center")
    save(fig, out, 4)

    fig, (a, b) = plt.subplots(1, 2, figsize=(170/25.4, 112/25.4), layout="constrained",
                              gridspec_kw={"width_ratios": [1.08, 1]})
    workflows, raw_error, shape_error = zip(*forecast)
    y = np.arange(len(workflows))
    raw_color, shape_color = "#B7BEC5", "#684A79"
    for values, offset, color, text_color, label in (
        (raw_error, -.25, raw_color, "#20232A", "Raw MAE"),
        (shape_error, .25, shape_color, "white", "Shape MAE"),
    ):
        a.barh(y + offset, values, height=.44, color=color, label=label)
        for row, value in zip(y + offset, values):
            a.annotate(f"{value:.1f}", (value, row), xytext=(-4, 0), textcoords="offset points",
                       ha="right", va="center", fontsize=7.4, color=text_color)
    a.set(yticks=y, yticklabels=workflows, ylim=(11.5, -.5), xlim=(0, 325),
          xticks=(0, 100, 200, 300), xlabel="Mean hourly MAE (MW)")
    a.set_title("(a) Historical forecast error", loc="left")
    a.legend(loc="upper center", bbox_to_anchor=(.5, -.19), ncol=2, fontsize=8)
    premiums = {(row[0], row[1]): row[5] for row in cost_detail}
    assert len(premiums) == 60
    amounts = np.array([[premiums[year, model] for year in YEARS] for model in workflows])
    assert np.allclose(amounts.min(axis=0), 0)
    cmap = LinearSegmentedColormap.from_list("cost_premium", ("#FAF8FB", "#D7C6DF", "#9E7CB0", "#573963"))
    color_max = max(32, math.ceil(amounts.max()))
    b.imshow(amounts, cmap=cmap, vmin=0, vmax=color_max, aspect="auto")
    b.set(xticks=np.arange(5), xticklabels=YEARS, yticks=y, yticklabels=[],
          ylim=(11.5, -.5), xlabel="Million EUR/year at 2025 prices")
    b.tick_params(axis="both", which="both", length=0)
    b.set_title("(b) Cost above annual minimum", loc="left")
    for i, row in enumerate(amounts):
        for j, value in enumerate(row):
            b.text(j, i, f"{value:.1f}", ha="center", va="center", fontsize=8,
                   color="white" if value >= color_max * 22 / 32 else "#27313B",
                   fontweight="bold" if value < .01 else "normal")
    save(fig, out, 5)

    fig, axes = plt.subplots(2, 3, figsize=(170/25.4, 102/25.4), sharey=True, layout="constrained")
    premium_max = max(33, amounts.max() * 1.06)
    for ax, year in zip(axes.flat, YEARS):
        ax.set(ylim=(-1.5, premium_max))
        ax.set_title(year, loc="left")
        for marker, color, label in (("o", "#798790", "Other workflows"),
                                      ("s", BLUE, "TimesFM-3"),
                                      ("^", RUST, "Chronos-2")):
            data = [row for row in cost_detail if row[0] == year and
                    (row[1] == label or label == "Other workflows" and row[1] not in ("TimesFM-3", "Chronos-2"))]
            ax.scatter([row[2] for row in data], [row[5] for row in data], s=21,
                       color=color, marker=marker, edgecolor="white", linewidth=.3, label=label)
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        ax.locator_params(axis="x", nbins=4)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    axes[1, 2].axis("off")
    axes[1, 2].legend(handles, labels, loc="center")
    fig.supxlabel("Installed solar (GW)", fontsize=8.4)
    fig.supylabel("Cost premium (million EUR/year)", fontsize=8.4)
    save(fig, out, 6)


def load_figure_data(data):
    def read(name, first_columns, types, remaining_type=None):
        path = data / f"{name}.csv"
        with path.open(newline="", encoding="utf-8-sig") as file:
            table = csv.reader(file)
            header = next(table, [])
            if header[:len(first_columns)] != list(first_columns):
                raise ValueError(f"{path}: unexpected column names")
            if remaining_type is None and len(header) != len(types):
                raise ValueError(f"{path}: unexpected number of columns")
            result = []
            for line, row in enumerate(table, 2):
                if len(row) != len(header):
                    raise ValueError(f"{path}:{line}: expected {len(header)} fields")
                result.append([
                    (types[index] if index < len(types) else remaining_type)(value)
                    for index, value in enumerate(row)
                ])
            return result

    forecast = read("forecast", ("Workflow", "Raw MAE (MW)", "Shape MAE (MW)"),
                    (str, float, float))
    profiles = read("profiles", ("Season", "Hour (UTC)", "Minimum (GW)", "Median (GW)", "Maximum (GW)"),
                    (str, int), float)
    invest = {name: read(name, ("Year", "NECP"), (int,), float)
              for name in ("solar", "wind", "battery")}
    cost = read("cost_detail", ("Year", "Workflow", "Installed solar (GW)", "Gross export (TWh)",
                                "Net cost (million EUR/year)", "Above minimum (million EUR/year)"),
                (int, str, float, float, float, float))
    workflows = {row[0] for row in forecast}
    expected = {(year, workflow) for year in YEARS for workflow in workflows}
    if len(forecast) != 12 or len(workflows) != 12 or len(cost) != len(expected) or {
        (row[0], row[1]) for row in cost
    } != expected:
        raise ValueError("Expected one forecast row per workflow and one cost row per workflow and planning year")
    for season in ("Dec–Feb", "Jun–Aug"):
        if [row[1] for row in profiles if row[0] == season] != list(range(24)):
            raise ValueError(f"Expected ordered hours 0–23 for {season}")
    for name, rows in invest.items():
        if [row[0] for row in rows] != list(YEARS) or any(len(row) != 14 for row in rows):
            raise ValueError(f"Expected the NECP portfolio and twelve sensitivity portfolios in {name}")
    return forecast, profiles, invest, cost


def render_from_tables(data, out):
    inputs = load_figure_data(data)
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Arial","DejaVu Sans"],
                         "font.size":8.4,"pdf.fonttype":42,"svg.fonttype":"none","axes.spines.top":False,
                         "axes.spines.right":False, "axes.linewidth":.65, "axes.edgecolor":"#71848F",
                         "axes.labelcolor":"#243746", "axes.titleweight":"bold", "axes.titlecolor":"#243746",
                         "text.color":"#243746", "xtick.color":"#405764", "ytick.color":"#405764",
                         "xtick.major.size":2.5, "ytick.major.size":2.5, "grid.color":"#E3EAEE",
                         "grid.linewidth":.6, "axes.axisbelow":True, "legend.frameon":False})
    workflow(out)
    figures(out, *inputs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True, help="Released figure_data directory")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory for regenerated artwork")
    args = parser.parse_args()
    render_from_tables(args.data_dir, args.output_dir)


if __name__ == "__main__":
    main()
