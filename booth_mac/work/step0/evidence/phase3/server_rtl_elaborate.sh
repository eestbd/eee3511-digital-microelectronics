#!/usr/bin/env bash
# Phase 3 RTL-only verification; do not run vvp or ORFS here.
set -eo pipefail
umask 077
cd "$HOME/booth_mac"
ev="$PWD/evidence/phase3"
test ! -e "$ev/rtl_check.vvp"
test ! -e "$ev/evidence.sha256"
test ! -e "$ev/top_compile.log"
export PATH="$PATH:/opt/oss-cad-suite/bin"
command -v iverilog vvp > "$ev/tools.log"
iverilog -V > "$ev/iverilog_version.log" 2>&1
sha256sum -c scripts/expected_work_inputs.sha256 | tee "$ev/source_check.log"
mkdir -p "$ev/rtl_snapshot"
cp rtl/*.v "$ev/rtl_snapshot/"
run_log() {
    local name=$1
    shift
    printf '%s' "$*" > "$ev/$name.command.txt"
    printf '\n' >> "$ev/$name.command.txt"
    set +e
    "$@" 2>&1 | tee "$ev/$name.log"
    local exits=( "${PIPESTATUS[@]}" )
    set -e
    printf 'exit=%s\ntee_exit=%s\n' "${exits[0]}" "${exits[1]}" > "$ev/$name.exit.txt"
    test "${exits[0]}" -eq 0 && test "${exits[1]}" -eq 0
}
run_log encoder_elaboration iverilog -g2005 -Wall -s booth_enc -tnull rtl/booth_enc.v
run_log adder32_elaboration iverilog -g2005 -Wall -s adder -P adder.W=32 -tnull rtl/adder.v
run_log adder41_elaboration iverilog -g2005 -Wall -s adder -P adder.W=41 -tnull rtl/adder.v
run_log top_compile iverilog -g2005 -Wall -s booth_mac_seq -o "$ev/rtl_check.vvp" rtl/*.v
test -s "$ev/rtl_check.vvp"
cd "$ev"
find . -type f ! -name evidence.sha256 -print0 | sort -z | xargs -0 sha256sum > evidence.sha256
echo "RTL-ONLY ELABORATION PASS; no vvp or ORFS execution."
