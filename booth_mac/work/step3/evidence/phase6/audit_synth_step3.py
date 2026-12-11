"""Read-only Step 3 structural/synthesis audit of an actual archived Phase6 trial.

Usage from project root:
  python booth_mac/work/step3/evidence/phase6/audit_synth_step3.py <trial-dir>
Add --source-only (without a trial) for a static source audit.
Prints actual checks/results to stdout; does not change trial files.
This checks the archived input identity and mapped netlist structure. A mapped
standard-cell netlist alone cannot prove that arithmetic was not expressed as
a prohibited RTL operator before mapping; frozen source identity and source
checks provide the independent evidence for that claim.
"""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

EV = Path(__file__).resolve().parent
WORK = EV.parents[1]
PARENT = WORK.parent / "step2/evidence/phase6/s2_02_p0p70"
PARENT_SEAL = "eb1af3c0aee28218d8c0547fd4258fe6d7b0164dc66132ecbdeb80774502b4ce"
PARENT_SDC = "c161819973779ba5d14067c3624f14508269f482aadaf1171099429dc9b2ccd3"
APPROVED_CHANGED = "rtl/booth_mac_seq.v"

PARENT_FROZEN = {
    "rtl/adder.v": "7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465",
    "rtl/booth_enc.v": "eaf9cd550dd97b586b98c272727eebf552751dd5da07098ed2a9c2eeb77b72a1",
    "rtl/booth_mac_seq.v": "ed3fe28a2e7e782b15a200d1b5f62520ef7b3b54eed590b3c6b424da3d04d83e",
    "tb/tb_booth_mac.v": "231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a",
    "orfs/seq/config.mk": "54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98",
}
EXPECTED_STEMS = {"q": 14, "q_prev": 1, "S": 30, "R": 32, "op_r": 2, "Result": 40, "cnt": 3, "state": 2, "out_valid": 1, "final_sum_r": 41}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def strip_annotations(content):
    return re.sub(r"/\*.*?\*/|//[^\n]*|\(\*.*?\*\)", "", content, flags=re.S)


def inspect_netlist(path):
    content = strip_annotations(path.read_text())
    require(not re.search(r"\$(?:mul|macc)\b", content, re.I),
            f"{path}: actual multiply/multiply-accumulate RTLIL token")
    modules = re.findall(r"\bmodule\s+([^\s(]+)", content)
    require(modules == ["booth_mac_seq"], f"unexpected module declarations: {modules}")
    typed = Counter()
    stems = Counter()
    instances = set()
    registers = set()
    # Generated mapped netlists are semicolon-delimited flat module statements.
    # Fail closed on a statement that is neither declaration/assign nor instance.
    for statement in content.split(";"):
        statement = statement.strip()
        if not statement:
            continue
        if re.match(r"^(module|input|output|wire|reg|assign|endmodule)\b", statement):
            continue
        match = re.match(r"^([A-Za-z0-9_.$\\]+)\s+([^\s()]+)\s*\(", statement)
        require(match is not None, f"{path}: unparsed statement {statement[:100]!r}")
        kind, name = match.groups()
        name = name.lstrip("\\")
        require(re.fullmatch(r"[A-Z][A-Z0-9_]+_X[0-9]+", kind) is not None,
                f"{path}: nonstandard/macro type {kind}")
        require(not re.search(r"(?i)mul|macc", kind), f"{path}: multiplier-like mapped type {kind}")
        require(name not in instances, f"{path}: duplicate cell instance {name}")
        instances.add(name)
        typed[kind] += 1
        stem = re.fullmatch(r"(q_prev|q|S|R|op_r|Result|cnt|state|out_valid|final_sum_r)(\[\d+\])?\$_\w+_$", name)
        if kind.startswith("DFF"):
            require(stem is not None and kind.startswith("DFFR"),
                    f"{path}: unexpected/reset-policy-mismatched flip flop {kind} {name}")
            registers.add(name)
            stems[stem[1]] += 1
        else:
            require(stem is None and not re.search(r"LATCH|^DLH|^DLL", kind),
                    f"{path}: unexpected non-DFF state element {kind} {name}")
    require(sum(typed.values()) > 0, "empty netlist")
    require(dict(stems) == EXPECTED_STEMS, f"{path}: unexpected register identity/counts {dict(stems)}")
    require(len(registers) == sum(EXPECTED_STEMS.values()) == 166, f"{path}: unexpected total FF count")
    print(f"{path.name}: instances={sum(typed.values())} unique_cell_types={len(typed)}"
          f" register_stems={dict(stems)}; no multiplier-like token/type, exactly one flat top module")
    print("  CELL_TYPES " + " ".join(f"{k}={v}" for k, v in sorted(typed.items())))
    return typed


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def frozen_manifest():
    # Read the actual candidate freeze, require only the approved top delta and
    # verify exact immutable Step2 parent snapshots independently.
    expected = dict(PARENT_FROZEN)
    expected[APPROVED_CHANGED] = None
    lines = (EV/"expected_step3_inputs.sha256").read_text(encoding="utf-8-sig").splitlines()
    actual = {}
    for line in lines:
        match = re.fullmatch(r"([0-9a-fA-F]{64})  (.+)", line)
        require(match is not None, f"Malformed candidate manifest line: {line}")
        h, name = match.groups()
        require(name in expected and name not in actual, f"Unexpected/duplicate manifest entry: {name}")
        actual[name] = h.lower()
    require(set(actual) == set(expected), "Candidate freeze does not identify all required source files")
    require(all(actual[k] == v for k,v in expected.items() if v is not None), "Unapproved frozen file change")
    require(actual[APPROVED_CHANGED] != PARENT_FROZEN[APPROVED_CHANGED], "Approved top change absent")
    require(digest(PARENT/"evidence.sha256") == PARENT_SEAL, "Selected Step2 archive seal changed")
    require(digest(PARENT/"inputs/orfs/seq/constraint.sdc") == PARENT_SDC, "Selected Step2 SDC changed")
    for name, h in PARENT_FROZEN.items():
        require(digest(PARENT/"inputs"/name) == h, f"Selected Step2 parent input changed: {name}")
    return actual


