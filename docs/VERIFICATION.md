# Project #3 — Verification Gate

공식 근거: [REQUIREMENTS](REQUIREMENTS.md)의 ID와 [QNA](QNA.md). 실행 순서: [PLAN](PLAN.md). 증거/결정은 [PROGRESS](PROGRESS.md)에 남긴다.

## 판정 공통 규칙

- **PASS:** 요구사항과 해당 Gate에 필요한 실제 증거가 모두 충족.
- **FAIL:** 실제 위반, 불일치 또는 실행 실패.
- **CHECK:** 필수 증거/정보가 누락되거나 애매하여 판정할 수 없음. PASS 아님.
- **NOT RUN:** 아직 실행하지 않음. PASS 아님.
- 실행 완료, 기능 PASS, Timing PASS, 개선 인정, 제출 완료는 서로 다른 판정이다. Phase 완료는 해당 Gate 통과 후에만 선언. 예외: G3의 목적은 두 period의 실제 비교이므로 **Timing FAIL 값 자체는 허용되는 비교 증거**이며 Timing PASS로 바꾸지 않는다.
- 사용자 승인 범위와 이전 유효 버전/원본 보호는 모든 Gate에 공통 적용. 자기 ORFS 진행 여부 확인은 원격 접속이 승인된 G1 및 원격 실행 관련 Gate/각 run에서만 수행한다. G0 같은 문서 전용 작업은 원격 확인 N/A.
- 아래의 실행 수·hash·계보·증거 회수 등 세부 절차는 공식 과제 요구를 실측 가능하게 만드는 Harness 내부 기준이다. Gate 판정에는 각 필수 항목의 기대/실제값, PASS/FAIL/CHECK, 증거 위치를 남긴다. 승인 범위를 넘는 복구/재실행 필요 시 다음 실행 전에 사용자에게 보고한다.

## G0 — Harness 문서 Gate (Phase 0)

1. A/L/S의 전체 페이지 내용과 주요 도표/설정을 확인, 출처/페이지 표기.
2. Q-01~12의 최신 공지와 미확인 내용을 반영하고 다른 문서 일관성 확인.
3. Harness 7파일, 내부 문서 링크, Phase/Gate 대응, 상태/이력 기록.
4. 기존 배포 파일/RTL/TB/config/PDF를 변경하지 않았음을 작업 전후 대조; simulation/ORFS/성능 실험 및 script 생성 없음.

증거: 문서 검토, 파일 목록 및 hash 대조, 작업 이력. G0은 설계 PASS를 의미하지 않는다.

## G1 — 환경 준비 Gate (승인 범위별 선행 하위 Gate)

2026-12-07 사용자 Phase 지정에 따라 아래 준비 항목을 범위별로 확인한다. 기능 검증에 무관한 물리/Part 2 항목은 그 단계의 승인을 받은 뒤 확인한다. G1 전체 PASS는 모든 해당 하위 Gate 완료 이후에만 선언한다.

| 하위 Gate | 적용 Phase | 필수 범위 |
|---|---|---|
| G1-F | Phase 1 | Icarus Verilog/vvp 실제 가용 경로·버전, 승인된 로컬 또는 개인 원격 작업 경로, 원본 보존 및 증거 보존 경로. 서버 사용 시 배정 계정/개인 경로와 기존 파일 확인. |
| G1-P1 | Phase 2 | Part 1 서버/ORFS/KLayout/설정·저장량·자기 job 확인, G2 PASS RTL/TB 동일성 및 서버 G2 재검증 필요 여부. |
| G1-B | Phase 3/4 | Part 2 starter ZIP 또는 사용자가 직접 제공한 풀린 배포본, 개인 dir 권한, 실제 simulator, 원본/작업본/PC 증거 경로. Phase 3은 구조 검증 범위만, ZIP 자체가 없으면 Q-13 미확인으로 별도 추적. Phase 4에서 기능 실행 환경·소스 hash 재확인. |
| G1-P2 | Phase 5 | Part 2 ORFS 도구/경로·SDC/config 규칙·저장량/자기 job 및 PC 증빙 경로 확인. |

