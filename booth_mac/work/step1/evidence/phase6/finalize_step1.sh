#!/usr/bin/env bash
# Step1 final evidence check only; Step0 remains immutable.
set -eo pipefail
umask 077
export LC_ALL=C
root="$HOME/booth_mac"
base="$root/evidence/phase6_step1"
work="$root/step1_work"
selected=$1
last=$2
shift 2
exec 9>"$base/flow.lock"
flock -n 9 || exit 2
ps -u "$(id -u)" -o pid,ppid,stat,comm
if pgrep -u "$(id -u)" -x 'make|openroad|yosys|klayout'; then exit 2; fi
cd "$root"
sha256sum -c evidence/phase4/expected_phase4_inputs.sha256
for v in s0_01_p2p00 s0_02_p1p70 s0_03_p1p45 s0_04_p1p40 s0_03_p1p45_sta_01; do
 echo "PARENT_ARCHIVE_CHECK $v"
 (cd "$root/evidence/phase5/$v"; sha256sum -c evidence.sha256; if [ -s native_source_hashes.log ]; then sha256sum -c native_source_hashes.log; fi)
done
cmp "$root/phase5_work/orfs/seq/constraint.sdc" "$root/evidence/phase5/s0_03_p1p45/inputs/orfs/seq/constraint.sdc"
echo "PARENT_PHYSICAL_SDC"
sha256sum "$root/phase5_work/orfs/seq/constraint.sdc"
cd "$work"
sha256sum -c "$base/expected_step1_inputs.sha256"
(cd "$base/functional"; sha256sum -c evidence.sha256)
for v in "$@"; do
 [[ "$v" =~ ^s1_[0-9]+_p[0-9]+p[0-9]{2}(_retry[0-9]+)?(_sta_[0-9]+)?$ ]] || exit 2
 echo "STEP1_ARCHIVE_CHECK $v"
 (cd "$base/$v"; sha256sum -c evidence.sha256)
 if [ -s "$base/$v/native_source_hashes.log" ]; then
  (cd "$base/$v"; sha256sum -c native_source_hashes.log)
 fi
 if [ -s "$base/$v/final_native_source_hashes.log" ]; then
  (cd "$base/$v"; sha256sum -c final_native_source_hashes.log)
 fi
done
if [ "$selected" != none ]; then
 [[ "$selected" =~ ^s1_[0-9]+_p[0-9]+p[0-9]{2}(_retry[0-9]+)?$ ]] || exit 2
 cmp orfs/seq/constraint.sdc "$base/$last/inputs/orfs/seq/constraint.sdc"
 cp "$base/$selected/inputs/orfs/seq/constraint.sdc" orfs/seq/constraint.sdc
 cmp orfs/seq/constraint.sdc "$base/$selected/inputs/orfs/seq/constraint.sdc"
 echo SELECTED_STEP1_PHYSICAL_SDC
 sha256sum orfs/seq/constraint.sdc
 grep -n 'set clk_period' orfs/seq/constraint.sdc
 tail -n 1 orfs/seq/constraint.sdc
fi
echo PART1_NATIVE_CHECK
cd "$HOME/adder_demo"
sha256sum orfs/results/nangate45/adder4/clk_2p0/6_final.gds orfs/reports/nangate45/adder4/clk_2p0/6_finish.rpt orfs/results/nangate45/adder4/clk_1p0/6_final.gds orfs/reports/nangate45/adder4/clk_1p0/6_finish.rpt
echo STEP1_FINAL_PRESERVATION_OK

