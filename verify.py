"""Reconstruct paper tables from the saved measurements. Python 3.9+, no dependencies."""
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def data(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checksums():
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        require(actual == expected, "Checksum mismatch: " + name)


def show(title, headers, rows):
    print("\n" + title)
    print(" | ".join(headers))
    for row in rows:
        print(" | ".join(map(str, row)))


def retention():
    a = data("retention/guarded-p4.json")["runs"]
    b = data("retention/p4-p5.json")["runs"]
    runs = [a["phaselm10m-p2-stack-bg55l"], a["phaselm10m-p2-stack-nog"], b["phaselm10m-p2-stack-qreset"]]

    def selected(run, channels, sets):
        return [r for r in run["cards"][str(channels)]
                if r["kind"] == "chain_3" and r["mode"] == "mem"
                and r["set"] in sets and r.get("offset", 0) == 0]

    panels = [(4096, ["s1701"]), (65536, ["s1701"]), (65536, ["s1702", "s1703"])]
    counts = [[sum(r["gold_top1"] for r in selected(run, ch, sets)) for run in runs] for ch, sets in panels]
    require(counts == [[16,16,30],[20,27,31],[41,54,59]], "Table 1 chains")
    baseline = data("retention/probe0-reader-gate-gpu.json")["rows"]
    variants = data("retention/probe0-p5-gpu.json")["rows"]
    readers = {r.get("reader"): r for r in baseline + variants}
    gates = [round(mean(r["gates"][0][0] for r in selected(run, 65536, ["s1701"])), 2) for run in runs[:2]]
    rows = [["First gate at 65k", *gates, "—"]]
    rows.extend([[label, *result] for label,result in zip(["4k chains","65k chains","65k fresh chains"],counts)])
    for label in ["never_practised","made_up"]:
        rows.append([label, *[f"{readers[k][label]['mem']['acc']:.2f}" for k in ["stack","p2-stack-nog","p2-stack-qreset"]]])
    show("Table 1", ["measure","guarded","P4","P5"], rows)


def stores():
    arms = ["closed","gold_table_ret","store_bank64k","store_bank256k","table_all_store","table_top32_ret_round1","table_top32_ret"]
    allruns = {model:[data(f"m1/{model}-seed{i}.json") for i in (1,2,3)] for model in ["guarded","p4","p5","38m"]}
    rows = []
    for arm in arms:
        rows.append([arm, *[sum(run["summary"][arm]["correct"] for run in allruns[k]) for k in ["guarded","p4","p5"]]])
    require([r[3] for r in rows] == [6,96,36,65,65,67,60], "Table 2 P5")
    show("Table 2", ["arm","guarded","P4","P5"], rows)
    last_counts, overlap = [], []
    for i in (1,2,3):
        store = data(f"m1/bindings-seed{i}.json")
        last = {}
        for node in sorted(store["events"], key=lambda x:x["order"]):
            for name, place in re.findall(r"\b([A-Z][a-z]+) is now in the ([a-z]+)\.",node["text"]):
                last[name] = place
        last_counts.append(sum(last.get(k) == v for k,v in store["truth"].items()))
        overlap.append(sum(d["in_million_prefix"] for d in store["fineweb_distractors"]))
    require(last_counts == [20,24,24] and overlap == [145,138,151], "Text and corpus checks")
    print("Text baseline by seed:",last_counts,"; repeated distractors:",overlap)
    totals=[sum(j["summary"][k]["correct"] for j in allruns["38m"]) for k in ["closed","gold_table_ret","table_all_store"]]
    require(totals == [11,76,8], "37.82M shared-text controls")
    sweep=data("m1/channel-sweep.json")
    rows=[]
    for channels in [None]+sweep["dims"]:
        selected=[r for r in sweep["rows"] if r["C"]==channels]
        gold=[r for r in selected if r["set"]=="gold"]
        full=[r for r in selected if r["set"]=="store"]
        rows.append([channels or "table",sum(x["correct"] for x in gold),sum(x["correct"] for x in full),
                     sum(x["same_top1_as_table"] for x in full) if channels else "—",
                     round(max(x["peak_gb"] for x in gold),2),round(max(x["peak_gb"] for x in full),2)])
    require(rows[-1][1:4] == [96,65,92] and rows[-1][-1] == 2.97 and rows[0][-2:] == [0.03,0.59],"Table 3")
    show("Table 3",["channels","one passage","full store","same first token (full)","peak GB (one passage)","peak GB (full)"],rows)
    g,p = [data(f"archive-growth/{x}.json") for x in ["guarded","p5"]]
    rows=[]
    for n in g["pads"]:
        k=str(n); a,b=g["end_to_end"][k],p["end_to_end"][k]
        rows.append([n,a["correct"],b["correct"],round(100*a["pad_share_of_retrieved"]),
                     round(100*b["pad_share_of_retrieved"]),g["routing"][k]["recall_at_32"]])
    require(rows[-1]==[1000000,24,63,94,91,49],"Table 4")
    show("Table 4",["padding","guarded","P5","guarded pad %","P5 pad %","guarded two-stage hits"],rows)


def code_panels():
    mem = data("code/code-and-identifiers.json")["runs"]["mem"]
    totals = {n:[0,0] for n in [0,128,320]}
    rows=[]
    for fam in ["assign","func","reassign","parallel","alias","chain_in","chain_out"]:
        row=[fam]
        for n in totals:
            condition=mem["code"][f"{fam} @{n}"]
            a,b=[condition[k]["exact"] for k in ["one call","memory only"]]
            totals[n][0]+=a
            totals[n][1]+=b
            row.append(f"{a}/{b}")
        rows.append(row)
    rows.append(["all", *[f"{a}/{b}" for a,b in totals.values()]])
    require(totals[320]==[319,349],"Table 5")
    show("Table 5 (one call / memory only)",["family","0","128","320"],rows)
    families=["unrelated","last","first","middle","order","prefix","camel","dotted","short"]
    rows=[[f,*[mem["ids"][f][k]["both_right"] for k in ["one call","memory only"]]] for f in families]
    require(sum(r[2] for r in rows)==569,"Table 6")
    show("Table 6",["family","one call","memory only"],rows)
    panel=data("code/panel-design.json")
    require(sum(r["numeric_answer"] for r in panel if r["filler_target"]==0)==219,"Numeric item count")


def other_controls():
    cells=data("scope/k1_A_seed1_cuda.json")["cells"]
    values=[c["arms"]["ast_scoped_lookup_LABELLED"]["scope_correct_first_piece"] for c in cells.values()]
    require((min(values),max(values))==(48,52),"Scoped lookup")
    ladder=data("scope/k1_B_seed1_cuda.json")["ladder"]["1000000"]
    require((ladder["auc_mentioned_vs_never"],ladder["auc_planted_vs_never"])==(0.517,0.545),"K1 AUC")
    require(round(data("replay/two-write-trace.json")["comparisons"]["full vs naive"]["delta_b"]["l2"],2)==6.92,"Two-write trace")
    for phase,count in [("pre",890019840),("mem",152371200)]:
        require(data(f"training/phaselm40m-a-{phase}-steps.json")[-1]["tokens"]==count,"Training tokens")
    for group,cut,expected in [("38m","completion_relaxed_passes",0),("reference","completion_relaxed_passes",1)]:
        results=[]
        for f in sorted((ROOT/"repository"/f"{group}-rows").glob("*.json")):
            pairs=defaultdict(list)
            for r in data(f):
                pairs[r["pair"]].append(r[cut])
            require(len(pairs)==64 and all(len(v)==2 for v in pairs.values()),"Repository pair design")
            results.append(sum(all(v) for v in pairs.values()))
        require(len(results)==(16 if group=="38m" else 18) and max(results)==expected,"Paired edit results "+group)


if __name__ == "__main__":
    checksums()
    retention()
    stores()
    code_panels()
    other_controls()
    print("\nAll checks passed.")
