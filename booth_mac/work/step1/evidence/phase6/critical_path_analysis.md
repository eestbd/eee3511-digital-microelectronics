# Step 1 selected physical baseline — measured routed critical-path analysis

## 1. Selection and evidence integrity

- Parent: Step 0 selected `s0_03_p1p45`, actual minimum PASS 1.45 ns, adjacent 1.40 ns FAIL.
- Child: Step 1 selected `s1_07_p0p75`, actual minimum PASS 0.75 ns on the tested 0.05 ns grid. The adjacent `s1_08_p0p70` trial completed all flow stages but failed actual setup Timing: exact setup WS -0.0364916 ns, 39 setup violations, setup TNS -1.26662 ns; hold WS +0.0739952 ns, zero hold violations. This is a measured boundary failure, not a flow error or early goal stop.
- Measured frequency: 689.655172 MHz -> 1333.333333 MHz (+93.333333%); native Design area: 2207 -> 2189 um^2 (-0.815587%). For the unchanged external protocol, 9T changes from 13.05 ns to 6.75 ns and 10T from 14.50 ns to 7.50 ns.
- Source audit `synth_audit_selected.log` PASS: approved common 4-bit Block CLA only; exact unchanged Booth/top/TB/config hashes; actual Yosys three RTL frontends and two adder AST derivations; ABC area script; flat mapped cell types and frozen register stems. Synthesized mapped instances 1195 -> 1413, DFFR_X1 129 -> 129. The selected final netlist has 3291 instances including filler/tap cells; this is distinct from reported Design area.
- `parse_critical_paths_step1.py` verified selected raw trial hashes 97/97 and supplemental STA hashes 9/9; actual same-variant 6_final.odb, 6_final.sdc, 6_final.spef and critical_paths.tcl matched supplemental input hashes. Successful OpenROAD/tee exit 0 and supplemental completion were checked.
- Supplementary report extracted 43 actual paths across 11 groups: 38 register-to-register and 5 input-port-to-register. All measured path splits cross-check native mapped pin/type identity and timing arithmetic; exact global worst slacks agree with authoritative native JSON within 6-decimal report rounding.
- Scope: no Step 2 change or experiment. `same_period_1p45_analysis.md` preserves the separate identical-clock Step 0/Step 1 diagnostic; this analysis compares the two **selected measured minimum-PASS variants**, not fixed-layout or same-period timing causality.

## 2. Global setup path

| Reported item | Step 0 selected 1.45 ns | Step 1 selected 0.75 ns |
|---|---:|---:|
| Launch -> capture | op_r[0] -> Result[9] | op_r[0] -> Result[3] |
| Exact global setup WS, native JSON (ns) | +0.00155953 | +0.00884443 |
| Data arrival (6-decimal STA, ns) | 1.520713 | 0.810262 |
| Data required (6-decimal STA, ns) | 1.522272 | 0.819106 |
| Launch clock-network component (ns) | 0.104169 | 0.103884 |
| Launch clock-to-Q (ns) | 0.112729 | 0.118967 |
| Post-launch combinational cell sum (ns) | 1.257347 | 0.575012 |
| Post-launch interconnect pin-increment sum (ns) | 0.046474 | 0.012400 |
| Combinational cell arcs | 82 | 26 |
| Interconnect arcs including receiving D pin | 83 | 27 |
| NAND2 family path arcs | 72 | 15 |
| Of those, NAND2_X4 arcs | 69 | 13 |

The observed selected-variant combinational sum is 54.268% lower, wire sum 73.318% lower and path combinational arc count 68.293% lower. These are comparisons of their actual measured worst paths, not a claim that the same individual path or same layout was timed in both variants. Step 1's selected setup path is still logic-dominated: logic is 97.89% of the post-Q-to-D cell+wire increment sum (separate launch/CQ/clock constraints excluded). Six-decimal row sums can differ by independent rounding: Step 1 sum residual is -0.000001 ns.

### Actual representative mapped path and remaining serial section

Step 1's global max path starts from the registered operation bit op_r[0] and ends at Result[3]/D. Actual mapped netlist examples:

