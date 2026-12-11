# Step 1 / Step 2 same-period diagnostic: 0.75 ns

**Scope:** actual completed Step 1 selected trial `s1_07_p0p75` and actual
Step 2 first trial `s2_01_p0p75`, both at 0.75 ns. This is a same-clock
diagnostic between their distinct routed implementations, not a declaration
of Step 2's selected minimum period. Further sweep and selected supplemental
STA are separate.

## Native measured result

| Item | Step 1 | Step 2 first trial |
|---|---:|---:|
| Constraint, ns | 0.75 | 0.75 |
| Exact setup WS, ns | +0.00884443 | +0.00608735 |
| Exact hold WS, ns | +0.0837823 | +0.0825839 |
| Setup / hold violations | 0 / 0 | 0 / 0 |
| Native Design area, um^2 | 2189 | 2339 |
| Synthesized mapped instances | 1413 | 1742 |
| Synthesized DFFR_X1 | 129 | 129 |
| Final instances including filler/tap | 3291 | 3757 |
| Worst setup | op_r[0] -> Result[3] | op_r[0] -> Result[9] |
| Worst hold | B[14] -> q[14] | B[15] -> q[15] |
| Connected worst setup cell arcs | 26 | 22 |
| Connected worst setup wire pin arcs | 27 | 23 |
| Longest contiguous NAND2-family arc sequence | 12 | 3 |

Setup margin is 2.75708 ps smaller at the identical clock period.
The increase of 150 um^2 in native Design area is 6.85%; synthesized
instance count rises by 329 (23.28%). Cell counts are not area; unchanged
sequential count and register stems support the frozen sequential structure.
The actual native reports do not establish a performance improvement merely
because the arithmetic graph is shallower. Their clock period here is the
same; Step 2's adjacent-grid minimum still requires measured evidence.

## Actual connected worst setup path

The reproducible `audit_native_same_period_step2.py` checks both native
manifests, mapped cell types, every reported post-Q wire net connection,
every cell input/output arc's instance identity and exact capture D pin.
`native_same_period_0p75_audit.log` contains actual observed arc types,
largest rounded increments and fanout endpoints.

- Step 1 contains the verified chain of 12 contiguous NAND2_X4 arcs in
  the selected native worst setup path. Step 2's longest contiguous
  NAND2-family chain has only 3 arcs: `_2761_/ZN` -> `_2768_/ZN` ->
  `_2777_/ZN`, connected via actual mapped nets.
- Step 2's early `_2433_/ZN` (NOR2_X4) combines the buffered op_r[0]
  input with another mapped net, drives 14 loads, and the native output
  increment is about 0.07 ns (two-decimal report).
- Step 2's late `_2796_/ZN` (INV_X4) also has approximately 0.07 ns
  output increment; reported fanout 39, reported cap 103.27. Actual final
  net `_0522_` drives 10 NAND2_X2 and 29 NAND2_X1 A2 input pins.
  Forward tracing through two combinational levels reaches all 39
  Result[0..38]/D pins, not the sign Result[39]/D. For Result[9], the
  measured path continues to `_3203_/A2` (roughly 0.01 ns wire increment),
  through `_3203_` NAND2_X1 and `_3206_` AOI21_X1, to the actual D net
  of Result[9]. This is direct evidence of a late broadcast result-control
  condition. It is consistent with RTL final selection/saturation, but not
  an exact gate-level assignment to an isolated logical block.
- Step 1's largest rounded cell increments are ~0.05 ns
  (`_2003_` XNOR2_X1 and `_2025_` AOI21_X2); its highest report fanout
  in the path is 25 (`place257` BUF_X8), versus Step 2's 39.

The native path table uses only two decimal digits. Rounded zero
increments do not imply no wire delay. No exact combined logic/wire
delay is inferred by summing the rounded rows. The selected supplemental
STA will provide higher-precision path splits and measured CALC/DONE
family slack ordering.

## Optimization hypotheses for later approval only

If the selected actual Step 2 case remains DONE-limited, eliminating
already-measured serial carry structure alone is not assured to help:
the observed same-period path contains fewer arcs but still has a large
early operation-dependent and late broadcast delay. Candidates for
separate evaluation after the selected STA are early predecoded final
operation control (registered at accepted E0, maintaining reset/valid),
or a one-change refactoring of final overflow/result selection such
that the late high-fanout condition is reduced or prepared earlier.
The launch source and late shared net motivate those candidates; netlist
mapping and target-period P&R may alter the paths. Neither predicted
gain nor an approved change is asserted. If CALC becomes the next
near-critical path, consider a different arithmetic/Booth architecture
appropriate to that actual bottleneck. Adhere to one Booth group per
cycle, external protocol, reset policy and one major structural change
per experiment.

## Sources

- `../` (Step 1 selected) raw `s1_07_p0p75` and its already-preserved
  `synth_audit_selected.log`.
- Step 2 raw `s2_01_p0p75`, specifically `6_finish.rpt`, `6_report.json`,
  `6_report.log`, `synth_netlist/1_synth.v`, `final_native/6_final.v`
  and `evidence.sha256`; `synth_audit_0p75.log`.
- From workspace root, reproduce:
  `python -B booth_mac/work/step2/evidence/phase6/audit_native_same_period_step2.py booth_mac/work/step1/evidence/phase6/s1_07_p0p75 booth_mac/work/step2/evidence/phase6/s2_01_p0p75`.
- Native exact Setup/Hold metrics are primary; same-period path findings
  complement rather than replace the Tmin sweep audit.
