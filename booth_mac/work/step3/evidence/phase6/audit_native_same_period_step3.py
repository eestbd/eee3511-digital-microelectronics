"""Measured same-period native report/netlist comparison; not a Tmin selection.

Uses native 2-decimal path rows. Verifies mapped net continuity and cell types,
counts exact report arcs and fanouts; never sums rounded delays as exact timing.
"""
import argparse
from collections import Counter,defaultdict,deque
from decimal import Decimal as D
from pathlib import Path
import re
import json
from parse_critical_paths_step3 import (PIN,verify_manifest,first_metric)
from trace_selected_paths_step3 import parse_pin_nets,net_for_pin,norm_net,max_nand2_chain

OUTPUT_PINS={"Q","QN","Z","ZN"}

def direct_endpoints(nets,start):
    consumers=defaultdict(list)
    for name,(kind,pins) in nets.items():
        for pin,net in pins.items():
            if pin not in OUTPUT_PINS:
                consumers[net].append((name,kind,pin))
    terminals=defaultdict(list); visited=set(); pending=deque([(start,0)])
    while pending:
        net,depth=pending.popleft()
        if net in visited: continue
        visited.add(net)
        for name,kind,pin in consumers[net]:
            if kind.startswith("DFF"):
                terminals[depth].append((name,pin))
                continue
            for out_pin,out_net in nets[name][1].items():
                if out_pin in OUTPUT_PINS:
                    pending.append((out_net,depth+1))
    return consumers[start],terminals

def audit(folder):
    print("NATIVE_ARCHIVE",folder)
    native=json.loads((folder/"6_report.json").read_text(encoding="utf-8"))
    for k in ("finish__timing__setup__ws","finish__timing__hold__ws","finish__timing__drv__setup_violation_count","finish__timing__drv__hold_violation_count"):
        print("EXACT_NATIVE_JSON",k,native[k])
    print("NATIVE_AREA",re.findall(r"^Design area .*$",(folder/"6_report.log").read_text(encoding="utf-8"),flags=re.M))
    verify_manifest(folder)
    final=parse_pin_nets(folder/"final_native/6_final.v")
    synth=parse_pin_nets(folder/"synth_netlist/1_synth.v")
    types=Counter(k for k,_ in synth.values())
    print("SYNTH_INSTANCES",len(synth),"DFFR_X1",types["DFFR_X1"])
    print("SYNTH_COUNTS",dict(sorted(types.items())))
    print("FINAL_INSTANCES_INCL_FILLER_TAP",len(final))
    text=(folder/"6_finish.rpt").read_text(encoding="utf-8")
    section=text.split("finish report_checks -path_delay max")[1].split("data arrival time",1)[0]
    launch=re.search(r"Startpoint: ([^\n ]+)",section)[1]
    capture=re.search(r"Endpoint: ([^\n ]+)",section)[1]
    active=False; prev_role=prev_pin=prev_net=None
    cells=[]; wires=[]
    for line in section.splitlines():
        row=PIN.fullmatch(line)
        if not row: continue
        fan,cap,slew,dt,time,name,kind=row.groups()
        name=norm_net(name)
        if not active:
            if name not in (launch+"/Q",launch+"/QN") and not (name==launch and kind=="in"): continue
            role="ANCHOR"; active=True
        else:
            role="WIRE" if fan is None or (kind=="out" and name==capture) else "CELL"
        net=net_for_pin(final,name,kind)
        if role=="WIRE":
            assert prev_role in ("ANCHOR","CELL") and prev_net==net, (prev_pin,prev_net,name,net)
            wires.append({"from_pin":prev_pin,"to_pin":name,"delay_ns":dt,"net":net})
        elif role=="CELL":
            assert prev_role=="WIRE" and prev_pin.rsplit("/",1)[0]==name.rsplit("/",1)[0]
            cells.append({"to_pin":name,"kind":kind,"delay_ns":dt,"fanout":fan,"cap":cap,"net":net})
        prev_role,prev_pin,prev_net=role,name,net
    assert prev_pin in (capture+"/D",capture)
    chain=max_nand2_chain(cells)
    print("CONNECTED_WORST_SETUP",launch,"->",capture,
          f"cell_arcs={len(cells)} wire_pin_arcs={len(wires)}")
    print("PATH_CELL_TYPES",dict(sorted(Counter(r["kind"] for r in cells).items())))
    print("LONGEST_CONTIGUOUS_NAND2_FAMILY",len(chain),[r["to_pin"] for r in chain])
    print("LARGEST_ROUNDED_CELL_INCREMENTS",sorted(cells,key=lambda r:D(r["delay_ns"]),reverse=True)[:4])
    print("LARGEST_REPORTED_FANOUT",sorted(cells,key=lambda r:int(r["fanout"]),reverse=True)[:3])
    print("LARGEST_ROUNDED_WIRE_PIN_INCREMENTS",sorted(wires,key=lambda r:D(r["delay_ns"]),reverse=True)[:3])
    high=max(cells,key=lambda r:int(r["fanout"]))
    sinks,ends=direct_endpoints(final,high["net"])
    print("HIGH_FANOUT_NET",high["net"],"SINK_COUNT",len(sinks),
          "SINK_TYPES",dict(Counter((kind,pin) for _,kind,pin in sinks)))
    for depth, terminals in sorted(ends.items()):
        print("REACHABLE_REG_PINS",depth,"cell levels",len(terminals),sorted(terminals))
    print("NATIVE_DETAILED_PATH_CONNECTIVITY_PASS")
    print("Native report delay rows use two decimals; exact setup/hold from 6_report.json.")
    print("No isolated RTL boundary or exact saturation mapping inferred.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("parent",type=Path)
    p.add_argument("child",type=Path)
    a=p.parse_args()
    audit(a.parent)
    audit(a.child)
