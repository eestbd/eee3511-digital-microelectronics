#!/usr/bin/env bash
set -eo pipefail
umask 077
export LC_ALL=C
root="$HOME/booth_mac"
base="$root/evidence/phase5"
work="$root/phase5_work"
exec 9>"$base/flow.lock"
flock -n 9 || exit 2
ps -u "$(id -u)" -o pid,ppid,stat,comm
if pgrep -u "$(id -u)" -x 'make|openroad|yosys|klayout'; then exit 2; fi
cd "$root"
sha256sum -c evidence/phase4/expected_phase4_inputs.sha256
cd "$work"
sha256sum -c "$base/reference/expected_frozen.sha256"
for v in s0_01_p2p00 s0_02_p1p70 s0_03_p1p45 s0_04_p1p40 s0_03_p1p45_sta_01; do
    echo "ARCHIVE_CHECK $v"
    (cd "$base/$v"; sha256sum -c evidence.sha256)
done
for v in s0_01_p2p00 s0_02_p1p70 s0_03_p1p45 s0_04_p1p40; do
    echo "NATIVE_CHECK $v"
    (cd "$base/$v"; sha256sum -c native_source_hashes.log)
done
# Restore physical-only active work SDC from selected valid PASS run.
# The original and Phase4 functional SDC are never touched.
cmp orfs/seq/constraint.sdc "$base/s0_04_p1p40/inputs/orfs/seq/constraint.sdc"
cp "$base/s0_03_p1p45/inputs/orfs/seq/constraint.sdc" orfs/seq/constraint.sdc
cmp orfs/seq/constraint.sdc "$base/s0_03_p1p45/inputs/orfs/seq/constraint.sdc"
echo 'SELECTED_PASS_SDC (physical working copy)'
sha256sum orfs/seq/constraint.sdc
grep -n 'set clk_period' orfs/seq/constraint.sdc
tail -n 1 orfs/seq/constraint.sdc
echo 'PART1_NATIVE_CHECK'
cd "$HOME/adder_demo"
sha256sum orfs/results/nangate45/adder4/clk_2p0/6_final.gds orfs/reports/nangate45/adder4/clk_2p0/6_finish.rpt orfs/results/nangate45/adder4/clk_1p0/6_final.gds orfs/reports/nangate45/adder4/clk_1p0/6_finish.rpt
echo 'FINAL_PRESERVATION_OK'

