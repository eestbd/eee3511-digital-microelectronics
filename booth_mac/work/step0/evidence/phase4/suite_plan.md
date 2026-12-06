# Phase 4 — Step 0 full functional verification plan

승인 범위: G4-F. 기능상 최소 RTL 결함 수정만 허용, optimization/ORFS 금지.
근거: L pp.174,181–191, A p.25/64, VERIFICATION G4-F T-01~08.

## Reference and sampling

- 공통 TB는 외부 port만 사용. signed 32-bit multiplication 및 wide signed 41-bit addition/subtraction 후 signed comparisons to MAX40/MIN40; previous expected Result is independent of DUT.
- Inputs는 negedge drive, Result/out_valid는 posedge +1ns sample. 정상 요청마다 E0..E8 Result held/valid0, E9 golden Result/valid1; E10을 다음 요청의 E0 또는 explicit idle에서 검사. 정상 요청마다 latency 90ns (10ns TB period × 9); back-to-back accept edges 100ns 간격.
- Immediate asynchronous reset checks occur between clock edges. Abort cases sample E0..E3 (CALC) 또는 E0..E8 (DONE) then assert reset before next edge, no delayed completions, recovery request.
- Any X/Z on expected or actual Result and any out_valid mismatch fails. Missing E9 out_valid explicitly flags timeout. Independent 2,000,000 ns watchdog.
- Assertion count combines one pair check for each sampled edge or async reset, literal check, latency check, extra coverage/group check. A successful normal operation count is separate from assertion count, abort count and observed completions.

## Planned checks

| Group | Requests | Completions | Aborts | Edge samples | Literal checks | Async checks | Latency checks |
|---|---:|---:|---:|---:|---:|---:|---:|
| Initial reset / idle | 0 | 0 | 0 | 2 | 0 | 1 | 0 |
| T-01 lecture five + signed MUL/MAC/MAC/MSUB/CLR chain | 10 | 10 | 0 | 100 | 10 | 0 | 10 |
| T-02 5×5 MUL Cartesian boundary, six-op signed chain | 31 | 31 | 0 | 310 | 10 | 0 | 31 |
| T-03 CLR + 512 MAC + MSUB recovery | 514 | 514 | 0 | 5140 | 3 | 0 | 514 |
| T-04 CLR + 513 MSUB + MAC recovery | 515 | 515 | 0 | 5150 | 3 | 0 | 515 |
| T-06 5 consecutive operations (+ idle before/after) | 5 | 5 | 0 | 52 | 5 | 0 | 5 |
| T-07 prime and busy poisoned request, then 12 idle edges | 2 | 2 | 0 | 32 | 2 | 0 | 2 |
| T-08 three prime/recovery pairs, CALC/DONE aborts, 12 idle edges after each reset | 8 | 6 | 2 | 109 | 6 | 3 | 6 |
| T-05 2000 random requests + final 12 idle edges | 2000 | 2000 | 0 | 20012 | 0 | 0 | 2000 |
| Total | 3085 | 3083 | 2 | 30907 | 39 | 4 | 3083 |

Extra: before/after T-06 back-to-back count delta=4 including sustained valid through busy E1..E9 and new E10 acceptance (nine poisoned samples), T-07 separate poison sample delta=9 and E10 deassertion, T-05 random count/opcode coverage=2000 (3 checks); group count assertion T-01~08 (8); final coverage invariant (1). Total full assertions planned = 34045. Expected successful normal operations = 3083, observed E9 completions = 3083, explicit aborts = 2, FAIL=0, TIMEOUT=0.

T-01 first 5 literals 81,12,42,38,0; signed chain -35,-29,-49,-43,0. T-02 boundary set MIN16, MAX16, -1, 0, 1; L188 exact four products plus signed chain (−1073709056, −32767, 1073676289, 2147418113, 1073741824, 0). Saturation literals: positive after 511 MAC 548682072064, 512th MAX40=549755813887, recovery MAX40−1; negative 512th exactly MIN40=−549755813888, 513th clamp, recovery MIN40+1. Random seed initial 32'h13579BDF, 2000 random op/A/B requests with opcode/sign counts.

Unit test (separate design-specific TB): encoder 8 patterns, RCA W32 10 cases and W41 10 cases including L p174, total 28.

Representative DUMP run with same common TB, +WAVE_ONLY: 3×27 (81) and exact consecutive MAC(2,5)→91, E0→E9 and E10→E19, two final idle samples; expected requests/completions=2, edge checks=24 (including two startup), literals=2, async=1, latency=2, one back-to-back assertion, final coverage assertion, total=31, FAIL0. Actual Step0 internal R sequence `0, -3, -15, 81...81` verified separately from saved actual VCD, not part of common TB's functional reference.
