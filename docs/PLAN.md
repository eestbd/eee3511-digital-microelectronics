# Project #3 — Phase 실행 계획

현재 상태의 유일한 빠른 요약은 [STATUS](STATUS.md), 공식 요구사항은 [REQUIREMENTS](REQUIREMENTS.md), 허용/정정 범위는 [QNA](QNA.md), 완료 판정은 [VERIFICATION](VERIFICATION.md)에 따른다.

이 계획은 **실행 승인 자체가 아니다**. 사용자가 특정 Phase 시작을 지시하면 그 범위만 수행하고, 통과 증거와 나머지 문제를 보고한 후 대기한다. 예상 작업량/기법은 실측 성능이 아니다. 각 Phase는 Planner → Implementer → Verifier → Recorder 순서로 수행한다.

## Phase 개요

| Phase | 목표 | 완료 Gate | 의존 |
|---|---|---|---|
| 0 | 프로젝트 이해 및 Harness 초기 구축 | G0 | 없음 |
| 1 | 필요한 기능 환경 준비 + Part 1 Adder4 RTL/TB 및 기능 검증 | G1-F, G2 | 0 |
| 2 | Part 1 물리 환경 + 2.0/1.0 ns ORFS 비교 및 증빙 확보 | G1-P1, G3 | 1 |
| 3 | Part 2 starter 작업본 + Step 0 Ripple Carry RTL 구현·문법/연결 검증 | G1-B(구조 범위), G4-I | 2 |
| 4 | Part 2 Golden Model/TB 완성 및 전체 Test Suite 기능·프로토콜 검증 | G4-F (G4 전체) | 3 |
| 5 | Part 2 물리 환경 + Step 0 Timing/Tmin/critical path 실측 및 기준 확정 | G1-P2, G5 | 4 |
| 6 | Part 2 Step별 성능 개선 (반복) | G6 | 5 |
| 7 | 보고서 작성, 7개 제출 파일 구성 및 제출본 재검증 | G7 | 2, 6 |
| 8 | 최종 LearnUs 제출 확인 | G8 | 7 및 별도 사용자 승인 |

**2026-12-07 사용자 Phase 지정 반영:** 사용자가 Phase 1을 Adder4 RTL·기능 검증, Phase 2를 Synthesis/P&R/GDS로 명시하여 기존 환경 준비 Phase를 실행 직전의 G1 하위 Gate로 분리하고 기존 Phase 2–8을 각각 Phase 1–7로 표기 정리했다. Gate ID G0~G8과 기존 과제 사양은 유지한다. 기존 PROGRESS의 역사적 Phase 표기는 당시 계획 기준. 환경 준비도 각 승인 범위 내에서만 실시한다.

**Phase 3 최신 지시 반영:** 사용자가 Phase 3을 Step 0 RTL 구현/문법·모듈 연결, Phase 4를 전체 Test Suite, Phase 5를 ORFS 성능 측정으로 각각 승인하도록 구분했다. G4를 G4-I(구조/RTL-only)와 G4-F(단위 및 전체 기능)로 분리하고, 전체 G4 PASS는 양쪽 통과 후에만 선언한다. 후속 Phase 6–8은 기존 최적화/보고서/제출의 순서 유지. 이전 기록은 당시 번호를 유지한다.

Phase 0 완료 후 최초 다음 승인 대상은 Phase 1이다. 이전 Phase Gate 미통과 시 다음 Phase로 이동하지 않는다. 모든 Phase의 승인 범위 및 시작·종료·중단 상태는 STATUS/PROGRESS에 즉시 기록한다.

## Phase 0 — 이해 및 Harness (이번 작업)

- **목표:** 부여된 PDF 세 개 전체 분석, QNA 반영, 기존 workspace와 문서 확인.
- **작업:** 요구사항/출처 ID, Phase별 산출물/Gate, 진행/이력, 운용 규칙 문서화; 원본 파일 상태 대조.
- **선행:** 사용자 bootstrap 요청.
- **완료:** G0. Harness 7개 문서가 서로 연결되고 공식/불확실/제안이 구분됨. 기존 RTL/TB/config/skeleton/PDF 변경 또는 실행 없음.
- **산출물:** AGENTS.md, docs/REQUIREMENTS.md, QNA.md, PLAN.md, VERIFICATION.md, STATUS.md, PROGRESS.md.

