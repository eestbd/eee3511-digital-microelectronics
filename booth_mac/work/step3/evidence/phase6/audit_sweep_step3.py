"""Read-only Phase6/Step3 sweep audit. Reparse native flow evidence, not cached analysis.

No simulation/flow execution or file writes. Run after trial archives and summary.csv
are complete; CHECK/error records are retained, never accepted as timing samples.
"""
from __future__ import annotations
import csv
from datetime import datetime
from decimal import Decimal
import hashlib
from pathlib import Path, PurePosixPath
import re
import sys

sys.dont_write_bytecode = True
from analyze_trial import analyze
from audit_synth_step3 import audit_source, PARENT_SEAL

EV = Path(__file__).resolve().parent
WORK = EV.parents[1]
PARENT = WORK.parent / "step2" / "evidence/phase6/s2_02_p0p70"
INPUT_PATHS = {
    "rtl/adder.v", "rtl/booth_enc.v", "rtl/booth_mac_seq.v",
    "tb/tb_booth_mac.v", "orfs/seq/config.mk",
}
UNCHANGED = INPUT_PATHS - {"rtl/booth_mac_seq.v"}
PARENT_FUNCTIONAL_SEAL = "f26e69c791f792b2e3f3d29e317eac4bb4a6121cd3a17f04ed451fbd74c09bbf"
PARENT_SDC_HASH = "c161819973779ba5d14067c3624f14508269f482aadaf1171099429dc9b2ccd3"
PERIOD = re.compile(rb"(?m)^([ \t]*set[ \t]+clk_period[ \t]+)([0-9]+\.[0-9]+)(?=[ ;\t\r\n]|$)")
VARIANT = re.compile(r"^s3_[0-9]+_p([0-9]+)p([0-9]{2})(?:_retry[0-9]+)?$")
NATIVE_NAMES = {
    "6_final.gds": "results", "6_finish.rpt": "reports",
    "6_report.log": "logs", "6_report.json": "logs"
}
FINAL_NAMES = {f"6_final.{ext}": "results" for ext in ("odb", "sdc", "spef", "v", "def")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(p):
    require(p.is_file(), f"Missing hash target: {p}")
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return p.read_text(encoding="utf-8-sig")


def row_dict(p):
    rows = {}
    require(p.is_file(), f"Missing SHA manifest: {p}")
    for line in read(p).splitlines():
        match = re.fullmatch(r"([0-9a-fA-F]{64})  (.+)", line)
        require(match is not None, f"Malformed hash row in {p}: {line!r}")
        h, name = match.groups()
        path = PurePosixPath(name)
        require(not path.is_absolute() and not (".." in path.parts) and not ("\\" in name) and ":" not in name,
                f"Invalid relative manifest path: {name}")
        name = path.as_posix()
        require(name not in (".", "") and name not in rows, f"Duplicate/empty manifest path: {name}")
        rows[name] = h.lower()
    require(rows, f"Empty manifest: {p}")
    return rows


def verify_rows(rows, root, all_files=False, manifest_path=None):
    for name, expected in rows.items():
        path = root / name
        require(path.resolve().is_relative_to(root.resolve()), f"Outside manifest root: {path}")
        require(sha(path) == expected, f"SHA mismatch: {path}")
    if all_files:
        actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p != manifest_path}
        require(actual == set(rows), f"Manifest coverage mismatch {root}: unlisted={sorted(actual-set(rows))}, missing={sorted(set(rows)-actual)}")
    return len(rows)


def full_manifest(root):
    path = root / "evidence.sha256"
    return verify_rows(row_dict(path), root, True, path)


def marker(path, literal):
    require(read(path).splitlines().count(literal) == 1,
            f"Missing/ambiguous marker {literal!r} in {path}")


def exact_text(p, expected):
    require(read(p).strip() == expected, f"Wrong content {p}; expected {expected!r}")


def same_bytes(a, b):
    require(a.is_file() and b.is_file() and a.read_bytes() == b.read_bytes(), f"Byte mismatch {a} vs {b}")


def compare_number(row, field, actual):
    recorded = row.get(field, "").strip()
    if actual is None:
        require(recorded == "", f"{row['variant']} {field}: no measured value, recorded {recorded!r}")
    else:
        require(recorded != "" and Decimal(recorded) == Decimal(str(actual)),
                f"{row['variant']} {field}: recorded {recorded!r}, actual {actual!r}")


def compare_text(row, field, actual):
    require(row.get(field, "") == (actual if actual is not None else ""),
            f"{row['variant']} {field}: recorded {row.get(field)!r}, actual {actual!r}")


