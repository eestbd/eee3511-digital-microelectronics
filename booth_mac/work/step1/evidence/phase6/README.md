# Phase 6 — Step 1 recognized improvement (S1-20261207-01)

**Selected Step 1: s1_07_p0p75, actual 0.75 ns PASS with adjacent 0.70 ns actual setup FAIL at the 0.05 ns grid.** First improvement recognized (G6 Step1 PASS; overall Phase6 remains incomplete, 1/3). No Step 2 changes/experiments.

## Frozen parent and approved change

Parent Step 0 [physical baseline](../../../step0/evidence/phase5/README.md), `s0_03_p1p45`. Only `../../rtl/adder.v` changed to common W-generic 4-bit local Block CLA with serial group carry. Exact new adder SHA 95a1ef49aa92716cf5172b91785fe7cdc93459a1a1ee11094e26be438d11ec85; unchanged non-adder files 5/5 versus copied parent input, including frozen common TB/config/local reference SDC. No encoder/PP/FSM/saturation/reset/out protocol/schedule or parallel-prefix change. W32 eight full blocks; W41 ten full plus last 1-bit block. All actual tail lengths 1/2/3/4 tested. See [architecture](architecture.md), [source diff](adder_change.diff), [static audit](static_audit.log).

## Actual functional G4 regression

| Suite | Actual PASS | FAIL | TIMEOUT |
|---|---:|---:|---:|
| Legacy original units | 28 | 0 | 0 |
| CLA units (19 widths) | 50724 | 0 | 0 |
| Common full regression | 34045 | 0 | 0 |
| Representative wave | 31 | 0 | 0 |
| Actual VCD post-edge audit | 218 | 0 | — |

CLA W1..7 exhaustive 43688; larger widths directed216 + boundary676 + random6144 =7036, W32 594, W41 612; base seed c1a047a5 xor W. Golden includes sum and cout not just sum. Common frozen TB SHA 231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a. All three legacy/full/wave raw sim logs byte-identical to Step0. All 11 elaboration/compile/sim command and tee exit0, compile logs empty; functional raw 55/55 hash. [CLA test log](functional/cla_sim.log), [full sim](functional/full_sim.log), [functional audit](derived/functional/functional_audit.log), [CLA unit PNG](derived/functional/block_cla_unit_summary.png), [common regression PNG](derived/functional/common_regression_summary.png), [protocol waveform](derived/waveform/protocol_waveform.png), [VCD checks](derived/waveform/waveform_check.txt).

## Actual physical sweep (official Nangate45 ORFS)

| Clock ns | Variant | Setup WS ns | Hold WS ns | Violations setup/hold | Area µm² | Timing |
|---:|---|---:|---:|---:|---:|---|
| 1.45 | s1_01_p1p45 | +0.507517 | +0.110767 | 0/0 | 2095 | PASS |
| 1.25 | s1_02_p1p25 | +0.306824 | +0.110110 | 0/0 | 2097 | PASS |
| 1.05 | s1_03_p1p05 | +0.150047 | +0.109718 | 0/0 | 2098 | PASS |
| 0.90 | s1_04_p0p90 | +0.0429712 | +0.110301 | 0/0 | 2105 | PASS |
| 0.85 | s1_05_p0p85 | +0.0269598 | +0.101732 | 0/0 | 2123 | PASS |
| 0.80 | s1_06_p0p80 | +0.0107865 | +0.0929134 | 0/0 | 2140 | PASS |
| 0.75 | s1_07_p0p75 | +0.00884443 | +0.0837823 | 0/0 | 2189 | PASS |
| 0.70 | s1_08_p0p70 | −0.0364916 | +0.0739952 | 39/0 | 2475 | FAIL |

All eight complete flow exit0, distinct one-at-a-time variants; 0.70ns final setup TNS −1.26662ns (not flow error); all hold PASS. Final area native Design area from 6_report.log, not footprint area. Actual exact final JSON signed WS/count cross-check with final report, no rounding-based acceptance. The first 1.25 ns PASS did exceed 5% goal, but sweep continued to actual adjacent 0.70ns FAIL. Tmin is smallest tested complete PASS on 0.05 ns grid with adjacent lower FAIL, not proof for arbitrary untested real periods.

| Metric | Step 0 | Step 1 |
|---|---:|---:|
| Tmin (ns) | 1.45 | 0.75 |
| fmax (MHz) | 689.655172413793 | 1333.333333333333 |
| Area (µm²) | 2207 | 2189 |
| 9T latency (ns) | 13.05 | 6.75 |
| 10T acceptance (ns) | 14.50 | 7.50 |

