# Step 0 — 공식 기준 구조 (Phase 3)

기준: L(전체 강의자료) pp.163–180, S(국문) pp.46–63, A(과제) pp.13–20/52–59,31/70 및 Q-07~12/16. 이 문서는 RTL 구현 전에 확정한 **설계 계획/구조**이며 기능 실측 결과가 아니다.

## Datapath

```text
                 IDLE/E0 capture
  A[15:0] ---- sign-extension ----> S[31:0] ------+
  B[15:0] ------------------------> q[15:0]       |
  op[1:0] ------------------------> op_r           |
                                      |            v
                          {q[1:0], q_prev}   0 / S / (S << 1)
                                      |        ^  MUX
                                  booth_enc ---+  X[31:0]
                                  one/two/neg      XOR with neg
                                                   Y[31:0]
                                      neg ---------> cin
                  R[31:0] -----------------------> 32-bit RCA
                                                     |
                                         D[31:0] ----+
                                            |  CALC/E1--E8
                                            v
                                          R register
                                            |
     Result[39:0] -- sign extend 41 ------+ | sign extend to 41
                                          | v
                                          | product41 XOR sub_final
                                          +----> 41-bit RCA (cin = sub_final)
                                                     |
                                                 final_sum
                                               [40:39] check
                                   MUL / MAC / MSUB / CLR MUX
                                                     |
                                      DONE/E9 store Result, out_valid
```

- q_prev = 이전 q[1]; q의 논리 right shift 2 및 S의 left shift 2를 매 CALC edge에서 수행.
- 32-bit CALC RCA는 R + Y + cin의 의미를 gate carry chain으로 구현. 16×16 signed 결과는 signed 32-bit 범위에 있고, 중간 S/R bitvector wrap은 32-bit modular 계산의 일부이다.
- 41-bit DONE RCA 입력은 40-bit 기존 Result 및 32-bit R의 sign extension. MSUB에서 Product XOR 및 cin=1 사용. `final_sum[40:39]` = 01이면 MAX40(2^39−1), 10이면 MIN40(−2^39), 그 외 low40. MUL은 sign-extended R, CLR은 0.
- a_r/b_r는 skeleton에 있던 입력 capture/reset mirror도 유지(실제 계산 입력은 같은 E0에 저장되는 S/q). 추가 pipeline 없음.
- 000/111 Booth digit 0, one/two/neg=0; L p.173의 bitwise 식 그대로. 두 RCA의 actual 인스턴스 폭은 W=32와 W=41.
- 모든 register의 async active-low reset 유지. Datapath 산술 연산자 금지; compile-time generate 폭/bit index 및 FSM counter 덧셈만 예외.

## FSM과 외부 edge 계약

| Edge | State 전후 | 동작 |
|---|---|---|
| E0 | IDLE → CALC | in_valid=1에서만 op/A/B를 저장, R=0, q_prev=0, cnt=0; Result 유지/out_valid=0 |
| E1–E7 | CALC → CALC | 한 group씩 R<=D, S/q shift, q_prev 갱신, cnt 증가; Result 유지/out_valid=0 |
| E8 | CALC → DONE | cnt==7의 여덟 번째 D를 R에 저장, shift 수행; Result 유지/out_valid=0 |
| E9 | DONE → IDLE | 선택된 op 결과를 Result에 저장, out_valid=1; E9 입력은 수락하지 않음 |
| E10 | IDLE → IDLE/CALC | out_valid=0; in_valid=1이면 다음 요청 수락 후 CALC, 아니면 IDLE 유지 |

모든 op(CLR 포함) 동일 8 CALC cycles. 9T latency 및 10T acceptance interval을 구조적으로 설계하고 Phase 4에서 실제 파형/edge-level TB로 검증한다. Q-10의 E0 group 처리, carry-save, group order 변경, reset 제거 등 후속 최적화는 Step 0에 적용하지 않는다.

## Phase 3 완료 기준

RTL-only Verilog-2005 encoder/adder W32/41/top elaboration 및 static 구조 검토, 입력/연결/출력 폭과 연산자 확인, source hash 보존. Golden/TB, unit/full functional simulation, VCD 및 ORFS는 미승인/NOT RUN.