def parse_trial_description(path, variant, period_text):
    require(read(path).splitlines() == [f"variant={variant}", f"period_ns={period_text}"],
            f"{variant} trial.txt disagrees with target/variant")


def check_sdc(source, template, period_text):
    sdc = source.read_bytes()
    match = list(PERIOD.finditer(sdc))
    require(len(match) == 1, f"Ambiguous period: {source}")
    require(match[0].group(2) == period_text.encode("ascii"), f"Wrong period: {source}")
    reverse = PERIOD.sub(lambda m: m.group(1) + b"0.70", sdc)
    require(reverse == template, f"Change beyond period against selected Step2 SDC: {source}")
    false_path = b"set_false_path -from [get_ports rst_n]"
    require(sdc.splitlines().count(false_path) == 1 and sdc.splitlines()[-1] == false_path,
            f"Missing or modified reset false path: {source}")


def verify_source_hash_log(path, trial, expected_paths, destination, remote_cwd, variant, complete):
    # Native hashes record absolute original server locations; compare the exact
    # reported file's basename to the archived raw copy (not another trial).
    if not path.is_file():
        require(not complete, f"Missing native source hash log: {path}")
        return 0
    seen = set()
    for line in read(path).splitlines():
        m = re.fullmatch(r"([0-9a-fA-F]{64})  (.+)", line)
        require(m is not None, f"Malformed native SHA entry: {path}: {line!r}")
        h, remote = m.groups()
        name = PurePosixPath(remote).name
        require(name in expected_paths and name not in seen, f"Unexpected/duplicate native artifact: {remote}")
        wanted = f"{remote_cwd}/{expected_paths[name]}/nangate45/booth_mac_seq/{variant}/{name}"
        require(remote == wanted, f"Native source path mismatch: {remote}, expected {wanted}")
        require(sha(destination/name) == h.lower(), f"Native hash mismatch: {destination/name}")
        seen.add(name)
    # Even unsuccessful attempts must preserve every actual available copy.
    actual = {n for n in expected_paths if (destination/n).is_file() and (destination/n).stat().st_size > 0}
    require(seen == actual, f"Native copy/hash inventory mismatch {trial.name}: {seen} vs {actual}")
    require(not complete or seen == set(expected_paths), f"Complete trial missing native artifacts {trial.name}")
    return len(seen)