- `_1890_` (INV_X4) input is op_r[0]; `_1892_` (NAND2_X4) combines its output with op_r[1], consistent with operation decode entering DONE datapath.
- `_2003_/ZN` and `_2005_/ZN` are XNOR2_X1 arcs (0.045781 and 0.044613 ns). The following actual path includes INV, NAND2, OAI22 and AOI21 logic; the largest single combinational output increment on this measured path is `_2025_/ZN` (AOI21_X2, 0.049628 ns).
- A remaining connected sequence of **12 consecutive NAND2_X4** arcs `_2026_ -> _2044_ -> _2051_ -> _2070_ -> _2077_ -> _2095_ -> _2102_ -> _2127_ -> _2134_ -> _2148_ -> _2155_ -> _2164_` (sum of observed incremental cell delays 0.169765 ns) feeds `_2174_/A1` (NAND4_X4). All serial ZN-to-next-A1 net names were checked against actual selected `6_final.v`.
- `_2174_/ZN` produces `_0223_`, which reaches `place257` (BUF_X8 output increment 0.040793 ns with 25 loads), then the measured wire arc to `_2500_/A2` is 0.007159 ns (largest incremental interconnect delay on this path). The last three traced combinational cells are `_2500_` NAND3_X1 -> `_2501_` NAND2_X1 -> `_2504_` AOI21_X1, feeding the real D net `_0086_` of Result[3].

All 26 actual combinational path arcs by cell type:

`AOI21_X1:1 AOI21_X2:1 BUF_X8:2 INV_X1:1 INV_X4:1 NAND2_X1:2 NAND2_X4:13 NAND3_X1:1 NAND4_X4:1 OAI22_X1:1 XNOR2_X1:2`.

The frozen CLA uses explicit expanded group P/G and bit-carry equations, with interblock carry still serial; the shorter measured mapped path and remaining series logic are consistent with that structural change. The optimized flattened netlist combines arithmetic, decode, saturation and result selection; the evidence does **not** assign exact individual mapped gates to each RTL block boundary or claim measured isolated per-block delay.

## 3. Global near-critical setup paths (selected Step 1)

| Rank | Actual start -> end | Arrival (ns) | Required (ns) | Slack (ns) | Cell arcs |
|---:|---|---:|---:|---:|---:|
| 1 | op_r[0] -> Result[3] | 0.810262 | 0.819106 | +0.008844 | 26 |
| 2 | op_r[0] -> Result[5] | 0.810279 | 0.819414 | +0.009134 | 26 |
| 3 | op_r[0] -> Result[7] | 0.809572 | 0.819496 | +0.009923 | 26 |
| 4 | op_r[0] -> Result[4] | 0.808892 | 0.819679 | +0.010787 | 26 |
| 5 | op_r[0] -> Result[8] | 0.808415 | 0.821441 | +0.013026 | 26 |

All global top five remain registered operation decode -> DONE Result bits, with very small positive margins. Unlike the separate 1.45 ns diagnostic, the selected Step 1 0.75 ns variant has 26 cell arcs, not 18; the distinct P&R targets and selected worst endpoints must not be conflated.

## 4. Actual CALC and DONE family path measurements

Each row is the worst path within the specified **targeted** family, measured at that step's selected actual passing period. Only native global setup/hold and violation counts determine Timing PASS.

| Group | Step 0 actual start -> end | Slack ns | Logic/wire ns | Cell arcs | Step 1 actual start -> end | Slack ns | Logic/wire ns | Cell arcs |
|---|---|---:|---:|---:|---|---:|---:|---:|
| CALC worst / Booth | q[1] -> R[31] | +0.022632 | 1.267010 / 0.008893 | 68 | q_prev -> R[29] | +0.019173 | 0.585457 / 0.003050 | 23 |
| CALC S -> R | S[1] -> R[31] | +0.065859 | 1.225445 / 0.009390 | 68 | S[2] -> R[29] | +0.081654 | 0.530402 / 0.002028 | 23 |
| CALC R feedback | R[1] -> R[31] | +0.175499 | 1.145206 / 0.008287 | 66 | R[0] -> R[29] | +0.110345 | 0.472238 / 0.002289 | 22 |
| DONE worst / control | op_r[0] -> Result[9] | +0.001560 | 1.257347 / 0.046474 | 82 | op_r[0] -> Result[3] | +0.008844 | 0.575012 / 0.012400 | 26 |
| DONE R -> Result | R[2] -> Result[20] | +0.032790 | 1.276927 / 0.021910 | 81 | R[0] -> Result[34] | +0.048690 | 0.531865 / 0.003882 | 29 |
| DONE Result feedback | Result[0] -> Result[20] | +0.076652 | 1.246568 / 0.021941 | 81 | Result[2] -> Result[34] | +0.082425 | 0.505075 / 0.003834 | 27 |

