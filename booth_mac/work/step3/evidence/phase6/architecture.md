# Step 3 — approved cycle repartition (source-derived)

## Scope and parent

The frozen recognized parent is Step2 `s2_02_p0p70`: 0.70 ns, 1,428.571428571429 MHz, design area 2,382 µm², actual setup/hold worst slack +0.005553/+0.0701015 ns. Step2 DONE `op_r[0] → Result[9]` includes subtraction selection, long arithmetic, and late result-selection load; CALC `q_prev → R[31]` is only 8.607 ps behind. Q-10 explicitly permits group zero at E0, seven remaining groups during CALC, and final arithmetic in the last CALC cycle. The purpose is to insert a sequential arithmetic/selection boundary, not simply to rename a path. No promised physical improvement is inferred from the RTL.

Only `rtl/booth_mac_seq.v` is changed relative to the selected Step2 six-file snapshot. SHA-256: `722b5001f52968ea2cc5e355f41858c87a03d6eb87988d83c7eda6ee4d21c91f`. `rtl/adder.v`, `rtl/booth_enc.v`, common `tb/tb_booth_mac.v`, config and parent-reference SDC match byte-for-byte (5/5). The existing W32 Booth CALC and W41 final adder combinational expressions are kept exactly. Top port list and FSM state encoding are identical. The explicit new 17-bit instance is of the same structural adder, a dependency of initializing the first PP without modifying the common adder or inserting behavioral arithmetic.

## E0 initialization identity

First-digit overlap bit is always zero. With signed A and `G0={B[1:0],1'b0}` the Booth digit is `d0 = B[0] - 2·B[1]` (reference only). The implementation uses the four-way table, not an arithmetic multiplier/subtractor:

| `B[1:0]` | Booth group | Digit | Value stored into R at E0 |
|---|---|---:|---|
| 00 | 000 | 0 | 0 |
| 01 | 010 | +1 | sign-extended A |
| 10 | 100 | −2 | sign-extended (−A) shifted left one |
| 11 | 110 | −1 | sign-extended (−A) |

`u_e0_neg` uses `adder #(W=17)` with operands `~{A[15],A}` and zero, carry-in 1. Width 17 covers +32768 when A=−32768. The 17-bit result is sign-extended to 32 **before** any doubling, so +65536 at digit −2 is valid. Capturing the initial partial product stores exactly one group at E0. The E0 cone and existing CALC cone are physically distinct combinational expressions, but are mutually exclusive in their only R update schedule; no second Booth group is stored or accumulated in parallel.

## Actual RTL edge schedule

Let `S_i = signext(A) << (2i)`, `Q_i = B >> (2i)` (logical right shift), and `R_i` be the accumulated low-32-bit sum of Booth digits G0…G(i−1). No later group is used in computing the current one.

| Edge | Pre-edge state / cnt | Action | Post-edge state / cnt | External Result/out_valid |
|---|---|---|---|---|
| E0 | IDLE / any, valid | Capture op/A/B; `R=PP0`, `S=S1`, `q=Q1`, `q_prev=B[1]` | CALC / 0 | old Result / 0 |
| E1…E7 | CALC / 0…6 | Existing `u_enc` + `u_calc`: single next group, update R/S/q/q_prev | CALC / 1…7 | old Result / 0 |
| E8 | CALC / 7 | R is exact completed product; capture unsaturated 41-bit `final_sum` in `final_sum_r`; hold R/S/q/q_prev | DONE / 7 | old Result / 0 |
| E9 | DONE / 7 | Saturate/select using `final_sum_r` or held R; commit once | IDLE / 7 | new Result / 1 |
| E10 | IDLE, next valid | May accept next request, reset group schedule | CALC / 0 | result of E9 / 0 |

The eight CALC cycles remain E1…E8. Booth group processing edges are E0…E7; E8 is final arithmetic only. Busy inputs are ignored, Result stays stable until E9, and the acceptance interval remains 10T with output at 9T. All original sequential values have identical async-active-low reset values. New `final_sum_r[40:0]` has explicit async reset to all zeros and is never committed from an aborted request.

## E8 → E9 arithmetic boundary

For MAC/MSUB, the existing W41 arithmetic uses the signed previous 40-bit Result extended to 41, signed 32-bit product R extended to 41, and `sub_final=(op_r==2'b10)`. Subtraction is complement/cin as in Step2. The registered sum carries its overflow sign bit and original 40 result bits. E9 uses the same two-bit overflow decoding (`01` positive maximum, `10` negative minimum, otherwise ordinary result) but no arithmetic carry propagation. 41 bits mathematically cover `previous ± signed product`, so saturation remains exact including crossing and returning from limits. MUL still uses sign-extended held R; CLR returns zero. The E8 arithmetic register captures even under MUL/CLR, then E9 discards it for those modes, preserving simple control and exact output semantics.

This is the single allowed schedule change. No prefix optimization, encoder optimization, reset removal, operand predecode, external protocol change, or timing-constraint relaxation is included. New E0 input→R may become critical; CALC has the same arithmetic cone but changed register enable/mux conditions; E8 arithmetic→`final_sum_r` retains the final carry and subtraction control but excludes E9 saturation/result selection; E9 now has register→selection→output. All four path families must be measured with post-route timing; additional register area is an expected trade-off, not a measured estimate.

## Verification evidence

- `top_change.diff`: exact source difference versus frozen selected Step2.
- `audit_step3_structure.py` / `static_audit.log`: source-scope and algebra checks. Independent integer identity verified for all 262,144 signed A/first-digit combinations, all 65,536 B recodings, and signed widened arithmetic bounds. These are not simulation results.
- `tb_step3_schedule.v`: separate supplemental internal checker; never modifies the frozen common TB. Verifies all 262,144 E0 combinational PP vectors, 1,175 complete requests (16 boundary, 128 PRNG, 1,030 saturation/clear/recovery, 1 final recovery), 2 aborts and 3 async resets, 141,192 per-edge register assertions. Independent radix-4 algebra and multiplication/widened signed arithmetic are TB-only. E0–E9 state, counter, op/A/B capture, R/S/q/q_prev, final_sum_r, Result/out_valid checked; immediate next acceptance is exercised across successive transactions. Busy valid input is deliberately perturbed.
- Functional and physical pass/fail are based only on raw returned artifacts and gate audits, linked separately in Step3 evidence index.
