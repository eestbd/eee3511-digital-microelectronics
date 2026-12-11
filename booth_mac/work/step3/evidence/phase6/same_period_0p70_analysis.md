# Actual same-clock diagnostic — 0.70 ns (not Step3 Tmin decision)

Sources: frozen selected Step2 `s2_02_p0p70` and actual Step3 `s3_01_p0p70`, both at 0.70 ns. `native_same_period_0p70_audit.log` verifies both 97/97 raw manifests and native report data pin connectivity against actual mapped final Verilog netlists. Global timing numbers below are exact `6_report.json` values; individual native `6_finish.rpt` pin increments are only printed to two decimals. No fixed layout is implied: both designs underwent actual synthesis and routing under identical evaluation conditions.

| Actual metric | Step2 | Step3 at same clock |
|---|---:|---:|
| Setup worst slack (ns) | +0.005553 | +0.0237172 |
| Hold worst slack (ns) | +0.0701015 | +0.0669234 |
| Setup/Hold violation count | 0 / 0 | 0 / 0 |
| Design area (µm²) | 2382 | 2606 |
| Synth mapped cells | 1742 | 1786 |
| DFFR_X1 cells | 129 | 166 |
| Global worst setup | op_r[0] → Result[9] | q[1] → R[29] |
| Connected cell / wire pin arcs | 21 / 22 | 20 / 21 |
| Longest contiguous NAND2-family arcs on global path | 3 | 7 |

Same-period setup worst slack increases by 18.1642 ps; the global setup family moves from DONE to CALC. Hold remains positive but decreases 3.1781 ps. Design area grows by 224 µm² (+9.4039%). These are same-period observations, not Step3 selected-performance or Tmin assertions.

The Step3 global path `q[1]→R[29]` has actual mapped cell types: INV_X1(2), NAND2_X1(7), NAND2_X2(3), NAND2_X4(3), NAND3_X1(1), NOR2_X1(1), NOR3_X1(1), OAI22_X1(1), XNOR2_X1(1). The longest connected seven consecutive NAND2-family arcs are `_2297_/ZN → _2309_/ZN → _2367_/ZN → _2371_/ZN → _2380_/ZN → _2382_/ZN → _2389_/ZN`. This sequence was checked against actual intermediate nets; the native two-decimal delay increments do not yield exact total logic/wire values.

On that global CALC path, `_2154_/ZN` (NAND2_X4) fans out to 16 actual OAI22 A1 sinks, with mapped combinational reachability to the D pins of all 16 high-half `R[16..31]` registers across 5–8 combinational cell levels. Additional `_1803_/ZN` (NAND2_X4) has fanout 13 and about 0.04 ns printed delay. The single largest printed cell increments include `_2209_/ZN` XNOR2_X1 and `_2296_/ZN` NOR3_X1, both approximately 0.05 ns. Thus the actual CALC bottleneck is now consistent with the high-fanout Booth/partial-product/accumulation cone rather than only the original final-stage output logic. This does not infer a precise abbreviation-level RTL mapping from flattened name alone.

One specific decode mapping can be proved exactly: actual `_1800_/ZN = ~(q[1] & (q[0] | q_prev))`; `_1801_/ZN = ~(q[0] & q_prev)`, `_1802_/ZN = ~q[1]`, `_1803_/ZN = ~(~(q[0] & q_prev) & ~q[1])`; `_2154_/ZN` NANDs the outputs of `_1800_` and `_1803_`. All eight control combinations give 1,1,1,0,0,1,1,1 in `{q[1],q[0],q_prev}` binary order, exactly the complement of Booth `two`. Therefore this particular high-fanout physical net `_1476_` is `!two`. The equality was independently checked from actual mapped gate inputs using the small-cone evaluator. This does not imply all remaining flattened gates can be assigned one RTL expression.

The new register boundary is present in RTL, the same-clock global path no longer includes the old DONE cone, and the measured comparative margin improves. It does not yet prove that *all* of the E0 (new first-group path), E8 (41-bit final arithmetic), and E9 (sum-register saturation/output selection) families have enough slack to reach the next 0.65 ns target. That requires the independently selected trial's full supplemental post-route STA and actual adjacent failing run. A 0.70 ns PASS alone is not a valid Step3 frequency improvement.

No new physical simulation/STA was run for this diagnostic: it reuses the two preserved native archives and same-period exact JSON/path reports.
