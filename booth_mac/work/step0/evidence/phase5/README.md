# Phase 5 — Step 0 physical baseline (sealed after G4)

## Selected baseline and measured sweep

Official server ORFS, Nangate45, target-resolution contract 0.05 ns. **Tmin = 1.45 ns**, variant `s0_03_p1p45`. Nearest smaller grid point 1.40 ns is actual final setup FAIL. These are measured tested periods; not a proof over all real periods or all physically possible placements. fmax uses actual minimum successful grid period, not the individual report's STA estimate.

| Variant | Clock (ns) | Flow exit | Setup worst slack (ns) | Setup count | Hold worst slack (ns) | Hold count | Design area (µm²) | Timing |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| s0_01_p2p00 | 2.00 | 0 | +0.360527 | 0 | +0.109862 | 0 | 2029 | PASS |
| s0_02_p1p70 | 1.70 | 0 | +0.12608 | 0 | +0.11001 | 0 | 2034 | PASS |
| s0_03_p1p45 | 1.45 | 0 | +0.00155953 | 0 | +0.111559 | 0 | 2207 | PASS |
| s0_04_p1p40 | 1.40 | 0 | −0.0231956 | 39 | +0.11004 | 0 | 2254 | FAIL |

- fmax = 1000/1.45 = 689.655172413793 MHz; 9Tmin = 13.05 ns; 10Tmin acceptance interval = 14.50 ns.
- Area = final native `6_report.log` Design area 2207 µm² (not die/core or filler/tap-inclusive total). Setup/hold signed whole-design values and counts read from actual final `6_report.json` and cross checked with `6_finish.rpt`. Selected setup report prints 0.00 MET because of rounding; precise signed WS is +0.00155953. At 1.40 ns, setup TNS = −0.717423 ns; hold TNS = 0. Full flow/GDS completed even for failed timing.
- Phase 4 exact same RTL+TB evidence: [Phase4](../phase4/README.md), full suite 34045/34045 PASS, 0 FAIL/TIMEOUT; source unchanged. `s0_03_p1p45/inputs/` contains actual frozen source, config and active SDC. No RTL optimization or TB edit. Original `booth_mac/orfs/seq` and former functional Step0 working path preserved.
- Clock/SDC hash `ce58f8d752de63a26f983e3e72a4b720e0e0f14174de5e61e25af0c9e6ade363` at selected run. Exact original config SHA256 `54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98`; Q03 false path append once, only period differences after Q03 ([diff](reference/q03.diff)). Selected PASS GDS SHA256 `2660b51eba76377920d4bdcbb767a76b9b290d67696e648d8baba9a937b9460c`.

## Critical path

- Selected post-route global setup: `op_r[0]$_DFFE_PN0P_/Q` → `Result[9]$_DFFE_PN0P_/D`; global final JSON signed WS +0.00155953 ns. Actual supplemental STA reproduces the selected final path with arrival 1.520713 ns, required 1.522272 ns, WS +0.001560 ns (6-digit report); clock launch latency 0.104169 ns, CK→Q 0.112729 ns, combinational logic 1.257347 ns, wire/input-pin arcs 0.046474 ns from actual increments (rounding residual few micro-ns). Logic delay dominates. This is a DONE control/decode → serial 41-bit final adder carry chain → saturation/result select path.
- CALC near-critical `q[1]` → `R[31]` (Booth recoding/PP and 32-bit RCA) +0.022632 ns; DONE `R[2]` → `Result[20]` +0.032790 ns, feedback `Result[0]` → `Result[20]` +0.076652 ns; see actual supplementary detailed report/analysis. Targeted paths are not substitutes for global timing. Critical path analysis identifies bottlenecks but does **not** approve or implement changes.
- Global hold `cnt[2]` → `cnt[2]`, exact +0.111559 ns, zero violations. All four final holds positive and count0. Stage metrics show no reported negative hold slack/positive hold count and CTS/GRT report no hold violations (missing metrics explicitly NOT_REPORTED; no claims of a hold fix).

## Reproduction and evidence index

Execution: `~/booth_mac/phase5_work/orfs/seq`, config paths resolve exactly 3 RTL files; `source /home/OpenROAD-flow-scripts/env.sh`. Each variant unique and sequential, `nice -n 19 make --file=/home/OpenROAD-flow-scripts/flow/Makefile DESIGN_CONFIG=$PWD/config.mk WORK_HOME=$PWD FLOW_VARIANT=<variant> NUM_CORES=2`. No Q06 override required. Remote evidence `~/booth_mac/evidence/phase5/<variant>`; active isolated SDC restored to selected 1.45 ns after sweep. Do not re-run or overwrite existing variant. Q13 original archive still unresolved; only supplied extracted sources verified.

| Required evidence | Local file |
|---|---|
| Preflight/setup and Q&A | [server_preflight.log](server_preflight.log), [server_setup.log](server_setup.log), [q03.diff](reference/q03.diff) |
| All actual sweep rows with paths, hashes, decisions | [summary.csv](summary.csv), [sweep audit](sweep_audit.log), [period summary](derived/baseline/s0_03_p1p45_period_summary.png) |
| Four native run evidence archives | [2.00](s0_01_p2p00/), [1.70](s0_02_p1p70/), [1.45](s0_03_p1p45/), [1.40](s0_04_p1p40/). Each includes input snapshot, actual flow/exit, raw final report/JSON, GDS, native ODB/SDC/SPEF/netlist, stage logs/reports and SHA256 manifest. |
| Baseline final timing evidence | [report](s0_03_p1p45/6_finish.rpt), [metrics](s0_03_p1p45/6_report.json), [setup PNG](derived/baseline/s0_03_p1p45_setup_timing.png), [hold PNG](derived/baseline/s0_03_p1p45_hold_timing.png), [area PNG](derived/baseline/s0_03_p1p45_area.png) |
| Adjacent fail evidence | [1.40 report](s0_04_p1p40/6_finish.rpt), [setup FAIL PNG](derived/s0_04_p1p40/s0_04_p1p40_setup_timing.png) |
| Selected native GDS + actual KLayout view | [6_final.gds](s0_03_p1p45/6_final.gds), [layout](derived/gds/s0_03_p1p45_gds_layout.png), [metadata](derived/gds/s0_03_p1p45_gds_layout.json) |
| Actual supplemental extracted STA | [raw critical_paths.log](s0_03_p1p45_sta_01/critical_paths.log), [analysis](critical_path_analysis.md), [43 path CSV](critical_path_paths.csv), [critical-path comparison PNG](derived/baseline/critical_path_comparison.png), same selected final ODB/SDC/SPEF and Liberty, read-only. |
| Synthesis, hold stage audit | [first trial synth audit](synth_audit_2p00.md), [baseline synth audit](synth_audit_baseline.log), [hold stage audit](hold_stage_audit.log) |
| Preservation | [local audit](preservation_audit.log), [remote final check](server_final_check.log), [baseline row](improvement_log.csv), phase5_manifest.csv |

D-02 7.1–7.3: [Phase3 architecture](../phase3/architecture.md) and [Phase4 independent TB, functional logs and waveform](../phase4/README.md). 7.4–7.5: derived per-trial setup/hold PNGs + native reports, exact JSON and hold-stage observations. 7.6: sweep + chosen fmax/area/latency/acceptance, adjacent failure. 7.7: baseline only; later optimization steps NOT RUN / zero recognized improvements. D-03 4–6: selected Step0 native inputs, common TB and GDS preserved; final variant/ZIP assembly deferred to authorized future phases.