| 확인 | 통과 기준 및 증거 |
|---|---|
| 계정/경로 | 실제 배정 계정으로 SSH 접근 및 자기 홈/작업 경로 확인, 학번과 계정 구분. 실제 Part 2 starter ZIP 확인(L p.170/S p.53), 원본과 작업본 파일 목록/hash 및 배포본 대조 결과 기록. Part 2 개인 작업 디렉터리 chmod 700 확인. 충돌/원본 덮어쓰기 없음. |
| 도구/환경 | 명령 경로 및 가능한 version/환경 확인 로그(iverilog, vvp, OpenROAD/ORFS 및 KLayout), env.sh/Makefile/platform 실제 경로 존재와 접근 확인. 필요하면 승인된 원격 shell에서 env.sh를 source한 뒤 도구 경로/버전만 확인. PC/서버 중 KLayout 사용 위치 결정. simulation 및 ORFS flow 미실행. PyYAML 조치는 Q-06 조건에서만. |
| 설정 | 실제 Part 1 p.61–65 기준값 및 RTL/SDC 목적 경로, 실제 Part 2 배포 config/SDC 및 선택된 폴더 구조 확인. 미생성 RTL의 목적 경로와 이후 Gate에서 확인할 부분을 구분. 경로 충돌 시 임의 설정 변경 금지. |
| 자원/보존 | 서버·PC free space 및 예상 run별 증빙 용량/개수(추정임을 표시), 원격/PC 증거 경로 매핑, 복사·hash 및 유지 계획. 자신의 기존 ORFS job 상태 확인; 이후 nice -n 19, NUM_CORES=2 및 고유 variant 실행 계획 기록. |
| 행정 사항 | Q-17 공식 마감/제출 방법 및 config 포함 여부 조기 확인 또는 접근 불가/미확인 사유와 다음 확인 시점 기록. 이것은 G8 제출 전 별도 blocking 항목으로 추적. |

해당 범위의 환경 준비 필수 항목의 증거가 있어야 하위 Gate PASS. 해당 범위의 서버/도구 등 필수 확인이 불확실하면 CHECK. 사용자가 승인한 기존 풀린 배포본에서 RTL-only 구현을 시작할 때 원본 ZIP 자체 대조는 확인된 것으로 꾸미지 않고 Q-13에 남긴다. 승인 전 실행하지 않음.

## G2 — Part 1 기능 Gate (P1-01/02, V-01)

| 확인 | 통과 기준 |
|---|---|
| RTL 인터페이스/논리 | Top adder4 정확한 포트, 4-bit unsigned와 5-bit 확장, 입력/출력 레지스터 |
| Reset 및 latency | async rst_n=0에서 0; 상승 edge 입력 capture 후 다음 상승 edge 합, 10ns TB clock에서 증명 |
| Icarus 컴파일/실행 | L p.48 RTL-only `iverilog -g2005 -s adder4 -tnull` syntax/elaboration PASS → L pp.56–57 Verilog-2005, module tb_adder4, 실제 compile/sim exit=0 및 log 확인; X/Z 비교 실패도 검출 |
| 명시된 두 벡터 | 실제 `PASS: 3 + 5 = 8`, `PASS: 15 + 15 = 30`, `ALL TESTS PASSED`, FAIL/timeout 없음 |
| Evidence | VCD와 동작 파형(checkpoint, L p.59: 강의 TB 예시 1ns reset clears a_reg/b_reg/y, 15ns a_reg=3/b_reg=5/y=0, 25ns y=8, 35ns a_reg=15/b_reg=15, 45ns y=30; 실제 clk/rst_n/a/b/a_reg/b_reg/y의 decimal bus, 0–50ns, 읽을 수 있는 waveform.png), compile/sim log, source snapshot 및 hash, PASS 캡처. PC 증거 회수/보존 확인. 파형 PDF 포함은 선택. 256 입력쌍 검사는 내부 추가 검증 후보로서 필수 공식 증빙을 대체하지 않음 |