def compact(text):
    return re.sub(r"\s+", "", strip_annotations(text))


def audit_source(source_root):
    frozen = frozen_manifest()
    source_root = Path(source_root)
    for rel, expected in frozen.items():
        row = source_root / rel
        actual = digest(row)
        require(actual == expected, f"frozen input hash mismatch: {row}")
        if rel != APPROVED_CHANGED:
            require(row.read_bytes() == (PARENT/"inputs"/rel).read_bytes(), f"Unexpected parent source difference: {rel}")
        print(f"FROZEN_INPUT_MATCH {rel} {actual}")
    top = (source_root / APPROVED_CHANGED).read_text()
    parent_top=(PARENT/"inputs"/APPROVED_CHANGED).read_text()
    flat=compact(top); parent_flat=compact(parent_top)
    # Exact interface and existing FSM, unchanged CALC and 41-bit arithmetic.
    require(flat.split("reg[1:0]state;")[0] == parent_flat.split("reg[1:0]state;")[0], "Top interface or state encoding changed")
    for left,right in (("booth_encu_enc(","wiresigned[40:0]product41;"),("wiresigned[40:0]product41;","always@(")):
        require(flat.split(left,1)[1].split(right,1)[0] == parent_flat.split(left,1)[1].split(right,1)[0], "CALC or 41-bit arithmetic changed")
    arith=flat.removeprefix("`timescale1ns/1ps")
    require("*" not in arith and "/" not in arith and "-" not in arith, "Prohibited RTL arithmetic")
    require(flat.count("+")==1 and "cnt<=cnt+3'd1;" in flat, "Only FSM counter add allowed")
    # Independently verify exact first-group arithmetic, stage repartition,
    # asynchronous reset and result/valid commits. No other top changes.
    patterns=(
        "reg[40:0]final_sum_r;",
        "adder#(.W(17))u_e0_neg(.a(~{A[15],A}),.b(17'b0),.cin(1'b1),.s(e0_neg17),.cout());",
        "assigne0_pos32={{16{A[15]}},A};",
        "assigne0_neg32={{15{e0_neg17[16]}},e0_neg17};",
        "assigne0_pp=B[1]?(B[0]?e0_neg32:(e0_neg32<<1)):(B[0]?e0_pos32:32'sd0);",
        "adder#(.W(32))u_calc(","adder#(.W(41))u_final(",
        "always@(posedgeclkornegedgerst_n)beginif(!rst_n)begin",
        "S<=32'sd0;R<=32'sd0;q<=16'd0;q_prev<=1'b0;final_sum_r<=41'd0;out_valid<=1'b0;Result<=40'sd0;",
        "IDLE:beginif(in_valid)beginop_r<=op;a_r<=A;b_r<=B;S<=e0_pos32<<2;q<=B>>2;R<=e0_pp;q_prev<=B[1];cnt<=3'd0;state<=CALC;endend",
        "CALC:beginif(cnt==3'd7)beginfinal_sum_r<=final_sum;state<=DONE;endelsebeginR<=D;S<=S<<2;q<=q>>2;q_prev<=q[1];cnt<=cnt+3'd1;endend",
        "DONE:begincase(op_r)2'b00:Result<={{8{R[31]}},R};2'b01,2'b10:begincase(final_sum_r[40:39])2'b01:Result<={1'b0,{39{1'b1}}};2'b10:Result<={1'b1,{39{1'b0}}};default:Result<=final_sum_r[39:0];endcaseend2'b11:Result<=40'sd0;endcaseout_valid<=1'b1;state<=IDLE;end",
        "default:state<=IDLE;endcaseendendendmodule",
    )
    for p in patterns:
        require(flat.count(p)==1,"missing or ambiguous approved step schedule clause: "+p)
    require(len(re.findall(r"\badder\s*#", strip_annotations(top)))==3,"unexpected adder instance count")
    require(len(re.findall(r"\bbooth_enc\s+\w+", strip_annotations(top)))==1,"unexpected encoder instance count")
    require(len(re.findall(r"\balways\b",strip_annotations(top)))==1,"unexpected sequential process count")
    # Check that original async-reset branch lies unchanged except new reg reset.
    require(flat.split("if(!rst_n)begin",1)[1].split("endelsebegin",1)[0].replace("final_sum_r<=41'd0;","") ==
            parent_flat.split("if(!rst_n)begin",1)[1].split("endelsebegin",1)[0],"Existing reset policy changed")
    print("SOURCE: only booth_mac_seq.v changed; frozen adder/encoder unchanged.")
    print("  E0 independent first partial product: exact signed 17-bit negation, sign extension BEFORE optional scale shift.")
    print("  E1-E7 original CALC; E8 widened final_sum_r register; E9 old saturation/selection uses registered arithmetic.")
    print("  Top ports, FSM state encoding, existing reset branch; no multiplier or behavioral datapath arithmetic.")
    return frozen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial", type=Path, nargs="?")
    parser.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    require(args.source_only != (args.trial is not None), "Supply either --source-only or an actual archive trial path")
    if args.source_only:
        audit_source(WORK)
        print("SOURCE AUDIT PASS (static only, no simulation/synthesis)")
        return
    print(f"ACTUAL ARCHIVED TRIAL {args.trial}")
    audit_source(args.trial / "inputs")
    require((args.trial/"expected_step3_inputs.sha256").read_bytes() == (EV/"expected_step3_inputs.sha256").read_bytes(),
            "Actual archived candidate manifest does not match local freeze")
    canonical = (args.trial / "stage_logs" / "1_1_yosys_canonicalize.log").read_text()
    synth = (args.trial / "stage_logs" / "1_2_yosys.log").read_text()
    user_sources = re.findall(r"Executing Verilog-2005 frontend: ([^\n]+/rtl/[^\n]+\.v)", canonical)
    require({Path(p).name for p in user_sources} == {"adder.v", "booth_enc.v", "booth_mac_seq.v"}
            and len(user_sources) == 3, f"unexpected design RTL files in Yosys log: {user_sources}")
    # Quiet Yosys hierarchy output omits numeric parameter values, but the
    # unchanged top has exactly the three above instantiated widths and the
    # actual hierarchy log derives the adder AST three times.
    derive = re.findall(r"Executing AST frontend in derive mode using pre-parsed AST for module .?.*?adder'\.", canonical)
    require(len(derive) == 3, f"expected three actual adder hierarchy derivations, got {len(derive)}")
    print("YOSYS_DESIGN_RTL " + " ".join(user_sources))
    print("YOSYS_HIERARCHY three actual adder AST derivations, widths from frozen top W17/W32/W41")
    require("Using ABC area script." in canonical and "Using ABC area script." in synth,
            "expected ABC area script not confirmed")
    require("abc_area.script" in synth, "missing actual ABC area invocation")
    print("ABC_AREA_SCRIPT confirmed in canonicalization/synthesis log")
    for leaf in ("synth_netlist/1_2_yosys.v", "synth_netlist/1_synth.v", "final_native/6_final.v"):
        inspect_netlist(args.trial / leaf)
    print("SYNTHESIS AUDIT PASS")


if __name__ == "__main__":
    main()
