"""Read-only Step 2 structural/synthesis audit of an actual archived Phase6 trial.

Usage from project root:
  python booth_mac/work/step2/evidence/phase6/audit_synth_step2.py <trial-dir>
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
PARENT = WORK.parent / "step1/evidence/phase6/s1_07_p0p75"
PARENT_SEAL = "d03cf0e80762d03743bc52c653e6c4e2947ec4155b4690d3ae3c2d11e5f7b64c"
PARENT_SDC = "2507d38cd38b0b5e7e5b1d8a9acc4f0aba30b8ca92836e5bbb8c30d309f6e904"
APPROVED_ADDER = "7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465"

PARENT_FROZEN = {
    "rtl/adder.v": "95a1ef49aa92716cf5172b91785fe7cdc93459a1a1ee11094e26be438d11ec85",
    "rtl/booth_enc.v": "eaf9cd550dd97b586b98c272727eebf552751dd5da07098ed2a9c2eeb77b72a1",
    "rtl/booth_mac_seq.v": "ed3fe28a2e7e782b15a200d1b5f62520ef7b3b54eed590b3c6b424da3d04d83e",
    "tb/tb_booth_mac.v": "231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a",
    "orfs/seq/config.mk": "54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98",
}
EXPECTED_STEMS = {"q": 16, "q_prev": 1, "S": 32, "R": 32, "op_r": 2, "Result": 40, "cnt": 3, "state": 2, "out_valid": 1}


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
        stem = re.fullmatch(r"(q_prev|q|S|R|op_r|Result|cnt|state|out_valid)(\[\d+\])?\$_\w+_$", name)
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
    require(len(registers) == sum(EXPECTED_STEMS.values()) == 129, f"{path}: unexpected total FF count")
    print(f"{path.name}: instances={sum(typed.values())} unique_cell_types={len(typed)}"
          f" register_stems={dict(stems)}; no multiplier-like token/type, exactly one flat top module")
    print("  CELL_TYPES " + " ".join(f"{k}={v}" for k, v in sorted(typed.items())))
    return typed


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def frozen_manifest():
    # Read the actual candidate freeze, require the approved adder version and
    # verify exact immutable Step1 parent snapshots independently.
    expected = dict(PARENT_FROZEN)
    expected["rtl/adder.v"] = APPROVED_ADDER
    lines = (EV/"expected_step2_inputs.sha256").read_text(encoding="utf-8-sig").splitlines()
    actual = {}
    for line in lines:
        match = re.fullmatch(r"([0-9a-fA-F]{64})  (.+)", line)
        require(match is not None, f"Malformed candidate manifest line: {line}")
        h, name = match.groups()
        require(name in expected and name not in actual, f"Unexpected/duplicate manifest entry: {name}")
        actual[name] = h.lower()
    require(actual == expected, "Candidate freeze does not identify the approved adder and exact unchanged parent files")
    require(digest(PARENT/"evidence.sha256") == PARENT_SEAL, "Selected Step1 archive seal changed")
    require(digest(PARENT/"inputs/orfs/seq/constraint.sdc") == PARENT_SDC, "Selected Step1 SDC changed")
    for name, h in PARENT_FROZEN.items():
        require(digest(PARENT/"inputs"/name) == h, f"Selected Step1 parent input changed: {name}")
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
        if rel != "rtl/adder.v":
            require(row.read_bytes() == (PARENT/"inputs"/rel).read_bytes(), f"Unexpected parent source difference: {rel}")
        print(f"FROZEN_INPUT_MATCH {rel} {actual}")
    rtl = [strip_annotations((source_root / rel).read_text()) for rel in frozen if rel.startswith("rtl/")]
    require(not any("*" in v for v in rtl[1:]), "unexpected * in frozen other RTL")
    cla = rtl[0]
    flat = compact(cla)
    parent_flat = compact((PARENT/"inputs/rtl/adder.v").read_text())
    # The entire block body (incl. every partial-width branch and every
    # intra-group carry equation) must be byte-identical after whitespace and
    # comments are removed, except replacing the old group carry by P/G exports.
    # The generated block begins `for(k=`, not the old carry network.
    group_re = r"(genvark;generatefor\(k=.*?endendgenerate)"
    old = re.search(group_re, parent_flat).group(1)
    new = re.search(group_re, flat).group(1)
    old_chain = "assignblock_carry[k+1]=group_g|(group_p&block_carry[k]);"
    new_exports = "assignup_p[k]=group_p;assignup_g[k]=group_g;"
    require(old.count(old_chain) == 1 and new == old.replace(old_chain, new_exports),
            "Local 4-bit and partial-width CLA equations differ from Step1 beyond P/G export")
    require(old_chain not in flat, "Sequential interblock carry still present")
    require(flat.startswith(parent_flat.split("localparamBLOCKS=")[0]), "Adder interface changed")
    require(flat.endswith("assigncout=block_carry[BLOCKS];endmodule"), "Adder cout interface changed")
    # The approved prefix body consists only of constant elaboration logic,
    # group P/G reduction and distribution. Check every branch/equation.
    for snippet in (
        "functionintegerceil_log2;inputintegern;integerremainder;beginremainder=n-1;ceil_log2=0;while(remainder>0)beginremainder=remainder>>1;ceil_log2=ceil_log2+1;endendendfunction",
        "localparamBLOCKS=(W+3)/4;",
        "localparamUP_LEVELS=ceil_log2(BLOCKS);",
        "localparamDOWN_LEVELS=(UP_LEVELS>0)?UP_LEVELS-1:0;",
        "wire[BLOCKS:0]block_carry;",
        "wire[(UP_LEVELS+1)*BLOCKS-1:0]up_p,up_g;",
        "wire[(DOWN_LEVELS+1)*BLOCKS-1:0]down_p,down_g;",
        "assignblock_carry[0]=cin;",
        "for(u=0;u<UP_LEVELS;u=u+1)begin:g_uplocalparamDIST=1<<u;",
        "for(ui=0;ui<BLOCKS;ui=ui+1)begin:g_nodeif((ui>=DIST)&&((ui+1)%(2*DIST)==0))begin:g_merge",
        "assignup_g[(u+1)*BLOCKS+ui]=up_g[u*BLOCKS+ui]|(up_p[u*BLOCKS+ui]&up_g[u*BLOCKS+ui-DIST]);",
        "assignup_p[(u+1)*BLOCKS+ui]=up_p[u*BLOCKS+ui]&up_p[u*BLOCKS+ui-DIST];",
        "endelsebegin:g_copyassignup_g[(u+1)*BLOCKS+ui]=up_g[u*BLOCKS+ui];assignup_p[(u+1)*BLOCKS+ui]=up_p[u*BLOCKS+ui];",
        "assigndown_p[0+:BLOCKS]=up_p[UP_LEVELS*BLOCKS+:BLOCKS];",
        "assigndown_g[0+:BLOCKS]=up_g[UP_LEVELS*BLOCKS+:BLOCKS];",
        "for(d=0;d<DOWN_LEVELS;d=d+1)begin:g_downlocalparamDIST=1<<(DOWN_LEVELS-d-1);",
        "for(di=0;di<BLOCKS;di=di+1)begin:g_nodeif((di>=3*DIST-1)&&((di+1)%(2*DIST)==DIST))begin:g_merge",
        "assigndown_g[(d+1)*BLOCKS+di]=down_g[d*BLOCKS+di]|(down_p[d*BLOCKS+di]&down_g[d*BLOCKS+di-DIST]);",
        "assigndown_p[(d+1)*BLOCKS+di]=down_p[d*BLOCKS+di]&down_p[d*BLOCKS+di-DIST];",
        "endelsebegin:g_copyassigndown_g[(d+1)*BLOCKS+di]=down_g[d*BLOCKS+di];assigndown_p[(d+1)*BLOCKS+di]=down_p[d*BLOCKS+di];",
        "for(i=0;i<BLOCKS;i=i+1)begin:g_prefix_carryassignblock_carry[i+1]=down_g[DOWN_LEVELS*BLOCKS+i]|(down_p[DOWN_LEVELS*BLOCKS+i]&cin);",
    ):
        require(flat.count(snippet) == 1, f"Missing/duplicate group-level Brent-Kung equation: {snippet}")
    require(not re.search(r"\b(always|reg|initial)\b", cla), "Unexpected adder state")
    # Only compile-time index/width operators are permitted. Check every
    # multiply site, not just selected examples. Arithmetic inside the frozen
    # constant function is also elaboration-time.
    residual = flat
    for expression in ("4*k", "(UP_LEVELS+1)*BLOCKS", "(DOWN_LEVELS+1)*BLOCKS", "(u+1)*BLOCKS", "u*BLOCKS",
                       "UP_LEVELS*BLOCKS", "(d+1)*BLOCKS", "d*BLOCKS", "DOWN_LEVELS*BLOCKS", "2*DIST", "3*DIST"):
        residual = residual.replace(expression, "CONST")
    require("*" not in residual, "Unexpected multiplication outside compile-time index/width expressions")
    require(re.search(r"adder\s*#\(\.W\(32\)\)\s*u_calc", rtl[2]), "missing 32-bit CALC adder")
    require(re.search(r"adder\s*#\(\.W\(41\)\)\s*u_final", rtl[2]), "missing 41-bit DONE adder")
    print("SOURCE: entire local 1/2/3/4-bit CLA body preserved; only interblock P/G prefix network changed")
    print("  Prefix: truncated Brent-Kung up+down, every final carry from inclusive group prefix & cin")
    print("  W32: 8 full groups; W41: 10 full groups + 1-bit group; every * is compile-time index/width only")
    print("  Top frozen u_calc W32, u_final W41; Booth encoder/top RTL/TB/config unchanged.")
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
    require((args.trial/"expected_step2_inputs.sha256").read_bytes() == (EV/"expected_step2_inputs.sha256").read_bytes(),
            "Actual archived candidate manifest does not match local freeze")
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
