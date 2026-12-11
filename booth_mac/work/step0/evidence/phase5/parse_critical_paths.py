"""Read-only supplemental routed STA path reconstruction.

Usage: python parse_critical_paths.py <phase5 dir> <new output csv>
Verify both raw manifests and actual STA inputs; then extract all actual
path reports. Partition launch-clock latency, launch clock->Q, subsequent
combinational cell arcs and interconnect pin-arrival arcs using the six-digit
pin rows of full_clock_expanded report_checks. No timing estimates or synthesis.
"""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

D = Decimal
NUM = r"-?\d+\.\d+"
PIN = re.compile(
    rf"^\s*(?:(\d+)\s+({NUM})\s+)?({NUM})\s+({NUM})\s+({NUM})\s+[\^v]\s+(\S+)\s+\(([^()]+)\)\s*$"
)
MANIFEST_ROW = re.compile(r"^([0-9a-f]{64})  (.+)$")
EXPECTED_GROUPS = {
    "GLOBAL_MAX_SETUP": 5, "GLOBAL_MIN_HOLD": 5, "REG_TO_REG_MAX": 5,
    "CALC_ALL_TO_R": 5, "CALC_PP_Q_TO_R": 3, "CALC_PP_S_TO_R": 3,
    "CALC_R_FEEDBACK": 3, "DONE_ALL_TO_RESULT": 5,
    "DONE_R_TO_RESULT": 3, "DONE_OP_TO_RESULT": 3, "DONE_RESULT_FEEDBACK": 3,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(folder):
    count = 0
    for line in (folder / "evidence.sha256").read_text().splitlines():
        row = MANIFEST_ROW.fullmatch(line)
        require(row is not None, f"invalid manifest row {line}")
        expected, rel = row.groups()
        target = folder / rel
        require(target.is_file(), f"missing {target}")
        require(digest(target) == expected, f"hash mismatch {target}")
        count += 1
    print(f"MANIFEST_PASS {folder.name} {count}/{count}")
    return count


def parse_mapped_cells(path):
    text = re.sub(r"/\*.*?\*/|//[^\n]*|\(\*.*?\*\)", "", path.read_text(), flags=re.S)
    cells = {}
    for statement in text.split(";"):
        row = re.match(r"^([A-Za-z0-9_.$\\]+)\s+([^\s()]+)\s*\(", statement.strip())
        if not row:
            continue
        kind, name = row.groups()
        if kind in {"module", "input", "output", "wire", "reg", "assign", "endmodule"}:
            continue
        name = name.lstrip("\\")
        pins = set(re.findall(r"\.(\w+)\s*\(", statement))
        cells[name] = (kind, pins)
    require(bool(cells), "no mapped cells")
    return cells


def check_cell_pin(mapped, name, kind):
    inst, port = name.rsplit("/", 1)
    require(inst in mapped, f"reported cell {inst} not in final_native/6_final.v")
    observed_kind, pins = mapped[inst]
    require(kind == observed_kind and port in pins,
            f"reported pin not matching final mapped cell/ports: {name} {kind}")


def first_metric(path, metric):
    row = re.search(rf"(?m)^\s*({NUM})\s+{metric}", path)
    require(row is not None, f"metric not found {metric}")
    return D(row[1])


def extract_paths(text, mapped):
    sections = list(re.finditer(r"^===== (.*?) =====$", text, re.M))
    found = Counter()
    results = []
    for i, header in enumerate(sections):
        group = header[1].split(" (")[0]
        body = text[header.end():sections[i + 1].start() if i + 1 < len(sections) else len(text)]
        pieces = re.split(r"(?m)^Startpoint: ", body)[1:]
        if not pieces:
            continue
        require(group in EXPECTED_GROUPS, f"unclassified group {group}")
        for rank, path in enumerate(pieces, 1):
            lines = path.splitlines()
            src = lines[0].strip()
            dst = next(line[10:].strip() for line in lines if line.startswith("Endpoint: "))
            path_type = next(line[11:].strip() for line in lines if line.startswith("Path Type: "))
            arrival = first_metric(path, "data arrival time")
            required = first_metric(path, "data required time")
            slack = first_metric(path, r"slack \(")
            active = False
            comb = []
            wires = []
            clock = cq = None
            last_pin = None
            for line in lines:
                if "data arrival time" in line:
                    break
                match = PIN.fullmatch(line)
                if not match:
                    continue
                fan, cap, slew, dt, time, name, kind = match.groups()
                if re.fullmatch(re.escape(src) + r"/Q[N]?", name):
                    check_cell_pin(mapped, name, kind)
                    require(fan is not None, f"launch pin without output arc: {name}")
                    active = True
                    # Decompose arrival at the launch Q pin (clock vs CQ).
                    cq = D(dt)
                    clock = D(time) - cq
                    continue
                if active:
                    check_cell_pin(mapped, name, kind)
                    if fan is None:
                        wires.append(D(dt))
                    else:
                        comb.append((kind, D(dt)))
                    last_pin = name
            require(active and last_pin == dst + "/D", f"unclassified data launch/capture {src}->{dst}")
            logic = sum((v for _, v in comb), D(0))
            wire = sum(wires, D(0))
            # Sums from rounded report rows may differ by independent rounding.
            residual = arrival - (clock + cq + logic + wire)
            require(abs(residual) <= D("0.000100"), f"data arc sum mismatch {group} {residual}")
            diff = required-arrival if path_type == "max" else arrival-required
            require(abs(diff-slack) <= D("0.000002"), f"slack/arrival mismatch {group}")
            types = Counter(kind for kind, _ in comb)
            results.append({
                "group": group, "rank": rank, "path_type": path_type,
                "startpoint": src, "endpoint": dst,
                "arrival_ns": arrival, "required_ns": required, "slack_ns": slack,
                "launch_clock_ns": clock, "clock_to_q_ns": cq,
                "comb_logic_ns": logic, "wire_ns": wire,
                "arc_sum_residual_ns": residual,
                "comb_arc_count": len(comb), "wire_arc_count": len(wires),
                "comb_cell_types": " ".join(f"{c}:{n}" for c,n in sorted(types.items())),
            })
            found[group] += 1
    require(dict(found) == EXPECTED_GROUPS, f"missing/incorrect report paths {found}")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    trial = args.base / "s0_03_p1p45"
    sta = args.base / "s0_03_p1p45_sta_01"
    verify_manifest(trial)
    verify_manifest(sta)
    for line in (sta / "inputs_sha256.log").read_text().splitlines():
        row = MANIFEST_ROW.fullmatch(line)
        require(row is not None, f"invalid STA input row {line}")
        expected, remote = row.groups()
        name = remote.split("/")[-1]
        path = sta / name if name == "critical_paths.tcl" else trial / "final_native" / name
        require(digest(path) == expected, f"actual STA input mismatch {name}")
        print(f"ACTUAL_STA_INPUT_MATCH {name} {expected}")
    require((sta / "sta_exit.txt").read_text().splitlines() == ["openroad exit = 0", "tee exit = 0"],
            "supplemental STA did not complete cleanly")
    require((sta / "runner.exit.txt").read_text().strip() == "runner_exit=0", "runner failure")
    text = (sta / "critical_paths.log").read_text()
    require("SUPPLEMENTAL_STA_COMPLETE" in text, "script incomplete")
    mapped = parse_mapped_cells(trial / "final_native/6_final.v")
    results = extract_paths(text, mapped)
    # The exact JSON slack must agree with the six-decimal supplemental report.
    pairs = json.loads((trial / "6_report.json").read_text(), parse_float=D, object_pairs_hook=list)
    for group, key in (("GLOBAL_MAX_SETUP", "finish__timing__setup__ws"),
                       ("GLOBAL_MIN_HOLD", "finish__timing__hold__ws")):
        observed = next(p for p in results if p["group"] == group and p["rank"] == 1)["slack_ns"]
        official = [v for k, v in pairs if k == key]
        require(len(official) == 1, f"missing/duplicate official metric {key}")
        require(abs(observed - official[0]) <= D("0.0000005"), f"STA/JSON difference {key}")
        print(f"METRIC_MATCH {key} report={observed} json={official[0]}")
    print(f"ACTUAL_PATHS_VERIFIED {len(results)} across {len(EXPECTED_GROUPS)} groups; all launch/output/input/capture pins matched final netlist")
    with args.csv.open("x", newline="", encoding="utf-8") as fd:
        writer = csv.DictWriter(fd, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    print(f"CSV_WRITTEN {args.csv}")


if __name__ == "__main__":
    main()
