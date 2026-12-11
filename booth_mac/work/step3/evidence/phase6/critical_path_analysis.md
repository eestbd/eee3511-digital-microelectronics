# Step 3 selected physical result -- measured routed critical-path comparison

## Evidence and scope

- Step 2: `s2_02_p0p70` @ 0.70 ns, parsed `booth_mac\work\step2\evidence\phase6\critical_path_paths.csv`; native `booth_mac\work\step2\evidence\phase6\s2_02_p0p70\6_report.json`.
  Observed 43 paths; classified splits: {'VERIFIED_REG_TO_REG': 38, 'VERIFIED_PORT_PATH_SEPARATE_ANCHOR': 5}.
- Step 3: `s3_02_p0p65` @ 0.65 ns, parsed `booth_mac\work\step3\evidence\phase6\critical_path_paths.csv`; native `booth_mac\work\step3\evidence\phase6\s3_02_p0p65\6_report.json`.
  Observed 70 paths; classified splits: {'VERIFIED_REG_TO_REG': 55, 'VERIFIED_PORT_PATH_SEPARATE_ANCHOR': 15}.

The raw trial and supplemental STA manifests and mapped pin checks must be separately retained with the path parser's execution log. Each comparison below uses a different actual selected routed variant and period; it is not a fixed-layout or same-period causal estimate. Only the native global metrics and complete sweep audit determine timing and minimum period.

## Exact global metrics (native 6_report.json)

| Metric | Step 2 | Step 3 |
|---|---|---|
| setup_ws | +0.005553 | +0.00799771 |
| hold_ws | +0.0701015 | +0.0604252 |
| setup_vio | 0 | 0 |
| hold_vio | 0 | 0 |
| setup_tns | 0 | 0 |
| hold_tns | 0 | 0 |

## Global and targeted family timing (observed, ns)

