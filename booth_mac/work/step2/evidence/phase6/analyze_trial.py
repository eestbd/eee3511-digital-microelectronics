#!/usr/bin/env python3
"""Audit downloaded final ORFS evidence without changing source artifacts.

Usage: python analyze_trial.py <trial-directory>
Writes one JSON document to stdout. Consult timing_status and flow_status,
not the process exit alone. Timing is valid only with final post-route
artifacts and exact whole-design JSON metrics cross-checked against the
human-readable finish report. A failed flow is not a timing-boundary proof.

Path row delays are native report-rounded values, not extracted parasitics.
The native Design area line (square micrometres) is separate from instance
area including filler/tap cells and from die/core area.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
from collections import defaultdict

NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
SECTION_RE = re.compile(
    r"(?m)^={10,}[ \t]*\n(?P<name>finish[^\n]+)\n-{10,}[ \t]*\n"
)
REQUIRED = (
    "6_final.gds", "6_finish.rpt", "6_report.json", "6_report.log",
    "make_exit.txt", "tee_exit.txt", "flow.log", "command.log",
)

def sha(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="strict")

def one_path(root: Path, name: str) -> Path | None:
    direct = root / name
    if direct.is_file():
        return direct
    matches = list(root.rglob(name))
    return matches[0] if len(matches) == 1 and matches[0].is_file() else None

def rel(path: Path | None, root: Path) -> str | None:
    return path.relative_to(root).as_posix() if path is not None else None

def exact_metric(multimap, name, issues, required=True, count=False):
    values = multimap.get(name, [])
    if not values:
        if required:
            issues.append(f"Missing exact JSON metric {name}")
        return None
    if any(not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x) for x in values):
        issues.append(f"Non-finite or non-numeric metric {name}: {values!r}")
        return None
    if any(x != values[0] for x in values[1:]):
        issues.append(f"Ambiguous duplicated critical metric {name}: {values!r}")
        return None
    val = values[0]
    if count and (val != int(val) or val < 0):
        issues.append(f"Invalid violation count {name}: {val!r}")
        return None
    return int(val) if count else val

def rounded_matches(exact, printed):
    """Half printed last-place tolerance, plus epsilon for decimal floats."""
    if exact is None or printed is None:
        return False
    m, *exp = re.split(r"[eE]", printed)
    frac = len(m.partition(".")[2]) if "." in m else 0
    scale = 10 ** ((int(exp[0]) if exp else 0) - frac)
    return abs(float(printed) - exact) <= scale / 2 + 1e-9

def extract_sections(text):
    hits = list(SECTION_RE.finditer(text))
    out = {}
    for idx, match in enumerate(hits):
        start = match.end()
        end = hits[idx + 1].start() if idx + 1 < len(hits) else len(text)
        name = match.group("name").strip()
        if name not in out:
            out[name] = []
        out[name].append({
            "text": text[start:end].strip("\n"),
            "header_line": text.count("\n", 0, match.start()) + 1,
            "last_line": text.count("\n", 0, end),
        })
    return out

def section_one(sections, name, issues, required=True):
    found = sections.get(name, [])
    if len(found) != 1:
        if required:
            issues.append(f"Expected one report section {name!r}; found {len(found)}")
        return None
    return found[0]

def numeric_line(section, pattern, label, issues):
    matches = re.findall(pattern, section["text"], re.M) if section else []
    if len(matches) != 1:
        issues.append(f"Expected one {label} report numeric line; got {len(matches)}")
        return None
    return matches[0]

def path_record(section, path_delay, issues, label):
    if not section:
        return None
    text = section["text"]
    # The report may add multiple paths in a customized finish flow. Preserve
    # each separately rather than silently substituting a later path.
    blocks = re.split(r"(?m)^(?=Startpoint:)", text)
    records = []
    for b in blocks:
        if not b.strip():
            continue
        start = re.search(r"(?m)^Startpoint:\s*(.+(?:\n[ \t]+\([^\n]+\))?)", b)
        end = re.search(r"(?m)^Endpoint:\s*(.+(?:\n[ \t]+\([^\n]+\))?)", b)
        group = re.search(r"(?m)^Path Group:\s*(.+)$", b)
        typ = re.search(r"(?m)^Path Type:\s*(\S+)", b)
        arrival = re.findall(rf"(?m)^\s*({NUMBER})\s+data arrival time\s*$", b)
        required = re.findall(rf"(?m)^\s*({NUMBER})\s+data required time\s*$", b)
        slack = re.findall(rf"(?m)^\s*({NUMBER})\s+slack\s*\((MET|VIOLATED)\)\s*$", b)
        if not all((start, end, group, typ, arrival, required, slack)) or len(slack) != 1:
            issues.append(f"{label} path parse incomplete; retain raw section text")
            records.append({"raw_text": b.strip()})
            continue
        if typ.group(1) != path_delay:
            issues.append(f"{label} path type {typ.group(1)} != {path_delay}")
        # Extract native report-rounded path detail, do not pretend that
        # rounded delay columns give exact cell/wire decomposition.
        data_rows = b.split("data arrival time", 1)[0]
        timing_pin_rows = []
        for line in data_rows.splitlines():
            m = re.search(rf"^\s*(?:{NUMBER}\s+)*({NUMBER})\s+({NUMBER})\s+([v^])\s+([^\s]+)\s+\(([^()]+)\)\s*$", line)
            if m:
                timing_pin_rows.append({
                    "description": m.group(4),
                    "cell_or_port": m.group(5),
                    "transition": m.group(3),
                    "incremental_delay_ns_rounded": float(m.group(1)),
                    "arrival_ns_rounded": float(m.group(2)),
                    "raw_line": line,
                })
        records.append({
            "startpoint": " ".join(start.group(1).split()),
            "endpoint": " ".join(end.group(1).split()),
            "path_group": group.group(1).strip(),
            "path_type": typ.group(1),
            "data_arrival_ns_rounded": float(arrival[0]),
            "data_required_ns_rounded": float(required[0]),
            "slack_ns_rounded": float(slack[0][0]),
            "slack_printed": slack[0][0],
            "slack_label": slack[0][1],
            "data_path_pin_rows_rounded": timing_pin_rows,
            "raw_text": b.strip(),
        })
    if not records:
        issues.append(f"{label} missing report path(s)")
    return {
        "report_header_line": section["header_line"],
        "report_last_line": section["last_line"],
        "paths": records,
    }

def parse_exit(path, kind, issues):
    if path is None:
        return None
    t = read(path).strip()
    pat = rf"(?:{kind}[\s_-]+exit(?:[\s_-]+code)?\s*[:=]\s*|exit\s*[:=]\s*)?(\d+)"
    m = re.fullmatch(pat, t, re.I)
    if not m:
        issues.append(f"Unparseable {kind} exit record: {t!r}")
        return None
    return int(m.group(1))

def audit_manifest(root, path, required_paths, issues):
    checks, listed = [], set()
    if path is None:
        issues.append("Missing evidence.sha256")
        return {"manifest_path": None, "count": 0, "matched": 0, "failures": []}
    for line in read(path).splitlines():
        if not line.strip():
            continue
        m = re.fullmatch(r"([0-9a-fA-F]{64}) [ *](.+)", line)
        if not m:
            checks.append({"path": line, "status": "invalid SHA manifest syntax"})
            continue
        wanted, raw_path = m.groups()
        candidate = root / raw_path
        try:
            resolved = candidate.resolve()
            resolved.relative_to(root.resolve())
        except (ValueError, OSError):
            checks.append({"path": raw_path, "status": "outside trial directory"})
            continue
        name = rel(resolved, root.resolve())
        if name in listed:
            checks.append({"path": name, "status": "duplicate manifest path"})
            continue
        listed.add(name)
        if not candidate.is_file():
            checks.append({"path": name, "status": "missing"})
            continue
        actual = sha(candidate)
        checks.append({"path": name, "status": "match" if actual.lower() == wanted.lower() else "mismatch"})
    failures = [item for item in checks if item["status"] != "match"]
    absent = sorted(name for name in required_paths if name and name not in listed)
    if not checks or failures or absent:
        issues.append(f"Manifest incomplete/invalid: checks={len(checks)}, failures={len(failures)}, absent required paths={absent!r}")
    return {
        "manifest_path": rel(path, root),
        "manifest_sha256": sha(path),
        "count": len(checks),
        "matched": sum(item["status"] == "match" for item in checks),
        "failures": failures,
        "required_files_unlisted": absent,
    }

def analyze(root: Path):
    root = root.resolve()
    issues, observations = [], []
    files = {}
    for name in REQUIRED:
        path = one_path(root, name)
        files[name] = path
        if path is None:
            issues.append(f"Missing or ambiguous artifact {name}")
        elif not path.stat().st_size:
            issues.append(f"Empty artifact {name}")
    make_exit = parse_exit(files["make_exit.txt"], "make", issues)
    tee_exit = parse_exit(files["tee_exit.txt"], "tee", issues)
    flow_status = (
        "ERROR" if make_exit is not None and make_exit != 0 else
        "COMPLETE" if make_exit == 0 and tee_exit == 0 and all(
            files[name] and files[name].stat().st_size for name in ("6_final.gds", "6_finish.rpt", "6_report.json", "6_report.log")) else
        "CHECK"
    )
    if tee_exit is not None and tee_exit != 0:
        issues.append(f"Log capture tee exit={tee_exit}")
    if make_exit is not None and make_exit != 0:
        issues.append(f"Flow make exit={make_exit} (not a final timing-boundary sample)")
    inputs = root / "inputs"
    sdc_matches = sorted(inputs.rglob("constraint.sdc")) if inputs.is_dir() else []
    sdc = sdc_matches[0] if len(sdc_matches) == 1 else None
    period_ns = None
    if sdc:
        terms = re.findall(rf"(?m)^\s*set\s+clk_period\s+({NUMBER})(?=[;\s]|$)", read(sdc))
        if len(terms) == 1 and math.isfinite(float(terms[0])) and float(terms[0]) > 0:
            period_ns = float(terms[0])
        else:
            issues.append(f"Ambiguous clk_period in archived SDC: {terms!r}")
    else:
        issues.append("No unique archived inputs/**/constraint.sdc")
    period_log = one_path(root, "period.log")
    if period_log is not None:
        terms = re.findall(rf"\bset\s+clk_period\s+({NUMBER})(?=[;\s]|$)", read(period_log))
        if len(terms) != 1 or period_ns != float(terms[0]):
            issues.append("Archived period.log and active SDC do not agree")
    integrity = audit_manifest(
        root, one_path(root, "evidence.sha256"),
        [rel(p, root) for p in files.values()] + [rel(sdc, root), rel(period_log, root)], issues)
    metric_map = defaultdict(list)
    if files["6_report.json"]:
        try:
            pairs = json.loads(read(files["6_report.json"]), object_pairs_hook=lambda pairs: pairs)
            for k, v in pairs:
                metric_map[k].append(v)
        except (json.JSONDecodeError, TypeError, ValueError, UnicodeError) as exc:
            issues.append(f"Could not parse raw 6_report.json: {exc}")
    sections = extract_sections(read(files["6_finish.rpt"])) if files["6_finish.rpt"] else {}
    timing = {}
    failure_indicators = []
    for name, kind in (("setup", "max"), ("hold", "min")):
        ws = exact_metric(metric_map, f"finish__timing__{name}__ws", issues)
        tns = exact_metric(metric_map, f"finish__timing__{name}__tns", issues)
        count = exact_metric(metric_map, f"finish__timing__drv__{name}_violation_count", issues, count=True)
        count_sec = section_one(sections, f"finish {name}_violation_count", issues)
        count_printed = numeric_line(count_sec, rf"^{name}\s+violation\s+count\s+(\d+)\s*$", f"{name} violation count", issues)
        count_report = int(count_printed) if count_printed is not None else None
        if count is not None and count_report is not None and count != count_report:
            issues.append(f"{name} violation counts disagree: JSON {count}, report {count_report}")
        path = path_record(section_one(sections, f"finish report_checks -path_delay {kind}", issues), kind, issues, f"global {name}")
        reg_path = path_record(
            section_one(sections, f"finish report_checks -path_delay {kind} reg to reg", issues, required=False),
            kind, issues, f"reg-to-reg {name}") if f"finish report_checks -path_delay {kind} reg to reg" in sections else None
        if ws is not None and path and path["paths"]:
            printed = path["paths"][0].get("slack_printed")
            if not rounded_matches(ws, printed):
                issues.append(f"{name} exact JSON worst slack {ws} and rounded global report path slack {printed} disagree")
        if (ws is not None and ws < 0) or (count is not None and count > 0) or (count_report is not None and count_report > 0):
            failure_indicators.append(name)
        if ws is not None and count is not None and ((ws < 0 and count == 0) or (ws >= 0 and count > 0)):
            issues.append(f"{name} signed worst slack/violation count inconsistent")
        if tns is not None and count is not None and ((count == 0 and tns != 0) or (count > 0 and tns >= 0)):
            issues.append(f"{name} TNS/count inconsistent")
        timing[name] = {
            "worst_slack_ns": ws,
            "wns_ns_derived_from_signed_ws": min(ws, 0) if ws is not None else None,
            "tns_ns": tns,
            "violation_count_json": count,
            "violation_count_report": count_report,
            "global_path": path,
            "reg_to_reg_path": reg_path,
        }
    for label, section_name, pattern, exact in (
        ("setup report_worst_slack", "finish report_worst_slack", rf"^worst\s+slack\s+max\s+({NUMBER})\s*$", timing["setup"]["worst_slack_ns"]),
        ("setup report_wns", "finish report_wns", rf"^wns\s+max\s+({NUMBER})\s*$", timing["setup"]["wns_ns_derived_from_signed_ws"]),
        ("setup report_tns", "finish report_tns", rf"^tns\s+max\s+({NUMBER})\s*$", timing["setup"]["tns_ns"]),
    ):
        value = numeric_line(section_one(sections, section_name, issues), pattern, label, issues)
        timing["setup"][label.replace("setup ", "") + "_ns_rounded"] = float(value) if value is not None else None
        if exact is not None and value is not None and not rounded_matches(exact, value):
            issues.append(f"{label}: printed value {value} does not match exact JSON {exact}")
    # Native log area is the official reporting definition. JSON's repeated
    # overall instance area values must never be collapsed silently.
    report_area = None
    area_literal = None
    if files["6_report.log"]:
        text = read(files["6_report.log"])
        found = re.findall(rf"(?m)^\s*Design area\s+({NUMBER})\s+u\^2[^\n]*$", text)
        if len(found) != 1:
            issues.append(f"Expected one native Design area line, got {len(found)}")
        else:
            report_area = float(found[0])
            area_literal = re.search(r"(?m)^\s*Design area[^\n]*$", text).group(0).strip()
    area = {
        "design_area_um2_native_report": report_area,
        "design_area_native_line": area_literal,
        "stdcell_area_um2_json": exact_metric(metric_map, "finish__design__instance__area__stdcell", issues, required=False),
        "tap_cell_area_um2_json": exact_metric(metric_map, "finish__design__instance__area__class:tap_cell", issues, required=False),
        "fill_cell_area_um2_json": exact_metric(metric_map, "finish__design__instance__area__class:fill_cell", issues, required=False),
        "instance_area_um2_json_all_occurrences": metric_map.get("finish__design__instance__area", []),
        "core_area_um2_json": exact_metric(metric_map, "finish__design__core__area", issues, required=False),
        "die_area_um2_json": exact_metric(metric_map, "finish__design__die__area", issues, required=False),
    }
    missing_area = area["design_area_um2_native_report"] is None
    if missing_area or area["design_area_um2_native_report"] <= 0:
        issues.append("Native final Design area missing or invalid")
    if len(area["instance_area_um2_json_all_occurrences"]) > 1:
        observations.append("Raw JSON repeats instance area; all occurrences retained separately. Baseline uses native Design area, not instance/die/core area.")
    sta_estimate = exact_metric(metric_map, "finish__timing__fmax", issues, required=False)
    critical_scalars = {}
    for name in ("critical path delay", "critical path slack", "critical path target clock latency max path", "critical path target clock latency min path", "critical path source clock latency min path"):
        s = section_one(sections, "finish " + name, issues, required=False)
        if s:
            vals = re.fullmatch(NUMBER, s["text"].strip())
            critical_scalars[name.replace(" ", "_") + "_ns_report"] = float(vals[0]) if vals else None
    if flow_status != "COMPLETE" or issues:
        status = "CHECK"
    else:
        status = "FAIL" if failure_indicators else "PASS"
    return {
        "trial": root.name,
        "directory": str(root),
        "period_ns": period_ns,
        "flow_status": flow_status,
        "make_exit": make_exit,
        "tee_exit": tee_exit,
        "timing_status": status,
        "timing_fail_indicators": sorted(set(failure_indicators)),
        "setup": timing["setup"],
        "hold": timing["hold"],
        "area": area,
        "critical_path_report_scalars": critical_scalars,
        "sta_estimate_fmax_hz_not_sweep_result": sta_estimate,
        "evidence": {k: rel(v, root) for k, v in files.items()},
        "sdc": rel(sdc, root),
        "integrity": integrity,
        "issues": issues,
        "notes": observations + [
            "PASS/FAIL uses signed precise whole-design final timing; not reg-to-reg-only values or STA period_min.",
            "CHECK is not evidence of timing-boundary FAIL.",
            "Native path pin delays are rounded report increments; exact logic/wire delay or near-critical paths require actual additional path reports.",
        ],
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("trial", type=Path, help="Downloaded raw trial archive")
    args = p.parse_args()
    try:
        result = analyze(args.trial)
    except (OSError, UnicodeError, ValueError, OverflowError) as ex:
        result = {"trial": str(args.trial), "flow_status": "CHECK", "timing_status": "CHECK", "issues": [f"Audit error: {ex}"]}
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    # Classifications (including CHECK/FAIL) are values in the output, not a
    # shell error; consumers must verify status explicitly.

if __name__ == "__main__":
    main()
