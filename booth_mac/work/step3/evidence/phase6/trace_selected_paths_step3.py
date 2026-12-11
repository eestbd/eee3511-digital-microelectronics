"""Trace observed worst paths from a selected final STA archive and flat netlist.

Only read measured reports and mapped nets. The output CSV includes each
observed data pin, increment and its net, after the actual Q/input anchor and
before data arrival. The launch/capture clock paths are excluded. All wire
edges and cell transitions are checked against the mapped instance/port data.
"""
import argparse
import csv
from decimal import Decimal as D
from pathlib import Path
import re

from parse_critical_paths_step3 import (PIN, verify_manifest, endpoint_name,
                                        extract_paths, parse_mapped_cells_and_ports)

GROUPS = ("GLOBAL_MAX_SETUP", "GLOBAL_MIN_HOLD", "REG_TO_REG_MAX",
          "CALC_ALL_TO_R", "CALC_PP_Q_TO_R", "CALC_PP_S_TO_R", "CALC_R_FEEDBACK",
          "E0_INPUT_TO_R", "E0_INPUT_TO_CAPTURE", "E8_ALL_TO_FINAL_SUM",
          "E8_R_TO_FINAL_SUM", "E8_OP_TO_FINAL_SUM", "E8_RESULT_FEEDBACK",
          "E9_ALL_TO_RESULT", "E9_FINAL_SUM_TO_RESULT", "E9_R_TO_RESULT",
          "E9_OP_TO_RESULT", "E9_RESULT_FEEDBACK")
GROUP_HEADER = re.compile(r"(?m)^===== (.*?) =====$")

def norm_net(v):
    return v.strip().lstrip("\\")

def parse_pin_nets(path):
    text = re.sub(r"/\*.*?\*/|//[^\n]*|\(\*.*?\*\)", "",
                  path.read_text(encoding="utf-8"), flags=re.S)
    result = {}
    for statement in text.split(";"):
        m = re.match(r"^([A-Za-z0-9_.$\\]+)\s+([^\s()]+)\s*\(", statement.strip())
        if not m:
            continue
        kind,name=m.groups()
        if kind in {"module","input","output","wire","reg","assign","endmodule"}:
            continue
        ports = {}
        for pin,net in re.findall(r"\.(\w+)\s*\(\s*([^()]*)\s*\)", statement):
            ports[pin] = norm_net(net)
        result[norm_net(name)] = (kind,ports)
    return result

def net_for_pin(nets,name,kind):
    if kind in ("in","out"):
        return name
    cell,pin = name.rsplit("/",1)
    actual,ports=nets[cell]
    if actual != kind or pin not in ports:
        raise ValueError(f"mapped instance/pin mismatch {name} {kind}")
    return ports[pin]

def group_paths(text):
    head=list(GROUP_HEADER.finditer(text))
    for j,h in enumerate(head):
        group = h[1].split(" (")[0]
        if group not in GROUPS:
            continue
        section=text[h.end():head[j+1].start() if j+1<len(head) else len(text)]
        paths=re.split(r"(?m)^Startpoint: ",section)[1:]
        if paths:
            yield group,paths[0]

