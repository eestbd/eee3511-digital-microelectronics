# First Step 0 ORFS trial (2.00 ns) — mapped structure and route-path audit

- Variant: `s0_01_p2p00`, archived in sibling directory.
- Evidence: `synth_audit_2p00.log` (actual stdout of `audit_synth_netlist.py s0_01_p2p00`, exit 0). Audit script only reads the archived inputs/log/netlists and cannot mutate the trial. It is reusable for the final selected Step 0 trial.
- Scope: G5 first-trial structural synthesis check and preliminary actual critical path; **not** the final Tmin measurement.

## Source and mapped structure evidence

The actual `inputs/rtl/{adder.v,booth_enc.v,booth_mac_seq.v}` and common `inputs/tb/tb_booth_mac.v` are byte-identical to the Phase 4 frozen hashes. Actual config matches the distribution. Direct RCA RTL constructs (`carry[0]=cin`, per-bit `p=a^b`, `carry[i+1]=(a[i]&b[i])|(p&carry[i])`) and W32 CALC / W41 DONE instantiations are present, no `*` in comment-stripped RTL. `stage_logs/1_1_yosys_canonicalize.log` lists exactly the 3 user RTL files plus Nangate45's platform cell definitions; no TB. Actual Yosys ABC area script is reported by canonicalize/synth; `1_2_yosys.log` invokes `abc_area.script`, with `-D 2.0`. Generic Yosys pass names ALUMACC ("create $alu and $macc cells") and TECHMAP reading a library mapping file are not actual multiplier instantiations.

| Artifact | Actual mapped instance count | DFFR_X1 | Unique cell types |
|---|---:|---:|---:|
| synth_netlist/1_2_yosys.v | 1195 | 129 | 38 |
| synth_netlist/1_synth.v | 1195 | 129 | 38 |
| final_native/6_final.v | 2935 | 129 | 44 |

Each audited netlist contains exactly one flattened `booth_mac_seq` module, only mapped standard-cell instances with Nangate45-style types, no `$mul`/`$macc` actual tokens or multiplier-like mapped cell types; the final routed netlist additionally includes fill/tap/clock buffers. The physical cell list alone is not proof of source operator legality, since a source multiply can be mapped to gates: combine with verified source hashes/direct RTL and synthesis source-list above. Logical RCA source structure is directly implemented; standard-cell logic mapping can restructure it.

Actual register instance naming and counts are stable across both synth and final routed netlists: `q` 16, `q_prev` 1, `S` 32, `R` 32, `op_r` 2, `Result` 40. Names include `R[0]$_DFFE_PN0P_`, `Result[0]$_DFFE_PN0P_`, `q_prev$_DFFE_PN0P_`; the supplemental STA uses actual OpenSTA output Q/QN and D pin objects and enumerates name matches rather than guessing those instance IDs.

## Preliminary 2.00 ns global setup/hold observation

Official routed `6_finish.rpt`, sections `finish report_checks -path_delay max` and `min`, and exact `6_report.json`:

- Worst setup slack **+0.360527 ns**, start `op_r[0]$_DFFE_PN0P_` Q, end `Result[17]$_DFFE_PN0P_` D, core_clock rising launch/capture. Rounded path arrival 1.71 ns, required 2.07 ns. No timing violations.
- The actual mapped critical path includes 81 combinational cell-output occurrences after launch Q, counted from the global setup data path section (not including source flip-flop Q); of these 74 NAND2 (56 NAND2_X4 and 18 NAND2_X2). The rounded report shows a long physically mapped gate chain.
- Concrete mapping evidence from `synth_netlist/1_synth.v`: _1608_ INV_X2 inverts `op_r[0]`; _1609_ NAND2_X4 outputs inverse of MSUB decode (`!(op_r[1] && !op_r[0])`, i.e. inverse sub_final) onto _0919_. Actual setup report shows that net fanout 32 and _1625_ / _1626_ XNORs feeding subsequent serial NAND2 carry-related network, then _1914_ AOI21 drives _0114_ → Result[17] D. This associates the measured bottleneck with DONE-stage operation decode, 41-bit final accumulation carry path and final selection/saturation logic, not merely an assumed worst-case CALC path. Exact logic/wire split and both loop paths await supplemental final selected Tmin routed STA.
- Worst hold slack **+0.109862 ns**, start and end `cnt[2]$_DFFE_PN0P_`, rounded arrival .22 ns / required .11 ns. `stage_logs/4_1_cts.log` and `5_1_grt.log` explicitly state `[INFO RSZ-0033] No hold violations found.` Relevant stage JSON hold slack: floorplan .105656, globalplace .106475, placeopt .106475, detailedplace .107191, CTS .110203, globalroute .112626, finish .109862 ns. All reported hold violation counts zero. No detected hold timing violation requiring hold repair at this trial.

The 2.00 ns trial is an actual PASS, but its route and endpoint cannot be extrapolated to the final selected Tmin without inspecting the corresponding selected trial evidence.
