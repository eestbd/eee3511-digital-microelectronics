"""Read-only Step 3 supplemental routed STA path reconstruction.

Usage:
    python parse_critical_paths_step3.py <trial-dir> <sta-dir> <new-csv>
The two input directories must be raw, hashed trial/STA archives from the same
variant. The parser cross-checks the official exact JSON slack against the
six-decimal extracted report; it does not run STA or infer performance.
Register-to-register data paths use the same partition as Step 0. Input/output
port paths get a separate classification and, only when actual pin rows permit,
a data-path split with a separate input-port arrival anchor (not clock-to-Q).
Unsupported path splits are left blank rather than invented.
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
NUM = r"[-+]?\d+\.\d+"
PIN = re.compile(
    rf"^\s*(?:(\d+)\s+({NUM})\s+)?({NUM})\s+({NUM})\s+({NUM})\s+[\^v]\s+(\S+)\s+\(([^()]+)\)\s*$"
)
MANIFEST_ROW = re.compile(r"^([0-9a-f]{64})  (.+)$")
REQUESTED_GROUPS = {
    "GLOBAL_MAX_SETUP":5,"GLOBAL_MIN_HOLD":5,"REG_TO_REG_MAX":5,
    "CALC_ALL_TO_R":5,"CALC_PP_Q_TO_R":3,"CALC_PP_S_TO_R":3,"CALC_R_FEEDBACK":3,
    "E0_INPUT_TO_R":5,"E0_INPUT_TO_CAPTURE":5,
    "E8_ALL_TO_FINAL_SUM":5,"E8_R_TO_FINAL_SUM":3,"E8_OP_TO_FINAL_SUM":3,"E8_RESULT_FEEDBACK":3,
    "E9_ALL_TO_RESULT":5,"E9_FINAL_SUM_TO_RESULT":3,"E9_R_TO_RESULT":3,"E9_OP_TO_RESULT":3,"E9_RESULT_FEEDBACK":3,
}



def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(folder):
    seen = set()
    for line in (folder / "evidence.sha256").read_text(encoding="utf-8").splitlines():
        row = MANIFEST_ROW.fullmatch(line)
        require(row is not None, f"invalid manifest row {line}")
        expected, rel = row.groups()
        target = folder / rel
        require(target.is_file(), f"missing {target}")
        require(target.resolve() not in seen, f"duplicate manifest path {target}")
        require(digest(target) == expected, f"hash mismatch {target}")
        seen.add(target.resolve())
    require(seen, f"empty manifest {folder}")
    print(f"MANIFEST_PASS {folder.name} {len(seen)}/{len(seen)}")
    return len(seen)


def parse_mapped_cells_and_ports(path):
    text = re.sub(r"/\*.*?\*/|//[^\n]*|\(\*.*?\*\)", "",
                  path.read_text(encoding="utf-8"), flags=re.S)
    cells = {}
    ports = {}
    for statement in text.split(";"):
        # ORFS final netlist is flat, with each top port declared independently.
        port_row = re.fullmatch(
            r"(input|output)\s+(?:wire\s+)?(?:signed\s+)?(?:\[(\d+):(\d+)\]\s+)?(\S+)",
            statement.strip())
        if port_row:
            direction, left, right, port = port_row.groups()
            port = port.lstrip("\\")
            if left is None:
                ports[port] = direction
            else:
                hi, lo = sorted((int(left), int(right)), reverse=True)
                for bit in range(lo, hi + 1):
                    ports[f"{port}[{bit}]"] = direction
            continue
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
    require(bool(ports), "no mapped top ports")
    return cells, ports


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


def endpoint_name(label):
    # OpenSTA may print the port/FF description on the same line or separately.
    return label.strip().split(" (", 1)[0].lstrip("\\")


def path_classification(src, dst, mapped, ports):
    source = "REG" if src in mapped and mapped[src][0].startswith("DFF") else (
        "IN" if ports.get(src) == "input" else "OTHER")
    target = "REG" if dst in mapped and mapped[dst][0].startswith("DFF") else (
        "OUT" if ports.get(dst) == "output" else "OTHER")
    return source, target


def empty_split(reason):
    return {
        "logic_split_status": reason,
        "launch_clock_ns": None, "clock_to_q_ns": None,
        "input_port_arrival_ns": None,
        "data_path_anchor_ns": None,
        "comb_logic_ns": None, "wire_ns": None,
        "arc_sum_residual_ns": None,
        "comb_arc_count": None, "wire_arc_count": None,
        "comb_cell_types": "",
    }


def split_data_path(lines, src, dst, source, target, arrival, mapped, ports):
    if source not in {"REG", "IN"} or target not in {"REG", "OUT"}:
        return empty_split("UNSUPPORTED_ENDPOINT_CLASS")
    # Only the data arrival block BEFORE the first 'data arrival time' belongs
    # to the data path. The capture clock and required-time block is excluded.
    active = False
    comb, wires = [], []
    clock = cq = input_anchor = anchor = None
    last_pin = None
    for line in lines:
        if "data arrival time" in line:
            break
        match = PIN.fullmatch(line)
        if not match:
            continue
        fan, cap, slew, dt, time, name, kind = match.groups()
        name = name.lstrip("\\")
        if not active:
            if source == "REG" and re.fullmatch(re.escape(src) + r"/Q[N]?", name):
                check_cell_pin(mapped, name, kind)
                require(fan is not None, f"launch pin without output arc: {name}")
                active = True
                cq = D(dt)
                clock = D(time) - cq
                anchor = D(time)
                last_pin = name
            elif source == "IN" and name == src and kind == "in":
                require(ports.get(name) == "input", f"invalid input anchor {name}")
                active = True
                input_anchor = D(time)
                anchor = input_anchor
                last_pin = name
            continue
        if name == dst and target == "OUT" and kind == "out":
            require(ports.get(name) == "output", f"invalid output terminal {name}")
            wires.append(D(dt))
            last_pin = name
            continue
        # A data path after Q/input may contain an ordinary cell pin or the
        # destination output port above. A mismatch must not yield a false
        # split. Unknown boundaries on a genuine port path are handled below.
        if "/" not in name:
            if source == "IN" or target == "OUT":
                return empty_split(f"PORT_PATH_SPLIT_UNAVAILABLE unexpected row {name}")
            raise ValueError(f"non-cell row after register launch: {name}")
        check_cell_pin(mapped, name, kind)
        if fan is None:
            wires.append(D(dt))
        else:
            comb.append((kind, D(dt)))
        last_pin = name

    expected_last = dst + "/D" if target == "REG" else dst
    if not active or last_pin != expected_last:
        message = f"unclassified data launch/capture {src}->{dst} last={last_pin}"
        if source == "IN" or target == "OUT":
            return empty_split("PORT_PATH_SPLIT_UNAVAILABLE " + message)
        raise ValueError(message)

    logic = sum((v for _, v in comb), D(0))
    wire = sum(wires, D(0))
    residual = arrival - (anchor + logic + wire)
    # Six-decimal row increments round independently.
    if abs(residual) > D("0.000100"):
        message = f"data arc sum mismatch {src}->{dst}: {residual}"
        if source == "IN" or target == "OUT":
            return empty_split("PORT_PATH_SPLIT_UNAVAILABLE " + message)
        raise ValueError(message)
    types = Counter(kind for kind, _ in comb)
    return {
        "logic_split_status": "VERIFIED_REG_TO_REG" if source == "REG" and target == "REG"
                              else "VERIFIED_PORT_PATH_SEPARATE_ANCHOR",
        "launch_clock_ns": clock, "clock_to_q_ns": cq,
        "input_port_arrival_ns": input_anchor,
        "data_path_anchor_ns": anchor,
        "comb_logic_ns": logic, "wire_ns": wire,
        "arc_sum_residual_ns": residual,
        "comb_arc_count": len(comb), "wire_arc_count": len(wires),
        "comb_cell_types": " ".join(f"{c}:{n}" for c, n in sorted(types.items())),
    }


# Verify group membership against the actual mapped register stems and top
# ports; a numerical path in a mislabeled report group is not admitted.
GROUP_FAMILIES = {
    "CALC_ALL_TO_R": ({"q","q_prev","S","R"},{"R"}),
    "CALC_PP_Q_TO_R": ({"q","q_prev"},{"R"}),
    "CALC_PP_S_TO_R": ({"S"},{"R"}),
    "CALC_R_FEEDBACK": ({"R"},{"R"}),
    "E0_INPUT_TO_R": (None,{"R"}),
    "E0_INPUT_TO_CAPTURE": (None,{"R","S","q","q_prev","op_r"}),
    "E8_ALL_TO_FINAL_SUM": ({"Result","R","op_r"},{"final_sum_r"}),
    "E8_R_TO_FINAL_SUM": ({"R"},{"final_sum_r"}),
    "E8_OP_TO_FINAL_SUM": ({"op_r"},{"final_sum_r"}),
    "E8_RESULT_FEEDBACK": ({"Result"},{"final_sum_r"}),
    "E9_ALL_TO_RESULT": ({"Result","R","op_r","final_sum_r"},{"Result"}),
    "E9_FINAL_SUM_TO_RESULT": ({"final_sum_r"},{"Result"}),
    "E9_R_TO_RESULT": ({"R"},{"Result"}),
    "E9_OP_TO_RESULT": ({"op_r"},{"Result"}),
    "E9_RESULT_FEEDBACK": ({"Result"},{"Result"}),
}
def stem(name):
    return name.split("$",1)[0].split("[",1)[0].lstrip("\\")
def require_membership(group,src,dst,source,target,path_type):
    require(path_type == ("min" if group=="GLOBAL_MIN_HOLD" else "max"), f"Wrong path delay type for {group}")
    if group=="REG_TO_REG_MAX":
        require((source,target)==("REG","REG"), f"Not reg-reg {src}->{dst}")
    if group not in GROUP_FAMILIES:
        return
    starts,ends=GROUP_FAMILIES[group]
    allowed_in=starts is None
    require((source,target)==("IN" if allowed_in else "REG","REG"), f"Wrong path class in {group}: {source}->{target}")
    require(stem(dst) in ends, f"Wrong target stem in {group}: {dst}")
    if allowed_in:
        require(stem(src) in {"A","B","op","in_valid"}, f"Wrong E0 source port: {src}")
    else:
        require(stem(src) in starts, f"Wrong launch stem in {group}: {src}")


def extract_paths(text, mapped, ports):
    sections = list(re.finditer(r"^===== (.*?) =====$", text, re.M))
    found = {}
    results = []
    for i, header in enumerate(sections):
        group = header[1].split(" (")[0]
        body = text[header.end():sections[i + 1].start() if i + 1 < len(sections) else len(text)]
        pieces = re.split(r"(?m)^Startpoint: ", body)[1:]
        if group not in REQUESTED_GROUPS:
            require(not pieces, f"unclassified path report group {group}")
            continue
        require(group not in found, f"duplicate report group {group}")
        found[group] = len(pieces)
        require(len(pieces)<=REQUESTED_GROUPS[group], f"Too many paths in requested group {group}")
        if not pieces:
            require(re.search(r"(?i)\bno\s+paths?\s+found\b", body),
                    f"empty report group without explicit no-path result {group}")
            print(f"PATH_GROUP_EMPTY {group}: actual STA reports no paths")
            continue
        prev_slack = None
        for rank, path in enumerate(pieces, 1):
            lines = path.splitlines()
            src = endpoint_name(lines[0])
            dst = endpoint_name(next(line[10:].strip() for line in lines if line.startswith("Endpoint: ")))
            path_type = next(line[11:].strip() for line in lines if line.startswith("Path Type: "))
            require(path_type in {"max", "min"}, f"unsupported path type {path_type}")
            arrival = first_metric(path, "data arrival time")
            required = first_metric(path, "data required time")
            slack = first_metric(path, r"slack \(")
            require(prev_slack is None or slack >= prev_slack,
                    f"report group not sorted by slack {group}")
            prev_slack = slack
            diff = required - arrival if path_type == "max" else arrival - required
            require(abs(diff - slack) <= D("0.000002"), f"slack/arrival mismatch {group}")
            source, target = path_classification(src, dst, mapped, ports)
            require_membership(group,src,dst,source,target,path_type)
            split = split_data_path(lines, src, dst, source, target, arrival, mapped, ports)
            result = {
                "group": group, "rank": rank, "path_type": path_type,
                "startpoint": src, "endpoint": dst,
                "path_class": f"{source}_TO_{target}",
                "arrival_ns": arrival, "required_ns": required, "slack_ns": slack,
                **split,
            }
            results.append(result)
        print(f"PATH_GROUP_COUNT {group} observed={len(pieces)} request={REQUESTED_GROUPS[group]}")
    require(set(found) == set(REQUESTED_GROUPS), f"missing report groups: {set(REQUESTED_GROUPS) - set(found)}")
    require(found["GLOBAL_MAX_SETUP"] > 0 and found["GLOBAL_MIN_HOLD"] > 0, "missing global timing paths")
    return results, found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial", type=Path)
    parser.add_argument("sta", type=Path)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    trial, sta = args.trial, args.sta
    verify_manifest(trial)
    verify_manifest(sta)
    native_names = {"6_final.odb", "6_final.sdc", "6_final.spef"}
    sta_inputs = set()
    for line in (sta / "inputs_sha256.log").read_text(encoding="utf-8").splitlines():
        row = MANIFEST_ROW.fullmatch(line)
        require(row is not None, f"invalid STA input row {line}")
        expected, remote = row.groups()
        name = remote.split("/")[-1]
        path = trial / "final_native" / name if name in native_names else sta / name
        require(name not in sta_inputs, f"duplicate STA input {name}")
        require(path.is_file() and digest(path) == expected, f"actual STA input mismatch {name}")
        sta_inputs.add(name)
        print(f"ACTUAL_STA_INPUT_MATCH {name} {expected}")
    require(native_names <= sta_inputs and any(p.endswith(".tcl") for p in sta_inputs),
            "missing native STA input or script hash")
    require((sta / "sta_exit.txt").read_text().splitlines() == ["openroad exit = 0", "tee exit = 0"],
            "supplemental STA did not complete cleanly")
    require((sta / "runner.exit.txt").read_text().strip() == "runner_exit=0", "runner failure")
    text = (sta / "critical_paths.log").read_text(encoding="utf-8")
    require("SUPPLEMENTAL_STA_COMPLETE" in text, "script incomplete")
    require(f"VARIANT={trial.name}" in text, "STA variant header does not match trial directory")
    mapped, ports = parse_mapped_cells_and_ports(trial / "final_native/6_final.v")
    results, found = extract_paths(text, mapped, ports)
    pairs = json.loads((trial / "6_report.json").read_text(), parse_float=D, object_pairs_hook=list)
    for group, key in (("GLOBAL_MAX_SETUP", "finish__timing__setup__ws"),
                       ("GLOBAL_MIN_HOLD", "finish__timing__hold__ws")):
        observed = next(p for p in results if p["group"] == group and p["rank"] == 1)["slack_ns"]
        official = [v for k, v in pairs if k == key]
        require(len(official) == 1, f"missing/duplicate official metric {key}")
        require(abs(observed - official[0]) <= D("0.0000005"), f"STA/JSON difference {key}: {observed} vs {official[0]}")
        print(f"METRIC_MATCH {key} report={observed} json={official[0]}")
    counts = Counter(p["logic_split_status"].split(" ")[0] for p in results)
    print(f"ACTUAL_PATHS_VERIFIED {len(results)} across {len(found)} report groups; split classifications={dict(counts)}")
    for p in results:
        if p["group"] in {"GLOBAL_MAX_SETUP", "GLOBAL_MIN_HOLD", "CALC_ALL_TO_R", "E0_INPUT_TO_R", "E0_INPUT_TO_CAPTURE", "E8_ALL_TO_FINAL_SUM", "E9_ALL_TO_RESULT"} and p["rank"] == 1:
            print("WORST_PATH", p["group"], p["startpoint"], "->", p["endpoint"],
                  "slack=", p["slack_ns"], "class=", p["path_class"],
                  "split=", p["logic_split_status"], "logic=", p["comb_logic_ns"], "wire=", p["wire_ns"])
    with args.csv.open("x", newline="", encoding="utf-8") as fd:
        writer = csv.DictWriter(fd, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    print(f"CSV_WRITTEN {args.csv}")


if __name__ == "__main__":
    main()

