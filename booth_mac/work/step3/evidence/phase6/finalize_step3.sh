#!/usr/bin/env bash
# Step3 final evidence check only; all prior Steps remain immutable.
set -eo pipefail
umask 077
export LC_ALL=C
root="$HOME/booth_mac"
base="$root/evidence/phase6_step3"
work="$root/step3_work"
selected=$1
last=$2
shift 2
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
parent_base="$root/evidence/phase6_step1"
parent_work="$root/step1_work"
echo "STEP1_PARENT_FUNCTIONAL"
printf '%s  %s\n' 87a72ba3386a9e0ffd0ba125438e2fc8a93fc5617f1c13768c2e8d52d7954014 "$parent_base/functional/evidence.sha256" | sha256sum -c -
test "$(wc -l < "$parent_base/functional/evidence.sha256")" -eq 55
(cd "$parent_base/functional"; sha256sum -c evidence.sha256)
for v in s1_01_p1p45 s1_02_p1p25 s1_03_p1p05 s1_04_p0p90 s1_05_p0p85 s1_06_p0p80 s1_07_p0p75 s1_08_p0p70 s1_07_p0p75_sta_01; do
 echo "STEP1_PARENT_ARCHIVE_CHECK $v"
 (cd "$parent_base/$v"; sha256sum -c evidence.sha256;
   if [ -s native_source_hashes.log ]; then sha256sum -c native_source_hashes.log; fi;
   if [ -s final_native_source_hashes.log ]; then sha256sum -c final_native_source_hashes.log; fi)
done
printf '%s  %s\n' d03cf0e80762d03743bc52c653e6c4e2947ec4155b4690d3ae3c2d11e5f7b64c "$parent_base/s1_07_p0p75/evidence.sha256" | sha256sum -c -
test "$(wc -l < "$parent_base/s1_07_p0p75/evidence.sha256")" -eq 97
(cd "$parent_work"; sha256sum -c "$parent_base/expected_step1_inputs.sha256")
cmp "$parent_work/orfs/seq/constraint.sdc" "$parent_base/s1_07_p0p75/inputs/orfs/seq/constraint.sdc"
echo "STEP1_PARENT_PHYSICAL_SDC"
sha256sum "$parent_work/orfs/seq/constraint.sdc"
parent2_base="$root/evidence/phase6_step2"
parent2_work="$root/step2_work"
echo "STEP2_PARENT_FUNCTIONAL"
printf '%s  %s\n' f26e69c791f792b2e3f3d29e317eac4bb4a6121cd3a17f04ed451fbd74c09bbf "$parent2_base/functional/evidence.sha256" | sha256sum -c -
test "$(wc -l < "$parent2_base/functional/evidence.sha256")" -eq 55
(cd "$parent2_base/functional"; sha256sum -c evidence.sha256)
for v in s2_01_p0p75 s2_02_p0p70 s2_03_p0p65 s2_02_p0p70_sta_01; do
 echo "STEP2_PARENT_ARCHIVE_CHECK $v"
 (cd "$parent2_base/$v"; sha256sum -c evidence.sha256;
   if [ -s native_source_hashes.log ]; then sha256sum -c native_source_hashes.log; fi;
   if [ -s final_native_source_hashes.log ]; then sha256sum -c final_native_source_hashes.log; fi)
done
printf '%s  %s\n' eb1af3c0aee28218d8c0547fd4258fe6d7b0164dc66132ecbdeb80774502b4ce "$parent2_base/s2_02_p0p70/evidence.sha256" | sha256sum -c -
test "$(wc -l < "$parent2_base/s2_02_p0p70/evidence.sha256")" -eq 97
(cd "$parent2_work"; sha256sum -c "$parent2_base/expected_step2_inputs.sha256")
cmp "$parent2_work/orfs/seq/constraint.sdc" "$parent2_base/s2_02_p0p70/inputs/orfs/seq/constraint.sdc"
echo "STEP2_PARENT_PHYSICAL_SDC"
sha256sum "$parent2_work/orfs/seq/constraint.sdc"
cd "$work"
sha256sum -c "$base/expected_step3_inputs.sha256"
(cd "$base/functional"; sha256sum -c evidence.sha256)
for v in "$@"; do
 [[ "$v" =~ ^s3_[0-9]+_p[0-9]+p[0-9]{2}(_retry[0-9]+)?(_sta_[0-9]+)?$ ]] || exit 2
 echo "STEP3_ARCHIVE_CHECK $v"
 (cd "$base/$v"; sha256sum -c evidence.sha256)
 if [ -s "$base/$v/native_source_hashes.log" ]; then
  (cd "$base/$v"; sha256sum -c native_source_hashes.log)
 fi
 if [ -s "$base/$v/final_native_source_hashes.log" ]; then
  (cd "$base/$v"; sha256sum -c final_native_source_hashes.log)
 fi
done
if [ "$selected" != none ]; then
 [[ "$selected" =~ ^s3_[0-9]+_p[0-9]+p[0-9]{2}(_retry[0-9]+)?$ ]] || exit 2
 cmp orfs/seq/constraint.sdc "$base/$last/inputs/orfs/seq/constraint.sdc"
 cp "$base/$selected/inputs/orfs/seq/constraint.sdc" orfs/seq/constraint.sdc
 cmp orfs/seq/constraint.sdc "$base/$selected/inputs/orfs/seq/constraint.sdc"
 echo SELECTED_STEP3_PHYSICAL_SDC
 sha256sum orfs/seq/constraint.sdc
 grep -n 'set clk_period' orfs/seq/constraint.sdc
 tail -n 1 orfs/seq/constraint.sdc
fi
echo PART1_NATIVE_CHECK
cd "$HOME/adder_demo"
sha256sum orfs/results/nangate45/adder4/clk_2p0/6_final.gds orfs/reports/nangate45/adder4/clk_2p0/6_finish.rpt orfs/results/nangate45/adder4/clk_1p0/6_final.gds orfs/reports/nangate45/adder4/clk_1p0/6_finish.rpt
echo STEP3_FINAL_PRESERVATION_OK