def preflight():
    # Parent archive is the actual selected Step2 Phase6 input, not the old editable SDC.
    require(sha(PARENT/"evidence.sha256") == PARENT_SEAL, "Selected Step2 archive seal hash changed")
    parent_count = full_manifest(PARENT)
    require(parent_count == 97, f"Selected Step2 archive changed count: {parent_count}")
    parent_manifest = row_dict(EV / "parent_inputs.sha256")
    require(set(parent_manifest) == INPUT_PATHS | {"orfs/seq/constraint.sdc"}, "Parent input inventory mismatch")
    verify_rows(parent_manifest, PARENT/"inputs")
    frozen = row_dict(EV / "expected_step3_inputs.sha256")
    require(audit_source(WORK) == frozen, "Candidate source audit/manifest mismatch")
    require(set(frozen) == INPUT_PATHS, "Step3 freeze inventory mismatch")
    verify_rows(frozen, WORK)
    for name in UNCHANGED:
        require(frozen[name] == parent_manifest[name], f"Prohibited unchanged input delta: {name}")
        same_bytes(WORK/name, PARENT/"inputs"/name)
    require(frozen["rtl/booth_mac_seq.v"] != parent_manifest["rtl/booth_mac_seq.v"], "No approved top delta")
    ref = EV/"reference/constraint_parent.sdc"
    require(sha(ref) == PARENT_SDC_HASH, "Parent SDC hash mismatch")
    same_bytes(ref, PARENT/"inputs/orfs/seq/constraint.sdc")
    template = ref.read_bytes()
    check_sdc(ref, template, "0.70")
    functional = EV/"functional"
    functional_count = full_manifest(functional)
    require(functional_count == 66, f"Unexpected Step3 functional raw count {functional_count}")
    parent_functional = PARENT.parent/"functional"
    require(sha(parent_functional/"evidence.sha256") == PARENT_FUNCTIONAL_SEAL,
            "Immediate parent functional archive seal changed")
    require(full_manifest(parent_functional) == 55, "Immediate parent functional archive incomplete")
    exact_text(functional/"runner.exit.txt", "runner_exit=0")
    for name in frozen:
        same_bytes(functional/"inputs"/name, WORK/name)
    same_bytes(functional/"inputs/orfs/seq/constraint.sdc", ref)
    same_bytes(functional/"inputs/expected_step3_inputs.sha256", EV/"expected_step3_inputs.sha256")
    same_bytes(functional/"inputs/functional_inputs.sha256", EV/"functional_inputs.sha256")
    verify_rows(row_dict(EV/"functional_inputs.sha256"), EV)
    for name in ("tb_block_cla.v", "tb_step0_units.v"):
        same_bytes(functional/"inputs"/name, parent_functional/"inputs"/name)
        same_bytes(functional/"inputs"/name, EV/name)
    same_bytes(functional/"inputs/server_run_functional_step3.sh", EV/"server_run_functional_step3.sh")
    same_bytes(functional/"inputs/tb_step3_schedule.v", EV/"tb_step3_schedule.v")
    for name in ("adder17_elaboration", "adder32_elaboration", "adder41_elaboration", "top_elaboration", "unit_compile", "unit_sim",
                 "cla_compile", "cla_sim", "full_compile", "full_sim", "wave_compile", "wave_sim", "schedule_compile", "schedule_sim"):
        exact_text(functional/f"{name}.exit.txt", "exit=0\ntee_exit=0")
    require((functional/"tb.vcd").is_file() and (functional/"tb.vcd").stat().st_size > 0, "Missing measured protocol VCD")
    for name in ("unit_sim", "cla_sim", "full_sim", "wave_sim"):
        require(not re.search(r"^(?:(?:CLA )?UNIT )?(?:FAIL|TIMEOUT)", read(functional/f"{name}.log"), flags=re.M),
                f"Unexpected failure marker in {name}.log")
    marker(functional/"full_sim.log", "ASSERTIONS PLANNED=34045 EXECUTED=34045")
    marker(functional/"full_sim.log", "PASS 34045  FAIL 0  TIMEOUT 0")
    marker(functional/"full_sim.log", "TOTAL REQUESTS=3085 COMPLETED=3083 OBSERVED=3083 OP_PASS=3083 ABORTED=2")
    marker(functional/"full_sim.log", "FULL SUITE PASS")
    marker(functional/"unit_sim.log", "UNIT SUMMARY PLANNED=28 EXECUTED=28 PASS=28 FAIL=0 TIMEOUT=0")
    marker(functional/"unit_sim.log", "UNIT SUITE PASS")
    marker(functional/"cla_sim.log", "CLA UNIT SUMMARY PLANNED=50724 EXECUTED=50724 PASS=50724 FAIL=0 TIMEOUT=0 WIDTHS_PASS=19 WIDTHS_TOTAL=19")
    marker(functional/"cla_sim.log", "CLA UNIT SUITE PASS")
    marker(functional/"wave_sim.log", "ASSERTIONS PLANNED=31 EXECUTED=31")
    marker(functional/"wave_sim.log", "PASS 31  FAIL 0  TIMEOUT 0")
    marker(functional/"wave_sim.log", "WAVE SUITE PASS")
    marker(functional/"schedule_sim.log", "STEP3_SCHEDULE_SUMMARY E0_VECTORS=262144 FULL=1175 ABORT=2 RESETS=3 SCHEDULE_CHECKS=141192 FAIL=0 TIMEOUT=0")
    marker(functional/"schedule_sim.log", "STEP3_SCHEDULE_PASS")
    require("STEP3_SCHEDULE_FAIL" not in read(functional/"schedule_sim.log"), "unexpected schedule failure marker")
    parent_cwd = read(PARENT/"command.log").splitlines()[0].removeprefix("cwd=")
    require(parent_cwd.endswith("/step2_work/orfs/seq"), f"Unexpected parent work path: {parent_cwd}")
    remote_cwd = parent_cwd.removesuffix("/step2_work/orfs/seq") + "/step3_work/orfs/seq"
    print(f"Parent selected archive {parent_count}/{parent_count}; exact six parent input hashes; Step3 frozen 5/5; only top changed")
    print(f"Functional raw archive {functional_count}/{functional_count}; actual CLA/legacy/full/wave/schedule PASS bound to physical sources")
    print("Parent SDC exact SHA and Q03 reset false-path retained")
    return frozen, template, remote_cwd, sha(functional/"evidence.sha256")