미통과 시 Part 1 ORFS 금지. 정상 exit만으로 PASS로 판단하지 않는다.

## G3 — Part 1 실제 물리 결과 Gate (P1-03/04, C-04, V-02/06, D-01)

- 두 run의 RTL/TB hash가 G2 PASS snapshot과 일치. 실제 config 동일, SDC diff는 clk_period=2.0/1.0만. Q-01 준수.
- 두 run(보존할 변형 clk_2p0, clk_1p0)이 순차적으로 전체 ORFS 완료, 각 make exit=0(tee exit 대신 실제 make/pipefail 확인) 및 해당 final GDS와 report nonempty. 매번 자기 진행 ORFS 없음, nice -n 19 및 NUM_CORES=2, 고유 실행 경로, snapshot·실제 명령·exit·log·실행 조건을 기록.
- 각 run의 **전 설계 최종** worst setup/hold signed slack(ns)을 final report/정확한 metrics에서 읽고 별도 상태 표시. 두 slack ≥0이면 Timing PASS, 둘 중 하나 음수는 Timing FAIL, 누락/모호하면 CHECK. make 성공/GDS 생성/특정 reg path 하나만으로 Timing PASS 아님.
- D-01의 실제 PASS 캡처 1개, timing 캡처 4개, signed slack 표, GDS 전체 캡처 2개 및 native GDS 2개, 2.0 ns cell-detail 캡처 확보(1.0 ns도 권장). 상대 경로/variant/units/판정이 읽혀야 한다. 원본 log/report/snapshot/GDS 및 PNG PC 회수·hash 대조, D-01 1.1–1.7 각각의 원본/캡처 위치와 준비 상태 기록. 두 period는 500/1000 MHz *target*이지 검증된 최대 성능이 아니다.
- 비교 Gate PASS = 두 run의 complete evidence, 올바른 비교 조건 및 실제 Timing 판정 확보. Timing FAIL을 숨기지 않는다; CHECK는 비교 Gate 미통과.

## G4 — Part 2 기능/구조/프로토콜 Gate (P2-01~06, C-01~03/06, V-01)

G4는 Step 0 및 모든 이후 변경 Step에서 재실행한다. Step 0에만 baseline RCA 구조를 요구하고 이후에는 승인된 구조가 P2-06 및 제약과 일치하는지 확인한다. 최신 사용자 Phase 지정에 따라 Phase 3은 G4-I만, Phase 4는 G4-F만 승인 후 실행하며 **전체 G4 PASS는 양쪽을 모두 통과한 상태**이다. G4-I 결과를 기능/latency/성능 PASS로 오인하지 않는다.

### G4-I — Phase 3 구조 정적 검토 및 RTL-only compile