## 공통 선행 준비 — G1 하위 Gate (운영 범위별)

- **목표:** 개인 서버에 안전한 실행 환경을 마련하고 배포 원본/변경본/실행 증거를 구분.
- **선행:** Phase 0 완료 및 해당 Phase의 명시적 승인, 필요한 서버 접근 정보·권한. G1-F(Phase 1 기능), G1-P1(Phase 2 물리), G1-B(Phase 3 starter/RTL-only 및 Phase 4 기능 환경 재확인), G1-P2(Phase 5 Part 2 물리)의 해당 범위만 순차 확인.
- **작업:** 실제 배정 서버 계정(학번과 구별)·SSH·개인 홈, starter ZIP 및 풀린 파일 대조(Q-13), 원본/작업본/PC 백업/원격 evidence 경로 매핑 기록. 기존 작업·경로 충돌과 자신의 실행 중 job 조회, Part 2 작업 디렉터리 chmod 700, Icarus(iverilog/vvp)·OpenROAD/ORFS·KLayout(서버 또는 PC) 이용 가능 경로/버전 및 env.sh·Makefile/platform 확인 로그. tool version/환경 확인만 수행(아직 simulation/ORFS 실행은 하지 않음). 서버·PC 가용 용량을 실측하고 예상 trial 수·증거 보존량/회수 계획에 대비한다. 원본과 이전 유효 버전은 보존하며, 필요한 복사본만 새 경로에 준비한다.
- **설정:** Part 1 물리 준비 시 서버 `~/adder_demo` 기준으로 실제 resolved RTL/SDC 경로 확인. 기존 파일 충돌 시 덮어쓰거나 PDF 외 설정을 임의 수정하지 않고 승인/공식 지침 확인. Part 2 기본안 `orfs/seq/` 유지. 실제 배포 ORFS 설정의 값은 변경하지 않음. reset false path 보정은 Phase 5에서 적용하고 작업본 diff 기록. PyYAML 환경 조치는 오류 확인 시에만 허용.
- **행정 확인:** 권한 범위의 LearnUs/공식 공지에서 제출 마감 및 config 제출 여부/위치(Q-17)를 조기 확인. 접근 또는 확인이 불가하면 미해결 사항과 확인 책임/다음 시점을 기록하며, 환경 준비 자체는 별도 판정한다.
- **완료:** 해당 범위 G1 하위 Gate. 실제 파일/경로, 실행 위치/명령/도구/자원/권한 점검 및 충돌 없는 실행 계획. 아직 미승인인 하위 Gate는 NOT RUN이며 G1 전체 PASS로 선언하지 않음.
- **산출물:** 실제 환경 확인 로그, 원본→작업본→원격/PC 증거 경로·전송 목록 및 hash/설정 기준, 안전한 실행 명령 계획, 저장량/회수 계획, 미해결 QNA 확인 상태(이력에 기록).

## Phase 1 — Part 1 RTL/TB 및 기능 PASS

- **목표:** L pp.36–59의 registered adder4 예제 동작 재현.
- **선행:** G0 PASS, Phase 1 승인 및 G1-F 기능 환경 준비. 다른 G1 하위 Gate는 해당 후속 승인 전 미실행.
- **작업:** 개인 작업본의 `rtl/adder4.v`, `tb/tb_adder4.v` 작성; top/시퀀스/reset 확인, Verilog-2005 compile 및 실제 기능 시뮬레이션. 3+5, 15+15 벡터와 timing of register 동작을 확인; 추가 coverage는 공식 예제 증빙을 대체하지 않음.
- **완료:** G1-F 및 G2. RTL-only syntax, 실제 PASS 두 줄 + ALL TESTS PASSED, FAIL/timeout 없음, reset 및 다음 에지 출력 확인. 공식 실습 서버 Icarus 우선; 로컬 Icarus로 실행 시 환경 명시 및 서버측 재검증은 승인된 물리 단계 전 준비로 추적.
- **산출물:** RTL/TB snapshot과 compile/sim log, PASS 캡처, 검증된 VCD/파형(checkpoint 증거 보존; PDF 포함은 선택), PC 증거 복사본. D-01 1.1 준비 상태/경로 기록.
- **제외:** 합성/P&R/ORFS.

## Phase 2 — Part 1 두 주기 물리 결과

