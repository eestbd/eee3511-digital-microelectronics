# Step 1 same-period diagnostic: 1.45 ns

**Measured comparison only:** Step 0 selected baseline `s0_03_p1p45` and Step 1 first trial `s1_01_p1p45` both used 1.45 ns target. This is not a Step 1 Tmin or final gain claim. Step 1 final selected variant will be determined by the full measured sweep.

## Archive and measurement evidence

- Independent rehash of raw manifests: Step 0 **85/85**, Step 1 **97/97**.
- Step 1 actual structural synthesis audit PASS: `audit_synth_step1.py` verified exact CLA source, unchanged Booth encoder/top/TB/config, 3 RTL frontend sources, 2 adder hierarchy AST derives, ABC area script, mapped primitive cells and preserved register stems.
- Both trials: native `6_report.json` setup and hold violation counts 0/0. Area is the actual `6_report.log` Design area, not die area or speculative gate-count estimate.

| Measured item | Step 0 (1.45 ns) | Step 1 (1.45 ns) |
|---|---:|---:|
| Global setup worst slack, exact JSON (ns) | +0.00155953 | +0.507517 |
| Global hold worst slack, exact JSON (ns) | +0.111559 | +0.110767 |
| Native Design area (um^2) | 2207 | 2095 |
| Synthesized mapped cell instances | 1195 | 1413 |
| Final netlist total cell instances, including filler/tap | 2926 | 3241 |
| Mapped DFFR_X1 instances | 129 | 129 |
| Global max path, launch -> capture | op_r[0] -> Result[9] | op_r[1] -> Result[14] |
| Global max path combinational output-pin arcs after launch Q | 82 | 18 |
| Global max path receiver-pin interconnect arcs | 83 | 19 |
| Global max path NAND2-family arcs | 72 | 8 |
| Of those, NAND2_X4 arcs | 69 | 6 |

The area change at the same 1.45 ns period is -112 um^2 (-5.075%), despite more synthesized cell instances. No claim is made that the measured area change will persist at the selected lower Tmin. Area depends on cell size/type and physical synthesis/repair, not instance count alone.

## Observed path structure change

The two global maximum paths were independently counted from the `finish report_checks -path_delay max` block of each native `6_finish.rpt` and every post-launch cell pin/type was checked against the respective final mapped `6_final.v`. Arc counts exclude the start FF clock-to-Q and launch/capture clock paths.

Step 0's actual 82 combinational-output arcs include 69 NAND2_X4, one NAND2_X1 and two NAND2_X2. The high concentration of serial NAND2 logic is consistent with its frozen bit-by-bit carry chain and DONE saturation/result-selection logic.

Step 1's actual path contains 18 combinational-output arcs:

| Mapped cell | Path count |
|---|---:|
| NAND2_X4 | 6 |
| NAND2_X1 | 1 |
| NAND2_X2 | 1 |
| NAND4_X4 | 1 |
| INV_X1 / INV_X2 / INV_X4 | 1 each |
| OR2_X1 | 2 |
| OAI21_X1 | 1 |
| AOI21_X1 / AOI21_X4 | 1 each |
| XNOR2_X1 | 1 |

The path enters the operation/decode logic from op_r[1], passes through a shorter connected NAND/AOI/OAI network, then saturation/result selection to Result[14]. For example, actual mapped net connections include:

- `_2134_/ZN` = `_0183_` feeding `_2148_/A1`.
- `_2148_/ZN` = `_0197_` feeding `_2155_/A1`.
- `_2155_/ZN` = `_0204_` feeding `_2164_/A1`.
- `_2164_/ZN` = `_0213_` feeding `_2174_/A1` (NAND4_X4).
- The native timing path reports `_2174_/ZN` driving a fanout of 40, then the actual path continues through NAND2/INV/NAND2/AOI21 to the capture D pin.

The common CLA source computes internal block carries from expanded P/G expressions and ripples only between block boundaries. The observed mapped global path shortening (82 -> 18 arcs; NAND2 family 72 -> 8) is **consistent with** reduced serial carry depth from the single approved architecture change. The flattened and optimized mapped netlist mixes control, carry and saturation logic; no individual mapped gate is claimed to represent one exact RTL CLA boundary without a preserved correspondence.

**Precision limitation:** the native `6_finish.rpt` prints path increments rounded to 0.01 ns; those row sums are not an exact logic/wire delay decomposition. A selected-variant six-decimal supplemental STA must provide that split. The official `6_report.json` exact slack above is authoritative for Timing classification.

Sources (preserved raw archives):

- `booth_mac/work/step0/evidence/phase5/s0_03_p1p45/`: `6_finish.rpt`, `6_report.json`, `6_report.log`, `synth_netlist/1_synth.v`, `final_native/6_final.v`.
- `booth_mac/work/step1/evidence/phase6/s1_01_p1p45/`: same filenames (Step 1 actual first trial).

No RTL, TB, SDC, config, baseline or raw evidence changed during this analysis. No server or synthesis run was executed by this read-only analysis.
