"""Read-only Step 1 structural/synthesis audit of an actual archived Phase6 trial.

Usage from project root:
  python booth_mac/work/step1/evidence/phase6/audit_synth_step1.py <trial-dir>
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

FROZEN = {
    "rtl/adder.v": "95a1ef49aa92716cf5172b91785fe7cdc93459a1a1ee11094e26be438d11ec85",
    "rtl/booth_enc.v": "eaf9cd550dd97b586b98c272727eebf552751dd5da07098ed2a9c2eeb77b72a1",
    "rtl/booth_mac_seq.v": "ed3fe28a2e7e782b15a200d1b5f62520ef7b3b54eed590b3c6b424da3d04d83e",
    "tb/tb_booth_mac.v": "231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a",
    "orfs/seq/config.mk": "54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98",
}
EXPECTED_STEMS = {"q": 16, "q_prev": 1, "S": 32, "R": 32, "op_r": 2, "Result": 40}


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
        stem = re.fullmatch(r"(q_prev|q|S|R|op_r|Result)(\[\d+\])?\$_\w+_$", name)
        if stem:
            require(kind.startswith("DFF"), f"{path}: matching register is {kind}, not DFF")
            stems[stem[1]] += 1
    require(sum(typed.values()) > 0, "empty netlist")
    require(dict(stems) == EXPECTED_STEMS, f"{path}: unexpected register identity/counts {dict(stems)}")
    print(f"{path.name}: instances={sum(typed.values())} unique_cell_types={len(typed)}"
          f" register_stems={dict(stems)}; no multiplier-like token/type, exactly one flat top module")
    print("  CELL_TYPES " + " ".join(f"{k}={v}" for k, v in sorted(typed.items())))
    return typed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial", type=Path)
    args = parser.parse_args()
    print(f"ACTUAL ARCHIVED TRIAL {args.trial}")
    for rel, expected in FROZEN.items():
        row = args.trial / "inputs" / rel
        actual = sha256(row.read_bytes()).hexdigest()
        require(actual == expected, f"frozen input hash mismatch: {row}")
        print(f"FROZEN_INPUT_MATCH {rel} {actual}")
    rtl = [strip_annotations((args.trial / "inputs" / rel).read_text())
           for rel in FROZEN if rel.startswith("rtl/")]
    # Frozen source identity already proves everything except the approved
    # common adder is unchanged. Explicit source checks make structure clear:
    # only a genvar/localparam AST expression contains multiplication.
    require(not any("*" in v for v in rtl[1:]), "unexpected * in frozen other RTL")
    cla = rtl[0]
    require(cla.count("*") == 1 and re.search(
        r"localparam\s+LOW\s*=\s*4\s*\*\s*k\s*;", cla),
        "unexpected multiplication outside exact compile-time index localparam")
    flat = re.sub(r"\s+", "", cla)
    for snippet in (
        "localparamBLOCKS=(W+3)/4;",
        "localparamLOW=4*k;",
        "localparamBW=((W-LOW)>=4)?4:(W-LOW);",
        "assignp=a[LOW+:BW]^b[LOW+:BW];",
        "assigng=a[LOW+:BW]&b[LOW+:BW];",
        "assigngroup_p=&p;",
        "assigngroup_g=g[3]|(p[3]&g[2])|(p[3]&p[2]&g[1])|(p[3]&p[2]&p[1]&g[0]);",
        "assigngroup_g=g[2]|(p[2]&g[1])|(p[2]&p[1]&g[0]);",
        "assigngroup_g=g[1]|(p[1]&g[0]);",
        "assigngroup_g=g[0];",
        "assignblock_carry[0]=cin;",
        "assignc[0]=block_carry[k];",
        "assignc[1]=g[0]|(p[0]&block_carry[k]);",
        "assignc[2]=g[1]|(p[1]&g[0])|(p[1]&p[0]&block_carry[k]);",
        "assignc[3]=g[2]|(p[2]&g[1])|(p[2]&p[1]&g[0])|(p[2]&p[1]&p[0]&block_carry[k]);",
        "assigns[LOW+:BW]=p^c;",
        "assignblock_carry[k+1]=group_g|(group_p&block_carry[k]);",
        "assigncout=block_carry[BLOCKS];",
    ):
        require(snippet in flat, f"missing frozen explicit block-CLA equation: {snippet}")
    require(not re.search(r"\b(always|reg)\b", cla), "unexpected adder state")
    require(re.search(r"adder\s*#\(\.W\(32\)\)\s*u_calc", rtl[2]), "missing 32-bit CALC CLA")
    require(re.search(r"adder\s*#\(\.W\(41\)\)\s*u_final", rtl[2]), "missing 41-bit DONE CLA")
    print("FROZEN_SOURCE explicit local 1/2/3/4-bit P/G/carry lookahead; interblock G|P&C only")
    print("  W32: 8 full groups; W41: 10 full groups + 1-bit group; * compile-time LOW=4*k only")
    print("  Top frozen u_calc W32, u_final W41; Booth encoder/top RTL/TB unchanged")
    canonical = (args.trial / "stage_logs" / "1_1_yosys_canonicalize.log").read_text()
    synth = (args.trial / "stage_logs" / "1_2_yosys.log").read_text()
    user_sources = re.findall(r"Executing Verilog-2005 frontend: ([^\n]+/rtl/[^\n]+\.v)", canonical)
    require({Path(p).name for p in user_sources} == {"adder.v", "booth_enc.v", "booth_mac_seq.v"}
            and len(user_sources) == 3, f"unexpected design RTL files in Yosys log: {user_sources}")
    # Quiet Yosys hierarchy output omits numeric parameter values, but the
    # unchanged top has exactly the two above instantiated widths and the
    # actual hierarchy log derives the adder AST twice.
    derive = re.findall(r"Executing AST frontend in derive mode using pre-parsed AST for module .?.*?adder'\.", canonical)
    require(len(derive) == 2, f"expected two actual adder hierarchy derivations, got {len(derive)}")
    print("YOSYS_DESIGN_RTL " + " ".join(user_sources))
    print("YOSYS_HIERARCHY two actual adder AST derivations, widths from frozen top W32/W41")
    require("Using ABC area script." in canonical and "Using ABC area script." in synth,
            "expected ABC area script not confirmed")
    require("abc_area.script" in synth, "missing actual ABC area invocation")
    print("ABC_AREA_SCRIPT confirmed in canonicalization/synthesis log")
    for leaf in ("synth_netlist/1_2_yosys.v", "synth_netlist/1_synth.v", "final_native/6_final.v"):
        inspect_netlist(args.trial / leaf)
    print("SYNTHESIS AUDIT PASS")


if __name__ == "__main__":
    main()