- **목표:** 기능 검증된 동일 Adder4의 2.0 ns와 1.0 ns 전체 ORFS 결과 비교.
- **선행:** G2 통과, Phase 2 승인, G1-P1 통과(서버 경로 및 동일 RTL/TB의 서버 기능 검증 포함).
- **작업:** config/SDC의 강의 p.61–65 값 및 G2 PASS source hash 점검; 2.0 ns clk_2p0 전체 flow → final report 및 GDS 확인·PC 회수 → 이전 run 종료 확인 → period만 1.0 ns로 변경 후 clk_1p0(같은 공용 서버 실행 제한 유지). 두 run의 global worst setup/hold slack, PASS/FAIL, GDS 전체 캡처와 2.0 ns cell-detail(1.0 ns도 권장), 비교표 저장. 어느 주기든 실제 Timing FAIL이 있다면 실제값 그대로 기록.
- **완료:** G3. 기능 PASS 유지, 두 flow 완료와 native GDS/report 존재, 정확한 네 slack/판정 확보. Part 1의 실제 Timing FAIL은 비교의 유효한 결과로 보존하며 이 비교 Gate를 실패로 만드는 조건은 증거 누락·설정 불일치·flow 미완료 등이다(Part 2 PASS 조건과 다름).
- **산출물:** 원본 GDS 2개, 2개 run별 입력 snapshot·log·report·metrics, 1.1–1.7 증빙 세트(최종 PDF는 Phase 7). PC 회수/해시 대조 및 항목별 증거·variant·준비상태 기록.

## Phase 3 — Part 2 Step 0 RTL 구현 및 구조 검증

- **목표:** 공식 기본 구조의 개선 전 RTL 작성과 문법·연결 검증.
- **선행:** G3 통과, Phase 3 승인, G1-B 구조 범위 준비. 사용자가 제공한 풀린 skeleton을 작업 기준으로 사용하며 실제 ZIP 자체의 출처 대조가 불가하면 Q-13 미확인 상태 유지(이를 ZIP 검증 PASS로 간주하지 않음).
- **작업:** 기준 datapath 블록도와 FSM 작성 → 작은 module 구현/개별 elaboration → top 연결, RTL-only compile. 배포 skeleton의 작업 복사본에 Booth encoder, radix-4 PP, CALC 32-bit ripple carry, DONE 41-bit ripple carry 및 덧셈 후 비교 saturation을 완성. E0 accept/초기화, E1–E8 group 처리, E9 완료의 기준 구조(Q-10은 후속 최적화 후보이지 Step 0 선적용 대상 아님). 모든 opcode의 외부 계약 보존.
- **완료:** G4-I(문법/구조): 실제 Verilog-2005 module 및 top elaboration 성공, 고정 포트/연결/폭, RCA/연산자/reset/FSM 구조 정적 검토 및 동결 RTL hash. 기능/latency 실측은 아직 NOT RUN.
- **산출물:** Step 0 RTL 전체, diagram/사양 설명, RTL-only compile log 및 구조검증/snapshot/hash, PC 증거 복사본. TB/config/SDC 배포 사본 미수정.
- **제외:** Golden/TB 구현, 단위/전체 functional simulation, VCD, 합성/ORFS/fmax 및 최적화.

## Phase 4 — Step 0 Golden Model 및 전체 Test Suite

- **목표:** 실제 기능·프로토콜 검증으로 기준 설계를 확립.
- **선행:** G4-I PASS, Phase 4 승인 및 G1-B 기능 환경/현재 RTL hash 재확인.
- **작업:** 독립 golden 및 필수 directed/saturation/control/protocol/random 수천 op를 포함하는 공통 TB; 사전 test case/검사 수·seed/count, 정확한 edge 검사/timeout/실패 입력 기록. encoder 8 pattern, RCA W32/41 단위 실제 검증, full suite와 3×27 기준 파형 확인. 기능 결함 수정 필요 시 승인 범위 내에서 G4-I 재검증 및 신규 snapshot, 최적화 금지.
- **완료:** G4-F 및 G4 전체 PASS. 필수 테스트 coverage/실제 FAIL 0, timeout 없음, P2-01~05, C-01~03/06 충족. 검증된 Step 0 RTL/TB 동결.
- **산출물:** Golden/TB, 단위/full-suite 로그, 파형, 검증 snapshot/hash와 PC 증거, D-02 7.1–7.3 준비 상태.
- **제외:** ORFS/fmax 및 최적화.

