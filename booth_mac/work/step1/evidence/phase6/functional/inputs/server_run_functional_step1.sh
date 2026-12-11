#!/usr/bin/env bash
# Step1 G4: frozen common TB and independent CLA units, no ORFS.
set -eo pipefail
umask 077
export LC_ALL=C
root="$HOME/booth_mac"
base="$root/evidence/phase6_step1"
work="$root/step1_work"
ev="$base/functional"
test ! -e "$ev"
exec 9>"$base/flow.lock"
flock -n 9 || exit 2
mkdir "$ev"
seal() {
 local rc=$?
 trap - EXIT
 printf 'runner_exit=%s\n' "$rc" > "$ev/runner.exit.txt"
 (cd "$ev"; find . -type f ! -name evidence.sha256 -print0 | sort -z | xargs -0 sha256sum > evidence.sha256)
 exit "$rc"
}
trap seal EXIT
ps -u "$(id -u)" -o pid,ppid,stat,comm > "$ev/own_jobs_before.log"
if pgrep -u "$(id -u)" -x 'make|openroad|yosys|klayout'; then exit 2; fi
cd "$work"
sha256sum -c "$base/expected_step1_inputs.sha256" | tee "$ev/source_check.log"
cmp orfs/seq/constraint.sdc "$base/reference/constraint_parent.sdc"
cd "$base"
sha256sum -c functional_inputs.sha256 | tee "$ev/unit_source_check.log"
mkdir -p "$ev/inputs/rtl" "$ev/inputs/tb" "$ev/inputs/orfs/seq"
cp "$work"/rtl/*.v "$ev/inputs/rtl/"
cp "$work/tb/tb_booth_mac.v" "$ev/inputs/tb/"
cp "$work"/orfs/seq/{config.mk,constraint.sdc} "$ev/inputs/orfs/seq/"
cp "$base"/{tb_step0_units.v,tb_block_cla.v,expected_step1_inputs.sha256,functional_inputs.sha256,server_run_functional_step1.sh} "$ev/inputs/"
export PATH="$PATH:/opt/oss-cad-suite/bin"
command -v iverilog vvp > "$ev/tools.log"
iverilog -V > "$ev/iverilog_version.log" 2>&1
run_log() {
 local name=$1; shift
 printf '%q ' "$@" > "$ev/$name.command.txt"
 printf '\n' >> "$ev/$name.command.txt"
 set +e
 "$@" 2>&1 | tee "$ev/$name.log"
 local exits=( "${PIPESTATUS[@]}" )
 set -e
 printf 'exit=%s\ntee_exit=%s\n' "${exits[0]}" "${exits[1]}" > "$ev/$name.exit.txt"
 test "${exits[0]}" -eq 0 && test "${exits[1]}" -eq 0
}
cd "$ev"
run_log adder32_elaboration iverilog -g2005 -Wall -s adder -P adder.W=32 -tnull inputs/rtl/adder.v
run_log adder41_elaboration iverilog -g2005 -Wall -s adder -P adder.W=41 -tnull inputs/rtl/adder.v
run_log top_elaboration iverilog -g2005 -Wall -s booth_mac_seq -tnull inputs/rtl/*.v
run_log unit_compile iverilog -g2005 -Wall -s tb_step0_units -o unit.vvp inputs/tb_step0_units.v inputs/rtl/adder.v inputs/rtl/booth_enc.v
run_log unit_sim vvp -n unit.vvp
grep -Fx 'UNIT SUMMARY PLANNED=28 EXECUTED=28 PASS=28 FAIL=0 TIMEOUT=0' unit_sim.log
grep -Fx 'UNIT SUITE PASS' unit_sim.log
! grep -Eq '^(FAIL|TIMEOUT|UNIT FAIL|UNIT TIMEOUT)' unit_sim.log
run_log cla_compile iverilog -g2005 -Wall -s tb_block_cla -o cla.vvp inputs/tb_block_cla.v inputs/rtl/adder.v
run_log cla_sim vvp -n cla.vvp
grep -Fx 'CLA UNIT SUMMARY PLANNED=50724 EXECUTED=50724 PASS=50724 FAIL=0 TIMEOUT=0 WIDTHS_PASS=19 WIDTHS_TOTAL=19' cla_sim.log
grep -Fx 'CLA UNIT SUITE PASS' cla_sim.log
! grep -Eq '^(FAIL|TIMEOUT|CLA UNIT FAIL|CLA UNIT TIMEOUT)' cla_sim.log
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
echo 'STEP1 G4 UNIT + CLA + FULL + WAVE PASS (simulation only).'

