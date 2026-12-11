#!/usr/bin/env bash
# Supplemental read-only extracted STA, never a second physical implementation.
set -eo pipefail
umask 077
export LC_ALL=C
root="$HOME/booth_mac"
base="$root/evidence/phase6_step3"
variant=$1
tag=$2
[[ "$variant" =~ ^s3_[0-9]+_p[0-9]+p[0-9]+(_retry[0-9]+)?$ ]] || exit 2
[[ "$tag" =~ ^sta_[0-9]+$ ]] || exit 2
ev="$base/${variant}_$tag"
src="$base/$variant"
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
ps -u "$(id -u)" -o pid,ppid,stat,comm | tee "$ev/own_jobs_before.log"
if pgrep -u "$(id -u)" -x 'make|openroad|yosys|klayout'; then exit 2; fi
cd "$src"
sha256sum -c evidence.sha256 > "$ev/raw_trial_hash_check.log"
grep -Fx 'make exit = 0' make_exit.txt
test -s final_native/6_final.odb
test -s final_native/6_final.sdc
test -s final_native/6_final.spef
cp "$base/critical_paths.tcl" "$ev/"
export STA_VARIANT=$variant
export STA_ODB="$src/final_native/6_final.odb"
export STA_SDC="$src/final_native/6_final.sdc"
export STA_SPEF="$src/final_native/6_final.spef"
sha256sum "$STA_ODB" "$STA_SDC" "$STA_SPEF" "$ev/critical_paths.tcl" > "$ev/inputs_sha256.log"
source /home/OpenROAD-flow-scripts/env.sh
openroad -version > "$ev/tool_version.txt"
printf 'nice -n 19 openroad -threads 2 -exit %s\n' "$ev/critical_paths.tcl" > "$ev/command.log"
cd "$ev"
set +e
nice -n 19 openroad -threads 2 -exit "$ev/critical_paths.tcl" 2>&1 | tee "$ev/critical_paths.log"
exits=( "${PIPESTATUS[@]}" )
set -e
printf 'openroad exit = %s\ntee exit = %s\n' "${exits[0]}" "${exits[1]}" > "$ev/sta_exit.txt"
test "${exits[0]}" -eq 0 && test "${exits[1]}" -eq 0
grep -F 'SUPPLEMENTAL' "$ev/critical_paths.log" | head -n 1
echo "Supplemental STA captured."