## Phase 5 — Step 0 Physical Baseline

- **목표:** 검증된 Step 0의 실제 Tmin/fmax와 critical path, area를 기준으로 확정.
- **선행:** G4 전체 통과, Phase 5 승인, G1-P2 통과.
- **작업:** G4 PASS source hash 확인, 실제 skeleton config 사용. 작업 SDC에 reset false path가 없다면 Q-03에 따라 마지막 줄에 한 번 추가(이미 있으면 중복 금지); 그 외 설정 유지. Step 0 최초 목표 2.0 ns로 전체 flow. 모든 run을 고유 variant로 순차 수행하여 coarse 탐색(~15%) 후 0.05 ns 해상도로 PASS/FAIL 경계 확인.
- **작업:** final whole-design worst setup/hold slack·위반 수, GDS, 실제 area, Tmin보다 한 단계 작은 FAIL, critical path start/end 및 logic/wire, PP/accumulation loop와 차순위 경로 확인. FIFO식 실행 아님: 한 run 결과 확인 후 다음 기간 결정.
- **완료:** G5. P2-01~05, C-01~05, V-01~06 충족, 기준 PASS run 동결 및 Improvement Log Step 0 기록. PASS 경계나 path evidence 확보 전에는 최적화 금지.
- **산출물:** Step 0 full sim 결과, period trial 표(모든 시도), 정확한 Tmin/fmax/area, critical path 및 근거, final GDS/report/metrics/netlist/snapshot. 각 trial 후 PC 증거 및 hash 확보, 보고용 setup/hold 캡처, D-02 7.4–7.7 준비 상태/경로 정리.

## Phase 6 — 실제 병목 기반 개선 (Step 1, 2, 3, …)

- **목표:** V-04의 인정 조건을 충족하는 최소 3회의 구조 개선. Step 수는 실제 결과에 따름.
- **선행:** G5 통과, Phase 6의 명시된 승인 범위(특정 Step만 승인된 경우 해당 Step 한정). 직전 인정 Step의 동결 버전 및 새 timing 병목 확인.
- **Planner:** 이전 Step의 measured start/end/경로 논리 또는 배선, 병목과 한 가지 RTL 주요 변경 후보, 기대 효과(가설), 제약·회귀 위험 명시. 예: PP/accumulation RCA→prefix, saturation과 carry 경로, carry-save, PP 순서/초기화 변경은 **후보**이며 선택·순서를 미리 확정하지 않음. 동일 외부 protocol, Q-09 group/cycle, reset 정책 유지.
- **Implementer:** 승인된 변경 한 가지를 작업본에 구현(원본/이전 인정 버전 별도 보존); 다른 구조/ORFS 조건/TB coverage 유지. TB에서 결함/누락을 발견하면 임의로 비교 기준을 바꾸지 않고 필요한 수정 범위 승인, 버전 구분 및 영향을 받는 비교 기준 동일 TB 재검증. 공식 허용되지 않은 제약 완화, datapath reset 제거 금지.
- **Verifier:** 전체 TB 재컴파일·재검증 → PASS 후에만 새 ORFS full flow 및 동일 기준 Tmin 탐색. netlist 및 실제 새 경로 확인, 면적/성능/이전 비교, 기능·프로토콜과 config 차이 감사. 인정 여부 판정.
- **Recorder:** 모든 시도에 고유 Attempt ID 및 parent/variant 부여. 성공/실패/미미한 개선 모두 기록. 인정되지 않은 변경은 이전 인정 snapshot으로 복원·hash 확인하고, 실패 branch를 새 비교 기준으로 삼지 않는다. 기능 검증 실패 시 합성 금지; Timing/이득 미통과 시 인정 횟수 증가 및 다음 Phase 진입 금지. 추가 major 변경은 사용자 승인 범위의 다음 독립 시도로만 수행한다.
- **완료:** 각 인정 Step G6 통과, Step 0→직전 인정 Step→다음 인정 Step의 단일 최종 계보에서 최소 3개 개별 개선 ≥5% 달성, 최종 PASS variant와 결과 확정. 같은 parent의 독립 후보를 합산 금지. Step 도중 이득 목표 미달 시 해당 실험 기록 후 승인 범위에서 복구/다음 후보 결정; Phase 6 완료 아님.
- **산출물:** 각 Step의 전후 RTL/diff, full suite log, trial/Timing/GDS/area/critical path/input snapshot, Improvement Log, 최종 선택 근거. trial/실패 포함 PC 증거와 hash 확보. 보고용 setup/hold 캡처 및 D-02 항목별 증빙 준비 상태 갱신.

