# Project #3 — 요구사항 기준서

기준일: 2026-12-07 (KST). 이 문서는 공식 요구사항의 추적 기준이며, 실제 구현이나 검증 완료를 의미하지 않는다.

## 0. 출처와 우선순위

| 기호 | 출처 | 페이지 기준 |
|---|---|---|
| A | [Project#3 과제.pdf](../announcement/Project%233%20과제.pdf) | PDF 실제 78쪽. 영문 p.1–39, 국문 p.40–78(영문 번호+39). A p.5/44는 동일 내용의 영문/국문 페이지. |
| L | [Project#3.pdf](../announcement/Project%233.pdf) | 전체 강의자료 PDF 실제 214쪽. L p.번호는 강의자료 페이지와 동일. pp.36–80 Part 1, pp.82–162 Booth/adder 이론 등, pp.163–214 Part 2 및 제출. |
| S | [Project#3_국문_Section24.pdf](../announcement/Project%233_국문_Section24.pdf) | PDF 실제 97쪽. 실제 p.1–45 = 강의 인쇄 p.36–80, 실제 p.46–97 = 강의 인쇄 p.163–214. S는 **실제 PDF 페이지**를 인용한다. |
| Q | [QNA](QNA.md) | 2026-12-06 23:05까지 전달된 최신 공식 답변(Q-ID). PDF와 직접 충돌하면 Q 우선. |
| K | 현재 로컬 배포 skeleton 및 Part 1 설정 | `adder4/`, `booth_mac/` 내 파일 및 `booth_mac/README.md`. Q-01/02에 의해 설정 파일의 기준. |

세 PDF 전체 페이지를 확인했다. 강의 이론/예시 숫자, 권장 검증 절차, 공식 필수 조건, Harness 내부 증빙 기준을 구별한다. 문서 간 표기 차이와 확인 대기 사항은 QNA에 기록한다.

## 1. 프로젝트 전체 목표

| ID | 요구사항 | 출처 |
|---|---|---|
| R-01 | Part 1에서 4-bit registered adder의 RTL → 기능 시뮬레이션 → 합성/P&R → native GDS 흐름을 학습하고 2.0 ns 및 1.0 ns의 setup/hold 결과를 비교한다. | A p.2/41,11/50, L pp.36–80, S pp.1–45 |
| R-02 | Part 2에서 16×16 signed radix-4 Booth arithmetic unit의 RTL, golden model, 테스트를 완성하고 기능 검증 후 전체 ORFS flow를 수행한다. 실제 최소 통과 주기(Tmin)로 fmax를 구한다. | A p.2–9/41–48,25–32/64–71, L pp.163–204, S pp.46–87 |
| R-03 | Step 0부터 구조 변경과 실제 Critical Path를 근거로 fmax 개선을 최소 3회 달성하며, 최종 수치뿐 아니라 과정과 실패한 시도를 증빙한다. | A p.31–34/70–73,38/77, L pp.201–206, S pp.84–89 |

## 2. Part 1 — Adder4

| ID | 요구사항 | 출처 |
|---|---|---|
| P1-01 | Top `adder4`: input clk, rst_n, a[3:0], b[3:0]; output y[4:0]. Unsigned 4-bit 입력의 5-bit zero-extended 합. 입력 레지스터 a_reg/b_reg 및 출력 y 레지스터; 상승 에지 입력 capture, 다음 상승 에지에서 해당 합 출력. rst_n active-low asynchronous reset, 두 입력 레지스터와 y=0. | L pp.36–38,43–47, S pp.1–3,8–12 |
| P1-02 | `rtl/adder4.v`, `tb/tb_adder4.v` 작성. TB module tb_adder4, Verilog-2005 컴파일 및 실제 Icarus 시뮬레이션. 강의 예제 3+5=8, 15+15=30의 PASS 두 줄 및 ALL TESTS PASSED, FAIL 없음. 기능 TB clock 10ns는 SDC 물리적 clock과 별개. | A p.11/50, L pp.39–59, S pp.4–24 |
| P1-03 | 배포 `config.mk`, `constraint.sdc`가 기준. 2.0 ns, 1.0 ns 각 완전한 ORFS flow 실행; 기간 외 설정 동일. 결과 변형 clk_2p0, clk_1p0 구분 및 입력/로그 보존. | L pp.61–76, S pp.26–41, Q-01, K |
| P1-04 | 각 실제 최종 `6_finish.rpt`에서 전체 설계 setup/hold signed worst slack 추출, PASS/FAIL 명시. 비교표 및 네 개 timing 증빙, 두 GDS 전체 화면. 2.0 ns의 cell-detail 화면도 실습 증거로 보존(1.0 ns도 보존 권장); PDF 포함은 선택. 해당 2개 GDS 제출. 어느 주기에서든 실제 FAIL이 발생하면 그대로 보고하며 설정을 바꿔 PASS로 만들지 않는다. Part 1은 두 주기 비교이지 fmax 탐색이 아니다. | L pp.67–80(특히 71,73,78–79),207–208, S pp.32–45,90–91, A p.39/78 |

### P1-03 설정 기준 (현재 로컬 파일과 L pp.61–65 확인)

| 파일 | 고정값 |
|---|---|
| config.mk | DESIGN_NAME=adder4, DESIGN_NICKNAME=adder4, PLATFORM=nangate45, VERILOG_FILES=$(HOME)/adder_demo/rtl/adder4.v, SDC_FILE=$(HOME)/adder_demo/orfs/constraint.sdc, DIE_AREA=0 0 100 100, CORE_AREA=10 10 90 90, PLACE_DENSITY=0.30 |
| constraint.sdc | current_design adder4; core_clock on clk; din=a[*],b[*]; dout=all_outputs; input max/min 0.20/0.00 ns, output max/min 0.20/0.00 ns, reset false path rst_n(이미 존재). clk_period만 2.0 → 1.0으로 변경. |

경로가 환경에 맞는지는 Part 1 물리 실행 전 G1-P1에서 확인한다. Part 2의 datapath 산술 연산자 금지 규칙을 Part 1의 강의 adder4 예제에 오적용하지 않는다.

## 3. Part 2 — 계산 사양 및 외부 프로토콜

| ID | 요구사항 | 출처 |
|---|---|---|
| P2-01 | Top module 이름 `booth_mac_seq` 및 port 이름/방향/폭/부호 고정. clk, rst_n, in_valid, op[1:0], signed A[15:0], signed B[15:0] 입력; out_valid, signed Result[39:0] 출력. | A p.4–9/43–48,36/75, L pp.163–168, S pp.46–51, K |
| P2-02 | signed 16×16 product, signed 40-bit Result(8-bit headroom). MUL(00)=A×B, MAC(01)=이전 Result+A×B, MSUB(10)=이전 Result−A×B, CLR(11)=0. 모든 산술 갱신은 signed 40-bit 범위 [−2^39, 2^39−1]로 saturation(overflow 시 wrap 금지). Golden은 signed product 32-bit, wide 41-bit 덧/뺄셈 후 clamp. | A p.4–5/43–44,25/64,36/75, L pp.164–165,178–185, S pp.47–48,61–68 |
| P2-03 | IDLE → CALC 8 cycles → DONE → IDLE. PDF는 모든 입력(in_valid, op, A, B)을 레지스터로 받는 기준을 명시; skeleton처럼 IDLE에서 in_valid=1일 때 op/A/B를 저장하고 CALC/DONE 중 입력 무시. 추가 in_valid pipeline으로 latency를 늘리면 안 되며, Q-10에 의해 E0 내부 초기값 처리는 허용. 모든 op(특히 CLR 포함) latency 9T, acceptance interval 10T. Result 및 out_valid는 registered output; Result는 완료 또는 reset 외에 보존. | A p.6–9/45–48,20/59,36/75, L pp.165–168,188–190, S pp.48–51,71–73, Q-07/10, K |
| P2-04 | rst_n active-low asynchronous reset: 즉시 Result=0, out_valid=0, state IDLE; 진행 중인 연산 취소 및 뒤늦은 out_valid 금지. 일반 STA reset false path는 이 기능 요구를 면제하지 않는다. datapath register reset 제거는 미확인. | A pp.7–9/46–48, L pp.167–168,172,190,194, S pp.50–51,55,73,77, K, Q-03/12 |
| P2-05 | Radix-4 Booth로 B의 총 8개 group을 cycle당 1개씩 순차 처리, 여러 group 동시 처리 금지. Booth recoding 000/111=0,001/010=+1,011=+2,100=−2,101/110=−1. Step 0 encoder의 000/111은 one=two=neg=0이며 8개 패턴 모두 단위 검증. | A p.6/45,31/70,36/75, L pp.172–177(특히 173), S pp.55–60, Q-09 |
| P2-06 | 최신 허용 내부 구조 변경: carry-save accumulation, register 갱신 시점 변경, 이전 Result 사전 로드, Booth group 순서 변경. E0에서 첫 group의 초기값 처리 시작 → E1–E7에 나머지 group → E8 마무리 또한 허용. A p.31/70의 FSM·encoder·PP generator 유지 및 p.33/72의 DONE 누산 1-cycle/feedback 제약은 baseline 설명과 최신 Q-07~10의 확인된 허용 범위를 구별해 적용한다. 이 정정은 제한 전반의 면제가 아니다: P2-01~05, E9/E10 외부 프로토콜, FSM/8 CALC cycles, group 수와 reset 정책 유지, 추가 cycle/pipeline stage·multicycle timing 제약 금지. | Q-07~10, A p.31/70,33/72, L pp.172–180,202, S pp.55–63,85 |

### P2-03 외부 에지 계약 (입력을 받아들인 상승 에지를 E0로 정의)

| 상승 에지 | 기준 동작 / 관측 조건 (에지 이후) |
|---|---|
| E0 | IDLE에서 수락, CALC로 전이. 기존 Result 유지, out_valid=0. E0 group 초기값 처리는 Q-10에 따라 가능. |
| E1–E8 | CALC 총 8 cycle, E8에서 DONE으로 전이. Result 기존값, out_valid=0. 수락 후 입력 변경은 현재 연산에 영향 없어야 함. |
| E9 | DONE 동작/결과 갱신, out_valid=1, IDLE 복귀. 수락 당시 op/A/B의 정확한 연산 결과. E9의 새로운 입력은 수락하지 않음. |
| E10 | out_valid=0. IDLE에서 in_valid=1이면 다음 연산 수락 가능(E19에서 완료). 입력 없으면 Result 유지. |

9T는 수락부터 완료까지의 latency, 10T는 연속 연산 수락 간 최소 간격이다. reset은 에지 사이에서도 동작하며 표의 연산을 취소한다. IDLE에서 in_valid=0일 때 **새 연산을 시작하지 않는다**는 의미이지, 이미 진행 중인 연산이 E9에 완료되는 것을 막는 조건이 아니다.

## 4. RTL 및 공통 실행 제약

| ID | 요구사항 | 출처 |
|---|---|---|
| C-01 | Part 2 `rtl/`에는 본인이 설계한 gate-level carry/Booth logic, bitwise logic, concatenation/shift 등 합성 가능한 RTL. 실제 multiplier `*` 및 datapath `+`, `-` 금지(감산과 negation은 직접 만든 adder/logic 사용). FSM counter, generate/for compile-time 변수·상수 index 연산은 예외(Q-11의 * 포함). TB에는 golden 계산용 behavioral arithmetic 허용. | A pp.13–20/52–59,22–25/61–64, L pp.169–180, S pp.52–63, K, Q-11 |
| C-02 | Verilog-2005. RTL에서 initial, delay(#), $display 등 simulation-only 문법 금지. 단일 driver, combinational blocking/all branches(불필요 latch 방지), sequential nonblocking, 올바른 signed/sign-extension. Top 유지, 하위 모듈 포트/구조는 변경 가능. | A pp.12–20/51–59, L pp.169–180, S pp.52–63, K |
| C-03 | Step 0은 8개 group/8 CALC의 기준 구조, CALC PP 누산 32-bit ripple-carry, DONE 40-bit Result 누산 ripple-carry 및 덧셈 후 saturation 비교. 강의 구체 구현은 41-bit wide DONE RCA(40-bit 결과+overflow 검출용 확장 비트). 모든 adder 직접 구현. 기본 구조와 전체 sim/flow/Tmin을 완료한 뒤 개선. | A p.8/47,31/70, L pp.172–180,201, S pp.55–63,84; QNA 표기 차이 참고 |
| C-04 | 공용 서버 개인 디렉터리(booth_mac chmod 700), RTL 타인 복사/공유 금지, ORFS nice -n 19 및 NUM_CORES=2, 개인 ORFS run 한 번에 하나. | A p.11/50, L pp.66–67,195, S pp.31–32,78, K |
| C-05 | 실제 ORFS 설정 배포본 우선, Part 2에서 reset false path와 clock period 외 설정 그대로 유지(허용된 경로 조정 제외). ABC_AREA=1과 ADDER_MAP_FILE 빈 값 유지. latency를 이유로 8-cycle multicycle path 추가 금지. TB는 합성 파일 목록에 포함하지 않는다. | A p.28/67, L pp.192–194, S pp.75–77, Q-02~06, K |
| C-06 | Part 2 착수 전 수업에서 배정한 서버 계정(학번과 다를 수 있음), 실제 starter ZIP 및 개인 홈, simulator 명령 확인. 설계 블록도 먼저 작성, small module별 작성·검증 후 top 연결 및 RTL-only Verilog-2005 compile; 그 후 full testbench 실행. 백업 RTL은 활성 rtl/ 바깥에 보관. | A p.17/56, L pp.170–174,180, S pp.53–57,63 |

### C-05 실제 Part 2 배포 설정 (K, 현행 파일 읽기 결과)

- `booth_mac/orfs/seq/config.mk`: DESIGN_NAME=booth_mac_seq, PLATFORM=nangate45, VERILOG_FILES = $(sort $(wildcard $(dir $(DESIGN_CONFIG))../../rtl/*.v)), SDC_FILE = $(dir $(DESIGN_CONFIG))constraint.sdc.
- ADDER_MAP_FILE 빈 값, ABC_AREA=1, CORE_UTILIZATION=40, PLACE_DENSITY_LB_ADDON=0.20, TNS_END_PERCENT=100.
- `constraint.sdc`: current_design booth_mac_seq, clk_name=core_clock, clk_port_name=clk, clk_period=2.0, clk_io_pct=0.2; input delay는 all_inputs -no_clocks, output delay는 all_outputs에 period×0.2로 설정.
- 현재 reset false path 줄 **없음**. 승인된 이후의 작업 복사본에 Q-03대로 한 번만 추가. Part 2에서 PDF 예시의 고정 DIE/CORE/PLACE_DENSITY, 고정 입출력 지연 등을 가져와 덮어쓰지 않는다. 기간 변화에 따라 I/O delay가 비례해 바뀌는 것은 배포 SDC 의도이므로 그대로 유지한다.
- 현재 로컬 `orfs/seq/` 구조를 유지하는 것을 계획상의 기본값으로 한다. 실제 Part 2 서버 환경은 G1-B/G1-P2에서 결정한다.

## 5. 기능 검증, Timing, 개선 인정 기준

| ID | 요구사항 | 출처 |
|---|---|---|
| V-01 | Part 1 실제 TB 컴파일 및 PASS 두 벡터+전체 PASS. Part 2는 독립 golden 및 signed boundary, MUL/MAC 연쇄/MSUB/CLR/reset, 양·음 saturation/회복, idle hold, busy ignore, mid-operation reset, exact protocol, 수천 random op/A/B. seed/count 및 실제 결과 기록. 전체 sim PASS 전에 합성하지 않는다. | A pp.22–25/61–64, L pp.51–59,181–191, S pp.16–24,64–74 |
| V-02 | ORFS 전체 run 결과 `6_final.gds`, `6_finish.rpt`(nonempty), exit status 실제 확인. P&R 완료와 Timing PASS 구분. 최종 whole-design signed setup 및 hold worst slack 모두 ≥0, Part 2는 setup/hold 위반 없음(최종 count=0 또는 그에 해당하는 신뢰 가능한 근거)까지 확인; 음수/위반은 FAIL, 필수 근거 누락/모호함 CHECK. 정확한 양수 slack은 WNS/TNS=0 표시만으로 판단 불가. | A pp.26–30/65–69, L pp.67–77,195–198, S pp.32–42,78–81 |
| V-03 | Part 2 Tmin = 전체 flow와 timing을 실제 통과한 시도 중 가장 작은 주기(ns). Step 0 최초 목표 2.0 ns(A p.28/67, L pp.194–195); 통과/실패에 따라 약 15% coarse 탐색, 경계 0.05 ns 단위 정밀 탐색, Tmin보다 바로 작은 실제 실패 시도까지 증빙. 비단조 결과도 전부 기록. STA period_min/fmax를 실제 Tmin으로 대체 금지. | A pp.28–32/67–71, L pp.194–195,199–204, S pp.77–78,82–87 |
| V-04 | fmax(MHz)=1000/Tmin(ns), 개선율(%)=(새 fmax−이전 fmax)/이전 fmax×100. 최소 3회, 각각 직전 Step 대비 fmax ≥5% 개선이어야 인정(0.05ns 탐색 해상도와 다른 기준). 무효/효과 없음/회귀 역시 기록. 모든 인정 Step은 동일 ORFS 설정, 기능 및 외부 프로토콜 PASS, 실제 Tmin 탐색 완료. Harness에서는 Step 0부터 최종까지 연결된 인정 Step의 순차적 개선만 누적하며, 같은 parent의 독립 후보를 각각 인정 횟수로 합산하지 않는다(G6). | A p.31–34/70–73, L pp.201–204, S pp.84–87 |
| V-05 | Step 0의 실제 Critical Path 측정 후 다음 Step 선택. Step별 한 가지 주요 RTL 구조 변경, 이전 경로 Start/End 및 문제 block, 논리/배선 지연 등 근거, 개선 후 실제 새 경로 및 면적(µm²) 기록. 두 loop 관련 경로와 hold violation/수정 과정도 검토. | A p.26/65,31–34/70–73,38/77, L pp.198–206, S pp.81–89 |
| V-06 | 성공·실패 모든 run별 고유 FLOW_VARIANT, clk_period와 variant 일치, RTL/TB/config/SDC snapshot, 실제 명령/exit/log/report/metrics/GDS 경로 보존. 결과물 기준 경로는 실제 WORK_HOME 확인 후 기록. 수행한 실습의 입력 snapshot·원본 로그·리포트·metrics·PNG 및 필요한 GDS는 PC 로컬 증거에도 회수/보존(전송 무결성은 Harness hash 검증). | A p.29/68, L pp.66–79,195–206,211,213, S pp.31–44,78–89,94,96, K |

검증 절차, Gate별 PASS/FAIL/CHECK 및 자동화 제안: [VERIFICATION](VERIFICATION.md).

## 6. 평가·보고서·제출

### D-01 Part 1 보고서 (L pp.78–80,207–208; S pp.43–45,90–91; A p.39/78)

- 1.1 실제 Icarus 출력 두 PASS와 ALL TESTS PASSED(FAIL 없음).
- 1.2–1.5 2.0 ns setup/hold, 1.0 ns setup/hold 각 캡처(총 4): variant, 기간, 단위, path header, signed worst slack 및 판단. 
- 1.6 두 주기의 setup/hold 비교표 및 실제 PASS/FAIL. 1.7 각 run의 native GDS 전체 화면 두 개(variant 표기). L pp.59,71,73의 파형·2.0 ns cell 상세 캡처는 실습 evidence로 별도 보존하며 PDF 포함은 선택.

### D-02 Part 2 보고서 (A p.38–39/77–78; L pp.205–206,211; S pp.88–89,94)

| 항목 | 포함 내용 |
|---|---|
| 7.1 | Datapath block diagram(Step 0의 q,q_prev,S,D,R,Result, 두 adder 및 FSM; 최종은 실제 변경된 구조 표시), FSM 상태 전이도, 각 CALC cycle의 동작과 수락/완료/다음 수락, Step 0 RCA 및 최종 adder/구조의 선택 이유, golden 계산과 signed saturation |
| 7.2 | 직접 작성한 golden 및 필수 테스트, seed/count/coverage, 정식 성능 측정·비교 Step별 실제 full-suite PASS/FAIL 출력(FAIL=0, timeout 없음). 기능 검증에 실패하여 물리 검증을 진행 못 한 시도는 7.7/PROGRESS에 실제 FAIL/NOT RUN 및 원인 기록(7.2용 성공 증거 아님). |
| 7.3 | 외부 protocol waveform (E0–E9–E10, 8 CALC, Result/out_valid), Step 0 3×27의 내부 R update 파형(L p.187/S p.70); 최적화 후에는 실제 내부 구조에 맞추고 외부 계약 동일 |
| 7.4–7.5 | 보고하는 각 run의 실제 timing report 증빙(읽기 가능한 캡처 포함)에서 signed worst setup/hold, 조건(clock period, variant, final stage, start/end), hold 위반이 있었으면 위치 및 tool의 수정 근거 |
| 7.6 | Step 0 및 각 Step의 실제 Tmin, 인접 더 작은 FAIL, fmax(MHz), area(µm²), 개선율; 9Tmin latency와 10Tmin 연산당 acceptance interval 구분 |
| 7.7 | Improvement Log: 이전 critical path→변경 내용→결과/원인, 인정 개선 최소 3회 및 효과 없었던 시도와 이유 |

모든 주장에는 직접 수행한 측정값과 조건(주기, flow 단계, 동일 설정)을 명시한다. 증거에는 설계 Step, 파일/버전, test case, expected value를 표시하고 화면의 신호명·축·수치를 읽을 수 있어야 한다(L p.205). **과정 자체가 평가 대상**이며 배점/별도 절대 fmax 기준은 세 PDF에서 확인되지 않았다.

### D-03 최종 제출 7개 (A p.39/78, L pp.207–214, S pp.90–97)

| 번호 | 정확한 파일명 | 필수 내용 |
|---|---|---|
| 1 | `adder4_[StudentID].pdf` | D-01 |
| 2 | `adder4_2p0ns_[StudentID].gds` | 2.0ns clk_2p0에서 생성된 native 6_final.gds |
| 3 | `adder4_1p0ns_[StudentID].gds` | 1.0ns clk_1p0에서 생성된 native 6_final.gds |
| 4 | `rtl_[StudentID].zip` | 압축 내부 `rtl/step0/*.v`, `rtl/final/*.v` 전체 필요 모듈 및 고정 top, 검증된 각각의 버전 |
| 5 | `tb_[StudentID].v` | 최종 검증 snapshot의 golden 및 전체 필수 테스트, module tb_booth_mac |
| 6 | `booth_mac_[StudentID].gds` | 최종 Timing PASS variant의 native 6_final.gds |
| 7 | `report_[StudentID].pdf` | D-02 |

학번 통일, ZIP 무결성 및 제출본을 새 경로에 풀어 Step 0/최종 각각 전체 테스트 재검증(FAIL=0, timeout 없음), PDF 전 페이지 가독성 확인, 3개 원본 GDS nonempty 및 KLayout 열기 확인. 최종 Part 2 RTL/TB/GDS/측정 증빙은 같은 선택된 PASS snapshot/variant에 대응해야 한다. 서버에서 준비한 5개 파일과 PC PDF 2개를 PC 단일 제출 폴더에 모으고(학번과 배정 계정 구별), 원본 증빙은 별도 PC 보관. LearnUs 최종 확인 7개, 별도 로그/캡처는 보존하되 추가 업로드 임의 판단 금지. ORFS config 제출 위치와 정확한 마감은 QNA 미확인 항목에서 조기 추적한다.
