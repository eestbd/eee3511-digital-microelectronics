# Phase 6 — Step 2 recognized improvement (S2-20261207-01)

**Selected `s2_02_p0p70`: actual 0.70 ns Setup/Hold PASS; adjacent 0.65 ns actual Setup FAIL on the 0.05 ns grid. G6 Step2 individual PASS, two recognized improvements of at least three required. Overall Phase 6 remains in progress. No Step 3 changes or experiments.**

## Approved single change and trade-off

Frozen parent [Step 1](../../../step1/evidence/phase6/README.md), `s1_07_p0p75`. Only `rtl/adder.v` changed: common local 4-bit CLA retains all bit/group P/G formulas, intra-block carries and exact tail treatment; serial inter-block carry replaced by sparse truncated Brent–Kung prefix, using the actual number of groups. W32=N8; W41=N11 (ten 4-bit groups and a real 1-bit tail). Symbolic N8 BK 11 merges / depth4, KS 17/depth3; N11 BK 15/depth5, KS 29/depth4. These are graph counts, not measured mapped cells or STA. BK chosen to reduce serial dependency while limiting merge count and routing burden. Actual graph verification: 2,080 inclusive prefixes over N1..64; unchanged Booth encoder, PP, FSM, saturation, resets, E0–E10 and top-level protocol. No other optimization.

[Plan](plan.md), [architecture](architecture.md), [datapath/protocol PNG](derived/architecture/step2_datapath_protocol.png), [prefix structure PNG](derived/architecture/step2_sparse_bk_graph.png), [RTL diff](adder_change.diff), [graph audit](prefix_graph_audit.log), [static audit](static_audit.log).

## G4 actual functional/protocol regression

| Suite | Actual PASS | FAIL | TIMEOUT |
|---|---:|---:|---:|
| Legacy original units | 28 | 0 | 0 |
| Frozen independent adder tests, 19 widths | 50724 | 0 | 0 |
| Frozen common full regression | 34045 | 0 | 0 |
| Representative waveform suite | 31 | 0 | 0 |
| Actual VCD post-edge checks | 218 | 0 | — |

CLA W1..7 exhaustive 43688; larger widths directed216 + boundary676 + random6144; W32 594, W41 612; seed `c1a047a5 xor W`. Golden checks sum/cout. Common test suite uses independent Golden Model for MUL/MAC/MSUB/CLR, signed boundaries/saturation/recovery, resets, busy ignored, 9T latency/10T acceptance/Result stability, 2000 random operations with frozen seed; actual 3085 accepted requests, 3083 completions and 2 reset aborts. All 11 compile/elaboration/sim and tee exit0; no compiler diagnostics, all four raw simulation logs byte-identical to Step1, three common logs also match Step0. Raw functional archive 55/55 hashes. [Function log](functional/full_sim.log), [adder log](functional/cla_sim.log), [functional audit](derived/functional/functional_audit.log), [adder unit PNG](derived/functional/block_cla_unit_summary.png), [full suite PNG](derived/functional/common_regression_summary.png), [protocol waveform](derived/waveform/protocol_waveform.png), [VCD checks](derived/waveform/waveform_check.txt).

## Actual ORFS post-route sweep

| Clock (ns) | Variant | Setup WS (ns) | Hold WS (ns) | Violations setup/hold | Design area (µm²) | Timing |
|---:|---|---:|---:|---:|---:|---|
| 0.75 | s2_01_p0p75 | +0.00608735 | +0.0825839 | 0/0 | 2339 | PASS |
| 0.70 | s2_02_p0p70 | +0.00555300 | +0.0701015 | 0/0 | 2382 | PASS |
| 0.65 | s2_03_p0p65 | −0.0385227 | +0.0582402 | 39/0 | 2798 | FAIL |

