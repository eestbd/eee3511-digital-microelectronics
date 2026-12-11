# Step 0 Tmin selected routed critical paths - observed analysis

Selected physical baseline: `s0_03_p1p45` (1.45 ns), adjacent 1.40 ns actual Timing FAIL. Supplemental read-only STA: `s0_03_p1p45_sta_01` (OpenROAD v2.0-24135-gb57dad1, 2 threads, actual same-variant final ODB/SDC/SPEF with standard Nangate45 liberty and propagated core_clock).

## Integrity and timing consistency

- ORFS baseline archive manifest 85/85 and supplemental STA archive manifest 9/9 SHA256 checks passed; all actual supplemental input hashes (three final native files and critical_paths.tcl) matched PC archives. Actual OpenROAD/tee and runner exits 0. STA log ends SUPPLEMENTAL_STA_COMPLETE.
- Official final JSON setup slack +0.00155953 ns, hold +0.111559 ns. Supplemental STA six-decimal global worst setup +0.001560 ns (rounded consistent with precise JSON), hold +0.111559 ns (identical). Official JSON counts setup/hold = 0. Whole-design max/min and targeted reports are distinct; do not replace the official final timing verdict with targeted paths.
- Reproducible read-only parser `parse_critical_paths.py` verifies both manifests, the actual native inputs, exact slack rounding and every post-launch pin/cell type against the actual final mapped Verilog (`s0_03_p1p45/final_native/6_final.v`). It successfully extracted 43 actual paths in 11 report groups. Full extracted table: `critical_path_paths.csv`.

## Worst path per global/targeted report

All timing quantities below are ns and come from six-decimal actual STA. Register base names are abbreviated; exact physical instance/pin names remain in the raw log and CSV.

| Report group | Start -> End | Arrival | Required | Slack | Launch clock | Clock->Q | Comb. arc delay | Wire arc delay | Comb. arcs |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GLOBAL_MAX_SETUP | op_r[0] -> Result[9] | 1.520713 | 1.522272 | 0.001560 | 0.104169 | 0.112729 | 1.257347 | 0.046474 | 82 |
| GLOBAL_MIN_HOLD | cnt[2] -> cnt[2] | 0.222906 | 0.111348 | 0.111559 | 0.105240 | 0.091182 | 0.026368 | 0.000115 | 2 |
| CALC_ALL_TO_R | q[1] -> R[31] | 1.492699 | 1.515331 | 0.022632 | 0.105196 | 0.111604 | 1.267010 | 0.008893 | 68 |
| CALC_PP_Q_TO_R | q[1] -> R[31] | 1.492699 | 1.515331 | 0.022632 | 0.105196 | 0.111604 | 1.267010 | 0.008893 | 68 |
| CALC_PP_S_TO_R | S[1] -> R[31] | 1.449472 | 1.515331 | 0.065859 | 0.104008 | 0.110634 | 1.225445 | 0.009390 | 68 |
| CALC_R_FEEDBACK | R[1] -> R[31] | 1.339832 | 1.515331 | 0.175499 | 0.104240 | 0.082103 | 1.145206 | 0.008287 | 66 |
| DONE_ALL_TO_RESULT | op_r[0] -> Result[9] | 1.520713 | 1.522272 | 0.001560 | 0.104169 | 0.112729 | 1.257347 | 0.046474 | 82 |
| DONE_R_TO_RESULT | R[2] -> Result[20] | 1.487616 | 1.520406 | 0.032790 | 0.104623 | 0.084155 | 1.276927 | 0.021910 | 81 |
| DONE_OP_TO_RESULT | op_r[0] -> Result[9] | 1.520713 | 1.522272 | 0.001560 | 0.104169 | 0.112729 | 1.257347 | 0.046474 | 82 |
| DONE_RESULT_FEEDBACK | Result[0] -> Result[20] | 1.443754 | 1.520406 | 0.076652 | 0.104687 | 0.070558 | 1.246568 | 0.021941 | 81 |

