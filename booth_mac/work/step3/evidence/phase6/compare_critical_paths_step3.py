"""Generate a measured Step2/Step3 critical-path comparison from selected STA.

Usage: python compare_critical_paths_step3.py <parent-trial> <parent-csv>
    <child-trial> <child-csv> <new-analysis.md> --parent-period 0.70
    --child-period <verified-selected-period>

The trials and path CSVs must already have passed their evidence audit and
parse_critical_paths_step1.py / parse_critical_paths_step3.py must have checked their selected supplemental
STA snapshots. This tool does not run simulation/STA, choose the selected
variant, infer unmapped cell functions, or predict performance. No output is
written until both native reports and path CSVs agree on timing.
"""
import argparse
from collections import Counter
import csv
from decimal import Decimal as D
import json
from pathlib import Path

GROUPS = (
    ("GLOBAL_MAX_SETUP", "Global setup"),
    ("GLOBAL_MIN_HOLD", "Global hold"),
    ("CALC_ALL_TO_R", "CALC any"),
    ("CALC_PP_Q_TO_R", "CALC Booth"),
    ("CALC_PP_S_TO_R", "CALC S"),
    ("CALC_R_FEEDBACK", "CALC R feedback"),
    ("DONE_ALL_TO_RESULT", "DONE any"),
    ("DONE_R_TO_RESULT", "DONE R"),
    ("DONE_OP_TO_RESULT", "DONE control"),
    ("DONE_RESULT_FEEDBACK", "DONE Result feedback"),
    ("E0_INPUT_TO_R", "E0 first PP"),
    ("E0_INPUT_TO_CAPTURE", "E0 capture"),
    ("E8_ALL_TO_FINAL_SUM", "E8 arithmetic any"),
    ("E8_R_TO_FINAL_SUM", "E8 R"),
    ("E8_OP_TO_FINAL_SUM", "E8 control"),
    ("E8_RESULT_FEEDBACK", "E8 Result feedback"),
    ("E9_ALL_TO_RESULT", "E9 commit any"),
    ("E9_FINAL_SUM_TO_RESULT", "E9 registered sum"),
    ("E9_R_TO_RESULT", "E9 R (MUL)"),
    ("E9_OP_TO_RESULT", "E9 control"),
    ("E9_RESULT_FEEDBACK", "E9 Result feedback"),
)
METRICS = {
    "setup_ws": "finish__timing__setup__ws",
    "hold_ws": "finish__timing__hold__ws",
    "setup_vio": "finish__timing__drv__setup_violation_count",
    "hold_vio": "finish__timing__drv__hold_violation_count",
    "setup_tns": "finish__timing__setup__tns",
    "hold_tns": "finish__timing__hold__tns",
}

def read_case(trial, path_csv, period):
    if period <= 0:
        raise ValueError(f"nonpositive selected period: {period}")
    report = json.loads((trial / "6_report.json").read_text(encoding="utf-8"),
                        parse_float=D, parse_int=D, object_pairs_hook=list)
    native = {}
    for field, key in METRICS.items():
        found = [v for k, v in report if k == key]
        if len(found) != 1:
            raise ValueError(f"missing or duplicate report key {key}: {trial}")
        native[field] = D(found[0])
    # Verify exact native timing retained; an explicit failed boundary does not
    # become a selected passing design merely because a report exists.
    if native["setup_ws"] < 0 or native["hold_ws"] < 0 or any(
        native[key] != 0 for key in ("setup_vio", "hold_vio", "setup_tns", "hold_tns")
    ):
        raise ValueError(f"requested selected trial does not satisfy timing: {native}")
    with path_csv.open(encoding="utf-8-sig", newline="") as f:
        paths = list(csv.DictReader(f))
    index = {}
    for row in paths:
        key = row["group"], int(row["rank"])
        if key in index:
            raise ValueError(f"duplicate path {key}")
        index[key] = row
    for group, field in (("GLOBAL_MAX_SETUP","setup_ws"), ("GLOBAL_MIN_HOLD","hold_ws")):
        row = index[(group, 1)]
        if abs(D(row["slack_ns"]) - native[field]) > D("0.0000005"):
            raise ValueError(f"native/parsed {field} disagreement")
    return {"trial": trial, "csv": path_csv, "period": period, "native": native,
            "paths": paths, "index": index}

def endpoint(row, field):
    return row[field].split("$", 1)[0]

def pair(row):
    return f'{endpoint(row,"startpoint")} -> {endpoint(row,"endpoint")}'

def details(row):
    if row is None:
        return ["No path", "-", "-", "-", "-", "-", "-"]
    return [pair(row), row["path_class"], row["arrival_ns"], row["required_ns"],
            f'{D(row["slack_ns"]):+f}', row["comb_logic_ns"] or "-",
            row["wire_ns"] or "-"]

def table(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |",
                      "|" + "|".join("---" for _ in headers) + "|"] +
                     ["| " + " | ".join(map(str,row)) + " |" for row in rows])

def format_signed(v):
    return f"{v:+f}"