| Step | Path family | Launch -> capture | Class | Arrival | Required | Slack | Post-anchor cell | Post-anchor wire | Cell arcs |
|---|---|---|---|---|---|---|---|---|---|
| Step 2 | Global setup | op_r[0] -> Result[9] | REG_TO_REG | 0.765994 | 0.771547 | +0.005553 | 0.507778 | 0.019863 | 21 |
| Step 2 | Global hold | B[15] -> q[15] | IN_TO_REG | 0.187517 | 0.117415 | +0.070102 | 0.047432 | 0.000084 | 3 |
| Step 2 | CALC any | q_prev -> R[31] | REG_TO_REG | 0.757989 | 0.772148 | +0.014160 | 0.520745 | 0.003114 | 24 |
| Step 2 | CALC Booth | q_prev -> R[31] | REG_TO_REG | 0.757989 | 0.772148 | +0.014160 | 0.520745 | 0.003114 | 24 |
| Step 2 | CALC S | S[4] -> R[31] | REG_TO_REG | 0.671224 | 0.772148 | +0.100924 | 0.441775 | 0.002470 | 20 |
| Step 2 | CALC R feedback | R[5] -> R[31] | REG_TO_REG | 0.629378 | 0.772148 | +0.142771 | 0.396747 | 0.002971 | 18 |
| Step 2 | DONE any | op_r[0] -> Result[9] | REG_TO_REG | 0.765994 | 0.771547 | +0.005553 | 0.507778 | 0.019863 | 21 |
| Step 2 | DONE R | R[0] -> Result[14] | REG_TO_REG | 0.713664 | 0.770839 | +0.057175 | 0.451962 | 0.020760 | 20 |
| Step 2 | DONE control | op_r[0] -> Result[9] | REG_TO_REG | 0.765994 | 0.771547 | +0.005553 | 0.507778 | 0.019863 | 21 |
| Step 2 | DONE Result feedback | Result[10] -> Result[14] | REG_TO_REG | 0.665661 | 0.770839 | +0.105179 | 0.419177 | 0.020294 | 18 |
| Step 3 | Global setup | q_prev -> R[23] | REG_TO_REG | 0.712357 | 0.720355 | +0.007998 | 0.473861 | 0.004264 | 22 |
| Step 3 | Global hold | B[14] -> q[12] | IN_TO_REG | 0.177572 | 0.117147 | +0.060425 | 0.047470 | 0.000103 | 3 |
| Step 3 | CALC any | q_prev -> R[23] | REG_TO_REG | 0.712357 | 0.720355 | +0.007998 | 0.473861 | 0.004264 | 22 |
| Step 3 | CALC Booth | q_prev -> R[23] | REG_TO_REG | 0.712357 | 0.720355 | +0.007998 | 0.473861 | 0.004264 | 22 |
| Step 3 | CALC S | S[2] -> R[23] | REG_TO_REG | 0.642293 | 0.720355 | +0.078062 | 0.409445 | 0.002804 | 19 |
| Step 3 | CALC R feedback | R[2] -> R[23] | REG_TO_REG | 0.582861 | 0.720355 | +0.137493 | 0.359592 | 0.002623 | 17 |
| Step 3 | E0 first PP | A[1] -> R[23] | IN_TO_REG | 0.619948 | 0.714256 | +0.094308 | 0.481753 | 0.008194 | 21 |
| Step 3 | E0 capture | A[1] -> R[23] | IN_TO_REG | 0.619948 | 0.714256 | +0.094308 | 0.481753 | 0.008194 | 21 |
| Step 3 | E8 arithmetic any | op_r[1] -> final_sum_r[7] | REG_TO_REG | 0.706513 | 0.718437 | +0.011924 | 0.470267 | 0.002455 | 16 |
| Step 3 | E8 R | R[8] -> final_sum_r[22] | REG_TO_REG | 0.660773 | 0.720475 | +0.059702 | 0.432533 | 0.003310 | 16 |
| Step 3 | E8 control | op_r[1] -> final_sum_r[7] | REG_TO_REG | 0.706513 | 0.718437 | +0.011924 | 0.470267 | 0.002455 | 16 |
| Step 3 | E8 Result feedback | Result[13] -> final_sum_r[27] | REG_TO_REG | 0.614475 | 0.719914 | +0.105439 | 0.393463 | 0.003112 | 17 |
| Step 3 | E9 commit any | op_r[1] -> Result[4] | REG_TO_REG | 0.570431 | 0.719878 | +0.149447 | 0.333252 | 0.003384 | 8 |
| Step 3 | E9 registered sum | final_sum_r[39] -> Result[4] | REG_TO_REG | 0.500165 | 0.719878 | +0.219714 | 0.283471 | 0.001440 | 7 |
| Step 3 | E9 R (MUL) | R[31] -> Result[31] | REG_TO_REG | 0.355416 | 0.719862 | +0.364446 | 0.119483 | 0.003103 | 4 |
| Step 3 | E9 control | op_r[1] -> Result[4] | REG_TO_REG | 0.570431 | 0.719878 | +0.149447 | 0.333252 | 0.003384 | 8 |
| Step 3 | E9 Result feedback | Result[0] -> Result[0] | REG_TO_REG | 0.285907 | 0.718089 | +0.432181 | 0.057464 | 0.000260 | 2 |

'-' indicates no supported split/readout; it is not zero. 'No path' means the selected verified path CSV contains no row for that group. Targeted path slack does not substitute for global setup/hold PASS.

## Worst setup path breakdown

