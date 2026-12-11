"""Read-only Step 0 structural/synthesis audit of an actual archived Phase5 trial.

Usage from project root:
  python booth_mac/work/step0/evidence/phase5/audit_synth_netlist.py <trial-dir>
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
    "rtl/adder.v": "27347f6eba9870ef660cc7d443f9c2b49bf9de2bf3a46ab08dc9ab8b24e12cdc",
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
    require(not any("*" in v for v in rtl), "unexpected * in actual frozen RTL")
    require("assign carry[0] = cin;" in rtl[0], "missing RCA carry launch")
    require("assign carry[i+1] = (a[i] & b[i]) | (p & carry[i]);" in rtl[0],
            "missing direct sequential bit-carry expression")
    require(re.search(r"adder\s*#\(\.W\(32\)\)\s*u_calc", rtl[2]), "missing 32-bit CALC RCA")
    require(re.search(r"adder\s*#\(\.W\(41\)\)\s*u_final", rtl[2]), "missing 41-bit DONE RCA")
    print("FROZEN_SOURCE direct bit-carry equations, u_calc W32, u_final W41, no multiplier operator")
    canonical = (args.trial / "stage_logs" / "1_1_yosys_canonicalize.log").read_text()
    synth = (args.trial / "stage_logs" / "1_2_yosys.log").read_text()
    user_sources = re.findall(r"Executing Verilog-2005 frontend: ([^\n]+/rtl/[^\n]+\.v)", canonical)
    require({Path(p).name for p in user_sources} == {"adder.v", "booth_enc.v", "booth_mac_seq.v"}
            and len(user_sources) == 3, f"unexpected design RTL files in Yosys log: {user_sources}")
    print("YOSYS_DESIGN_RTL " + " ".join(user_sources))
    require("Using ABC area script." in canonical and "Using ABC area script." in synth,
            "expected ABC area script not confirmed")
    require("abc_area.script" in synth, "missing actual ABC area invocation")
    print("ABC_AREA_SCRIPT confirmed in canonicalization/synthesis log")
    for leaf in ("synth_netlist/1_2_yosys.v", "synth_netlist/1_synth.v", "final_native/6_final.v"):
        inspect_netlist(args.trial / leaf)
    print("SYNTHESIS AUDIT PASS")


if __name__ == "__main__":
    main()