Each flow completed normally with make/tee exit0; final 0.65 ns setup TNS −1.20256 ns, not a tool exit failure. All reported complete trials pass hold; no negative hold slack or positive hold violation counts observed in available stage metrics (missing fields explicitly N/R, not assumed zero). At selected 0.70 ns detailed placement Setup/Hold +0.00281664/+0.104464 ns, CTS +0.00487094/+0.0689989 ns, global route +0.00175243/+0.0675661 ns, and final +0.005553/+0.0701015 ns, no violations at these stages. Faster trial 0.65 ns has setup negatives at seven reported stages incl final. Tmin means lowest tested complete PASS on the requested grid with measured adjacent lower FAIL, not proof over arbitrary periods. No early stop at the 5% threshold.

| Metric | Step 0 | Step 1 | Step 2 |
|---|---:|---:|---:|
| Tmin (ns) | 1.45 | 0.75 | 0.70 |
| fmax (MHz) | 689.655172413793 | 1333.333333333333 | 1428.571428571429 |
| Design area (µm²) | 2207 | 2189 | 2382 |
| 9T latency (ns) | 13.05 | 6.75 | 6.30 |
| 10T acceptance (ns) | 14.50 | 7.50 | 7.00 |

Actual gain vs Step1: `100*(0.75/0.70−1) = 7.142857142857%` (≥5%); period reduction 6.666667%, area +193 µm² (+8.816811329374%), total fmax improvement vs Step0 +107.142857142857%. At identical 0.75 ns, Step2 area 2339 vs Step1 2189, setup +0.00608735 vs +0.00884443 ns; the same-clock gain is not inferred from a symbolic prefix graph. Actual synthesis mapped cell count 1413→1742, unchanged 129 DFFR; design area is the native 6_report.log metric, not footprint or GDS bbox. [Same-period analysis](same_period_0p75_analysis.md), [sweep CSV](summary.csv), [period PNG](derived/selected/s2_02_p0p70_period_summary.png), [improvement ledger (parent rows retained)](improvement_log.csv), [performance PNG](derived/selected/performance_comparison.png), [stage CSV](derived/selected/timing_stage_audit.csv).

## Measured critical paths

Supplementary read-only STA of selected exact final ODB/SDC/SPEF reproduced global timing; 43 reported paths, 11 groups, native raw hashes and mapped pin connectivity validated. Global/DONE `op_r[0]→Result[9]` arrival 0.765994 / required 0.771547 ns, post-anchor cell increments 0.507778 ns, wire increments 0.019863 ns, 21 combinational cell/22 wire arcs. Step1 global 26 arcs, logic0.575012 and wire0.012400 ns. Consecutive NAND2 family chain reduced from 12 arcs to 3 (0.050169ns); worst Step2 cell increment `_2637_/ZN` XNOR2_X1 0.045390 ns, longest wire `place298/Z→_3202_/A2` 0.013956 ns (fanout22). CALC `q_prev→R[31]` slack +0.014160 ns, only 8.607 ps above global DONE, logic0.520745/wire0.003114 ns, 24 cell arcs. CALC longest single cell OR2_X1 0.054358 ns and 6 consecutive NAND2 family arcs 0.108068 ns. Worst hold `B[15]→q[15]` input-port path, exact +0.0701015 ns. Actual global top five setup all op_r[0] to Result bits; CALC also near-critical. No standalone block delay is claimed from flattened path groups.

[Selected critical-path analysis](critical_path_analysis.md), [43-path CSV](critical_path_paths.csv), [mapped trace CSV](critical_path_trace.csv), [comparison PNG](derived/selected/critical_path_comparison.png), [raw selected STA](s2_02_p0p70_sta_01/critical_paths.log), [parser audit](critical_path_parse.log), [mapped trace audit](critical_path_trace.log), [mapped control cone audit](critical_path_control_cones.log), [synthesis audit](synth_audit_selected.log). The next choice must address measured DONE and near-critical CALC together or acknowledge potential bottleneck swap; no next architecture implemented or tested.

## Recommendation only (next approval required)