The selected Step 1 CALC worst path q_prev -> R[29] includes Booth/PP control and the accumulation adder, arrival 0.803054 ns, required 0.822227 ns. Its slack is only about 10.329 ps larger than the global DONE slack, using six-decimal path values (0.019173 - 0.008844 ns). A change addressing DONE alone can therefore expose CALC as the next limiting family. Measured S and R feedback, and DONE data and result feedback paths also remain positive. Every measured split is included in `critical_path_paths.csv`.

## 5. Actual hold path change and I/O classification

| Item | Step 0 selected | Step 1 selected |
|---|---:|---:|
| Native global hold WS (exact JSON, ns) | +0.111559 | +0.0837823 |
| Native hold violations | 0 | 0 |
| Worst hold path | cnt[2] -> cnt[2] (register-register) | B[14] -> q[14] (input-register) |
| Arrival / required (ns) | 0.222906 / 0.111348 | 0.197451 / 0.113668 |
| Post-anchor cell increments (ns) | 0.026368 | 0.047326 |
| Post-anchor wire increments (ns) | 0.000115 | 0.000124 |
| Combinational arcs | 2 | 3 |

The selected Step 1 worst hold starts at an external input port. Its actual input-port arrival anchor is 0.150000 ns (SDC I/O constraint set to 20% of 0.75 ns); the subsequent cell increments (BUF_X1, NAND2_X1 and OAI21_X1) and wire increment sum reconstruct arrival at q[14]/D. It is classified separately as `IN_TO_REG` with input anchor, **not** an FF launch clock/CQ split. The remaining four actual global minimum-hold paths also start at input ports (B[15], A[1], A[0], op[1]); all are positive. The unchanged proportional I/O constraint naturally tightens with clock period. No timing exception or reset policy was altered to obtain hold PASS.

## 6. Potential next limiting family (analysis only)

The actual global DONE path still contains a measured serial carry-like logic section, while the worst CALC family is only about 10 ps away. A future approved optimization targeting group-level carry propagation (rather than the present within-block lookahead) is a defensible shared-adder candidate because it addresses both families; however operation/PP decode and high-fanout result/saturation control are also significant remaining observed components. No new implementation or numerical future improvement is claimed.

For the next 5% threshold, the mathematical bound relative to the selected Step 1 parent is 0.75/1.05 = 0.714286 ns; 0.70 ns is the required next finer-grid passing candidate. The current Step 1 already actually failed at 0.70 ns. For diagnostic scale only, at the selected **fixed** current layout/clock relationship, subtracting 0.05 ns from the period would require removing about 41.156 ps from DONE and 30.827 ps from targeted CALC to stay nonnegative. New P&R, setup/capture clock, I/O and cell changes mean these are not predictions or proof of improvement.

## 7. Reproducibility and preserved files

- Parent raw: `booth_mac/work/step0/evidence/phase5/s0_03_p1p45/` and supplementary `s0_03_p1p45_sta_01/`; parent `critical_path_paths.csv`.
- Child raw: `booth_mac/work/step1/evidence/phase6/s1_07_p0p75/` and supplementary `s1_07_p0p75_sta_01/critical_paths.log`. Adjacent failure `s1_08_p0p70/`; all raw sweeps `summary.csv`.
- Child derived: `critical_path_paths.csv`, `synth_audit_selected.log`, `derived/selected/critical_path_comparison.png`, `same_period_1p45_analysis.md`.
- Actual path report increments and mapped pin identities: `parse_critical_paths_step1.py`; exact JSON and raw archives are the primary Timing evidence.

No new simulation, synthesis, ORFS or server action was performed by this analysis. Parent Step 0 and all raw evidence remained unchanged.
