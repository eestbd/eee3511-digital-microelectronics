# Phase 6 — Step 3 recognized improvement (S3-20261207-01)

**Selected `s3_02_p0p65`: actual 0.65 ns Setup/Hold PASS, adjacent 0.60 ns actual Setup FAIL at the 0.05 ns grid. G6 Step3 individual PASS; Step0→1→2→3 is a single accepted lineage with three consecutive ≥5% improvements. Overall G6 PASS. Phase7 and any additional optimization are NOT RUN / not authorized.**

## Single approved cycle repartition

Frozen parent [Step 2](../../../step2/evidence/phase6/README.md), `s2_02_p0p70`. Only `rtl/booth_mac_seq.v` changed. Existing common 32/41-bit 4-bit local Block CLA + group-level Brent–Kung adder and Booth encoder unchanged. E0 processes group zero using exact first-PP selection from B[1:0] (overlap zero) and unchanged common W17 adder for negating sign-extended A, sign extend before optional doubling to cover +65536. E1–E7 process groups1–7 via unchanged CALC arithmetic, E8 uses eighth CALC cycle to capture unsaturated 41-bit final arithmetic into async-reset `final_sum_r`, E9 performs registered saturation/operation select and Result/out_valid commit, E10 next acceptance. No second group stored per cycle; no added external cycle; signed arithmetic, reset, ports and FSM unchanged. Q07–10 permitted; no unrelated optimization, no datapath multiplier or forbidden operators. `final_sum_r` separates the arithmetic and selection cones instead of moving the complete old DONE path.

[Plan](plan.md), [architecture](architecture.md), [cycle schedule PNG](derived/architecture/step3_cycle_repartition.png), [datapath PNG](derived/architecture/step3_datapath.png), [RTL diff](top_change.diff), [static source/algebra audit](static_audit.log). Static checker initial false positive on timescale slash is preserved in `static_audit_initial.log`; checker only corrected, no RTL change.

## Actual G4 functional and schedule regression

| Suite | Actual PASS | FAIL | TIMEOUT |
|---|---:|---:|---:|
| Legacy original units | 28 | 0 | 0 |
| Frozen independent adder tests (19 widths) | 50724 | 0 | 0 |
| Frozen common full regression | 34045 | 0 | 0 |
| Frozen waveform suite | 31 | 0 | 0 |
| Actual VCD post-edge checks | 303 | 0 | — |
| Additional exhaustive E0 signed A × first digit vectors | 262144 | 0 | 0 |
| Additional schedule checks | 141192 | 0 | 0 |

Four common simulator logs byte-identical to Step2. Actual common suite 3085 accepted requests, 3083 completions, 2 intentional reset aborts; 2000 random op/A/B with frozen seed 13579bdf→c1ca7cef. Additional independent behavioral reference checks 1175 completed transactions, 2 aborts E3/E8, 3 async reset checks, and 128 xorshift random seed3A17C0DE→c2093fcd. E0 exhaustive checks all 65536 signed A bit patterns × four digits (262144 actual vectors). Actual 14 compile/elaboration/sim and tee exits0; empty compile diagnostics. Raw functional archive 66/66, SHA `2dcac379e1220ca89af7089a7aa012c3caf64d0acbce56349fd0c248a86491f1`; 303 actual VCD checks include E0..E7 partial sums, E8 final register, hold of Result until E9, and E0/E10 acceptance at25/125ns, E9/E19 valid at115/215ns, Result81/91. G4-I/G4-F PASS. No synthesis before this gate.

[Full simulation](functional/full_sim.log), [CLA log](functional/cla_sim.log), [supplement schedule](functional/schedule_sim.log), [schedule audit](schedule_result_audit.log), [schedule PNG](derived/functional/schedule_summary.png), [functional audit](derived/functional/functional_audit.log), [CLA PNG](derived/functional/block_cla_unit_summary.png), [common regression PNG](derived/functional/common_regression_summary.png), [protocol waveform](derived/waveform/protocol_waveform.png), [internal waveform](derived/waveform/lecture_3x27_waveform.png), [VCD checks](derived/waveform/waveform_check.txt).

## Actual ORFS trials (same official Nangate45 conditions)