def trace(path, expected, nets):
    target=expected["endpoint"]
    launch=expected["startpoint"]
    source_class, dest_class = expected["path_class"].split("_TO_")
    rows=[]
    active=False
    prev_pin=None
    prev_net=None
    prev_role=None
    for line in path.splitlines():
        if "data arrival time" in line:
            break
        m=PIN.fullmatch(line)
        if not m:
            continue
        fan,cap,slew,dt,time,name,kind=m.groups()
        name=norm_net(name)
        if not active:
            if not ((source_class=="REG" and name in {launch+"/Q",launch+"/QN"})
                    or (source_class=="IN" and name == launch and kind == "in")):
                continue
            role="ANCHOR"
            active=True
        elif kind=="out" and name==target and dest_class=="OUT":
            role="WIRE"
        else:
            role="WIRE" if fan is None else "CELL"
        net = net_for_pin(nets,name,kind)
        if role=="WIRE":
            if prev_role not in ("ANCHOR","CELL") or prev_net != net:
                raise ValueError(f"actual wire connectivity mismatch ({prev_pin}, {prev_net}) -> ({name}, {net})")
        elif role=="CELL":
            if prev_role!="WIRE" or prev_pin.rsplit("/",1)[0]!=name.rsplit("/",1)[0]:
                raise ValueError(f"cell input/output mismatch {prev_pin} -> {name}")
        if role!="ANCHOR":
            rows.append({"group":expected["group"], "step":len(rows)+1,
                         "role":role,"from_pin":prev_pin,"to_pin":name,
                         "kind":kind,"from_net":prev_net,"to_net":net,
                         "delay_ns":dt,"arrival_ns":time,"fanout":fan or "",
                         "cap":cap or "","slew_ns":slew})
        prev_pin,prev_net,prev_role=name,net,role
    tail=target+"/D" if dest_class=="REG" else target
    if not active or prev_pin != tail:
        raise ValueError(f"missing exact anchor/capture {launch} -> {target}")
    for role,field,count_field in (("CELL","comb_logic_ns","comb_arc_count"),
                                  ("WIRE","wire_ns","wire_arc_count")):
        delays=[D(row["delay_ns"]) for row in rows if row["role"]==role]
        if len(delays) != expected[count_field] or sum(delays,D(0)) != expected[field]:
            raise ValueError(f"{role} split mismatch: {expected['group']}")
    return rows

def max_nand2_chain(cell_rows):
    # Detect contiguous reported NAND2-family combinational arcs. This does
    # not imply an exact RTL-to-gate boundary or an arithmetic-only function.
    best=[]
    run=[]
    for row in cell_rows:
        if row["kind"].startswith("NAND2_"):
            run.append(row)
            if len(run)>len(best):
                best=run[:]
        else:
            run=[]
    return best

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("trial",type=Path)
    p.add_argument("sta",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    verify_manifest(a.trial)
    verify_manifest(a.sta)
    netlist=a.trial/"final_native/6_final.v"
    text=(a.sta/"critical_paths.log").read_text(encoding="utf-8")
    if f"VARIANT={a.trial.name}" not in text:
        raise ValueError("mismatched selected variant")
    mapped,ports=parse_mapped_cells_and_ports(netlist)
    results,_=extract_paths(text,mapped,ports)
    result_map={(r["group"],r["rank"]):r for r in results}
    nets=parse_pin_nets(netlist)
    all_rows=[]
    found_groups=set()
    for group,path in group_paths(text):
        found_groups.add(group)
        expected=result_map[(group,1)]
        if not expected["logic_split_status"].startswith("VERIFIED"):
            print("UNSUPPORTED_PATH_SPLIT",group,expected["logic_split_status"])
            continue
        rows=trace(path,expected,nets)
        cells=[r for r in rows if r["role"]=="CELL"]
        wires=[r for r in rows if r["role"]=="WIRE"]
        print("CONNECTED_PATH",group,expected["startpoint"],"->",expected["endpoint"],
              f"cells={len(cells)}",f"wires={len(wires)}")
        if cells:
            worst=max(cells,key=lambda r:D(r["delay_ns"]))
            print("MAX_CELL_INCREMENT",worst)
            chain=max_nand2_chain(cells)
            print("LONGEST_NAND2_FAMILY_SEQUENCE",len(chain),
                  "sum_ns=",sum((D(r["delay_ns"]) for r in chain),D(0)),
                  "sequence=", " -> ".join(r["to_pin"] for r in chain))
        if wires:
            print("MAX_WIRE_INCREMENT",max(wires,key=lambda r:D(r["delay_ns"])))
        all_rows+=rows
    for group in GROUPS:
        if group not in found_groups:
            if (group,1) in result_map:
                raise ValueError(f"parsed path not traced: {group}")
            print("NO_PATH_IN_REPORT",group)
    if not all_rows:
        raise ValueError("no supported selected traces")
    with a.output.open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    print("VERIFIED_CONNECTED_TRACE_WRITTEN",a.output)

if __name__=="__main__":
    main()
