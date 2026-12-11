#!/usr/bin/env bash
# Step3 G4: frozen common TB/frozen CLA units and supplemental cycle repartition test, no ORFS.
set -eo pipefail
umask 077
export LC_ALL=C
root="$HOME/booth_mac"
base="$root/evidence/phase6_step3"
work="$root/step3_work"
parent="$root/evidence/phase6_step2/s2_02_p0p70"
parent_functional="$root/evidence/phase6_step2/functional"
ev="$base/functional"
test ! -e "$ev"
exec 9>"$base/flow.lock"
flock -n 9 || exit 2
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
# Validate archive, exact candidate manifest, and byte-exact prior sources.
test "$(wc -l < "$parent/evidence.sha256")" -eq 97
printf '%s  %s\n' eb1af3c0aee28218d8c0547fd4258fe6d7b0164dc66132ecbdeb80774502b4ce "$parent/evidence.sha256" | sha256sum -c - >/dev/null
(cd "$parent"; sha256sum -c evidence.sha256) >/dev/null
test "$(wc -l < "$parent_functional/evidence.sha256")" -eq 55
printf '%s  %s\n' f26e69c791f792b2e3f3d29e317eac4bb4a6121cd3a17f04ed451fbd74c09bbf "$parent_functional/evidence.sha256" | sha256sum -c - >/dev/null
(cd "$parent_functional"; sha256sum -c evidence.sha256) >/dev/null
cd "$work"
test "$(wc -l < "$base/expected_step3_inputs.sha256")" -eq 5
for p in rtl/adder.v rtl/booth_enc.v rtl/booth_mac_seq.v tb/tb_booth_mac.v orfs/seq/config.mk; do
    test "$(awk -v p="$p" '$2 == p {n++} END {print n+0}' "$base/expected_step3_inputs.sha256")" -eq 1
done
sha256sum -c "$base/expected_step3_inputs.sha256" | tee "$ev/source_check.log"
for p in rtl/adder.v rtl/booth_enc.v tb/tb_booth_mac.v orfs/seq/config.mk; do
    cmp "$p" "$parent/inputs/$p"
done
if cmp -s rtl/booth_mac_seq.v "$parent/inputs/rtl/booth_mac_seq.v"; then
    echo 'Expected approved top cycle repartition absent'; exit 2