def compare(parent, child):
    out = ["# Step 3 selected physical result -- measured routed critical-path comparison", "",
           "## Evidence and scope", ""]
    for step, case in ((2,parent),(3,child)):
        out += [f'- Step {step}: `{case["trial"].name}` @ {case["period"]} ns, '
                f'parsed `{case["csv"]}`; native `{case["trial"] / "6_report.json"}`.',
                f'  Observed {len(case["paths"])} paths; classified splits: '
                f'{dict(Counter(r["logic_split_status"].split(" ")[0] for r in case["paths"]))}.']
    out += ["", "The raw trial and supplemental STA manifests and mapped pin checks "
            "must be separately retained with the path parser's execution log. Each comparison "
            "below uses a different actual selected routed variant and period; it is not a "
            "fixed-layout or same-period causal estimate. Only the native global metrics and "
            "complete sweep audit determine timing and minimum period.", ""]
    rows = []
    for field in METRICS:
        fmt = format_signed if field in ("setup_ws","hold_ws") else str
        rows.append([field,fmt(parent["native"][field]),fmt(child["native"][field])])
    out += ["## Exact global metrics (native 6_report.json)", "", table(
        ["Metric","Step 2","Step 3"],rows), ""]
    rows = []
    for step, case in ((2,parent),(3,child)):
        for group, label in GROUPS:
            if (step == 2 and group.startswith(("E0_","E8_","E9_"))) or (step == 3 and group.startswith("DONE_")):
                continue  # distinct architectural families, not failed STA checks
            row = case["index"].get((group,1))
            rows.append([f"Step {step}", label] + details(row) +
                        ([row["comb_arc_count"] or "-"] if row else ["-"]))
    out += ["## Global and targeted family timing (observed, ns)", "", table(
        ["Step","Path family","Launch -> capture","Class","Arrival","Required",
         "Slack","Post-anchor cell","Post-anchor wire","Cell arcs"], rows), "",
        "'-' indicates no supported split/readout; it is not zero. 'No path' means "
        "the selected verified path CSV contains no row for that group. Targeted path "
        "slack does not substitute for global setup/hold PASS.", ""]
    fields = (
        ("startpoint","Launch"),("endpoint","Capture"),("path_class","Path class"),
        ("launch_clock_ns","Launch clock component"),("clock_to_q_ns","Clock-to-Q"),
        ("input_port_arrival_ns","Input-port arrival"),
        ("data_path_anchor_ns","Data-path anchor"),
        ("comb_logic_ns","Post-anchor cell increments"),("wire_ns","Post-anchor wire increments"),
        ("arc_sum_residual_ns","Arc-sum residual"),
        ("comb_arc_count","Cell arcs"),("wire_arc_count","Wire arcs"),
        ("comb_cell_types","Mapped cell types and arc counts"),
    )
    for group, title in (("GLOBAL_MAX_SETUP","Worst setup path breakdown"),
                         ("GLOBAL_MIN_HOLD","Worst hold path breakdown")):
        a,b=[c["index"][(group,1)] for c in (parent,child)]
        out += ["## "+title,"",table(["Observed item","Step 2","Step 3"],
                                    [[label,a[field] or "-",b[field] or "-"]
                                     for field,label in fields]),""]
        for step,row in ((2,a),(3,b)):
            logic,wire = row["comb_logic_ns"], row["wire_ns"]
            if logic and wire and D(logic)+D(wire) > 0:
                fraction = 100*D(logic)/(D(logic)+D(wire))
                out += [f'- Step {step}: post-anchor cell share {fraction:.3f}% of observed '
                        "cell+wire increments (not of total clock period)."]
        if a["comb_logic_ns"] and b["comb_logic_ns"]:
            for field,label in (("comb_logic_ns","cell increment"),("wire_ns","wire increment"),
                                 ("comb_arc_count","cell arc count")):
                if a[field] and b[field] and D(a[field]) != 0:
                    change = (D(b[field])/D(a[field])-1)*100
                    out += [f'- Observed worst path {label} change: {change:+.3f}%.']
        out += ["", "Input paths use their reported port arrival as the anchor; no "
                "fabricated FF launch/CQ component. Cell types are actual report arc counts, "
                "not counts of all cells in the design.", ""]
    for step,case in ((2,parent),(3,child)):
        setup = [r for r in case["paths"] if r["group"] == "GLOBAL_MAX_SETUP"]
        out += [f"## Global near-critical setup paths: Step {step}", "", table(
            ["Rank","Launch -> capture","Class","Arrival (ns)","Required (ns)",
             "Slack (ns)","Cell increments (ns)","Wire increments (ns)"],
            [[r["rank"]]+details(r) for r in setup]),""]
        out += ["### Measured margin ordering at selected period", ""]
        rows = []
        global_ws = D(case["index"][("GLOBAL_MAX_SETUP",1)]["slack_ns"])
        for group,label in GROUPS[2:]:
            row = case["index"].get((group,1))
            if row:
                slack = D(row["slack_ns"])
                rows.append((slack,label,pair(row),(slack-global_ws)*1000))
        out += [table(["Family","Worst endpoint pair","Slack (ns)","Gap vs global (ps)"],
                      [[label,path,f"{slack:+f}",f"{gap:+.3f}"]
                       for slack,label,path,gap in sorted(rows)]),"",
                "Families overlap; this ranking identifies measured slack proximity, not independent "
                "isolated block timing. Inspect the actual flattened mapped path (including "
                "decode/saturation/PP logic) before selecting a next optimization.", ""]
    out += ["## Limits", "", "The comparison above is numerical evidence from selected STA. "
            "A future architecture recommendation must additionally inspect the measured logic sequence "
            "and netlist connections, and distinguish possible structure changes from approved ones. "
            "No additional optimization or Phase7 work is implied.", ""]
    return "\n".join(out)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent_trial","parent_csv","child_trial","child_csv","output"):
        p.add_argument(name,type=Path)
    p.add_argument("--parent-period",type=D,required=True)
    p.add_argument("--child-period",type=D,required=True)
    a=p.parse_args()
    parent=read_case(a.parent_trial,a.parent_csv,a.parent_period)
    child=read_case(a.child_trial,a.child_csv,a.child_period)
    content=compare(parent,child)
    with a.output.open("x",encoding="utf-8",newline="\n") as f:
        f.write(content)
    print("MEASURED_COMPARISON_WRITTEN",a.output)

if __name__=="__main__":
    main()
