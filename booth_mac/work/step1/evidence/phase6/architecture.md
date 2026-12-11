# Step 1 architecture — 4-bit Block CLA (approved single change)

Parent: Step 0 actual accepted `s0_03_p1p45`, Tmin 1.45 ns, fmax 689.655172413793 MHz, area 2207 µm². Parent actual input snapshots are under `../../../step0/evidence/phase5/s0_03_p1p45/inputs` (see `parent_inputs.sha256`). Only common parameterized `rtl/adder.v` changes.

## Carry architecture

For block k of actual width b=min(4,W-4k):

- bit propagate P_i=a_i XOR b_i, generate G_i=a_i AND b_i.
- group P = AND of all actual b propagates.
- group G for b=4: G3 | (P3&G2) | (P3&P2&G1) | (P3&P2&P1&G0). For b=1,2,3, use exactly the appropriate shortened expression.
- next block carry C_(k+1)=group_G | (group_P & C_k); C_0=cin.
- Bit carries within the block are direct lookahead expansions from C_k, not the preceding bit carry. Example c2 = G1 | (P1&G0) | (P1&P0&C_k). Sum bits P_i XOR c_i.
- cout = carry after the **last actual block**, including a short tail. No padded bit/carry and no new register.

```
 a,b --> local P/G logic       (4-bit group)       (4-bit group)
                |                     |                   |
cin ----> [G0,P0 lookahead] --C1--> [G1,P1] --C2--> ... [tail G,P] --> cout
                |                     |                   |
            direct c1..c3         direct c1..c3       actual b only
                |                     |                   |
             sum[3:0]              sum[7:4]            final sum
```

W32: 8 full blocks, W41: 10 full blocks + 1-bit final block. The same generic `adder` and group algorithm instantiate for both. Block-to-block group carry remains serial; parallel prefix is neither applied nor combined. All arithmetic in `localparam`/generate/slice indices is elaboration-time; datapath uses bitwise gates only. Compile-time 4*k is Q-11 allowed. Top hierarchy, adder port/default W=40, Booth encoder/PP, FSM/cycle schedule, saturation, reset and external protocol unchanged (source SHA verified). Saturation still computes the actual W41 extended sum and clamps to W40.

## Functional evidence

- Actual same Icarus Verilog on official server; existing W32/W41+encoder tests 28/28 PASS, standalone CLA test 50724/50724 over 19 widths (W1..7 exhaustive, W8..11/W32..35/W40..43 directed/boundary/random). Independent widened golden checks both sum and cout, including X/Z detection, every possible tail remainder class, full block carry propagation and complement add.
- Frozen common TB exact SHA256 231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a. Full regression 34045/34045, wave run 31/31, actual VCD audit 218/218. Unit/full/wave raw logs identical to Step0, no Fail/Timeout. See `functional/`, `derived/functional/`, `derived/waveform/`.
- These tests verify behavior under the stated coverage and structural constraints; do not by themselves imply physical timing PASS.

Step 1 physical timing results are tracked separately in actual variant archives and `summary.csv`.