| Clock (ns) | Variant | Final Setup WS (ns) | Final Hold WS (ns) | Violations setup/hold | Native Design area (µm²) | Timing |
|---:|---|---:|---:|---:|---:|---|
| 0.70 | s3_01_p0p70 | +0.0237172 | +0.0669234 | 0/0 | 2606 | PASS |
| 0.65 | s3_02_p0p65 | +0.00799771 | +0.0604252 | 0/0 | 2687 | PASS |
| 0.60 | s3_03_p0p60 | −0.0266694 | +0.0484536 | 38/0 | 3097 | FAIL |

All three complete flows make/tee exit0; actual 0.60 final setup TNS −0.530249ns, not an execution failure. All observed hold metrics nonnegative, no positive hold counts; unreported intermediate fields N/R, not inferred. Selected detailed placement setup −0.00589828ns/3 violations, CTS +0.000725531/0, GRT −0.00124961/2, final +0.00799771/0. Intermediate timing is not final timing; final exact JSON and native report cross-check confirms setup/hold. 0.60 setup negatives at seven reported stages. Tmin means lowest tested complete PASS on 0.05ns grid with real adjacent lower FAIL; no early stop at target and no claim over arbitrary untested periods.

| Metric | Step 0 | Step 1 | Step 2 | Step 3 |
|---|---:|---:|---:|---:|
| Tmin (ns) | 1.45 | 0.75 | 0.70 | 0.65 |
| fmax (MHz) | 689.655172413793 | 1333.333333333333 | 1428.571428571429 | 1538.461538461538 |
| Design area (µm²) | 2207 | 2189 | 2382 | 2687 |
| 9T latency (ns) | 13.05 | 6.75 | 6.30 | 5.85 |
| 10T acceptance (ns) | 14.50 | 7.50 | 7.00 | 6.50 |
| Gain vs recognized parent | — | 93.333333% | 7.142857% | 7.692308% |

Step3 gain `100*(0.70/0.65−1)=7.692307692308%` (≥5%); period −7.142857%, design area +305 µm² (+12.804366078925%), total fmax improvement from Step0 +123.076923076923%, area +21.74898%. At same 0.70ns, setup +0.005553→+0.0237172ns (+18.1642ps) and area 2382→2606; global path shifts from DONE `op_r[0]→Result[9]` to CALC `q[1]→R[29]`. Final metrics are the selected variant, not the same-period diagnostic. Actual flat synthesized cells 1742→1786, async-reset DFFR 129→166 (41 new sum registers minus four constant S/q bits). Area is the native 6_report.log metric, not GDS extent.

[Same-period native analysis](same_period_0p70_analysis.md), [sweep CSV](summary.csv), [period PNG](derived/selected/s3_02_p0p65_period_summary.png), [cumulative Improvement Log](improvement_log.csv), [performance PNG](derived/selected/performance_comparison.png), [stage CSV](derived/selected/timing_stage_audit.csv), [selected stage PNG](derived/selected/s3_02_p0p65_stage_timing.png), [adjacent failure stage PNG](derived/selected/s3_03_p0p60_stage_timing.png), [sweep audit](sweep_audit.log).

## Measured selected Critical Path and decomposition

Actual read-only supplementary STA used selected same final ODB/SDC/SPEF and official Liberty. 70 paths /18 groups (55 reg→reg, 15 input-port anchored) and actual mapped pin connectivity verified. Exact native global setup +0.00799771 and hold +0.0604252. Global CALC `q_prev→R[23]`: arrival0.712357 / required0.720355 ns; launch0.104941 + C→Q0.129292 + cell0.473861 + wire0.004264 ns, 22 cell/23 wire arcs. Largest cell XNOR2_X1 0.041818ns and four connected NAND2-family arcs 0.062146ns. Global top five all `q_prev→R[23/29/22/31/30]`; adjacent .60 failure `q[0]→R[26]` also CALC. Worst hold `B[14]→q[12]` input-port path +0.0604252ns.

