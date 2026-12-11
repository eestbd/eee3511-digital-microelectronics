#!/usr/bin/env bash
# Phase 6, approved Step 3 only: cycle repartitioning, full flow under accepted Step2 conditions.
# Caller stages an independent work tree, exact parent SDC reference, sealed G4
# regression evidence, and expected_step3_inputs.sha256. Never writes Step0/1/2 files.
set -eo pipefail
umask 077
export LC_ALL=C
root="$HOME/booth_mac"
base="$root/evidence/phase6_step3"
work="$root/step3_work"
orfs="$work/orfs/seq"
parent="$root/evidence/phase6_step2/s2_02_p0p70"
parent_functional="$root/evidence/phase6_step2/functional"
functional="$base/functional"
reference="$base/reference/constraint_parent.sdc"
manifest="$base/expected_step3_inputs.sha256"
test "$#" -ge 2 && test "$#" -le 3 || exit 2
variant=$1
period=$2
mode=${3:-default}
[[ "$variant" =~ ^s3_[0-9]+_p([0-9]+)p([0-9]{2})(_retry[0-9]+)?$ ]] || exit 2
variant_period="${BASH_REMATCH[1]}.${BASH_REMATCH[2]}"
[[ "$period" =~ ^(0|[1-9][0-9]*)\.[0-9]{2}$ ]] || exit 2
test "$period" = "$variant_period" && test "$period" != 0.00 || exit 2
fraction=${period#*.}
((10#$fraction % 5 == 0)) || exit 2
test "$mode" = default || { echo 'No environment override in Step3 baseline comparison.'; exit 2; }
test -d "$base" && test -d "$work" && test -d "$orfs" || exit 2
# Lock candidate workspace before read-only checks on prior work.
exec 9>"$base/flow.lock"
flock -n 9 || { echo 'Prior own Step3 runner active; not starting.'; exit 2; }
# Also acquire the pre-existing parent lock(s) read-only.
if [ -f "$root/evidence/phase6_step2/flow.lock" ]; then
    exec 6<"$root/evidence/phase6_step2/flow.lock"
    flock -n 6 || { echo 'Prior own Step2 runner active; not starting.'; exit 2; }
fi
if [ -f "$root/evidence/phase6_step1/flow.lock" ]; then
    exec 7<"$root/evidence/phase6_step1/flow.lock"
    flock -n 7 || { echo 'Prior own Step1 runner active; not starting.'; exit 2; }
fi
if [ -f "$root/evidence/phase5/flow.lock" ]; then
    exec 8<"$root/evidence/phase5/flow.lock"
    flock -n 8 || { echo 'Prior own Phase5 runner active; not starting.'; exit 2; }
fi
ev="$base/$variant"
test ! -e "$ev"
for kind in results reports logs objects; do test ! -e "$orfs/$kind/nangate45/booth_mac_seq/$variant"; done
mkdir "$ev"
res="$orfs/results/nangate45/booth_mac_seq/$variant"
rpt="$orfs/reports/nangate45/booth_mac_seq/$variant"
logs="$orfs/logs/nangate45/booth_mac_seq/$variant"
seal() {
    local rc=$?
    local seal_rc=0
    trap - EXIT
    set +e
    date -Is > "$ev/finished_at.txt" || seal_rc=5
    ps -u "$(id -u)" -o pid,ppid,stat,comm > "$ev/own_jobs_after.log" || seal_rc=5
    mkdir -p "$ev/stage_logs" "$ev/synth_netlist" "$ev/final_native" || seal_rc=5
    if [ -d "$logs" ]; then cp -a "$logs/." "$ev/stage_logs/" || seal_rc=5; fi
    if [ -d "$res" ]; then
        for f in "$res"/1*.v; do [ ! -f "$f" ] || cp "$f" "$ev/synth_netlist/" || seal_rc=5; done
        for f in "$res"/6_final.{odb,sdc,spef,v,def}; do
            [ ! -f "$f" ] || cp "$f" "$ev/final_native/" || seal_rc=5
        done
    fi
    : > "$ev/artifact_checks.log" || seal_rc=5
    : > "$ev/native_source_hashes.log" || seal_rc=5
    for file in "$res/6_final.gds" "$rpt/6_finish.rpt" "$logs/6_report.log" "$logs/6_report.json"; do
        if [ -s "$file" ]; then
            cp "$file" "$ev/" || seal_rc=5
            sha256sum "$file" >> "$ev/native_source_hashes.log" || seal_rc=5
            ls -lh "$file" >> "$ev/artifact_checks.log" || seal_rc=5
        else
            printf 'MISSING %s\n' "$file" >> "$ev/artifact_checks.log" || seal_rc=5
        fi
    done
    for ext in odb sdc spef v def; do
        f="$res/6_final.$ext"
        if [ -s "$f" ]; then
            sha256sum "$f" >> "$ev/final_native_source_hashes.log" || seal_rc=5
            ls -lh "$f" >> "$ev/artifact_checks.log" || seal_rc=5
        else
            printf 'MISSING %s\n' "$f" >> "$ev/artifact_checks.log" || seal_rc=5
        fi
    done
    if [ -d "$rpt" ]; then
        mkdir -p "$ev/stage_reports" && cp -a "$rpt/." "$ev/stage_reports/" || seal_rc=5
    fi
    printf 'seal_copy_exit=%s\n' "$seal_rc" > "$ev/seal_copy_exit.txt"
    if [ "$rc" -eq 0 ] && [ "$seal_rc" -ne 0 ]; then rc=$seal_rc; fi
    printf 'runner_exit=%s\n' "$rc" > "$ev/runner.exit.txt"
    (cd "$ev"; find . -type f ! -name evidence.sha256 -print0 | sort -z | xargs -0 sha256sum > evidence.sha256)
    if [ "$?" -ne 0 ]; then
        echo "ERROR: evidence manifest incomplete!" >&2
        printf 'runner_exit=5\n' > "$ev/runner.exit.txt"
        exit 5
    fi
    echo "SEALED $variant runner exit=$rc"
    exit "$rc"
}
trap seal EXIT
date -Is > "$ev/started_at.txt"
printf 'variant=%s\nperiod_ns=%s\n' "$variant" "$period" > "$ev/trial.txt"
# No shared/other-user jobs queried. Also reject another own physical tool.
ps -u "$(id -u)" -o pid,ppid,stat,comm | tee "$ev/own_jobs_before.log"
if pgrep -u "$(id -u)" -x 'make|openroad|yosys|klayout' > "$ev/own_orfs_jobs_before.txt"; then
    echo 'Existing own ORFS process; stop before flow.'; exit 2
fi
# Check immutable Step0 baseline plus accepted Step2 selected raw archive.
cd "$root"
sha256sum -c evidence/phase4/expected_phase4_inputs.sha256 | tee "$ev/phase4_source_check.log"
grep -Fx 'FULL SUITE PASS' evidence/phase4/run_01/full_sim.log
test "$(wc -l < "$parent/evidence.sha256")" -eq 97
printf '%s  %s\n' eb1af3c0aee28218d8c0547fd4258fe6d7b0164dc66132ecbdeb80774502b4ce "$parent/evidence.sha256" | sha256sum -c - >/dev/null
(cd "$parent"; sha256sum -c evidence.sha256) | tee "$ev/parent_archive_check.log"
test "$(grep -Fxc 'runner_exit=0' "$parent/runner.exit.txt")" -eq 1
test "$(grep -Fxc 'make exit = 0' "$parent/make_exit.txt")" -eq 1
test "$(wc -l < "$parent_functional/evidence.sha256")" -eq 55
printf '%s  %s\n' f26e69c791f792b2e3f3d29e317eac4bb4a6121cd3a17f04ed451fbd74c09bbf "$parent_functional/evidence.sha256" | sha256sum -c - >/dev/null
# Independently fix reference to the selected parent, not a mutable working SDC.
printf '%s  %s\n' c161819973779ba5d14067c3624f14508269f482aadaf1171099429dc9b2ccd3 "$reference" |
    sha256sum -c - | tee "$ev/reference_check.log"
cmp "$reference" "$parent/inputs/orfs/seq/constraint.sdc"
# Exactly the approved top can differ from parent common RTL/TB/config.
cd "$work"
test "$(wc -l < "$manifest")" -eq 5
for p in rtl/adder.v rtl/booth_enc.v rtl/booth_mac_seq.v tb/tb_booth_mac.v orfs/seq/config.mk; do
    test "$(awk -v p="$p" '$2 == p {n++} END {print n+0}' "$manifest")" -eq 1
done
sha256sum -c "$manifest" | tee "$ev/source_check.log"
for p in rtl/adder.v rtl/booth_enc.v tb/tb_booth_mac.v orfs/seq/config.mk; do
    cmp "$work/$p" "$parent/inputs/$p"
done
if cmp -s "$work/rtl/booth_mac_seq.v" "$parent/inputs/rtl/booth_mac_seq.v"; then
    echo 'Expected approved top cycle repartition absent'; exit 2
fi
# Sort and compare the real active synthesis list (TB excluded).
printf '%s\n' "$work/rtl/adder.v" "$work/rtl/booth_enc.v" "$work/rtl/booth_mac_seq.v" > "$ev/expected_synthesis_source_paths.log"
realpath "$work"/rtl/*.v > "$ev/synthesis_source_paths.log"
cmp "$ev/expected_synthesis_source_paths.log" "$ev/synthesis_source_paths.log"
# Verify actual Step3 functional evidence and bind it to current physical input.
test "$(grep -Fxc 'runner_exit=0' "$functional/runner.exit.txt")" -eq 1
test "$(wc -l < "$functional/evidence.sha256")" -eq 66
test "$(grep -Fxc 'UNIT SUMMARY PLANNED=28 EXECUTED=28 PASS=28 FAIL=0 TIMEOUT=0' "$functional/unit_sim.log")" -eq 1
test "$(grep -Fxc 'UNIT SUITE PASS' "$functional/unit_sim.log")" -eq 1
test "$(grep -Fxc 'CLA UNIT SUMMARY PLANNED=50724 EXECUTED=50724 PASS=50724 FAIL=0 TIMEOUT=0 WIDTHS_PASS=19 WIDTHS_TOTAL=19' "$functional/cla_sim.log")" -eq 1
test "$(grep -Fxc 'CLA UNIT SUITE PASS' "$functional/cla_sim.log")" -eq 1
test "$(grep -Fxc 'PASS 31  FAIL 0  TIMEOUT 0' "$functional/wave_sim.log")" -eq 1
test "$(grep -Fxc 'ASSERTIONS PLANNED=31 EXECUTED=31' "$functional/wave_sim.log")" -eq 1
test "$(grep -Fxc 'WAVE SUITE PASS' "$functional/wave_sim.log")" -eq 1
test -s "$functional/tb.vcd"
test "$(grep -Fxc 'ASSERTIONS PLANNED=34045 EXECUTED=34045' "$functional/full_sim.log")" -eq 1
test "$(grep -Fxc 'PASS 34045  FAIL 0  TIMEOUT 0' "$functional/full_sim.log")" -eq 1
test "$(grep -Fxc 'TOTAL REQUESTS=3085 COMPLETED=3083 OBSERVED=3083 OP_PASS=3083 ABORTED=2' "$functional/full_sim.log")" -eq 1
test "$(grep -Fxc 'FULL SUITE PASS' "$functional/full_sim.log")" -eq 1
test "$(grep -Fxc 'STEP3_SCHEDULE_SUMMARY E0_VECTORS=262144 FULL=1175 ABORT=2 RESETS=3 SCHEDULE_CHECKS=141192 FAIL=0 TIMEOUT=0' "$functional/schedule_sim.log")" -eq 1
test "$(grep -Fxc 'STEP3_SCHEDULE_PASS' "$functional/schedule_sim.log")" -eq 1
(cd "$functional"; sha256sum -c evidence.sha256) | tee "$ev/functional_evidence_check.log"
for p in rtl/adder.v rtl/booth_enc.v rtl/booth_mac_seq.v tb/tb_booth_mac.v; do
    cmp "$work/$p" "$functional/inputs/$p"
done
cmp "$work/orfs/seq/config.mk" "$functional/inputs/orfs/seq/config.mk"
cmp "$reference" "$functional/inputs/orfs/seq/constraint.sdc"
cmp "$functional/inputs/tb_block_cla.v" "$parent_functional/inputs/tb_block_cla.v"
cmp "$functional/inputs/tb_step0_units.v" "$parent_functional/inputs/tb_step0_units.v"
cmp "$functional/inputs/tb_step3_schedule.v" "$base/tb_step3_schedule.v"
sha256sum "$functional/evidence.sha256" > "$ev/functional_manifest_hash.log"
printf '%s\n' 'Actual source and full G4 regression match.' > "$ev/functional_gate.log"
# Derive period-only SDC from the separate byte-exact parent template.
test "$(grep -Ec '^set[[:blank:]]+clk_period[[:blank:]]+' "$reference")" -eq 1
sed -E "s/^([[:blank:]]*set[[:blank:]]+clk_period[[:blank:]]+)[0-9.]+/\1${period}/" "$reference" > "$ev/constraint_active.sdc"
sed -E 's/^([[:blank:]]*set[[:blank:]]+clk_period[[:blank:]]+)[0-9.]+/\10.70/' "$ev/constraint_active.sdc" > "$ev/constraint_reverse_check.sdc"
cmp "$reference" "$ev/constraint_reverse_check.sdc"
test "$(grep -Fxc 'set_false_path -from [get_ports rst_n]' "$ev/constraint_active.sdc")" -eq 1
test "$(tail -n 1 "$ev/constraint_active.sdc")" = 'set_false_path -from [get_ports rst_n]'
cp "$ev/constraint_active.sdc" "$orfs/constraint.sdc"
set +e
diff -u "$reference" "$orfs/constraint.sdc" > "$ev/sdc_changes.diff"
d=$?
diff -u "$parent/inputs/rtl/booth_mac_seq.v" "$work/rtl/booth_mac_seq.v" > "$ev/top_changes.diff"
a=$?
set -e
if [ "$period" = 0.70 ]; then test "$d" -eq 0; else test "$d" -eq 1; fi
test "$a" -eq 1
grep -n 'set clk_period' "$orfs/constraint.sdc" | tee "$ev/period.log"
mkdir -p "$ev/inputs/rtl" "$ev/inputs/tb" "$ev/inputs/orfs/seq"
cp rtl/*.v "$ev/inputs/rtl/"
cp tb/tb_booth_mac.v "$ev/inputs/tb/"
cp "$orfs/config.mk" "$orfs/constraint.sdc" "$ev/inputs/orfs/seq/"
cp "$base/server_flow_step3.sh" "$ev/inputs/"
cp "$manifest" "$ev/expected_step3_inputs.sha256"
(cd "$ev/inputs"; find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$ev/inputs_sha256.log"
source /home/OpenROAD-flow-scripts/env.sh
{ command -v openroad yosys klayout make; openroad -version; yosys -V; klayout -v; printf 'PYTHON_EXE=%s\n' "${PYTHON_EXE:-unset}"; } > "$ev/environment.log"
cmp "$parent/environment.log" "$ev/environment.log"
cd "$orfs"
printf '%s\n' "cwd=$PWD" "nice -n 19 make --file=/home/OpenROAD-flow-scripts/flow/Makefile DESIGN_CONFIG=$PWD/config.mk WORK_HOME=$PWD FLOW_VARIANT=$variant NUM_CORES=2" > "$ev/command.log"
# Recheck source immediately before launching actual flow.
(cd "$work"; sha256sum -c "$manifest") > "$ev/prelaunch_source_check.log"
cmp "$ev/constraint_active.sdc" "$orfs/constraint.sdc"
if pgrep -u "$(id -u)" -x 'make|openroad|yosys|klayout' > "$ev/own_orfs_jobs_prelaunch.txt"; then
    echo 'Existing own ORFS process; stop before flow.'; exit 2
fi
set +e
nice -n 19 make --file=/home/OpenROAD-flow-scripts/flow/Makefile \
    DESIGN_CONFIG="$PWD/config.mk" WORK_HOME="$PWD" \
    FLOW_VARIANT="$variant" NUM_CORES=2 2>&1 | tee "$ev/flow.log"
exits=( "${PIPESTATUS[@]}" )
set -e
printf 'make exit = %s\n' "${exits[0]}" | tee "$ev/make_exit.txt"
printf 'tee exit = %s\n' "${exits[1]}" > "$ev/tee_exit.txt"
test "${exits[0]}" -eq 0 && test "${exits[1]}" -eq 0 || exit 3
test -s "$res/6_final.gds" && test -s "$rpt/6_finish.rpt" && test -s "$logs/6_report.log" && test -s "$logs/6_report.json" || exit 4
for ext in odb sdc spef v def; do test -s "$res/6_final.$ext" || exit 4; done
echo "FLOW COMPLETE $variant (timing is separate)."

