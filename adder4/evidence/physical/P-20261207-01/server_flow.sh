#!/usr/bin/env bash
# Approved Part 1 only: official sequential RTL-to-GDS flow on the course server.
set -eo pipefail
umask 077
variant=$1
case "$variant" in
    clk_2p0|clk_1p0) ;;
    *) echo "Invalid Part 1 variant"; exit 2 ;;
esac
cd "$HOME/adder_demo"
root="$PWD"
ev="$root/evidence/$variant"
test -d "$ev/inputs"
test ! -e "$ev/flow.log"
test ! -e "$ev/make_exit.txt"
for kind in results reports logs objects; do
    test ! -e "orfs/$kind/nangate45/adder4/$variant"
done
test -s evidence/functional/simulation.log
grep -Fx 'ALL TESTS PASSED' evidence/functional/simulation.log
if grep -F FAIL evidence/functional/simulation.log; then exit 2; fi

ps -u "$(id -u)" -o pid,ppid,stat,comm | tee "$ev/own_jobs_before.log"
if pgrep -u "$(id -u)" -x 'make|openroad|yosys|klayout' > "$ev/own_orfs_jobs_before.txt"; then
    echo "Existing own ORFS-related process; not starting another run."
    exit 2
fi

# Use only the verified working copy; original PC SDC remains unchanged.
if [ "$variant" = clk_1p0 ]; then
    grep -Fx 'make exit = 0' evidence/clk_2p0/make_exit.txt
    test -s evidence/clk_2p0/6_final.gds
    test -s evidence/clk_2p0/6_finish.rpt
    cmp -s orfs/constraint.sdc evidence/clk_2p0/inputs/constraint.sdc
    set +e
    diff -u orfs/constraint.sdc scripts/constraint_1p0.sdc > "$ev/sdc_period.diff"
    diff_exit=$?
    set -e
    test "$diff_exit" -eq 1
    cat "$ev/sdc_period.diff"
    # Local and remote manifests verify the exact pre-planned, period-only SDC.
    cp scripts/constraint_1p0.sdc orfs/constraint.sdc
fi
sha256sum -c "scripts/expected_$variant.sha256" | tee "$ev/source_check.log"
cp rtl/adder4.v tb/tb_adder4.v orfs/config.mk orfs/constraint.sdc "$ev/inputs/"
sha256sum "$ev"/inputs/* | tee "$ev/inputs_sha256.log"
grep -n 'set clk_period' orfs/constraint.sdc | tee "$ev/period.log"
source /home/OpenROAD-flow-scripts/env.sh
cd "$root/orfs"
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

res="$PWD/results/nangate45/adder4/$variant"
rpt="$PWD/reports/nangate45/adder4/$variant"
logs="$PWD/logs/nangate45/adder4/$variant"
test -s "$res/6_final.gds"
test -s "$rpt/6_finish.rpt"
cp "$res/6_final.gds" "$rpt/6_finish.rpt" "$ev/"
sha256sum "$res/6_final.gds" "$rpt/6_finish.rpt" > "$ev/native_source_hashes.log"
mkdir "$ev/stage_logs" "$ev/synth_netlist"
cp -a "$logs/." "$ev/stage_logs/"
for name in 6_report.log 6_report.json; do
    if [ -s "$logs/$name" ]; then cp "$logs/$name" "$ev/"; else echo "Missing $name" >> "$ev/artifact_checks.log"; fi
done
for netlist in "$res"/1*.v; do
    if [ -f "$netlist" ]; then cp "$netlist" "$ev/synth_netlist/"; fi
done
ls -lh "$res/6_final.gds" "$rpt/6_finish.rpt" | tee -a "$ev/artifact_checks.log"
ps -u "$(id -u)" -o pid,ppid,stat,comm | tee "$ev/own_jobs_after.log"
cd "$ev"
find . -type f ! -name evidence.sha256 -print0 | sort -z | xargs -0 sha256sum > evidence.sha256
echo "FLOW COMPLETE: $variant; timing status must be separately judged from final report."