| Observed item | Step 2 | Step 3 |
|---|---|---|
| Launch | op_r[0]$_DFFE_PN0P_ | q_prev$_DFFE_PN0P_ |
| Capture | Result[9]$_DFFE_PN0P_ | R[23]$_DFFE_PN0P_ |
| Path class | REG_TO_REG | REG_TO_REG |
| Launch clock component | 0.105049 | 0.104941 |
| Clock-to-Q | 0.133303 | 0.129292 |
| Input-port arrival | - | - |
| Data-path anchor | 0.238352 | 0.234233 |
| Post-anchor cell increments | 0.507778 | 0.473861 |
| Post-anchor wire increments | 0.019863 | 0.004264 |
| Arc-sum residual | 0.000001 | -0.000001 |
| Cell arcs | 21 | 22 |
| Wire arcs | 22 | 23 |
| Mapped cell types and arc counts | AOI21_X1:2 BUF_X4:2 INV_X1:1 INV_X8:1 NAND2_X1:3 NAND2_X2:2 NAND2_X4:4 NAND3_X1:1 NAND3_X4:1 NAND4_X4:1 NOR2_X2:1 NOR2_X4:1 XNOR2_X1:1 | BUF_X2:1 INV_X1:3 NAND2_X1:7 NAND2_X2:2 NAND2_X4:3 NAND3_X1:2 NOR2_X2:1 OAI21_X1:1 OAI21_X2:1 XNOR2_X1:1 |

- Step 2: post-anchor cell share 96.236% of observed cell+wire increments (not of total clock period).
- Step 3: post-anchor cell share 99.108% of observed cell+wire increments (not of total clock period).
- Observed worst path cell increment change: -6.679%.
- Observed worst path wire increment change: -78.533%.
- Observed worst path cell arc count change: +4.762%.

Input paths use their reported port arrival as the anchor; no fabricated FF launch/CQ component. Cell types are actual report arc counts, not counts of all cells in the design.

## Worst hold path breakdown

| Observed item | Step 2 | Step 3 |
|---|---|---|
| Launch | B[15] | B[14] |
| Capture | q[15]$_DFFE_PN0P_ | q[12]$_DFFE_PN0P_ |
| Path class | IN_TO_REG | IN_TO_REG |
| Launch clock component | - | - |
| Clock-to-Q | - | - |
| Input-port arrival | 0.140000 | 0.130000 |
| Data-path anchor | 0.140000 | 0.130000 |
| Post-anchor cell increments | 0.047432 | 0.047470 |
| Post-anchor wire increments | 0.000084 | 0.000103 |
| Arc-sum residual | 0.000001 | -0.000001 |
| Cell arcs | 3 | 3 |
| Wire arcs | 4 | 4 |
| Mapped cell types and arc counts | BUF_X1:1 NAND2_X1:1 OAI21_X1:1 | BUF_X1:1 NAND2_X1:1 OAI21_X1:1 |

- Step 2: post-anchor cell share 99.823% of observed cell+wire increments (not of total clock period).
- Step 3: post-anchor cell share 99.783% of observed cell+wire increments (not of total clock period).
- Observed worst path cell increment change: +0.080%.
- Observed worst path wire increment change: +22.619%.
- Observed worst path cell arc count change: +0.000%.

Input paths use their reported port arrival as the anchor; no fabricated FF launch/CQ component. Cell types are actual report arc counts, not counts of all cells in the design.

## Global near-critical setup paths: Step 2

| Rank | Launch -> capture | Class | Arrival (ns) | Required (ns) | Slack (ns) | Cell increments (ns) | Wire increments (ns) |
|---|---|---|---|---|---|---|---|
| 1 | op_r[0] -> Result[9] | REG_TO_REG | 0.765994 | 0.771547 | +0.005553 | 0.507778 | 0.019863 |
| 2 | op_r[0] -> Result[8] | REG_TO_REG | 0.764920 | 0.772499 | +0.007579 | 0.506579 | 0.019987 |
| 3 | op_r[0] -> Result[14] | REG_TO_REG | 0.762463 | 0.770839 | +0.008376 | 0.498758 | 0.025353 |
| 4 | op_r[0] -> Result[12] | REG_TO_REG | 0.764290 | 0.773528 | +0.009238 | 0.504691 | 0.021245 |
| 5 | op_r[0] -> Result[19] | REG_TO_REG | 0.764131 | 0.773898 | +0.009767 | 0.519532 | 0.006249 |

### Measured margin ordering at selected period

