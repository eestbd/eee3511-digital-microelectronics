#!/usr/bin/env bash
# Phase 2 preflight: server-side functional regression of frozen G2 inputs.
set -eo pipefail
umask 077
cd "$HOME/adder_demo"
ev="$PWD/evidence/functional"
test ! -e "$ev/simulation.log"
mkdir -p "$ev/inputs"
sha256sum -c scripts/expected_clk_2p0.sha256 | tee "$ev/source_check.log"
cp rtl/adder4.v tb/tb_adder4.v orfs/config.mk orfs/constraint.sdc "$ev/inputs/"
export PATH="$PATH:/opt/oss-cad-suite/bin"
iverilog -V > "$ev/iverilog_version.log" 2>&1
vvp -V > "$ev/vvp_version.log" 2>&1
run_log() {
    local name=$1
    shift
    set +e
    "$@" 2>&1 | tee "$ev/$name.log"
    local exits=( "${PIPESTATUS[@]}" )
    set -e
    printf 'exit=%s\ntee_exit=%s\n' "${exits[0]}" "${exits[1]}" > "$ev/$name.exit.txt"
    test "${exits[0]}" -eq 0 && test "${exits[1]}" -eq 0
}
run_log rtl_syntax iverilog -g2005 -s adder4 -tnull rtl/adder4.v
run_log compile iverilog -g2005 -s tb_adder4 -o sim/tb_adder4.vvp tb/tb_adder4.v rtl/adder4.v
run_log simulation vvp -n sim/tb_adder4.vvp
grep -Fx 'PASS: 3 + 5 = 8' "$ev/simulation.log"
grep -Fx 'PASS: 15 + 15 = 30' "$ev/simulation.log"
grep -Fx 'ALL TESTS PASSED' "$ev/simulation.log"
if grep -F 'FAIL' "$ev/simulation.log"; then exit 2; fi
test -s sim/adder4.vcd
cp sim/adder4.vcd sim/tb_adder4.vvp "$ev/"
cd "$ev"
find . -type f ! -name evidence.sha256 -print0 | sort -z | xargs -0 sha256sum > evidence.sha256
echo "SERVER FUNCTIONAL PASS"