The next valid grid target from 0.70 ns is 0.65 ns (7.692308% fmax gain). At fixed current path/skew margins this would need about 44.447 ps improvement on DONE and 35.840 ps on CALC; this is a budget illustration, not P&R prediction. The measured 0.65 ns failing trial's worst path is `op_r[1]→Result[8]` and it has 39 setup violations. Selected DONE shows `!sub_final` decode feeding the arithmetic and late high-fanout Result-selection cone; CALC contains the mapped Booth `one` decode (`q[0] XOR q_prev`) and PP/carry logic. An isolated operation predecode might help DONE but expose CALC immediately. Dense KS adds symbolic prefix merges/wiring, so it is not the first recommendation given the demonstrated area and wire increase.

Recommend investigating one approved major change: **cycle repartition** explicitly permitted by Q-10 (E0 first Booth group, E1–E7 remaining seven groups, E8 last CALC cycle to register final arithmetic, E9 saturation/operation select and Result/out_valid commit; E10 next acceptance). The proposed register cuts the late 41-bit addition and result-selection path; preserve all external ports/9T/10T, IDLE→CALC eight cycles→DONE, one Booth group per cycle, existing reset semantics and common adder. It may expose CALC or a new input→E0 path and increase register area; 0.65 ns PASS is not promised. Only inspect/implement under a new Step3 user approval. Do not concurrently change adder or Booth decoding.

## Frozen inputs, comparison conditions and evidence map

- PC `booth_mac/work/step2/`, official remote `~/booth_mac/step2_work/orfs/seq`, independent archive `~/booth_mac/evidence/phase6_step2/`. Remote active SDC restored selected 0.70ns; PC working SDC retained parent reference 0.75ns. Use selected input snapshot for future accepted parent, not mutable working config. Selected adder SHA `7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465`, TB SHA `231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a`, selected SDC SHA `c161819973779ba5d14067c3624f14508269f482aadaf1171099429dc9b2ccd3`, config SHA `54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98`.
- Q-03 reset false-path exactly one at end; exact same config, period-normalized SDC, I/O delay ratio0.2, actual environment/tool versions (OpenROAD v2.0-24135-gb57dad1, Yosys0.57, KLayout0.30.4), nice -n19 NUM_CORES=2, sequential jobs. Source input five hashes and native 4+5 hashes each verified. Q-13 original ZIP unavailable; extracted distribution untouched. Does not invalidate identical-condition relative measurement, but provenance not officially resolved. Q-12 and Q-17 remain open.
- Raw three physical archives 291/291, supplemental 9/9, functional55/55. Step0 453/453, Step1 986/986 and prior Part1, Phase3/4 & original PDF/distribution hashes unchanged; server Part1 raw four hashes identical and no own ORFS running. [Sweep audit](sweep_audit.log), [preservation audit](preservation_audit.log), [server final check](server_final_check.log).
- Selected [native GDS](s2_02_p0p70/6_final.gds) SHA `109427981112b0e820f2c8bb4ff4ce53a6fa04ccad59bb130152e2f2d03b8978`, [KLayout actual layout](derived/gds/s2_02_p0p70_gds_layout.png) hierarchy bbox 78.28×78.28 µm (not cell area), [setup PASS](derived/selected/s2_02_p0p70_setup_timing.png), [hold PASS](derived/selected/s2_02_p0p70_hold_timing.png), [adjacent setup FAIL](derived/s2_03_p0p65/s2_03_p0p65_setup_timing.png), [native finish report](s2_02_p0p70/6_finish.rpt), [JSON](s2_02_p0p70/6_report.json), reports/snapshots/netlists/logs for each variant retained.
- D-02 7.1 diagram/architecture/diff; 7.2 frozen regression logs and unit/full PNGs; 7.3 VCD/waveforms; 7.4–7.5 native timing, per-trial setup/hold/stage captures; 7.6 native area/period sweep and performance; 7.7 accepted improvement ledger and actual paths incl 0.65 failure. Formal report/submission still not authorized.