| Family | Worst endpoint pair | Slack (ns) | Gap vs global (ps) |
|---|---|---|---|
| DONE any | op_r[0] -> Result[9] | +0.005553 | +0.000 |
| DONE control | op_r[0] -> Result[9] | +0.005553 | +0.000 |
| CALC Booth | q_prev -> R[31] | +0.014160 | +8.607 |
| CALC any | q_prev -> R[31] | +0.014160 | +8.607 |
| DONE R | R[0] -> Result[14] | +0.057175 | +51.622 |
| CALC S | S[4] -> R[31] | +0.100924 | +95.371 |
| DONE Result feedback | Result[10] -> Result[14] | +0.105179 | +99.626 |
| CALC R feedback | R[5] -> R[31] | +0.142771 | +137.218 |

Families overlap; this ranking identifies measured slack proximity, not independent isolated block timing. Inspect the actual flattened mapped path (including decode/saturation/PP logic) before selecting a next optimization.

## Global near-critical setup paths: Step 3

| Rank | Launch -> capture | Class | Arrival (ns) | Required (ns) | Slack (ns) | Cell increments (ns) | Wire increments (ns) |
|---|---|---|---|---|---|---|---|
| 1 | q_prev -> R[23] | REG_TO_REG | 0.712357 | 0.720355 | +0.007998 | 0.473861 | 0.004264 |
| 2 | q_prev -> R[29] | REG_TO_REG | 0.714706 | 0.723449 | +0.008743 | 0.475758 | 0.004717 |
| 3 | q_prev -> R[22] | REG_TO_REG | 0.700294 | 0.710107 | +0.009813 | 0.462273 | 0.003790 |
| 4 | q_prev -> R[31] | REG_TO_REG | 0.712995 | 0.722944 | +0.009949 | 0.473873 | 0.004893 |
| 5 | q_prev -> R[30] | REG_TO_REG | 0.712743 | 0.723433 | +0.010690 | 0.473738 | 0.004775 |

### Measured margin ordering at selected period

| Family | Worst endpoint pair | Slack (ns) | Gap vs global (ps) |
|---|---|---|---|
| CALC Booth | q_prev -> R[23] | +0.007998 | +0.000 |
| CALC any | q_prev -> R[23] | +0.007998 | +0.000 |
| E8 arithmetic any | op_r[1] -> final_sum_r[7] | +0.011924 | +3.926 |
| E8 control | op_r[1] -> final_sum_r[7] | +0.011924 | +3.926 |
| E8 R | R[8] -> final_sum_r[22] | +0.059702 | +51.704 |
| CALC S | S[2] -> R[23] | +0.078062 | +70.064 |
| E0 capture | A[1] -> R[23] | +0.094308 | +86.310 |
| E0 first PP | A[1] -> R[23] | +0.094308 | +86.310 |
| E8 Result feedback | Result[13] -> final_sum_r[27] | +0.105439 | +97.441 |
| CALC R feedback | R[2] -> R[23] | +0.137493 | +129.495 |
| E9 commit any | op_r[1] -> Result[4] | +0.149447 | +141.449 |
| E9 control | op_r[1] -> Result[4] | +0.149447 | +141.449 |
| E9 registered sum | final_sum_r[39] -> Result[4] | +0.219714 | +211.716 |
| E9 R (MUL) | R[31] -> Result[31] | +0.364446 | +356.448 |
| E9 Result feedback | Result[0] -> Result[0] | +0.432181 | +424.183 |

Families overlap; this ranking identifies measured slack proximity, not independent isolated block timing. Inspect the actual flattened mapped path (including decode/saturation/PP logic) before selecting a next optimization.

## Limits

The comparison above is numerical evidence from selected STA. A future architecture recommendation must additionally inspect the measured logic sequence and netlist connections, and distinguish possible structure changes from approved ones. No additional optimization or Phase7 work is implied.

## Interpretation of the selected actual E0/CALC/E8/E9 paths

