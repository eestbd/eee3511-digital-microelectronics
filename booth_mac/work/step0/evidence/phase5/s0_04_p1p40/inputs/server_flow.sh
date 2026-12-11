#!/usr/bin/env bash
# Phase 5 only: immutable Step0 functional source, independent ORFS workspace.
set -eo pipefail
umask 077
export LC_ALL=C
root="$HOME/booth_mac"
base="$root/evidence/phase5"
work="$root/phase5_work"
orfs="$work/orfs/seq"
if [ "$1" = setup ]; then
    test ! -e "$work"
    cd "$root"
    sha256sum -c evidence/phase4/expected_phase4_inputs.sha256
    grep -Fx 'FULL SUITE PASS' evidence/phase4/run_01/full_sim.log
    mkdir -p "$work/rtl" "$work/tb" "$orfs" "$base/reference"
    cp rtl/*.v "$work/rtl/"
    cp tb/tb_booth_mac.v "$work/tb/"
    cp orfs/seq/config.mk "$orfs/"
    cp orfs/seq/constraint.sdc "$base/reference/constraint_distributed.sdc"
    cp orfs/seq/config.mk "$base/reference/config.mk"
    cp evidence/phase4/expected_phase4_inputs.sha256 "$base/reference/phase4_expected.sha256"
    # Original ends in LF. Keep every byte and append exactly the Q-03 line.
    cp "$base/reference/constraint_distributed.sdc" "$base/reference/constraint_q03.sdc"
    if ! grep -Fxq 'set_false_path -from [get_ports rst_n]' "$base/reference/constraint_q03.sdc"; then
        printf '%s\n' 'set_false_path -from [get_ports rst_n]' >> "$base/reference/constraint_q03.sdc"
    fi
    test "$(grep -Fxc 'set_false_path -from [get_ports rst_n]' "$base/reference/constraint_q03.sdc")" -eq 1
    test "$(tail -n 1 "$base/reference/constraint_q03.sdc")" = 'set_false_path -from [get_ports rst_n]'
    cp "$base/reference/constraint_q03.sdc" "$orfs/constraint.sdc"
    set +e
    diff -u "$base/reference/constraint_distributed.sdc" "$base/reference/constraint_q03.sdc" > "$base/reference/q03.diff"
    d=$?
    set -e
    test "$d" -eq 1
    cd "$work"
    grep -E '  (rtl/|tb/|orfs/seq/config.mk)' "$base/reference/phase4_expected.sha256" > "$base/reference/expected_frozen.sha256"
    sha256sum -c "$base/reference/expected_frozen.sha256"
    realpath "$orfs"/../../rtl/*.v
    (cd "$base/reference"; sha256sum constraint_distributed.sdc constraint_q03.sdc config.mk q03.diff expected_frozen.sha256 phase4_expected.sha256 > reference.sha256)
    echo PHASE5_SETUP_OK
    exit 0
fi
variant=$1
period=$2
mode=${3:-default}
[[ "$variant" =~ ^s0_[0-9]+_p[0-9]+p[0-9]+(_retry[0-9]+)?$ ]] || exit 2
[[ "$period" =~ ^[0-9]+\.[0-9]{2}$ ]] || exit 2
case "$mode" in default|pyyaml) ;; *) exit 2;; esac
# Separate lock only in own workspace; check other own processes as well.
exec 9>"$base/flow.lock"
flock -n 9 || { echo 'Prior own Phase5 runner active; not starting.'; exit 2; }
ev="$base/$variant"
test -d "$work"
test ! -e "$ev"
for kind in results reports logs objects; do test ! -e "$orfs/$kind/nangate45/booth_mac_seq/$variant"; done
mkdir "$ev"
res="$orfs/results/nangate45/booth_mac_seq/$variant"
rpt="$orfs/reports/nangate45/booth_mac_seq/$variant"
logs="$orfs/logs/nangate45/booth_mac_seq/$variant"
seal() {
    local rc=$?
    trap - EXIT
    set +e
    date -Is > "$ev/finished_at.txt"
    printf 'runner_exit=%s\n' "$rc" > "$ev/runner.exit.txt"
    ps -u "$(id -u)" -o pid,ppid,stat,comm > "$ev/own_jobs_after.log"
    mkdir -p "$ev/stage_logs" "$ev/synth_netlist" "$ev/final_native"
    if [ -d "$logs" ]; then cp -a "$logs/." "$ev/stage_logs/"; fi
    if [ -d "$res" ]; then
        for f in "$res"/1*.v; do [ ! -f "$f" ] || cp "$f" "$ev/synth_netlist/"; done
        for f in "$res"/6_final.{odb,sdc,spef,v,def}; do [ ! -f "$f" ] || cp "$f" "$ev/final_native/"; done
    fi
    : > "$ev/artifact_checks.log"
    : > "$ev/native_source_hashes.log"
    for file in "$res/6_final.gds" "$rpt/6_finish.rpt" "$logs/6_report.log" "$logs/6_report.json"; do
        if [ -s "$file" ]; then
            cp "$file" "$ev/"
            sha256sum "$file" >> "$ev/native_source_hashes.log"
            ls -lh "$file" >> "$ev/artifact_checks.log"
        else printf 'MISSING %s\n' "$file" >> "$ev/artifact_checks.log"; fi
    done
    # Report directory contains extra path/stage evidence, all actual outputs.
    if [ -d "$rpt" ]; then mkdir -p "$ev/stage_reports"; cp -a "$rpt/." "$ev/stage_reports/"; fi
    (cd "$ev"; find . -type f ! -name evidence.sha256 -print0 | sort -z | xargs -0 sha256sum > evidence.sha256)
    echo "SEALED $variant runner exit=$rc"
    exit "$rc"
}
trap seal EXIT
date -Is > "$ev/started_at.txt"
cd "$root"
sha256sum -c evidence/phase4/expected_phase4_inputs.sha256 | tee "$ev/phase4_source_check.log"
grep -Fx 'FULL SUITE PASS' evidence/phase4/run_01/full_sim.log
ps -u "$(id -u)" -o pid,ppid,stat,comm | tee "$ev/own_jobs_before.log"
if pgrep -u "$(id -u)" -x 'make|openroad|yosys|klayout' > "$ev/own_orfs_jobs_before.txt"; then
    echo "Existing own ORFS process; stop before flow."; exit 2
fi
cd "$base/reference"; sha256sum -c reference.sha256 | tee "$ev/reference_check.log"
cd "$work"; sha256sum -c "$base/reference/expected_frozen.sha256" | tee "$ev/source_check.log"
# Always derive SDC from exact Q03 template; no path or other parameter change.
test "$(grep -Ec '^set[[:blank:]]+clk_period[[:blank:]]+' "$base/reference/constraint_q03.sdc")" -eq 1
sed -E "s/^([[:blank:]]*set[[:blank:]]+clk_period[[:blank:]]+)[0-9.]+/\1${period}/" "$base/reference/constraint_q03.sdc" > "$ev/constraint_active.sdc"
# byte comparison against reverse period substitution ensures period-only change.
sed -E 's/^([[:blank:]]*set[[:blank:]]+clk_period[[:blank:]]+)[0-9.]+/\12.0/' "$ev/constraint_active.sdc" > "$ev/constraint_reverse_check.sdc"
cmp "$base/reference/constraint_q03.sdc" "$ev/constraint_reverse_check.sdc"
test "$(grep -Fxc 'set_false_path -from [get_ports rst_n]' "$ev/constraint_active.sdc")" -eq 1
cp "$ev/constraint_active.sdc" "$orfs/constraint.sdc"
set +e
diff -u "$base/reference/constraint_distributed.sdc" "$orfs/constraint.sdc" > "$ev/sdc_changes.diff"
d=$?
set -e
test "$d" -eq 1
grep -n 'set clk_period' "$orfs/constraint.sdc" | tee "$ev/period.log"
mkdir -p "$ev/inputs/rtl" "$ev/inputs/tb" "$ev/inputs/orfs/seq"
cp rtl/*.v "$ev/inputs/rtl/"
cp tb/tb_booth_mac.v "$ev/inputs/tb/"
cp "$orfs/config.mk" "$orfs/constraint.sdc" "$ev/inputs/orfs/seq/"
cp "$base/server_flow.sh" "$ev/inputs/"
(cd "$ev/inputs"; find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$ev/inputs_sha256.log"
source /home/OpenROAD-flow-scripts/env.sh
if [ "$mode" = pyyaml ]; then export PYTHON_EXE=/usr/bin/python3; fi
{ command -v openroad yosys klayout make; openroad -version; yosys -V; klayout -v; printf 'PYTHON_EXE=%s\n' "${PYTHON_EXE:-unset}"; } > "$ev/environment.log"
cd "$orfs"
realpath ../../rtl/*.v > "$ev/synthesis_source_paths.log"
printf '%s\n' "cwd=$PWD" "nice -n 19 make --file=/home/OpenROAD-flow-scripts/flow/Makefile DESIGN_CONFIG=$PWD/config.mk WORK_HOME=$PWD FLOW_VARIANT=$variant NUM_CORES=2" > "$ev/command.log"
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
echo "FLOW COMPLETE $variant (timing is separate)."