Actual gain=100*(1.45/0.75−1)=+93.333333333333%; period −48.275862%, area −18 µm² (−0.8155867694%). G6 threshold >=5% met with identical functional/physical conditions. [Measured summary](summary.csv), [period summary PNG](derived/selected/s1_07_p0p75_period_summary.png), [improvement log (copied parent row + accepted child)](improvement_log.csv), [performance comparison PNG](derived/selected/performance_comparison.png). [Same-clock 1.45 diagnostic](same_period_1p45_analysis.md) provides an additional like-for-like comparison (setup +0.00155953→+0.507517 ns, 82→18 cell arcs, 2207→2095 area); do not confuse that trial with selected Tmin.

## Physical critical path evidence

Actual selected read-only supplementary STA same final routed ODB/SDC/SPEF and Liberty: setup `op_r[0]`→`Result[3]`, arrival0.810262 / required0.819106 ns, 6-digit WS +0.008844 vs exact official JSON +0.00884443. Launch clock0.103884 + C→Q0.118967 + logic0.575012 + wire0.012400 ns (26 comb arcs, 27 wire arcs; small rounding residual). Parent 82 comb arcs / logic1.257347 / wire0.046474 ns. CALC `q_prev`→`R[29]`, slack +0.019173ns, logic0.585457/wire0.003050 ns, 23 arcs; only 10.329ps slack gap versus global DONE selected. At 0.80ns earlier measured global path CALC q_prev→R[29], selected 0.75ns DONE; both remain important. Potential next bottleneck shared block-level serial carry and operand/decode/PP/saturation gates; no new architecture selected/implemented. Global hold B[14]→q[14], input-port constrained path, positive0.0837823 ns, no clock-to-Q assigned. All reported hold metrics nonnegative, missing stage metrics NOT_REPORTED. [Critical path analysis](critical_path_analysis.md), [actual 43-path CSV](critical_path_paths.csv), [comparison](derived/selected/critical_path_comparison.png), [same-variant raw STA](s1_07_p0p75_sta_01/critical_paths.log), [hold stages](hold_stage_audit.log), [actual mapped netlist audit](synth_audit_selected.log).

## Actual sources / comparison conditions / report evidence

- PC work `booth_mac/work/step1/`; remote `~/booth_mac/step1_work/orfs/seq`, isolated top mode700, evidence `~/booth_mac/evidence/phase6_step1/<variant>`. Active remote SDC restored selected 0.75ns; PC work SDC initially copied parent 1.45ns and remains unchanged for functional evidence; actual selected SDC in selected inputs snapshot SHA 2507d38cd38b0b5e7e5b1d8a9acc4f0aba30b8ca92836e5bbb8c30d309f6e904. Future accepted parent from selected inputs, not mutable work config.
- Q03 one reset false path, unchanged exact config SHA 54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98; only clk_period changes in physical reference, CLK I/O ratio 0.2 retained. Same actual environment byte check, OpenROAD v2.0-24135-gb57dad1 Yosys0.57, KLayout0.30.4; no PyYAML override/new settings, nice -n19 NUM_CORES2. Q13 remains source ZIP not found, extracted originals unchanged.
- All trial raw 8×97=776/776, STA9/9, functional55/55, actual main source 5/5 each and same parent config; Step0 phase5 manifest453/453 intact, prior Part1/PDF etc unchanged. [Sweep audit](sweep_audit.log), [preservation audit](preservation_audit.log), [server final check](server_final_check.log).
- Selected [native GDS](s1_07_p0p75/6_final.gds), SHA fab6ad04bc6de188c6c1c5ed47fad0708b8375507beaf518f1b6c7b495fabe98. [GDS layout](derived/gds/s1_07_p0p75_gds_layout.png), actual hierarchy bbox 73.95×73.95µm, not cell area. [Setup PASS](derived/selected/s1_07_p0p75_setup_timing.png), [Hold PASS](derived/selected/s1_07_p0p75_hold_timing.png), [adjacent setup FAIL](derived/s1_08_p0p70/s1_08_p0p70_setup_timing.png), [native 6_finish.rpt](s1_07_p0p75/6_finish.rpt), [6_report.json](s1_07_p0p75/6_report.json), all raw trial reports/stage logs/netlists/inputs in corresponding variant folders and per-run derived timing images.
- D-02 7.1 architecture; 7.2 actual regression logs and PNG; 7.3 VCD; 7.4–7.5 actual native timing and per-trial capture/hold; 7.6 measured sweep/area/gain; 7.7 actual improvement lineage and path comparison. Final submission and Step2 not authorized.