def compare_analysis(row, m, manifest_count):
    compare_text(row, "flow", m["flow_status"])
    compare_text(row, "timing", m["timing_status"])
    for name in ("period_ns", "make_exit", "tee_exit"):
        compare_number(row, name, m.get(name))
    for kind in ("setup", "hold"):
        d = m.get(kind, {})
        compare_number(row, f"{kind}_ws_ns", d.get("worst_slack_ns"))
        compare_number(row, f"{kind}_violations", d.get("violation_count_json"))
        compare_number(row, f"{kind}_tns_ns", d.get("tns_ns"))
        global_path = (d.get("global_path") or {}).get("paths") or []
        rec = global_path[0] if global_path else {}
        compare_text(row, f"{kind}_start", rec.get("startpoint"))
        compare_text(row, f"{kind}_end", rec.get("endpoint"))
    compare_number(row, "design_area_um2", m.get("area", {}).get("design_area_um2_native_report"))
    integrity = m.get("integrity", {})
    require(integrity.get("matched") == manifest_count and integrity.get("count") == manifest_count,
            f"{row['variant']} parser manifest count disagrees with actual complete manifest")
    compare_number(row, "evidence_hash_match", manifest_count)
    compare_number(row, "evidence_hash_count", manifest_count)


def audit_trial(row, frozen, template, remote_cwd, functional_manifest_hash):
    variant = row["variant"]
    match = VARIANT.fullmatch(variant)
    require(match is not None, f"Invalid variant: {variant}")
    period_text = f"{match[1]}.{match[2]}"
    period = Decimal(period_text)
    require(period > 0 and period % Decimal("0.05") == 0, f"Off-grid period: {period_text}")
    trial = EV/variant
    count = full_manifest(trial)
    parse_trial_description(trial/"trial.txt", variant, period_text)
    # Reparse native timing. Any parser CHECK is not a timing boundary.
    m = analyze(trial)
    compare_analysis(row, m, count)
    complete = m["flow_status"] == "COMPLETE"
    require(not complete or count == 97, f"Unexpected complete trial raw count {count}: {variant}")
    valid_timing = complete and m["timing_status"] in ("PASS", "FAIL")
    require(m["flow_status"] in ("COMPLETE", "CHECK", "ERROR") and m["timing_status"] in ("PASS", "FAIL", "CHECK"),
            f"Unknown verdict pair: {variant}")
    require(complete or m["timing_status"] == "CHECK", f"Incomplete flow represented as timing result: {variant}")
    require(m.get("period_ns") is None or Decimal(str(m["period_ns"])) == period,
            f"Actual SDC period differs from variant target: {variant}")
    if valid_timing:
        require(not m.get("issues") and m["make_exit"] == 0 and m["tee_exit"] == 0,
                f"Invalid admitted timing result: {variant}")
        exact_text(trial/"runner.exit.txt", "runner_exit=0")
        exact_text(trial/"seal_copy_exit.txt", "seal_copy_exit=0")
    else:
        print(f"{variant}: UNSUITABLE FOR Tmin boundary; {m['flow_status']}/{m['timing_status']}: {m['issues']}")
    # Complete snapshots mandatory for a real flow. Failed preflight records
    # may lack snapshots; verify any that exist without inventing evidence.
    source_count = 0
    for name, h in frozen.items():
        p = trial/"inputs"/name
        if p.is_file():
            require(sha(p) == h, f"Frozen physical input mismatch {variant}: {name}")
            source_count += 1
            if name in UNCHANGED:
                same_bytes(p, PARENT/"inputs"/name)
        else:
            require(not complete, f"Complete trial missing input {name}: {variant}")
    source_manifest = trial/"expected_step3_inputs.sha256"
    if source_manifest.is_file():
        same_bytes(source_manifest, EV/"expected_step3_inputs.sha256")
    else:
        require(not complete, f"Complete trial missing copied Step3 source manifest: {variant}")
    input_hashlog = trial/"inputs_sha256.log"
    if input_hashlog.is_file():
        n = verify_rows(row_dict(input_hashlog), trial/"inputs", True)
        require(not complete or n == 7, f"Unexpected complete trial input count: {n}")
    else:
        require(not complete, f"Missing complete trial input hash log: {variant}")
    sdc = trial/"inputs/orfs/seq/constraint.sdc"
    if sdc.is_file():
        check_sdc(sdc, template, period_text)
        same_bytes(sdc, trial/"constraint_active.sdc")
        require((trial/"constraint_reverse_check.sdc").read_bytes() == template, f"Bad reverse SDC check {variant}")
    else:
        require(not complete, f"Complete trial missing active SDC: {variant}")
    environment = trial/"environment.log"
    if environment.is_file():
        same_bytes(environment, PARENT/"environment.log")
    else:
        require(not complete, f"Complete trial missing actual environment log: {variant}")
    command = trial/"command.log"
    if command.is_file():
        required = [
            f"cwd={remote_cwd}",
            "nice -n 19 make --file=/home/OpenROAD-flow-scripts/flow/Makefile "
            f"DESIGN_CONFIG={remote_cwd}/config.mk WORK_HOME={remote_cwd} FLOW_VARIANT={variant} NUM_CORES=2",
        ]
        require(read(command).splitlines() == required, f"Actual command differs from allowed conditions: {variant}")
    else:
        require(not complete, f"Complete trial missing actual command log: {variant}")
    source_paths = trial/"synthesis_source_paths.log"
    if source_paths.is_file():
        remote_work = remote_cwd.removesuffix("/orfs/seq")
        expected = [f"{remote_work}/{p}" for p in sorted(INPUT_PATHS) if p.startswith("rtl/")]
        require(read(source_paths).splitlines() == expected, f"Wrong actual synthesis file list: {variant}")
    else:
        require(not complete, f"Complete trial missing actual synthesis paths: {variant}")
    gate_hash = trial/"functional_manifest_hash.log"
    if gate_hash.is_file():
        lines = read(gate_hash).splitlines()
        require(len(lines) == 1 and lines[0] == f"{functional_manifest_hash}  {remote_cwd.removesuffix('/step3_work/orfs/seq')}/evidence/phase6_step3/functional/evidence.sha256",
                f"Physical gate does not refer to current functional archive: {variant}")
        exact_text(trial/"functional_gate.log", "Actual source and full G4 regression match.")
    else:
        require(not complete, f"Complete trial missing functional manifest gate: {variant}")
    native_count = verify_source_hash_log(trial/"native_source_hashes.log", trial, NATIVE_NAMES, trial, remote_cwd, variant, complete)
    final_count = verify_source_hash_log(trial/"final_native_source_hashes.log", trial, FINAL_NAMES, trial/"final_native", remote_cwd, variant, complete)
    start_text = read(trial/"started_at.txt").strip()
    end_text = read(trial/"finished_at.txt").strip()
    compare_text(row, "started_server", start_text)
    compare_text(row, "finished_server", end_text)
    start, end = datetime.fromisoformat(start_text), datetime.fromisoformat(end_text)
    require(start <= end, f"Invalid trial time order: {variant}")
    print(f"{variant}: recorded/reparsed {m['flow_status']}/{m['timing_status']}; archive {count}/{count}; "
          f"source {source_count}/5; native hashes {native_count}/4+{final_count}/5; SDC/environment/command/functional gate verified when present")
    return period, m, start, end