The supplemental STA loaded the selected routed ODB/SDC/SPEF and matching Liberty; 70 actual paths in 18 report groups were parsed and verified (55 register-to-register, 15 input-to-register). The following interpretations use both the measured pin increments and the corresponding mapped Verilog, with 18 rank-1 family traces checked for connected nets and cell pins. Targeted families select endpoint objects, not a constrained functional mode; they do not by themselves establish path sensitization or isolated adder/encoder delay.

**The final arithmetic and commit logic really are separated.** In Step2 the worst combined DONE path was `op_r[0] → Result[9]`, 21 combinational cell arcs, cell delay 0.507778 ns and wire 0.019863 ns. The actual Step3 E8 worst arithmetic path ends at `final_sum_r[7]`, not Result, and has 16 cell arcs, 0.470267 ns cell and 0.002455 ns wire. The E9 worst commit path has 8 arcs (0.333252 ns cell and 0.003384 ns wire). The newly registered sum specifically drives the E9 saturation/selection path `final_sum_r[39] → Result[4]` with only 7 cell arcs (0.283471 ns cell and 0.001440 ns wire). These independent register-bounded paths have fewer combinational arcs than the prior combined DONE path. The E9 result-select margin grows to +149.447 ps (registered sum path +219.714 ps), showing that the old path was not merely renamed/moved to E8. These are different physically routed designs at different selected periods; they are not a fixed-layout subtraction of the same path delay.

**E8 remains a secondary bottleneck even though E9 is relieved.** The E8 worst setup path is `op_r[1] → final_sum_r[7]`: +11.924 ps slack, only 3.926 ps above the global CALC slack. In its measured trace, the largest cell increment is `_3355_/Z` XOR2_X1 at 0.051113 ns, two consecutive NAND2-family arcs total 0.038195 ns, and maximum wire-pin increment is 0.000509 ns. `clone405/ZN` NAND2_X4 drives eight mapped sinks; `place370/Z` BUF_X1 has three. The actual Boolean cone of both nets is `!sub_final` (truth 1,1,0,1 in binary order `op_r[1:0]`), verified from gate inputs. The final adder/control cone still needs almost the entire setup budget; splitting off saturation and output selection does not remove that arithmetic path.

**The additional E0 input path is not the current limiting path.** The actual worst input-to-capture and input-to-R reports both show `A[1] → R[23]` with +94.308 ps slack (86.310 ps less critical than global setup). Input-port arrival is 0.130000 ns, so no flop clock-to-Q component is assigned; the cell increments are 0.481753 ns and wires 0.008194 ns over 21 cell / 22 wire arcs. Largest cell increment is `_2273_/ZN` AOI21_X1 at 0.057854 ns; preceding wire `_2169_/ZN→_2273_/A` is 0.006302 ns. `_2169_/ZN` AOI21_X2 is a 15-sink mapped broadcast with 0.045083 ns cell increment. The extra first-group logic, although significant, did not become the selected global timing bottleneck.

**CALC becomes the actual limiting family.** Global `q_prev → R[23]` arrival 0.712357 ns and required 0.720355 ns yield +0.007998 ns in supplemental precision; exact native JSON is +0.00799771 ns. Launch clock 0.104941 ns, clock-to-Q 0.129292 ns, cell increments 0.473861 ns, wire increments 0.004264 ns, 22 combinational cell arcs and 23 wire arcs. Actual largest cell increment `_2288_/ZN` XNOR2_X1 is 0.041818 ns. Longest consecutive connected NAND2-family chain is four cells (`_2019_/ZN → _2022_/ZN → _2147_/ZN → _2150_/ZN`) totaling 0.062146 ns. Largest wire-pin increment `split408/Z → _2005_/A3` is 0.000962 ns. Relative to Step2's selected CALC family (logic 0.520745 / wire 0.003114 ns, 24 cell arcs), observed Step3 CALC logic delay decreases by 0.046884 ns and cell arcs by two while wire increments grow by 0.001150 ns. The CALC adder/encoder RTL itself was preserved, so the measured change reflects changed surrounding control and actual technology mapping/place/route, not a new carry architecture.

