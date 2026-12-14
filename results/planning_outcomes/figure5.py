"""Plot installed capacity and the date at which new battery power enters service."""
import csv
from pathlib import Path
from statistics import median
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent
BLUE, ORANGE, INK = "#216b8b", "#af5b33", "#233943"


def draw(output=ROOT, audit=False):
    with (ROOT / "capacity.csv").open(encoding="utf-8-sig") as f:
        cap = {(r["case"], int(r["year"]), r["model"]):r for r in csv.DictReader(f)}
    with (ROOT / "necp_by_asset.csv").open(encoding="utf-8-sig") as f:
        models = next(csv.reader(f))[3:-1]
    years = range(2030, 2051, 5)
    assert len(cap) == 120 and len(models) == 12
    plt.rcParams.update({"font.family":["Arial","DejaVu Sans"],"font.size":8.5,
                         "text.color":INK,"xtick.color":INK,"ytick.color":INK,
                         "pdf.fonttype":42,"svg.fonttype":"none"})
    fig = plt.figure(figsize=(167/25.4,5.55))
    fig.text(.017,.955,"Capacity in service by planning year",fontsize=11.2,weight="bold")
    fig.legend(handles=[Patch(color=BLUE,label="NECP ceilings"),Patch(color=ORANGE,label="Without ceilings (median)")],
               loc="center left",bbox_to_anchor=(.012,.906),frameon=False,ncol=2,handlelength=1.3,fontsize=9)
    axes = []
    def panel(x,y,w,h,title):
        ax = fig.add_axes([x,y,w,h])
        axes.append(ax)
        ax.set_title(title,loc="left",weight="bold",fontsize=9.0,pad=7,color=INK)
        ax.spines[:].set_visible(False)
        ax.spines["bottom"].set_visible(True)
        ax.spines["bottom"].set_color("#adbcc5")
        ax.tick_params(length=0,pad=4)
        ax.set_axisbelow(True)
        return ax
    fields = ["solar_installed_MW","wind_installed_MW","battery_in_service_MW_AC"]
    for j,(title,step) in enumerate(zip(["Solar (GW)","Wind (GW)","Batteries in service (MW AC)"],[4,2,100])):
        ax = panel(.058+j*.329,.603,.263,.224,title)
        ax.grid(axis="y",color="#dce5eb",lw=.6)
        for case,dx,color in [("necp",-.17,BLUE),("uncapped",.17,ORANGE)]:
            v=[median(float(cap[case,y,m][fields[j]]) for m in models)/(1000 if j<2 else 1) for y in years]
            ax.bar([i+dx for i in range(5)],v,.31,color=color)
        ax.set_xticks(range(5),years,fontsize=8.2)
        ax.set_xlim(-.52,4.52)
        ax.set_yticks(range(0,(5 if j==1 else 4)*step,step))
        ax.set_ylim(0,[12,8,300][j])
    fig.text(.017,.511,"Installed capacity in 2050 without ceilings",fontsize=11.2,weight="bold")
    for j,title in enumerate(["Solar (GW)","Wind (GW)"]):
        ax=panel(.221+.414*j,.069,.334,.376,title)
        ax.grid(axis="x",color="#dce5eb",lw=.6)
        v=[float(cap["uncapped",2050,m][fields[j]])/1000 for m in models]
        ax.axvline(v[models.index("Calendar baseline")], color="#8295a1", lw=.85, zorder=2)
        ax.scatter(v,range(len(v)),s=16,color=ORANGE,zorder=3)
        ax.set_yticks(range(len(v)),models if j==0 else [""]*len(v))
        ax.set_ylim(11.62,-.62)
        ax.set_xticks([9.5,9.6,9.7,9.8,9.9,10] if j==0 else [6.74,6.76,6.78,6.80,6.82,6.84])
        ax.set_xlim(*[(9.48,10.02),(6.735,6.845)][j])
    if audit:
        from audit_panel_alignment import require_matplotlib_panel_alignment
        require_matplotlib_panel_alignment(fig,axes=axes,panel_ids=list("abcde"),
            row_groups=[list("abc"),list("de")],json_out=output/"Fig5_alignment.json",strict=True)
    fig.savefig(output / "Fig5.png", dpi=600, facecolor="white")
    fig.savefig(output / "Fig5.svg", facecolor="white")
    fig.savefig(output / "Fig5.pdf", facecolor="white")
    plt.close(fig)


if __name__=="__main__":
    draw()
