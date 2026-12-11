"""Read-only mapped netlist cone identity/connectivity audit for selected Step2.

The identities are derived from actual selected flat gate pin connections.
No timing model or simulation is run. Boolean algebra here classifies only
small observed decode cones, not the rest of the flattened datapath.
"""
from pathlib import Path
from collections import Counter
import argparse
from parse_critical_paths_step1 import verify_manifest
from trace_selected_paths_step2 import parse_pin_nets
from audit_native_same_period_step2 import direct_endpoints

def assert_cell(cells,name,kind,**ports):
    assert cells[name]==(kind,ports),(name,cells[name],kind,ports)
    print("EXACT_MAPPED_CELL",name,kind,ports)

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("trial",type=Path)
a=p.parse_args()
assert a.trial.name=="s2_02_p0p70"
verify_manifest(a.trial)
c=parse_pin_nets(a.trial/"final_native/6_final.v")
assert_cell(c,"_1746_","INV_X1",A="q[0]",ZN="_0988_")
assert_cell(c,"_1747_","INV_X1",A="q_prev",ZN="_0989_")
assert_cell(c,"_1748_","NAND2_X2",A1="_0988_",A2="_0989_",ZN="_0990_")
assert_cell(c,"_1749_","NAND2_X4",A1="q[0]",A2="q_prev",ZN="_0991_")
assert_cell(c,"_1750_","NAND2_X4",A1="_0990_",A2="_0991_",ZN="_0992_")
assert_cell(c,"_1751_","INV_X4",A="_0992_",ZN="_0993_")
print("BOOLEAN_IDENTITY _0993_ = (q[0] | q_prev) & ~(q[0] & q_prev) = q[0] XOR q_prev")
assert_cell(c,"_2386_","INV_X8",A="op_r[0]",ZN="_1596_")
assert_cell(c,"_2388_","NAND2_X4",A1="_1596_",A2="op_r[1]",ZN="_1598_")
assert_cell(c,"place325","BUF_X4",A="_1598_",Z="net325")
print("BOOLEAN_IDENTITY net325 = ~(~op_r[0] & op_r[1]) = !sub_final")
assert_cell(c,"place298","BUF_X4",A="_0513_",Z="net298")
assert_cell(c,"_2787_","NAND4_X4",A1="_0503_",A2="net69",A3="net315",A4="_0506_",ZN="_0513_")
print("Late broadcast next D-stage net; not assigned an isolated RTL saturation flag.")
for net in ("_0993_","net325","net298"):
    sinks,ends=direct_endpoints(c,net)
    print("IMMEDIATE_FANOUT",net,len(sinks),dict(Counter((k,pin) for _,k,pin in sinks)))
    if net=="net298":
        for depth,terminals in sorted(ends.items()):
            print("REACHABLE_REG_PINS",net,depth,"cell levels",len(terminals),sorted(terminals))
print("SELECTED CONTROL CONES PASS")