The beginning of the selected global path is an actual Booth-control cone: `_1801_/ZN` NAND2_X4 implements `!(q[0]&q_prev)` (six sinks, 0.026964 ns increment); `_1803_/ZN` implements `q[1] | (q[0]&q_prev)` (six sinks, 0.028261 ns increment); `split408/Z` preserves that latter function (four NAND3_X1 A3 sinks, 0.032670 ns increment). All eight input combinations were independently evaluated through actual connected gates. The same-clock 0.70 ns archive instead had the mapped complement of Booth `two` on its worst path; together the evidence identifies control/partial-product/accumulation as a path family, rather than an isolated prefix-node delay. The top five selected global setup paths all launch from q_prev and capture R bits 23, 29, 22, 31, 30. The actual 0.60 ns failing run has global `q[0] → R[26]` (negative setup slack -0.0266694 ns, 38 setup violations), consistent with the CALC family still limiting the measured boundary. The unrecognized lower-period trial is preserved.

**E9 has high fanout but ample slack at the selected period.** The E9 worst `op_r[1]→Result[4]` path includes `_2523_/ZN` INV_X1 (0.111066 ns, 18 mapped sinks, 16 OAI21_X1 A pins + two buffers) and `place347/Z` BUF_X2 (0.062578 ns, 13 OAI21_X1 sinks). The specific `final_sum_r[39]→Result[4]` trace evaluates `_2521_/ZN` as exactly `!negative_overflow` (truth 1,1,0,1 in order final_sum_r[40:39]), while the later broadcast depends on a wider mapped expression and is not named an isolated RTL overflow flag. The large fanout increments are real, but do not threaten current 0.65 ns setup.

Selected global hold is `B[14]→q[12]` (input-to-register anchor 0.130000 ns, 3 subsequent cell arcs totaling 0.047470 ns plus 0.000103 ns wire increment), globally positive +0.0604252 ns exact JSON and count zero. The shift-capture endpoint is expected after the E0 repartition.

The same-clock `same_period_0p70_analysis.md` demonstrates +18.1642 ps setup margin improvement under identical 0.70 ns evaluation, area +224 µm². At selected Tmin 0.65 ns the Step3 area is 2687 µm² vs Step2's 2382 µm² (+305, +12.8044%). The additional widened register and changed initialization/mux logic increase register/logic cost; actual synthesized DFFR_X1 count 129→166 and mapped instance count 1742→1786. Step3 source adds 41 latch bits, but the shifted S/q capture fixes two low S and two high q bits to zero, explaining the arithmetic count difference of +37 mapped resettable DFFs in the observed netlist. This area is the native design-area metric, not GDS bounding-box area.

## Supporting exact evidence

- `critical_path_parse.log`, `critical_path_paths.csv`: actual global and targeted path extraction; all native JSON precision, selected archive and pin object checks.
- `trace_selected_paths_step3.py`, `critical_path_trace.log`, `critical_path_trace.csv`: actual rank-1 path-family per-pin increments, mapped cell transitions, net continuity, longest consecutive NAND2 family sequence, and actual largest cell/wire increments.
- `audit_selected_control_cones_step3.py`, `critical_path_control_cones.log`: exact small mapped gate truth tables for supported control identities and mapped fanout sink counts. No unsupported identity or path sensitization is inferred.
- `derived/selected/critical_path_comparison.png`: rendered actual selected-period path comparison (the raw reports remain primary evidence).
- `same_period_0p70_analysis.md`, `native_same_period_0p70_audit.log`, `native_0p65_preselection_audit.log`, `native_0p60_boundary_audit.log`: actual native path/flat-netlist audits, with two-decimal raw native pin increments distinguished from supplemental six-decimal selected data.

The authorized Step3 ends here after measurement and gate recording. No further architecture, RTL edits, timing runs or Phase7 actions follow from this analysis.
