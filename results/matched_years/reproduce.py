"""Reproduce the historical-year sensitivity from aggregate outputs, Python 3.11+."""
from pathlib import Path
import json, math, csv, statistics as stats
root=Path(__file__).resolve().parent

def read(name):
    with (root/name).open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))

def write(name,rows):
    with (root/name).open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,rows[0])
        writer.writeheader()
        writer.writerows(rows)

def main():
    if not __debug__:
        raise RuntimeError("Run without -O so checks are enabled.")
    annual=read("annual.csv")
    models={r["code"]:r["name"] for r in read("model_names.csv")}
    assert len(models)==13 and "direct" in models
    cases=(2023,2024,2025)
    anchors=(2030,2035,2040,2045,2050)
    data={(int(r["chronology"]),r["model"],int(r["anchor"])):r for r in annual}
    expected={(c,m,y) for c in cases for m in models for y in anchors}
    assert set(data)==expected and len(annual)==195
    for y in anchors:
        demand=[float(r["energy_gross_demand_MWh"]) for r in annual if int(r["anchor"])==y]
        assert max(demand)-min(demand)<.001
    for r in annual:
        assert abs(float(r["energy_unserved_MWh"]))<1e-6
        ledger=math.fsum(float(v) for k,v in r.items() if k.startswith("cost_") and k.endswith("_EUR"))
        assert abs(ledger-float(r["annual_net_EUR"]))<.01
    sources=json.loads((root/"inputs.json").read_text())["years"]
    assert len({r["plan_hash"] for r in annual})==len({r["operation_hash"] for r in annual})==195
    for c in cases:
        for y in anchors:
            assert len({data[c,m,y]["profile_hash"] for m in models})==1
            assert {data[c,m,y]["weather_hash"] for m in models}=={sources[str(c)]["weather_sha256"]}
    for y in anchors:
        assert len({data[c,m,y]["price_hash"] for c in cases for m in models})==1
    assert all(abs(float(r["balance_MW"]))<1e-5 and abs(float(r["ledger_error_EUR"]))<.01 for r in annual)
    ref_paths=read("paths.csv")
    published={(int(r["chronology"]),r["model"]):r for r in ref_paths}
    assert len(ref_paths)==len(published)==36
    summaries=read("summary.csv")
    assert len(summaries)==3
    paths={}
    rows=[]
    for c in cases:
        for m in models:
            plan={}
            net=trade=0.
            for y in anchors:
                r=data[c,m,y]
                plan[f"Solar MW {y}"]=float(r["solar_MW"])
                plan[f"Wind MW {y}"]=float(r["wind_MW"])
                cost=float(r["annual_net_EUR"])
                plan[f"Annual net cost EUR {y}"]=cost
                weight=sum(1/1.05**i for i in range(y-2030,min(21,y-2025)))
                net+=cost*weight
                trade-=weight*(float(r["cost_market_purchase_EUR"])+float(r["cost_market_sale_credit_EUR"]))
            plan.update({"Net cost":net,"Net trade revenue":trade,"Other costs":net+trade})
            paths[c,m]=plan
        ref=paths[c,"direct"]["Net cost"]
        costs={m:paths[c,m]["Net cost"] for m in models if m!="direct"}
        spread=100*(max(costs.values())/min(costs.values())-1)
        summary,=[r for r in summaries if int(r["chronology"])==c]
        assert summary["minimum_model"]==min(costs,key=costs.get)
        for key,value in [("min_EUR",min(costs.values())),("max_EUR",max(costs.values())),("direct_EUR",ref)]:
            assert abs(float(summary[key])-value)<.01
        for key,value in [("spread_pct",spread),("lo_pct",100*(min(costs.values())/ref-1)),("hi_pct",100*(max(costs.values())/ref-1))]:
            assert abs(float(summary[key])-value)<1e-8
        for m,v in costs.items():
            record=published[c,m]
            for key,value in [("discounted_EUR",v),("direct_EUR",ref),("difference_EUR",v-ref)]:
                assert abs(float(record[key])-value)<.01
            assert abs(float(record["difference_pct"])-100*(v/ref-1))<1e-8
        print(c,models[min(costs,key=costs.get)],f"spread {spread:.4f}%, maximum absolute gap from reference {max(abs(100*(v/ref-1)) for v in costs.values()):.4f}%")
        if c==2023:
            continue
        for metric in plan:
            differences=[100*(paths[c,m][metric]/paths[2023,m][metric]-1) for m in costs]
            rows.append({"Historical inputs":c,"Metric":metric,"Median change (%)":stats.median(differences),"Minimum (%)":min(differences),"Maximum (%)":max(differences)})
    selected=["Solar MW 2030","Wind MW 2030","Solar MW 2050","Wind MW 2050","Net trade revenue","Net cost"]
    table=[]
    for metric in selected:
        record={"Outcome":metric}
        for c in (2024,2025):
            change,=[r["Median change (%)"] for r in rows if r["Metric"]==metric and r["Historical inputs"]==c]
            record[f"{c} vs 2023"]=f"{change:+.1f}%" if abs(change)>=.05 else "0.0%"
        table.append(record)
    write("table3.csv",table)
    write("comparison.csv",rows)
    write("model_values.csv",[dict(chronology=c,model=models[m],**v) for (c,m),v in paths.items()])
    print("Verified 195 annual results. Wrote comparison.csv and model_values.csv.")

if __name__=="__main__":
    main()