| Actual path family | Launch→capture | Setup Slack (ns) | Cell delay (ns) | Wire delay (ns) | Cell arcs |
|---|---|---:|---:|---:|---:|
| Step2 old combined DONE | op_r[0]→Result[9] | +0.005553 | 0.507778 | 0.019863 | 21 |
| Step3 CALC (global) | q_prev→R[23] | +0.007998 | 0.473861 | 0.004264 | 22 |
| Step3 E0 input capture | A[1]→R[23] | +0.094308 | 0.481753 | 0.008194 | 21 |
| Step3 E8 arithmetic | op_r[1]→final_sum_r[7] | +0.011924 | 0.470267 | 0.002455 | 16 |
| Step3 E9 commit | op_r[1]→Result[4] | +0.149447 | 0.333252 | 0.003384 | 8 |
| Step3 E9 registered sum | final_sum_r[39]→Result[4] | +0.219714 | 0.283471 | 0.001440 | 7 |

E0 not critical in the selected implementation; input anchor 0.13ns separated from reg C→Q. E8/E9 actually divide old arithmetic plus output-selection cone, measured 16 and 8 cell arcs on worst family paths instead of one 21-arc combined path. They are separate actual paths from different physical designs; not an addition of logical depths or proof of fixed-layout causal reduction. E8 arithmetic is only 3.926ps above CALC, so both limit further gain. E9 result-select has ample margin despite observed high-fanout condition. Mapped E8 `!sub_final` and E9 `!negative_overflow` identities audited. Do not start another optimization. [Detailed path analysis](critical_path_analysis.md), [path CSV](critical_path_paths.csv), [mapped arc trace](critical_path_trace.csv), [control cones](critical_path_control_cones.log), [comparison PNG](derived/selected/critical_path_comparison.png), [raw STA](s3_02_p0p65_sta_01/critical_paths.log), [parser audit](critical_path_parse.log), [synth audit](synth_audit_selected.log).

## Evidence map, frozen source and preservation

- PC Step3 `booth_mac/work/step3`, remote `~/booth_mac/step3_work/orfs/seq`, archive `~/booth_mac/evidence/phase6_step3`. Remote restored selected 0.65 ns; PC working SDC retained parent .70 ns reference. Final selected frozen `s3_02_p0p65/inputs/` rather than working SDC is definitive. Selected top SHA `722b5001f52968ea2cc5e355f41858c87a03d6eb87988d83c7eda6ee4d21c91f`, adder `7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465`, TB `231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a`, selected SDC `02bbbc13c3f29ec75f82b1572aa852be14b4809e996b35d289792d154845ca15`, config `54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98`.
- Q-03 exactly one reset false path; identical actual config, period-normalized SDC/IO ratio0.2, tool environment (OpenROAD v2.0-24135-gb57dad1, Yosys0.57, KLayout0.30.4), nice -n19 NUM_CORES=2, no concurrent own jobs. Hash 5/5 sources and native 4+5 for each saved trial. Q-13 original ZIP unresolved; extracted originals unchanged, relative comparison exact. Q-12 and Q-17 unresolved.
- Step0 453/453, Step1 986/986, Step2 477/477 full manifests, original distribution/PDF 13/13 (others in audit); Step3 functional66/66 physical291/291 STA9/9; server native Part1 4/4, no own ORFS processes, server preservation marker exit0. [Preservation audit](preservation_audit.log), [server final](server_final_check.log).
- Selected [native GDS](s3_02_p0p65/6_final.gds) SHA `54c55eea7a9097d5a0db40b4de9306b9ce59db8d12dd4bc6b4514ac04b4c599e` and [actual KLayout layout](derived/gds/s3_02_p0p65_gds_layout.png) (hierarchy bbox81.76×81.76µm, not design area). [Setup PASS](derived/selected/s3_02_p0p65_setup_timing.png), [Hold PASS](derived/selected/s3_02_p0p65_hold_timing.png), [adjacent fail](derived/s3_03_p0p60/s3_03_p0p60_setup_timing.png), [6_finish.rpt](s3_02_p0p65/6_finish.rpt) and [6_report.json](s3_02_p0p65/6_report.json), all native logs/netlists/input snapshots by trial.
- D-02 7.1 diagrams, schedule and source diff; 7.2 actual common/extra regression; 7.3 raw VCD + actual external/internal waveforms; 7.4–7.5 signed final setup/hold and stage/trial evidence; 7.6 measured sweep, area and metrics; 7.7 full accepted lineage, physical comparison and 0.60 failed attempt. Phase7 formal report/submission package and G7/G8 not begun.