## Phase 7 — 보고서 및 제출본 검증

- **목표:** 검증된 근거만으로 PDF 보고서 2개와 제출 파일 총 7개(제출 직전 패키지) 구성.
- **선행:** G3, G6 통과, Phase 7 승인; 실제 학번 및 최종 선택된 Step 0/final variant, Q-17 최신 확인 상태(미확인 시 추적; 실제 업로드는 별도 G8).
- **작업:** L p.207 / p.211 항목별로 기존 증빙 매핑(별도 실험 결과를 하나로 섞지 않음). 2개 Part 1 native GDS, Step 0/final RTL ZIP, 동일 최종 TB, 선택된 최종 native GDS, Part 2 PDF. exact filenames.
- **작업:** 서버의 5개 파일과 PC PDF 2개를 PC 단일 제출 폴더에 모음(L pp.208–213). fresh unzip 후 제출 TB로 step0/final 각각 전 suite 실행, ZIP 무결성, native GDS 3개 KLayout open, PDF 전 페이지 렌더링/가독성 확인, 각 파일 및 압축 내부 RTL의 source milestone/variant/hash 대조. 서버→PC 전송 hash 확인. 잘못된 파일 교체 시 해당 Gate 재검증.
- **완료:** G7. 공식 최신 목록에 따른 패키지(현재 7개)가 PC에 존재하고 검증 완료, 주장·측정값 출처 및 variant 추적 가능. Q-17 확인 상태 기록(업로드 전 공식 제출 정보 확인 필수); 정정으로 패키지에 영향이 있으면 G7 재검증. 승인 전 업로드하지 않음.
- **산출물:** 최종 7-file 패키지, 항목별 증빙/원본 대조표 및 검증 로그, 파일별 SHA-256 manifest(문서/기록용, 제출 항목 아님).

## Phase 8 — 제출 (별도 승인 필요)

- **목표:** 검증된 7개 파일을 LearnUs 지정 과제에 제출 또는 사용자 제출을 확인하고 실제 완료 여부 기록.
- **선행:** G7 통과, 공식 마감/제출 방식 확인, 명시적 업로드 승인 또는 사용자 제출.
- **작업:** Q-17 해소, 정확한 계정/과제/파일 이름 확인. G7 검증된 제출 파일 목록/hash 재대조(변경 시 G7 재검증); 공식 방식 사용, 7개 업로드 결과 및 완료 증빙 확인.
- **완료:** G8. 실제 제출 확인 증거(미확인 시 CHECK). 사용자 확인 없이 제출했다고 보고하지 않음.
- **산출물:** 업로드 확인 기록, 최종 STATUS/PROGRESS.

## 향후 증거 구조 제안 (미생성)

실행 위치 및 PC evidence root는 각 G1 하위 Gate에서 실제로 확정한다. 각 프로젝트 작업본의 활성 `rtl/`과 분리된 `evidence/<variant>/`에 RTL/TB/config/SDC snapshot 및 hash, 명령/버전/exit log, final report/metrics/GDS, 파형·이미지 등을 보존한다. `step0_clk_2p0`, `step1_clk_1p70`처럼 설계 Step과 기간을 포함하고 재시도는 별도 suffix로 구분한다. 경로 예시는 계획이지 현재 파일 존재의 주장이 아니다.

**증거 회수 규칙:** G2/G4 기능 검증 및 G3/G5/G6의 각 trial 종료 시 원격 실물 증거(성공·실패·일부 생성물 포함)를 PC로 복사, 파일 목록 및 필요한 원본 SHA-256 일치 확인, remote↔local 경로와 보고서 항목을 PROGRESS에 남기고 STATUS에 최신 기록을 연결한다. 원격 증거를 정리하기 전 PC 사본이 완전한지 확인하고 승인 범위에서만 정리한다. 필요한 자동화는 [VERIFICATION](VERIFICATION.md)에 제시하며 Phase 0에서는 script를 만들지 않는다.