Delay split method: From each full_clock_expanded data-path block, isolate source FF Q/QN launch row. Its Time minus its incremental Delay is launch clock-network latency; its incremental Delay is clock->Q. Subsequent output-pin delay rows (fanout/cap columns) sum to combinational cell arc delay, and subsequent receiver-input-pin delay rows (no fanout/cap columns, including capture D) sum to interconnect/wire delay. Capture clock path and setup/hold required-time terms are excluded from data-path delay sums. Every counted pin and cell type is independently matched against the selected final netlist. The sums use rounded six-decimal report entries, so a few fs of cumulative residual are expected. See CSV arc_sum_residual_ns.

For the actual worst setup path, 1.257347 ns combinational cell arcs and 0.046474 ns interconnect arcs comprise the post-Q to D propagation; **96.44%** of that source-Q-to-capture-D delay is cell arcs. Separate launch clock 0.104169 ns and clock->Q 0.112729 ns; summed arrival 1.520719 ns vs actual printed 1.520713 ns (rounding residual -0.000006 ns = -6 fs). This does not count or allocate capture clock latency to data-path logic.

## Global near-critical setup paths (top 5 distinct endpoints)

| Rank | Start -> End | Arrival ns | Required ns | Slack ns |
|---:|---|---:|---:|---:|
| 1 | op_r[0] -> Result[9] | 1.520713 | 1.522272 | 0.001560 |
| 2 | op_r[0] -> Result[11] | 1.517590 | 1.520860 | 0.003270 |
| 3 | op_r[0] -> Result[0] | 1.517721 | 1.521578 | 0.003857 |
| 4 | op_r[0] -> Result[10] | 1.518036 | 1.522406 | 0.004371 |
| 5 | op_r[0] -> Result[20] | 1.515435 | 1.520406 | 0.004971 |

## Actual physical bottleneck mapped to RTL

- Whole-design worst setup launch/capture: **op_r[0] -> Result[9]**, core_clock rising edge, 82 post-launch combinational cell arcs (72 NAND2: 69 X4, 2 X2, 1 X1). The selected period path differs in endpoint from first 2.00 ns run (Result[17]). The physical 1.45 ns log traces op_r[0] -> _1608_ inverter -> place223 BUF_X1 -> _1617_ NAND3 -> _1618_ NAND2 -> _1621_ NOR2 -> _1624_ OAI21 -> _1627_/_1630_/_1633_ etc. serial NAND2 network. Actual final netlist proves _1608_ output _0918_ feeds place223, and _1617_ uses net223 plus op_r[1] and side logic. The propagated chain then reaches _1828_ AOI21 / _1831_ NAND4 to _0204_, which fans through place181 BUF_X16, _2130_/_2131_/_2134_, and _2134_ output _0145_ goes directly to Result[9] D. The measured endpoints, serial carry-related logic and RTL u_final/W41 plus signed saturation/result select support DONE-stage decode/final RCA/output logic as the limiting path. No claim of a formally proven sensitization or pre-mapped gate equivalence is made.
- All five worst global setup paths launch op_r[0] and terminate Result bits, with only 1.560-4.971 ps positive slack. Thus the global DONE bottleneck is not a single isolated endpoint. The CALC worst path q[1] -> R[31] includes the Booth window/encoder, PP selection and W32 carry chain; it has +22.632 ps slack. The gap between measured global DONE and CALC worst slacks is only **21.072 ps**, so CALC is a meaningful near-critical competing path. CALC S[1] -> R[31] and R[1] -> R[31] direct feedback are less tight but explicitly measured; DONE R[2] -> Result[20] and Result[0] -> Result[20] feedback were also separately measured. This evidence distinguishes operand/decode-to-accumulator paths from direct feedback loops. Structural optimization has not been performed.
- Worst hold: cnt[2] -> cnt[2], short two-combinational-arc local feedback path, +0.111559 ns. All four trial hold signed slacks remain positive (and reported final violation counts zero); CTS/GRT explicitly log no hold violations. See `hold_stage_audit.log` for actual stage data, including explicit missing-field markers. A final setup FAIL at 1.40 ns is not a hold FAIL.

Register classifier used actual OpenSTA register Q/QN and D pin objects; matched counts output/data q=32/16, q_prev=2/1, S=64/32, R=64/32, op_r=4/2, Result=80/40. These counts agree with actual final mapped register instances and distinguish both 32-bit CALC and 40-bit Result registers.

Note: this is Phase 5 baseline measurement evidence only. No change to RTL, common TB, synthesis configuration, or timing rules; no Step 1 selection/implementation.
