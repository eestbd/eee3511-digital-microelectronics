#!/usr/bin/env bash
# Phase 4 only: Icarus unit/full suite and representative waveform. No ORFS.
set -eo pipefail
umask 077
export LC_ALL=C
cd "$HOME/booth_mac"
base="$PWD/evidence/phase4"
case "$1" in run_[0-9][0-9]) ;; *) exit 2;; esac
ev="$base/$1"
test ! -e "$ev"
mkdir "$ev"
# Preserve actual inputs, commands, exit codes, and even partial failed-run evidence.
seal() {
    local rc=$?
    trap - EXIT
    printf 'runner_exit=%s\n' "$rc" > "$ev/runner.exit.txt"
    (cd "$ev"; find . -type f ! -name evidence.sha256 -print0 | sort -z | xargs -0 sha256sum > evidence.sha256)
    exit "$rc"
}
trap seal EXIT
export PATH="$PATH:/opt/oss-cad-suite/bin"
command -v iverilog vvp > "$ev/tools.log"
iverilog -V > "$ev/iverilog_version.log" 2>&1
sha256sum -c "$base/expected_phase4_inputs.sha256" | tee "$ev/source_check.log"
mkdir -p "$ev/inputs/rtl" "$ev/inputs/tb" "$ev/inputs/orfs/seq"
cp README.md "$ev/inputs/"
cp rtl/*.v "$ev/inputs/rtl/"
cp tb/tb_booth_mac.v "$ev/inputs/tb/"
cp orfs/seq/{config.mk,constraint.sdc} "$ev/inputs/orfs/seq/"
cp "$base/tb_step0_units.v" "$base/expected_phase4_inputs.sha256" "$base/server_run_suite.sh" "$ev/inputs/"
run_log() {
    local name=$1
    shift
    printf '%q ' "$@" > "$ev/$name.command.txt"
    printf '\n' >> "$ev/$name.command.txt"
    set +e
    "$@" 2>&1 | tee "$ev/$name.log"
    local exits=( "${PIPESTATUS[@]}" )
    set -e
    printf 'exit=%s\ntee_exit=%s\n' "${exits[0]}" "${exits[1]}" > "$ev/$name.exit.txt"
    test "${exits[0]}" -eq 0 && test "${exits[1]}" -eq 0
}
# Compile the exact preserved snapshots, not mutable active paths.
cd "$ev"
run_log unit_compile iverilog -g2005 -Wall -s tb_step0_units -o unit.vvp inputs/tb_step0_units.v inputs/rtl/adder.v inputs/rtl/booth_enc.v
run_log unit_sim vvp -n unit.vvp
grep -Fx 'UNIT SUMMARY PLANNED=28 EXECUTED=28 PASS=28 FAIL=0 TIMEOUT=0' unit_sim.log
grep -Fx 'UNIT SUITE PASS' unit_sim.log
! grep -Eq '^(FAIL|TIMEOUT|UNIT FAIL|UNIT TIMEOUT)' unit_sim.log
run_log full_compile iverilog -g2005 -Wall -s tb_booth_mac -o full.vvp inputs/tb/tb_booth_mac.v inputs/rtl/*.v
run_log full_sim vvp -n full.vvp
grep -Fx 'PASS 34045  FAIL 0  TIMEOUT 0' full_sim.log
grep -Fx 'ASSERTIONS PLANNED=34045 EXECUTED=34045' full_sim.log
grep -Fx 'FULL SUITE PASS' full_sim.log
! grep -Eq '^(FAIL|TIMEOUT)' full_sim.log
run_log wave_compile iverilog -g2005 -Wall -DDUMP -s tb_booth_mac -o wave.vvp inputs/tb/tb_booth_mac.v inputs/rtl/*.v
run_log wave_sim vvp -n wave.vvp +WAVE_ONLY
grep -Fx 'PASS 31  FAIL 0  TIMEOUT 0' wave_sim.log
grep -Fx 'ASSERTIONS PLANNED=31 EXECUTED=31' wave_sim.log
grep -Fx 'WAVE SUITE PASS' wave_sim.log
! grep -Eq '^(FAIL|TIMEOUT)' wave_sim.log
test -s tb.vcd
echo 'PHASE4 UNIT + FULL + WAVE PASS (simulation only).'

