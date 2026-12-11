"""Read-only hold timing and repair audit of archived complete ORFS trials.

Usage: python audit_hold_stages.py <trial-dir> [<trial-dir> ...]
Printed values are raw JSON values (Decimal for JSON floats), not inferred
values. Duplicate keys are kept in source order; conflicting duplicates
are marked unknown for summaries rather than silently picking one.
No file is changed. Generic timing repair action/buffer lines are NOT
automatically attributed to hold repair; explicit hold log messages only.
"""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re


class ObjectPairs(list):
    """Distinguish JSON object pairs from arrays and retain duplicate keys."""


SUFFIX_FIELDS = {
    "hold_ws": "__timing__hold__ws",
    "hold_tns": "__timing__hold__tns",
    "hold_count": "__timing__drv__hold_violation_count",
}
LOG_EXPLICIT = re.compile(
    r"(?i)\bhold\b|\brepair_timing\b|repair setup and hold violations"
)
LOG_GENERIC_REPAIR = re.compile(
    r"\b(?:Inserted \d+ buffers?|Resized \d+ instances?|Swapped pins|Cloned \d+ instances?)\b"
)


def show(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return str(value).lower()
    return str(value)


def flatten_object(pairs, prefix=""):
    if not isinstance(pairs, ObjectPairs):
        return
    for key, value in pairs:
        fullkey = f"{prefix}/{key}" if prefix else key
        if isinstance(value, ObjectPairs):
            yield from flatten_object(value, fullkey)
        else:
            yield fullkey, value


def get_stage_fields(path):
    pairs = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=ObjectPairs,
                       parse_float=Decimal)
    if not isinstance(pairs, ObjectPairs):
        raise ValueError(f"Expected JSON object: {path}")
    values = {field: [] for field in SUFFIX_FIELDS}
    for key, value in flatten_object(pairs):
        for field, suffix in SUFFIX_FIELDS.items():
            if key.endswith(suffix):
                values[field].append((key, value))
    return values


def consensus(entries):
    if not entries:
        return "NOT_REPORTED", None
    raw = [value for _, value in entries]
    if any(isinstance(x, bool) or not isinstance(x, (Decimal, int)) for x in raw):
        return "MISSING_OR_INVALID_VALUE", None
    if len(set(raw)) > 1:
        return "CONFLICTING_REPORTED_VALUES", None
    return show(raw[0]), raw[0]


def summary_metric(filename, field, entries):
    summary, value = consensus(entries)
    print(f"  {field}={summary}")
    for idx, (key, raw) in enumerate(entries, start=1):
        print(f"    RAW[{idx}] {key} = {show(raw)}")
    if len(entries) > 1:
        print(f"    MULTIPLE_OCCURRENCES={len(entries)} (retained in original order)")
    return value


def scan_repair_log(path):
    print(f"REPAIR LOG {path.name}")
    if not path.is_file():
        print("  NOT_REPORTED (file missing)")
        return 0, 0
    explicit = 0
    no_violations = 0
    for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(),
                                  start=1):
        if LOG_EXPLICIT.search(line):
            print(f"  {path.name}:{lineno}: {line}")
            if re.search(r"(?i)\bhold\b", line):
                explicit += 1
            if re.search(r"(?i)No hold violations found", line):
                no_violations += 1
        elif LOG_GENERIC_REPAIR.search(line):
            print(f"  {path.name}:{lineno}: [GENERIC TIMING REPAIR, NO HOLD ATTRIBUTION] {line}")
    print(f"  EXPLICIT_HOLD_LINES={explicit} NO_HOLD_VIOLATIONS_LINES={no_violations}")
    if explicit == 0:
        print("  No explicit hold message found; this is not evidence of zero violations.")
    return explicit, no_violations


def audit(trial):
    print(f"===== TRIAL {trial.name} =====")
    print(f"PATH {trial}")
    make_status = (trial / "make_exit.txt").read_text().strip()
    print(f"STATUS {make_status}")
    if make_status != "make exit = 0":
        print("INCOMPLETE ORFS RUN: only extant evidence is listed (no final inference).")
    stage_logs = trial / "stage_logs"
    stage_files = sorted(stage_logs.glob("*.json"), key=lambda p: p.name)
    if not stage_files:
        print("NO_STAGE_JSON_REPORTED")
    first = {}
    final = {}
    any_negative = []
    any_positive_violation_count = []
    unknown_stages = []
    for path in stage_files:
        print(f"STAGE {path.name}")
        fields = get_stage_fields(path)
        values = {}
        for field, entries in fields.items():
            values[field] = summary_metric(path.name, field, entries)
        for field, value in values.items():
            if value is not None and field not in first:
                first[field] = (path.name, value)
        if values["hold_ws"] is not None and values["hold_ws"] < 0:
            any_negative.append(path.name)
        if values["hold_count"] is not None and values["hold_count"] > 0:
            any_positive_violation_count.append(path.name)
        if values["hold_ws"] is None or values["hold_count"] is None:
            unknown_stages.append(path.name)
        if path.name == "6_report.json":
            final = values
            report_copy = trial / "6_report.json"
            if report_copy.is_file():
                exact_copy = hashlib.sha256(path.read_bytes()).digest() == hashlib.sha256(report_copy.read_bytes()).digest()
                print(f"  FINAL_JSON_ARCHIVE_MATCH={exact_copy}")
            else:
                print("  FINAL_JSON_ARCHIVE_MATCH=NOT_REPORTED")
    for name in ("4_1_cts.log", "5_1_grt.log"):
        scan_repair_log(stage_logs / name)
    print("FIRST VS FINAL REPORTED HOLD METRICS")
    for field in SUFFIX_FIELDS:
        if field in first:
            initial_name, initial_value = first[field]
            print(f"  {field} first reported {initial_name}={show(initial_value)}")
        else:
            print(f"  {field} first reported NOT_REPORTED")
        end_value = final.get(field)
        print(f"  {field} final 6_report.json={show(end_value) if end_value is not None else 'NOT_REPORTED_OR_CONFLICTING'}")
        if field in first and end_value is not None:
            print(f"  {field} final minus first={show(end_value-first[field][1])}")
    print(f"NEGATIVE_REPORTED_HOLD_SLACK_STAGES={','.join(any_negative) or 'NONE_OBSERVED'}")
    print(f"POSITIVE_REPORTED_HOLD_VIOLATION_COUNT_STAGES={','.join(any_positive_violation_count) or 'NONE_OBSERVED'}")
    print(f"STAGES_WITH_MISSING_OR_CONFLICTING_HOLD_WS_OR_COUNT={','.join(unknown_stages) or 'NONE_OBSERVED'}")
    final_ws, final_count = final.get("hold_ws"), final.get("hold_count")
    if final_ws is None or final_count is None:
        print("FINAL_HOLD=CHECK (required final evidence unavailable or conflicting)")
    elif final_ws < 0 or final_count > 0:
        print("FINAL_HOLD=FAIL (actual signed final metric and count)")
    elif final_ws >= 0 and final_count == 0:
        print("FINAL_HOLD=PASS (actual signed final metric and count)")
    else:
        print("FINAL_HOLD=CHECK (unexpected reported count)")
    print("NOTE: A missing stage metric is not zero. Generic repair buffers are not evidence of hold repair."
          " Positive final hold does not establish setup PASS.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trials", type=Path, nargs="+")
    args = parser.parse_args()
    for trial in args.trials:
        audit(trial)


if __name__ == "__main__":
    main()