fi
printf '%s  %s\n' c161819973779ba5d14067c3624f14508269f482aadaf1171099429dc9b2ccd3 "$base/reference/constraint_parent.sdc" | sha256sum -c - >/dev/null
cmp orfs/seq/constraint.sdc "$base/reference/constraint_parent.sdc"
cmp orfs/seq/constraint.sdc "$parent/inputs/orfs/seq/constraint.sdc"
cd "$base"
sha256sum -c functional_inputs.sha256 | tee "$ev/unit_source_check.log"
cmp tb_block_cla.v "$parent_functional/inputs/tb_block_cla.v"
cmp tb_step0_units.v "$parent_functional/inputs/tb_step0_units.v"
mkdir -p "$ev/inputs/rtl" "$ev/inputs/tb" "$ev/inputs/orfs/seq"
cp "$work"/rtl/*.v "$ev/inputs/rtl/"
cp "$work/tb/tb_booth_mac.v" "$ev/inputs/tb/"
cp "$work"/orfs/seq/{config.mk,constraint.sdc} "$ev/inputs/orfs/seq/"
cp "$base"/{tb_step0_units.v,tb_block_cla.v,tb_step3_schedule.v,expected_step3_inputs.sha256,functional_inputs.sha256,server_run_functional_step3.sh} "$ev/inputs/"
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
run_log adder17_elaboration iverilog -g2005 -Wall -s adder -P adder.W=17 -tnull inputs/rtl/adder.v
run_log adder32_elaboration iverilog -g2005 -Wall -s adder -P adder.W=32 -tnull inputs/rtl/adder.v
run_log adder41_elaboration iverilog -g2005 -Wall -s adder -P adder.W=41 -tnull inputs/rtl/adder.v
run_log top_elaboration iverilog -g2005 -Wall -s booth_mac_seq -tnull inputs/rtl/*.v
run_log unit_compile iverilog -g2005 -Wall -s tb_step0_units -o unit.vvp inputs/tb_step0_units.v inputs/rtl/adder.v inputs/rtl/booth_enc.v
run_log unit_sim vvp -n unit.vvp
grep -Fx 'UNIT SUMMARY PLANNED=28 EXECUTED=28 PASS=28 FAIL=0 TIMEOUT=0' unit_sim.log
grep -Fx 'UNIT SUITE PASS' unit_sim.log
if grep -Eq '^(FAIL|TIMEOUT|UNIT FAIL|UNIT TIMEOUT)' unit_sim.log; then echo "Unexpected FAIL/TIMEOUT marker"; exit 2; fi
run_log cla_compile iverilog -g2005 -Wall -s tb_block_cla -o cla.vvp inputs/tb_block_cla.v inputs/rtl/adder.v
run_log cla_sim vvp -n cla.vvp
grep -Fx 'CLA UNIT SUMMARY PLANNED=50724 EXECUTED=50724 PASS=50724 FAIL=0 TIMEOUT=0 WIDTHS_PASS=19 WIDTHS_TOTAL=19' cla_sim.log
grep -Fx 'CLA UNIT SUITE PASS' cla_sim.log
if grep -Eq '^(FAIL|TIMEOUT|CLA UNIT FAIL|CLA UNIT TIMEOUT)' cla_sim.log; then echo "Unexpected FAIL/TIMEOUT marker"; exit 2; fi
run_log full_compile iverilog -g2005 -Wall -s tb_booth_mac -o full.vvp inputs/tb/tb_booth_mac.v inputs/rtl/*.v
run_log full_sim vvp -n full.vvp
grep -Fx 'PASS 34045  FAIL 0  TIMEOUT 0' full_sim.log
grep -Fx 'ASSERTIONS PLANNED=34045 EXECUTED=34045' full_sim.log
grep -Fx 'FULL SUITE PASS' full_sim.log
if grep -Eq '^(FAIL|TIMEOUT)' full_sim.log; then echo "Unexpected FAIL/TIMEOUT marker"; exit 2; fi
run_log wave_compile iverilog -g2005 -Wall -DDUMP -s tb_booth_mac -o wave.vvp inputs/tb/tb_booth_mac.v inputs/rtl/*.v
run_log wave_sim vvp -n wave.vvp +WAVE_ONLY
grep -Fx 'PASS 31  FAIL 0  TIMEOUT 0' wave_sim.log
grep -Fx 'ASSERTIONS PLANNED=31 EXECUTED=31' wave_sim.log
grep -Fx 'WAVE SUITE PASS' wave_sim.log
if grep -Eq '^(FAIL|TIMEOUT)' wave_sim.log; then echo "Unexpected FAIL/TIMEOUT marker"; exit 2; fi
test -s tb.vcd
run_log schedule_compile iverilog -g2005 -Wall -s tb_step3_schedule -o schedule.vvp inputs/tb_step3_schedule.v inputs/rtl/*.v
run_log schedule_sim vvp -n schedule.vvp
grep -Fx 'STEP3_SCHEDULE_SUMMARY E0_VECTORS=262144 FULL=1175 ABORT=2 RESETS=3 SCHEDULE_CHECKS=141192 FAIL=0 TIMEOUT=0' schedule_sim.log
grep -Fx 'STEP3_SCHEDULE_PASS' schedule_sim.log
if grep -Eq '^(FAIL|TIMEOUT|STEP3_SCHEDULE_FAIL)' schedule_sim.log; then echo "Unexpected FAIL/TIMEOUT marker"; exit 2; fi
echo 'STEP3 G4 UNIT + CLA + FULL + WAVE + SCHEDULE PASS (simulation only).'