- 고정 포트, signed widths, 입력 capture/registered output, FSM/CALC 8 cycle, one group per cycle; RTL 내부 multiplier 및 금지 datapath +/− 없음. FSM counter/compile-time generate index/for 예외를 실제 연산과 구분. TB behavior arithmetic과 RTL 합성 경계 확인.
- 모든 sequential/reset 및 combinational assignment 규칙 확인, 불필요 latch/multiple driver 없음. 허용되지 않은 reset 제거 금지.
- Step 0 사전 block diagram, 32-bit CALC 및 41-bit DONE ripple 구조, compare-after-add saturation, 8 CALC group 처리 확인. Booth encoder의 공식 recoding 식(000/111 all 0), RCA bit carry chain의 직접 구현, 신호 연결과 부호 확장/폭을 정적 검토. RTL 문법 및 모듈 연결 검증만 수행.
- 작은 module부터 개별 RTL-only elaboration(encoder, adder W=32/41), 이어 top compile(Verilog-2005, top booth_mac_seq, 활성 rtl/*.v만, 백업/중복 정의 없음) 로그의 실제 exit0 및 오류 없음 확인(L p.180). G4-I PASS에는 source static audit 및 동결 hash 증거가 필요. Golden/TB 작성과 vvp 실행, 단위 및 전체 functional simulation/VCD·ORFS는 Phase 3에서 NOT RUN.

### G4-F — Phase 4 실제 단위 검증, 기능 및 coverage

- G4-I PASS source hash에서 시작. Booth encoder 8가지 recoding 실제 전수 단위 검증(000/111의 one/two/neg=0 포함), adder W=32/41 실제 단위 검증: 0+0+cin1 → s=1/cout=0, all1s+1+cin0 → s=0/cout=1, a+~a+cin1 → s=0/cout=1, carry 및 signed edge cases. 기대/실제/결과 로그 보존(L pp.173–174). 이후 구조 변경 시 해당 module 단위 검증 갱신.

Golden은 DUT adder/encoder를 재사용하지 않는 독립 참조. signed 32-bit product → 41-bit wide arithmetic → signed 40-bit saturation; reset/CLR ref_result=0. 기대값이나 실제값의 X/Z 자체도 FAIL, 그 외 exact equality. 실패 op/A/B/actual/expected/에지 기록. 실행 전 T-01~08 각 fixture/검사 종류의 예정 실행 수와 기대값·seed/count, PASS count 집계 규칙을 정하고 실행 후 실제 수행 수와 비교(coverage 및 assertion 누락 검출).

| ID | 필수 coverage와 대표 case | 통과 기준/근거 |
|---|---|---|
| T-01 | MUL, MAC 연쇄, MSUB, CLR 및 reset. A p.25/64의 MUL→MAC→MAC 포함. L pp.181–191 대표 3×27→81, 3×4→12, MAC(5,6)→42, MSUB(2,2)→38, CLR→0 | 각 op golden 일치 |
| T-02 | signed boundary -32768×-32768=1073741824, -32768×32767=-1073709056, -1×-1=1, 0×32767=0 및 양/음/0 조합 | signed product 및 확장 정확 |
| T-03 | 양 saturation: CLR 후 MAC(-32768,-32768) 512회, MSUB(1,1) | MAX40(549755813887) clamp, 이후 MAX40−1 |
| T-04 | 음 saturation: CLR 후 MSUB(-32768,-32768) 513회, MAC(1,1) | MIN40(-549755813888) clamp, 이후 MIN40+1. 정확히 limit인 경우와 crossing 모두 검증 |
| T-05 | 수천 random op/A/B를 seed와 실제 count 기록. 공통 TB 내부 회귀 기준: 최소 2000 requests 및 seed 32'h13579BDF(L p.190 예시); 추가 실험 seed/count는 별도 기록 | 모든 ref 일치, 예정 random 개수와 실제 수행 개수 일치. 2000은 Harness 선택값/강의 예시이지 과제의 별도 명시된 절대 최소 수치 아님 |
| T-06 | E0 accept 후 E1–E8, E9, E10과 back-to-back E10→E19. 모든 op 포함 CLR. | 아래 exact protocol |
| T-07 | CALC/DONE busy 중 in_valid/op/A/B 변화(특히 DONE 수락 금지; 무시 검사를 위해 E10 전에 in_valid=0), idle input 변화/hold. E10까지 valid 유지 시에는 T-06의 합법적 새 수락으로 별도 검증 | 현재 연산 불변, phantom request/추가 pulse 없음 |
| T-08 | reset in IDLE/CALC/DONE, clock 사이 mid-operation async reset 및 이후 새로운 정상 연산 | 다음 상승 edge 전 Result/out_valid=0, abort된 연산 완료 pulse 없음, IDLE 복귀 및 재수락 |

**Exact protocol (상승 에지의 레지스터 갱신 이후 샘플링):** 외부 관측상 E0은 accept, Result hold, out_valid=0(Q-10의 내부 첫 group 초기 처리는 허용). E1–E8 기존 Result와 out_valid 0을 매 edge 확인. E9 정확한 새 Result와 1-cycle out_valid=1. E10 out_valid=0, 해당 edge에서 새 요청 받을 수 있고 완료는 E19. in_valid=0 idle에서는 request 없음/Result hold. busy 입력으로 변경 금지. 단순 timeout 이내 한 번의 out_valid 검사만으로 latency gate를 통과할 수 없다. FSM/group 수는 구조/내부 파형으로 확인하되 최적화 이후 외부 관측 계약은 항상 동일.

**Step 0 기준 파형(L p.187/S p.70):** reset 후 3×27 요청은 R=0(E0), −3(E1), −15(E2), 81(E3–E8), Result=0 및 out_valid=0(E0–E8), Result=81/out_valid=1(E9), out_valid=0(E10). baseline의 내부 신호와 상태/Booth group 처리 수를 증명한다. 최적화된 내부 신호 값은 실제 설계 기준으로 검증하며 이 R 수열을 강제하지 않는다.

**G4-F/전체 G4 PASS:** G4-I와 실제 단위 테스트, full suite compile/run exit=0, T-01~08 전부 예정 검사 수와 실제 실행 수 일치, PASS count가 사전 집계 규칙과 일치, FAIL 0, timeout 없음, 검증된 대표 VCD/프로토콜 파형 및 log의 PC 보존·hash 확인. 일반 suite는 DUMP 없이 실행, 대표 파형용 실행은 별도. TB 기능 주기 10 ns와 ORFS period 구분. 공통 TB의 기능/프로토콜 검사는 내부 신호명에 의존하지 않고 Step 0과 최종 설계 모두에 재실행 가능해야 한다(내부 관측 파형 및 module 단위 검사는 별도 증거로 관리). TB 수정 필요 시 승인된 범위·버전 기록 및 비교 parent도 동일 TB로 재검증. G4 전체 미통과 시 합성 금지.

## G5 — Part 2 Step 0 baseline Gate (V-02~06, C-03~05)

G4를 통과한 Step 0에 적용. 설정과 물리 run 공통 Gate는 이후 각 Step에도 동일 적용.

### ORFS 설정 및 실행 무결성

1. 실제 `booth_mac/orfs/seq` 기준 config: ABC_AREA=1, ADDER_MAP_FILE 빈 값, 기타 실제 배포값 유지. SDC reset false path가 없으면 Q-03에 따라 마지막 줄에 한 번 추가, 이미 존재하면 중복 금지. 비교에서는 clk_period 이외 변화 없음(초기 허용 경로 정정은 기록). multicycle path 금지.
2. RTL-only synthesis list, 동일 도구 환경/플랫폼/제약/자원, G4 PASS와 actual RTL/TB hash가 일치하는지 run마다 확인(불일치 시 G4 재검증 필수). 실행 위치와 상대 경로 검사; 다른 Step의 RTL이 포함되지 않도록 한다. 의도치 않은 도구/환경 차이가 발생하면 비교 영향 및 관련 기준 재측정을 검토하고 동등 조건을 확보하기 전 인정 금지.
3. nice -n 19 NUM_CORES=2, 자신의 진행 중 ORFS job이 없는 상태에서 순차 실행. 실제 make exit(tee pipeline의 exit와 혼동 금지), log, variant 및 period 일치 확인. 이전 run 재사용/덮어쓰기 금지.
4. 최종 `results/nangate45/booth_mac_seq/<variant>/6_final.gds`, `reports/.../6_finish.rpt`, `logs/.../6_report.log` 및 `6_report.json` 대응 확인. 실제 경로는 WORK_HOME/서버에 의존. GDS/report nonempty, flow exit=0. 파싱 실패/누락 시 CHECK. 첫 run 이후 synth log/실제 netlist에서 금지 multiplier 합성 여부 및 직접 구현한 구조/매핑을 검토(합성 변환을 추정으로 단정하지 않음).
5. 모든 trial 종료 후 원격↔PC 증거 목록 및 필요한 원본 hash 대조. 실패/부분 결과도 남기며 미생성 증거는 해당 없음/누락 사유 명시. 보고하는 run의 setup/hold 캡처(경로 start/end, signed slack, 기간·variant·단위·stage)와 원본 근거 연결. G5/G6 완료 전 D-02 7.1–7.7별 준비 상태·경로·variant 기록.

### Timing PASS

| 증거 | 판정 |
|---|---|
| Global final setup | worst signed setup slack ≥0 ns, setup violation 없음 |
| Global final hold | worst signed hold slack ≥0 ns, hold violation 없음 |
| 판단 | 양쪽 모두 충족 = PASS; 어느 쪽이든 음수 slack/위반 수>0 = FAIL; 필수 증거 누락·불명확 = CHECK |

전체 설계의 worst slack을 사용하며 reg-to-reg 일부 path만으로 전 설계 PASS를 판정하지 않는다. 6_finish.rpt, 실제 JSON 정밀 지표(예: finish__timing__setup__ws)를 확인하고 최종 violation count나 그에 해당하는 신뢰 가능한 근거로 위반 없음을 입증한다. WNS/TNS 0.00은 clamping/rounding 가능, 양수/정확 수치 증거가 아님. intermediate WNS/CTS의 hold buffer 삽입은 final hold와 구분한다. hold FAIL을 period 증가로 자동 해결된다고 가정하지 않는다. reset false path는 정상 STA 제외 조건일 뿐 reset 기능·release timing에 대한 자동 증명이 아니다.

### Tmin / fmax / area / path

- Step 0 최초 target 2.0 ns. 한 Step에서 같은 RTL과 config, period만 변경하고 새 variant 사용. 충분한 period에서 PASS 확보, 약 15% coarse 조정, 경계 0.05 ns 간격으로 시도. 모든 PASS/FAIL/CHECK/flow error와 이유 기록; 비단조 결과 숨기지 않음.
- Tmin은 실제 full flow 완료 + final setup/hold PASS 중 최소 주기. 바로 작은 0.05 ns 시험점의 실제 Timing FAIL을 증빙. 인접 run이 CHECK/flow error면 정상 timing 경계의 증거가 아니므로 해결 후 판정. 더 작은 PASS가 나오면 기록/재탐색. STA period_min/fmax 추정값 대체 금지.
- `fmax = 1000/Tmin(ns) MHz`, `latency = 9*Tmin(ns)`, `acceptance interval = 10*Tmin(ns)`. 면적은 동일 final stage 6_report.log의 Design area/해당 metrics, 단위 µm²; die area와 혼동 금지.
- 선택된 run의 actual critical path startpoint/endpoint, launch/capture, 경로의 logic cell/wire delay, data arrival/required time, slack, RTL 해당 block 및 mapped netlist 확인. 두 loop 관련 경로와 near-critical 경로도 확인. hold violation이 발생하고 해결되었으면 위치/수정 도구 근거 기록.
- 기준 Step 0의 실제 위 증거, frozen RTL/TB/config/SDC, PASS GDS, baseline row가 모두 존재해야 G5 PASS. 그전에는 구조 최적화 금지.

## G6 — 개선 인정 Gate (각 Step, V-04/05)

1. 입력은 직전 인정된 Step의 동결 PASS snapshot(Step 0 또는 마지막 인정 개선), 병목 근거와 한 가지 승인된 주요 변경. 변경 전 parent snapshot/hash 및 기대 효과, 변경 후 diff를 기록. 각 시도의 고유 Attempt ID와 parent 구분.
2. G4 전체 PASS를 실제 재검증, 그리고 G5의 ORFS/Tmin 탐색/Timing 공통 Gate PASS(이후 Step에는 RCA 요구 대신 승인된 구조 규칙 적용).
3. 동일 시험 기준 및 설정 확인. 비교에 사용한 직전 인정 parent의 실측값과 hash를 명시하고, 중간에 실패/미미했던 시도를 숨기지 않는다. 실제 RTL parent와 gain 비교 대상이 같아야 한다. 개선율 정확 계산:

   `100 × (fmax_new − fmax_prev) / fmax_prev` (%)

   fmax=1000/Tmin이므로 0.05 ns 탐색 간격과 5% 개선율은 별개다. 반올림으로 5% 충족을 만들지 않는다.
4. 각 개선이 **5% 이상**, 직전 인정 parent 대비 증가, 모든 기능/protocol/Timing/설정 증빙 정상이어야 한 번의 인정 개선. 단순 area 개선, STA 예측, 동일 fmax, 5% 미만, 실패 run은 인정하지 않음. Q-07~12 준수.
5. 이전 path와 실제 새 path/면적 변화 및 개선/미개선의 원인을 설명. 실측과 가설을 구분하고 증거 없는 이유는 가설로 표시. 한 Step에서 여러 주요 변경 결합 금지.
6. 실패 또는 무효 시도를 비롯한 모든 variant 및 비교를 기록. 불인정 시도는 원본 evidence 보존 후 직전 인정 parent로 복구하고 hash 확인(미미한 개선이라도 새 parent로 삼지 않음). **최종 채택 설계의 단일 연속 계보 Step 0 → 인정 Step 1 → 인정 Step 2 → 인정 Step 3 이상**에서 각 ≥5% 및 한 변경씩 달성해야 G6 PASS. 같은 parent의 여러 후보를 누적 횟수로 합산하거나 분기 간 성능 비교 금지. G6의 Phase 완료는 인정 개선 누적 최소 3회와 최종 PASS variant 선택 후 가능. 미달이면 승인 범위를 확인하며 Phase 6에 머무름.

## G7 — 제출 전 Gate (D-01~03)

다음 마일스톤에서 미리 증거를 확보하고, 준비 상태 및 원본/PC 사본 경로를 PROGRESS에 기록한다. G7에서 뒤늦게 근거 없는 캡처를 만들거나 숫자를 보충하지 않는다.

| 제출 항목 | 증거 확보 Gate |
|---|---|
| D-01 1.1 | G2 (PASS 로그·캡처) |
| D-01 1.2–1.7 및 제출 2–3 | G3 (각 period report/캡처, 비교표, layout 및 native GDS) |
| D-02 7.1–7.3 | G4에서 Step 0 diagram/TB/log/파형, G6에서 채택 설계별 갱신 |
| D-02 7.4–7.7 | G5에서 Step 0 timing/period sweep/path/area와 기준 row, G6에서 각 Step 및 실패 시도 증거/판정 |
| 제출 4–6 | G5에서 Step 0 PASS snapshot, G6에서 최종 PASS snapshot·TB·GDS 확정, G7에서 원본과 제출 복사본 hash 대조 |
| 제출 1/7 및 전체 1–7 | G7에서 위 증거를 PDF/제출 패키지에 매핑하고 최종 검증 |

- 7개 정확한 filename, 동일 실제 StudentID, 각 PDF 필수 항목 1.1–1.7 및 7.1–7.7 대조. 항목별 원본 log/metrics/report/snapshot·캡처 경로, variant, 수치 일치. 정식 측정 Step은 7.2 full-suite FAIL0, 기능/flow 실패 시도는 7.7에서 있는 값 및 NOT RUN/FAIL 사유를 투명히 표시.
- ZIP integrity 및 `rtl/step0/*.v`, `rtl/final/*.v`의 모든 RTL module 목록과 hash가 선택된 각각의 frozen PASS RTL과 일치. 제출 TB hash는 최종 run의 frozen TB와 일치; 파일명만 변경. 제출용 ZIP을 새 경로에 풀어 제출 TB와 각 버전 compile + 공통 full suite G4 기능/프로토콜 확인. 두 결과 예정 coverage/실행 수 충족, FAIL0, timeout 없음.
- 3개 native GDS nonempty, KLayout open, 제출 파일 각각의 hash가 해당 6_final.gds와 일치. screenshot과 native GDS 구분. 최종 Part 2 RTL/TB/GDS 및 보고서 수치/variant/hash 동일한 passing run을 가리킴.
- report PDF 2개 전 페이지 실제 시각 검사; 글자, 단위, 경로, label, 파일명 및 figure 가독성.
- 서버 준비 5개와 PC PDF 2개를 PC 단일 제출 폴더에 모으고, 전송 전후 hash 및 G7 검증본 파일 목록/size/SHA-256 manifest 보존. 로그/설정 snapshot/PNG는 제출 폴더 바깥 PC evidence에 보관. Q-17 최신 확인 상태 기록; 명시된 현재 7-file 패키지 준비는 가능하나 미확인 사항은 G8 전에 해소. 정정으로 패키지에 영향이 생기면 G7 재검증. 별도 공식 정정이 없다면 추가 제출 파일을 임의로 생성/업로드하지 않는다.
- 미통과 시 제출 차단, 결함 수정과 관련 Gate 재실행. 업로드 이전에 사용자에게 결과 보고.

## G8 — LearnUs 제출 확인 Gate

실제 명시적 승인 또는 사용자 직접 제출 확인 후에만 진행. Q-17 공식 마감/제출 방식/config 포함 여부를 확인하고, 최종 파일 manifest와 G7 검증본 hash가 일치하는지 다시 확인(변경/정정 시 G7 재검증). 올바른 학번/과제에 공식 목록(현재 7개) 제출, 업로드 목록 및 완료 상태 확인. 사용자 직접 제출 시 실제 확인된 증거 또는 사용자 확인 기록; 모호하거나 조회 불가면 CHECK. 제출 성공 추정 금지.

## 증거·실험 기록 형식 (향후)

| Run/Step 필드 | 기록할 내용 |
|---|---|
| 날짜/시각, 환경 | KST 시간, 승인 범위, 실제 로컬/원격 작업·증거 위치/환경/버전, 실행 상태/복구 포인터 |
| 설계/비교 | Step ID, Attempt ID, parent Step/variant/hash, 한 변경/diff, 변경 근거, 예상 효과(가설), 파일 hash/snapshot |
| 기능 evidence | compile/실행 명령과 exit, coverage, seed/count, PASS/FAIL/timeout, log, waveform |
| Timing trial | FLOW_VARIANT, clock period, 실제 make exit, final GDS/report/metrics 경로, signed setup/hold, violation count, PASS/FAIL/CHECK/NOT RUN, 오류·해결 |
| 수치/path | Tmin 및 인접 작은 FAIL, fmax, area(단위/단계), 9T/10T, 이전 대비 gain, critical path start/end/block/logic/wire |
| 판정 | Gate별 결과, 인정 여부/누적 횟수, 결정 근거, 선택/복구 snapshot, PC evidence hash·경로, 제출 증거 항목, 다음 승인 대상 |

수치 필드는 실측 전 빈칸 또는 NOT RUN. 계산값은 원천 run과 계산 방법 명시. 로그/문서의 예상값과 실제값을 구별.

## 향후 자동화 제안 (이번 Phase에 구현하지 않음)

- RTL 및 TB source manifest/hash, 파일 경로·compile 대상·top 포트 consistency, 연산자 규칙(주석과 generate compile-time 표현식 예외의 수동 확인 필요).
- 기능 로그 parser: 정상 exit와 PASS/FAIL/timeout, 실제 test count/seed, coverage 및 exact edge assertion 결과, 재현 명령 수집.
- ORFS serial 실행 래퍼: 사용자 작업 범위·동시 실행 lock/실행 확인, period/variant/config diff/입력 snapshot 및 exit status·로그 수집. lock 외부에서 시작된 자기 job은 별도 점검.
- 6_finish.rpt/6_report.json의 실제 키·단위 파싱, signed global worst slack/violation count, file 존재·크기, area·critical path 기록. 누락이면 CHECK; 비단조 sweep 모두 기록. 보고용 표/개선율 자동 계산 및 수동 원본 교차 검증.
- 제출 7-file manifest, ZIP structure/hash integrity, 새 디렉터리 재시뮬레이션, GDS/PDF 확인 체크리스트. 스크린샷/가독성, 실제 path→RTL 근거 및 최종 제출 여부는 직접 확인.

이 자동화는 승인된 Phase에서 필요한 범위만 설계·구현한다. Phase 0에서는 검증 스크립트, 자동 실행 wrapper, testbench를 생성하지 않았다.