def main():
    frozen, template, remote_cwd, funcional_hash = preflight()
    with (EV/"summary.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    require(rows, "No trial summary rows")
    seen = set()
    previous_end = None
    accepted = []
    for row in rows:
        variant = row["variant"]
        require(variant not in seen, f"Duplicate summary variant: {variant}")
        seen.add(variant)
        period, m, start, end = audit_trial(row, frozen, template, remote_cwd, funcional_hash)
        require(previous_end is None or previous_end <= start, f"Overlapping/out-of-order ORFS trials: {variant}")
        previous_end = end
        if m["flow_status"] == "COMPLETE" and m["timing_status"] in ("PASS","FAIL"):
            accepted.append((period,m["timing_status"],variant))
    actual_trials = {p.name for p in EV.iterdir() if p.is_dir() and VARIANT.fullmatch(p.name)}
    require(actual_trials == seen, f"Actual archived trial inventory differs from summary: unlisted {actual_trials-seen}, missing {seen-actual_trials}")
    passes = [(p,v) for p,t,v in accepted if t == "PASS"]
    if passes:
        p,v = min(passes)
        next_fails = [x for q,t,x in accepted if q == p-Decimal("0.05") and t == "FAIL"]
        print(f"Smallest observed complete PASS {p} ns ({v}); adjacent lower complete FAIL(s): {next_fails or 'NOT ESTABLISHED'}")
    else:
        print("No complete measured Timing PASS")
    print(f"SWEEP AUDIT PASS ({len(rows)} sealed raw archives and exact summary reparse; CHECK/error never timing evidence)."
          " Not standalone Step3/gain/boundary judgment.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, ArithmeticError) as exc:
        print(f"SWEEP AUDIT FAIL: {exc}", file=sys.stderr)
        sys.exit(1)

