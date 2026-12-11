# Project #3 — 누적 작업 및 실험 기록

시간은 KST 기준. 기록은 append 중심으로 관리하고 과거 실제 결과·실패·결정을 삭제하거나 성공으로 바꾸지 않는다. 정정 시 새 항목에 이유를 적는다. 현재 값은 [STATUS](STATUS.md), Gate는 [VERIFICATION](VERIFICATION.md)를 따른다.

## 2026-12-07 — Phase 0 (Harness)

### 00:43 — Planner / 원본 및 구조 조사

- 작업 범위: 사용자 요청에 따라 PDF 분석·읽기 전용 디렉터리 조사·Harness 문서만 생성. RTL/TB/ORFS config/skeleton 변경 및 simulation/ORFS/성능 실험 금지.
- 프로젝트 루트: `C:\Users\super\DigitalMicroelectronics_Project3`. 기존 AGENTS.md 및 docs/ 없음; 보존할 기존 Harness 이력 없음.
- 초기 디렉터리 및 파일 (13개, 전부 기존 원본으로 보존):

  ```text
  DigitalMicroelectronics_Project3/
  ├── announcement/
  │   ├── Project#3 과제.pdf
  │   ├── Project#3.pdf
  │   └── Project#3_국문_Section24.pdf
  ├── adder4/
  │   ├── config.mk
  │   └── constraint.sdc
  ├── booth_mac/
  │   ├── README.md
  │   ├── orfs/seq/
  │   │   ├── config.mk
  │   │   └── constraint.sdc
  │   ├── rtl/
  │   │   ├── adder.v
  │   │   ├── booth_enc.v
  │   │   └── booth_mac_seq.v
  │   └── tb/
  │       └── tb_booth_mac.v
  └── 새 텍스트 문서.txt
  ```

- Part 1 배포 config/SDC만 있고 RTL/TB 없음. Part 2 README와 RTL/TB skeleton은 존재하나 TODO/placeholder가 남아 있음. 원본의 실물 존재는 기능 PASS 증거가 아님.
- Part 1 reset false path 이미 존재. Part 2 reset false path 없음. Q-03의 후속 적용 대상은 Part 2 작업 복사본의 SDC; 현재 변경 금지.
- ORFS skeleton 실제 config/SDC는 PDF의 예시와 다름(C-05). Q-02 우선 적용. 계획 기본안 `orfs/seq/` 유지.
- 초기 SHA-256 전수 취득(아래 기준 snapshot). 서버/도구 실행 여부와 배포 ZIP 원본 검증은 하지 않음.

### 00:46 — Implementer / 요구사항 및 공지 정리

- 세 PDF 전체(78+214+97=389 physical pages) 내용 확인; 관련 주요 도식/설정/edge/제출 목록 시각 검토. 담당별 PDF 분석을 대조하여 A/L/S 페이지 기준 수립.
- 일반 Python의 PDF 라이브러리/Poppler 없음이 확인됨. 이미 설치된 Codex bundled Python(pypdf/pypdfium2 등) 및 시스템 임시 공간의 캐시 기반 PDF 도구로 읽기/주요 페이지 시각 검토 완료; 업무 원본 및 환경의 패키지 설치·변경 없음.
- AGENTS와 REQUIREMENTS/QNA 작성. Q-15~18에 문서간 오기/표기 차이/제출 미확인/예시 주기 구분 기록. 최신 공지로 허용된 내부 구조 변형을 baseline과 분리.
- 결정: Part 1은 두 주기 actual Timing 비교, Part 2 Step 0은 양쪽 RCA부터 전체 검증 및 실제 최적화 이전 critical path 측정. 실제 fmax 증가 ≥5%를 최소 세 번 인정, 한 Step 한 주요 변경.

### 00:48 — Implementer / 실행 계획 및 Gate 작성

- Phase 0–8 계획, G0–G8 및 기능/프로토콜/Timing/Tmin/개선/제출의 증빙 기준, 상태/이력 구조를 작성.
- 자동화는 제안으로만 기록. 실제 검증 script, RTL/TB/flow configuration, 경로용 script를 생성하지 않음.
- 중간 hash 대조: 기존 13개 파일 전부 SHA-256 동일, 기존 파일 변경 0. 신규 파일은 Harness 문서뿐.
- 실험 상태: NOT RUN. 실측 성능/면적/경로/기능 결과 없음. 개선 시도 및 인정 0. 아직 서버에 접속하지 않음.

### 00:50 — Verifier / Recorder: Phase 0 완료

- 독립 PDF별 재검토로 공식 요구사항·출처·QNA·Phase/Gate 일관성 확인. 보완한 항목: 입력 레지스터 요구사항과 Q-10 예외, 보고서 block diagram/FSM diagram 및 가독성, Part 1 VCD/파형 checkpoint와 PDF 포함 선택의 구분, E0 외부 계약, ZIP 배포 일자 표현.
- 문서 파일 확인: 7/7, UTF-8 읽기 가능, 상대 링크 32/32 유효, Phase 0–8 ↔ Gate G0–G8 대응, Q-01~12 전달 공지 및 Q-13~18 추가 확인/표기 차이 기록.
- 독립 및 최종 SHA-256 원본 대조: 13/13 동일, 총 workspace 파일 20개(기존 13 + 요청된 신규 Harness 7). RTL/TB/config/skeleton/PDF 및 기타 원본 변경 없음.
- **G0 PASS** (문서 초기 구축 Gate만). 기능/Timing/Tmin/fmax/면적은 여전히 NOT RUN/미측정. G1–G8 NOT RUN. 추가 실험·검증 스크립트·서버 작업 없음.
- STATUS 갱신. Q-12/13/14/17은 후속 검증에서 추적, Phase 1 미승인. Harness 초기 구축을 마치고 다음 사용자 지시를 대기한다.

### 초기 배포/프로젝트 원본의 SHA-256 (2026-12-07 00:43)

| 상대 경로 | SHA-256 |
|---|---|
| adder4/config.mk | DF62D7F46D5BB14FAC4356A5A721260432BD96A5A5AFCA50667D28AF4779DF86 |
| adder4/constraint.sdc | 928110387E1AF816340CAF0C4ADD8A5A57F18B5E74DA0C50F89C30B43EF0766E |
| announcement/Project#3 과제.pdf | 1D41ED3D9DCE63AFB49CFEB5D5324A432C95D3EB8D062190494818D7764C060B |
| announcement/Project#3.pdf | 8465FF6BCBFD9F49B46882CC847C99DEF83A625DD2B158934A181B5BC5B6CAC8 |
| announcement/Project#3_국문_Section24.pdf | D7283BA71F4D4379DAABC71C44F21A4B74672B7354B64823601977FAF2A8FA48 |
| booth_mac/orfs/seq/config.mk | 54D7925D821D648253A04CAF90AC0FA56850BD1813EBA8340C3B6844B7D2BA98 |
| booth_mac/orfs/seq/constraint.sdc | ED11815F2784FC3FEF4AD4EEAE64EED6A6DAE9D892DA711E0A79A5E64B64D070 |
| booth_mac/README.md | 4A83088174E92057455EB5254DB285B91B08F4A676833B5824799C6B4D260CF7 |
| booth_mac/rtl/adder.v | F09092445A17820E6487CA2308375CF23E08B9BE60A22D3C30C59882553ABC1D |
| booth_mac/rtl/booth_enc.v | 11210D34704451C95DC56EC78127BB0124F1287F52A6BDC05FE1CBC004209C90 |
| booth_mac/rtl/booth_mac_seq.v | 896DB7DF60A4528ABC90A76E5800937B9F231F20D3CCA5CC46156B6521029B61 |
| booth_mac/tb/tb_booth_mac.v | 536CB688E8D347A6B99BC43EEC6FF4DBCEBD3D3A5BE190C2C3D55E6DBF0AE1BB |
| 새 텍스트 문서.txt | AFBC028AE9CE3A35C2C8065C3BCD01CA2ECD5C1ED4830B9AA0145D0841C2F32A |

## 이후 기록 규약 (템플릿 — 실제 실험 아님)

- YYYY-MM-DD HH:mm:ss KST / Phase / Step / variant / 역할 / 승인 범위
- 변경 및 근거: 이전 유효 Step/critical path → 한 가지 변경, source diff 및 snapshot/hash, 예상효과(가설).
- 실제 실행: 위치, 조건/버전, 명령, exit/로그, functional coverage/seed/count/PASS/FAIL/timeout, 외부 프로토콜 evidence.
- Timing trial별: 기간, setup/hold precise signed slack + violation count, flow 완료 및 GDS 여부, PASS/FAIL/CHECK, 관련 파일/로그. 미실행은 NOT RUN.
- Step 요약: Tmin, 인접 작은 FAIL, fmax, area, latency/acceptance, 개선율, 이전/새 critical path와 근거, 인정/미인정 및 선택한 snapshot.
- 오류/해결: 실제 메시지, 재현 조건, 수행한 해결, 재검증 결과. 미해결은 그대로 기록.
- Gate 결과, STATUS의 다음 승인 대상 및 남은 확인 사항.

실제 Step 0 run이 없으므로 현재 Improvement Log의 데이터 행은 없음. Phase 5에서 실제 기준 행을 추가한 뒤 이후 Step 및 실패한 시도도 누적한다.

## 2026-12-07 — Phase 0 후속 Harness 감사

### 00:53–01:01 — H-20261207-01 (문서 전용)

- **승인:** 사용자의 Harness 전체 재검토 및 발견 문제의 Harness 문서 수정 요청. RTL/TB/config/skeleton, 서버 연결, simulation/ORFS/실험은 승인되지 않음. Planner→문서 수정→독립 Verifier→Recorder 범위로 수행.
- **Audit 결과:** A/L/S의 공식 요구사항 및 2026-12-06 23:05까지의 사용자 전달 Q-01~12를 재대조. 기능 계약, 실제 ORFS 설정 우선순위, 5% 개선 기준, 제출 7개 파일명/ZIP 경로는 유지. 원문 추가 확보는 하지 않았으며 기존 미확인 사항 유지.
- **정정/보완 근거:**
  - REQUIREMENTS/QNA: A p.31/70,33/72 baseline 제한과 최신 Q-07~10 허용 범위 명시; L p.170/173/174/180/187의 starter ZIP·단위 검증·RTL-only compile·Step 0 파형; L pp.194–195 Step 0 첫 run 2.0 ns; L pp.59,71,73,79,211–213의 증빙 보존 반영. 실패한 시도와 정식 성능 비교 Step의 full-suite PASS 구별.
  - AGENTS/PLAN/VERIFICATION: 승인된 서버 작업에서만 자기 ORFS run 확인; 실제 작업 전 source hash 및 실행 기록; 사전 테스트 계획 대비 실제 coverage/검사 수, X/Z 및 async reset 확인. 하나의 연속 인정 계보에서 ≥5% 개선 3회 이상, 같은 parent의 독립 후보 중복 계수 금지. 미인정 시도 rollback/hash 및 Attempt ID 추적. TB 변화는 승인·재검증 후 비교.
  - PLAN/VERIFICATION: G1 준비 증거 및 원격↔PC 경로/저장공간 확인, 각 trial 이후 PC evidence 회수 및 hash, Part 1 cell-detail, 제출 항목별 증거 매핑. G7 서버 5파일+PC PDF 2파일·원본 hash·fresh ZIP test 검증, G8 검증본 hash 재대조와 별도 업로드 승인. Q-17을 조기에 확인하되 제출 패키지 준비와 실제 업로드 Gate 구분.
  - STATUS/PROGRESS: 후속 세션의 승인 범위, 최신 Gate/기록 ID, 경로/Step/parent/Attempt/variant, 진행·중단 run 상태, 다음 단일 작업과 미해결 항목 복구 가능하도록 규약 보완.
- **작업 결과:** G0 문서 및 원본 보존 재검토 PASS. 기존 원본 13개 SHA-256 일치, 내부 상대 링크 34/34, Phase 0–8와 G0–G8 대응, Q-01~18 및 정확한 제출 파일명 7개 대조. 수정본에 대한 독립 재검토에서도 실질적 신규 충돌 없음. 신규 프로젝트 실행 파일 없음. 승인된 문서 7개만 수정, 총 파일 20개 유지. 이후 Gate/실험 NOT RUN, 서버 미접속.
- **다음:** STATUS 갱신, Phase 1 미승인. 현재 실행 중/중단된 프로젝트 run 없음(서버 상태 자체는 미조회). 사용자 다음 지시 대기.

## 후속 세션 복구·증빙 기록 규약 (템플릿, 미실행)

실제 기록을 실행 전에 추가하고 각 종료/오류/중단 시 후속 기록으로 판정한다. 행/블록은 고유 기록 ID(예: 날짜+순번), 수정된 경우 원기록 ID를 참조한다. 별도 기록 ID의 Step/Attempt/variant와 연결하고 STATUS의 현행 포인터를 함께 갱신한다.

| 기록 종류 | 실행 시 반드시 남길 필드 |
|---|---|
| 승인 / 준비 | 승인 시각·정확한 범위·제외 행동, Phase/Gate, 실제 원본·작업본 local/remote 절대경로와 PC evidence root, 계정 식별(비밀 정보 제외), 도구/버전/환경, 충돌/자원/권한 확인 로그 및 출처 |
| 기능 / 중단 | Step/Attempt/parent, 검증된 입력 manifest/hash, 계획 test 수와 실제 coverage/count/seed 및 결과/exit/로그/파형, 종료/오류/중단 시각, 마지막 검증 Gate 및 다음 단일 작업 |
| ORFS trial (시작 전 및 종료 후) | 고유 variant/Trial ID, target period, 정확한 cwd/명령/환경/입력 snapshot/hash, 이전 job 확인 근거, 시작·종료 시각, 실제 job ID/PID/로그 위치(확인 가능할 때), 실행 상태(NOT RUN/RUNNING/중단/완료/UNKNOWN), 실제 make exit와 Timing 별도 판정, 생성물/누락 이유 |
| Improvement Log (Step 및 미인정 시도) | 고유 Attempt ID, 기존 인정 Step과 parent RTL/variant/hash, 변경 한 가지·근거/diff, full-suite 결과, 모든 trial/원본, Tmin/fmax/area/gain/critical path, 인정 여부(현재 최종 계보 누적 수), rollback/선택 snapshot hash와 다음 계획 |
| 증빙 회수 / 제출 매핑 | remote 원본 경로→PC 사본 경로, 원본/복사본 size/SHA-256 대조, 보고서 항목 ID(1.1–1.7, 7.1–7.7) 또는 제출 번호(1–7), 준비 상태 PASS/FAIL/CHECK/NOT RUN, Step/variant 및 원본 근거 링크; G7 파일 목록/hash와 재검증 log |

서버 상태나 종료 여부 확인 전에는 중복 시작하지 않는다. 이전 승인 범위에서 복구에 필요한 실제 파일·job·최종 결과 확인부터 수행한다. 실행/회수에 필요한 권한이나 원본 정보가 누락되면 CHECK로 남긴다.

## 2026-12-07 — Phase 1 Part 1 Adder4 기능 검증

### 01:02–01:05 — F-20261207-01 (Planner / 작업 승인)

- 사용자 명시 범위: Phase 1 = Adder4 RTL 구현, Testbench, functional simulation 및 waveform·증거 보존, STATUS/PROGRESS 갱신. Phase 2 Synthesis/P&R/GDS 금지, Part 2 미승인.
- 종전 Phase 1(전체 환경 준비)·Phase 2(Adder4 기능)의 번호 충돌을 사용자 최신 지시에 따라 정리: G1 하위 준비 Gate는 각 실행 직전으로 분리, Phase 1=G1-F+G2, Phase 2=G1-P1+G3; 후속 Phase 번호도 순서대로 조정(이전 역사 기록 유지, Gate ID 유지). 물리 환경 및 Part 2 starter 준비는 후속 승인까지 NOT RUN.
- L pp.36–59, S pp.1–24, P1-01/02 및 G2 재대조. p.47 RTL의 포트/입력 레지스터/5-bit sum/async reset, pp.54–55 TB의 10ns clock, 1ns reset, 10/30ns 자극, 26/46ns 비교, 100ns timeout 그대로 구현. 15/25/35/45ns waveform 및 1ns reset 확인.
- 완료 기준: G1-F 실제 Icarus/vvp 환경, p.48 RTL-only 문법 검사 exit0, p.56 compile exit0, p.57 vvp exit0 + 정확한 PASS 두 줄과 ALL TESTS PASSED/FAIL 없음, p.59 VCD/decimal waveform, p.207 실제 simulation.log 출력 캡처. 원본 및 실행 RTL/TB hash·PC 증거 보존 및 독립 검증.
- 로컬 PATH/일반 설치 경로에서 Icarus 미발견. ModelSim 설치 존재(보조 수단, 공식 Icarus Gate 대체 불가). 기존 수업 서버 Icarus 접근 여부를 먼저 확인한다. 아직 simulation/ORFS 실행 없음.

### 01:07–01:08 — F-20261207-01 (G1-F / Implementer)

- 이전 수업 배정 계정으로 공식 서버에 제한된 읽기 전용 SSH 시도: 165.132.46.232:22, Connection timed out. 원격 파일 변경/실행 없음. 서버 쪽 실제 계정/경로/도구 확인은 G1-P1 때 다시 필요.
- WSL Ubuntu-22.04와 Ubuntu 확인(기존 설치, Icarus 없음). Ubuntu-22.04.5 LTS의 jammy/universe 공식 apt 후보 `iverilog 11.0-1.1`을 확인하고 Windows TEMP의 격리 디렉터리 `p3-iverilog-20261207`에 `apt-get download iverilog` 실행 후 `dpkg-deb -x`로 풀었음. sudo/시스템 패키지 설치 없음. 초기 wslpath 변환에서 경로 오류가 발생하여 직접 검증된 /mnt/c/... 경로로 재시도, download exit0/추출 성공.
- 패키지 SHA-256 `56B2B91E23F51C571B8CF43EF2DF3A137A1BF4B6BCBFF0FA3463B5B89403A852`; 실제 추출 바이너리 Icarus Verilog 11.0 stable 및 vvp 11.0 stable 확인. WSL cwd `/mnt/c/Users/super/DigitalMicroelectronics_Project3/adder4`가 로컬 workspace와 일치. G1-F 로컬 기능 도구 가용 확인; 증거는 PC workspace에 저장. 다른 G1 하위 Gate는 NOT RUN.
- **생성:** `adder4/rtl/adder4.v`, `adder4/tb/tb_adder4.v` (L p.47, pp.54–55). 기존 `adder4/config.mk`, `adder4/constraint.sdc`, `booth_mac/`, PDF 수정 없음. 기능 검증 증거는 `adder4/evidence/functional/`, 생성 시뮬레이터/VCD는 `adder4/sim/`에 보존 예정.

### 01:09–01:11 — F-20261207-01 (Verifier / Recorder, Phase 1 완료)

- **실제 환경:** Windows PC에 설치된 WSL Ubuntu-22.04.5 LTS. Icarus compiler/runtime 11.0 stable(격리 추출)에서 Verilog-2005 기능 simulation. 수업 서버는 SSH 연결 시간 초과, 원격 실행 없음. 후속 G1-P1에서 동일 소스 서버 기능검증 및 ORFS 환경 확인 필요.
- **실행:** cwd `/mnt/c/Users/super/DigitalMicroelectronics_Project3/adder4`. 실제 경로·명령/옵션·종료 상태는 `adder4/evidence/functional/commands.log`, `environment.log`, `tool_versions.log`에 저장. 추출 패키지의 ivl 모듈 경로를 compiler `-B`, runtime `-M`으로 지정. 계정/공용 환경 변경 없음.

| Checkpoint | 실제 결과 | 판정 |
|---|---|---|
| L p.48 RTL-only syntax/elaboration | `iverilog -g2005 -s adder4 -tnull rtl/adder4.v` exit=0, 오류 출력 없음 | PASS |
| L p.56 RTL/TB compile | `iverilog -g2005 -s tb_adder4 -o sim/tb_adder4.vvp tb/tb_adder4.v rtl/adder4.v` exit=0, 오류 출력 없음 | PASS |
| L p.57 Icarus run | `vvp -n sim/tb_adder4.vvp` exit=0, `PASS: 3 + 5 = 8`, `PASS: 15 + 15 = 30`, `ALL TESTS PASSED`; FAIL/timeout 없음 | PASS |
| L p.59 Waveform | actual VCD 1 ps resolution, 10 ns TB clock, 46 ns 종료. 41/41 값 비교 PASS(두 논리 연산의 테스트 수와 별도), 0–50 ns 표시/46 ns 이후 데이터 없음 명시 | PASS |

실제 VCD 관측 (에지 업데이트 이후):

| 시각(ns) | a_reg | b_reg | y | 판정 |
|---:|---:|---:|---:|---|
| 1 | 0 | 0 | 0 | clk=0, rst_n=0, async reset PASS |
| 15 | 3 | 5 | 0 | 새 입력 capture, 이전 결과 유지 PASS |
| 25 | 3 | 5 | 8 | 결과 capture PASS |
| 35 | 15 | 15 | 8 | 다음 입력 capture, 이전 결과 유지 PASS |
| 45 | 15 | 15 | 30 | 5-bit carry 보존, 결과 capture PASS |

- **증거 보존:** `adder4/evidence/functional/`: `simulation.log`, `rtl_syntax.log`, `compile.log`(컴파일 오류 내용이 없어 빈 로그; 각각 별도 *.exit.txt의 exit=0 참조), 실제 VCD/생성 vvp 복사본, `waveform.png`(실제 VCD를 Python으로 파형 표시 후 시각 검토), `adder4_sim_pass.png`(원본 터미널 로그 실제 텍스트 렌더, GUI 스크린샷으로 위장하지 않음; D-01 1.1), `waveform_check.csv/.txt`, `render_evidence.py`, `inputs/`, `sha256_manifest.csv`. PNG 2개 가독성 직접 확인. 모든 원본/증거 PC에 존재. 24개 파일(매니페스트 자신 제외) size/SHA-256 명세.
- 내장 Icarus log와 VCD의 독립 검토로 t=1,3,15,25,35,45,46ns 및 PASS 메시지·실제 exit 일치 확인. `adder4.v` SHA-256 `3BA4754232C1ABADD33E6944D0676C535D465DEF70BCFFC4BD0ADF6E2B73B6FA`, `tb_adder4.v` SHA-256 `616DAF6968B6DBBB0E09D024DFD1492160D01B34983E048291A2EF5D18F88C70`, `adder4.vcd` SHA-256 `C9F44496AE170D93F578208DC84DE5160B00EF65C233A9FCFA59DEAE04D6182B`: 각 원본↔증거 사본 모두 동일. 시뮬레이션 프로그램 사본도 동일. 기존 13개 원본 SHA-256 전부 일치.
- **Gate:** G1-F PASS 및 G2 PASS(로컬 기능/지정 테스트 2/2 PASS; 256개 입력 조합의 exhaustive test는 별도이며 미실행). G1 전체는 미완료, G1-P1/B/P2와 G3–G8 NOT RUN. Synthesis/P&R/ORFS/GDS 생성 없음(물리 결과 디렉터리 및 GDS 파일 0개), Part 2 변경 없음.
- **다음:** STATUS에서 Phase 1 완료/Phase 2 미승인 표시. Phase 2 지시 시 서버 재접속 및 원본 동일성 검증부터 수행. 사용자 다음 지시를 대기한다.

## 2026-12-07 — Phase 2 Part 1 ORFS / post-route 검증

### 01:15–01:16 — P-20261207-01 (Planner / 승인)

- 사용자 Phase 2 명시 승인: 2.0 ns/1.0 ns 각각 ORFS full flow, clock period 외 동일 조건, 실제 post-route Setup/Hold 및 GDS/리포트/로그/스냅샷 비교, 보고서 증거 보존. Part 2 Booth MAC 구현/실험은 금지.
- 근거: L pp.61–80, S pp.26–45, P1-03/04, C-04, V-02/06, D-01, G1-P1/G3, Q-01. 기능 G2 PASS 원본 및 Phase 1 manifest 24/24 hash 대조, 기존 13개 원본 hash 일치.
- G1-P1 우선: 공식 서버 개인 계정/경로 및 Icarus/ORFS/OpenROAD/KLayout, 설치된 nangate45 platform, 저장 공간, 자기 ORFS job 0 여부 확인. 원본 덮어쓰기 금지. 같은 Phase 1 RTL/TB hash를 서버에서 G2 재검증. 환경 불가 시 G1-P1 CHECK이며 flow 실행하지 않음.
- G3 계획: 2.0ns `clk_2p0` 및 1.0ns `clk_1p0` 독립 순차 run. each snapshot `adder4.v`, `tb_adder4.v`, `config.mk`, `constraint.sdc` 및 실제 hash; 둘 사이 SDC clk_period만 2.0→1.0. 공식 config.mk·I/O delay·reset false path·Nangate45·DIE/CORE/density 유지. 공식 `source /home/OpenROAD-flow-scripts/env.sh`, `nice -n 19 make --file=/home/OpenROAD-flow-scripts/flow/Makefile DESIGN_CONFIG="$PWD/config.mk" WORK_HOME="$PWD" FLOW_VARIANT=<variant> NUM_CORES=2`; make 실제 exit, log, GDS 및 report/metrics 보존. 이전 자기 job 종료 뒤 다음 run. 환경/설정 `CHECK`는 해결 전 진행하지 않음. 실제 timing FAIL은 변경 없이 보존.
- 완료 기준: G1-P1 + G3, 양쪽 full flow exit0 및 각각 native 6_final.gds/6_finish.rpt nonempty, 2×2 global final worst signed slack 및 판정(음수 FAIL, missing CHECK), phase1 source·설정 hash 일치/diff, 원본/PC 사본 무결성, D-01 1.2–1.7 캡처/비교표/natives. Target 500/1000 MHz는 달성 fmax가 아님.

### 01:16–01:20 — P-20261207-01 (G1-P1 / 접속 복구 및 준비)

- 초기에 Windows SSH exit255 `Connection timed out`, WSL TCP도 TimeoutError. 로컬 WSL에 OpenROAD/Yosys/KLayout 설치 경로 확인 불가. 공식 외 환경으로 바꾸지 않음. `adder4/evidence/physical/P-20261207-01/`의 `ssh_preflight.log`, `wsl_tcp_preflight.log`, `local_tools_preflight.log`, `ssh_effective_route.log`에 보존.
- 로컬 `planned_inputs/clk_2p0`와 `planned_inputs/clk_1p0`를 별도 준비하고 `planned_inputs_sha256.csv`, `planned_sdc_period.diff` 기록. **실제 run 입력 사본이 아니라 사전 계획 사본**이며 현재 동일 RTL/TB/config, SDC의 period 변경 한 줄만 byte-level 확인. 기존 원본 13/13 및 Phase 1 manifest 24/24 동일.
- 사용자가 YSVPN 연결 완료를 알려주어 공식 서버 재접속 성공. SSH exit0, 실제 사용자 `DM26_060`, `/home/DM26_060`, 기존 `~/adder_demo` 없음, 자기 ORFS 실행 작업 없음(ps 결과 sshd/bash/ps만), 공식 ORFS/nangate45 경로 존재. /home 가용 29T. `ssh_preflight_after_vpn.log`, `server_environment.log`에 보존. Icarus 13.0 devel, OpenROAD v2.0-24135-gb57dad1, Yosys 0.57, KLayout 0.30.4, GNU Make 3.82 실제 확인.
- 다음: 기존 디렉터리 부재 확인 후 개인 `~/adder_demo` 신규 생성, 동결 Phase 1 RTL/TB 및 Q-01 설정 복사/원본 동일성 검증, 서버 G2 재실행. 성공 시 G1-P1 완료 후 첫 flow 시작.

### 01:21–01:22 — P-20261207-01 (Implementer / G1-P1 PASS)

- `/home/DM26_060/adder_demo`가 존재하지 않음을 확인한 후 `umask 077; mkdir`로 새 개인 디렉터리(mode700)만 생성, 신규 하위 rtl/tb/orfs/sim/scripts/evidence. 원본 13개와 기존 원격 파일 변경 없음. SCP transfer 성공. `server_setup.log`, `expected_clk_2p0.sha256`, `expected_clk_1p0.sha256`으로 active RTL/TB/config/SDC SHA-256 4/4 서버 일치 검증. 1ns SDC는 비활성 scripts 사본으로만 전송.
- 공식 서버 `/opt/oss-cad-suite/bin` Icarus 13.0에서 `server_functional.sh`로 frozen Phase 1 소스의 RTL syntax/compile/vvp 각각 exit0 및 tee exit0, 지정 두 PASS/ALL TESTS PASSED, FAIL 없음. 실제 서버 VCD t1/15/25/35/45ns 기준 모두 일치(46ns 종료). `server_functional/` 실제 raw log, VCD, 입력 사본 및 remote manifest 15/15 PC SHA-256 일치. `server_functional_ssh.log` 전송/실행 결과 보존.
- 서버 /home 29T 가용, PC C: 41863901184 bytes 가용. 공식 OpenROAD/Makefile/platform 및 KLayout CLI 확인, 자기 ORFS 작업 없음. 별도 adder4.zip 원본은 아직 미확보이나 사용자 배포된 config/SDC의 hash 및 L pp.61–65 값 동일; 임의 설정 변경 없음.
- **G1-P1 PASS**, 서버 G2도 PASS. 다음: 실제 `clk_2p0` run(1.0ns 미실행). 독립 스냅샷, 이전 자기 job 검사 및 make 실제 exit를 활용하는 `server_flow.sh` 준비. 실행 전 상태 저장.

### 01:23 — P-20261207-01 / clk_2p0 start

- 최초 PC 실행 wrapper의 PowerShell 문자열 `$v:` 파싱 오류 발생(SSH 호출 전 종료, remote run 미시작). 문자열 포맷 수정 후 재시도.
- 01:23:30 KST `bash ~/adder_demo/scripts/server_flow.sh clk_2p0` 시작. 실제 source/config/SDC 해시 확인 및 자기 ORFS job 검사 뒤 공식 명령 시작; OpenROAD 실행/2_1 floorplan 단계 로그 확인. 증거: PC `clk_2p0_ssh.log`, remote `/home/DM26_060/adder_demo/evidence/clk_2p0/flow.log`. RUNNING. clk_1p0 미실행.

### 01:24 — P-20261207-01 / clk_2p0 완료

- 실제 full flow synthesis→floorplan→placement→CTS→route→fill→final report 완료, make exit=0, tee exit=0, SSH script/SCP exit0. PC `clk_2p0/` evidence manifest 55/55 SHA-256 일치. native GDS 180290 bytes, 6_finish.rpt 16548 bytes; 서버 원본 위치/hash `native_source_hashes.log`. `own_jobs_after.log`에는 sshd/bash/ps/tee만 관측.
- 6_report.json 실측 global final `finish__timing__setup__ws=1.60313` ns, `finish__timing__hold__ws=0.000945473` ns; setup/hold violation count 각각 0. 6_finish.rpt max path y[3]$_DFF_PN0_→y[3] (1.60ns MET), min path a[0]→a_reg[0]$_DFF_PN0_ (0.00ns MET, JSON 정밀값 양수). **Timing PASS**. 단순 `WNS=0`으로 판정하지 않음.
- 다음: clk_1p0 (active SDC 1.0ns 사본 적용 전/후 frozen hash 및 diff 확인). 첫 run 디렉터리·보고서 보존.

### 01:25–01:26 — P-20261207-01 / clk_1p0 순차 실행 및 완료

- 01:25:27 KST 서버 `server_flow.sh clk_1p0` 시작. 첫 make exit0/natives 및 자기 job 종료 확인, 서버 `sdc_period.diff`에서 2.0→1.0 한 줄 확인, 실제 input manifest 4/4. 같은 command/NUM_CORES/nice/ORFS/PDK 유지. 종료 및 실제 GDS/리포트 존재, make=0/tee=0/SSH=0, SCP=0. PC `clk_1p0/` remote evidence 56/56 SHA-256 일치. native GDS 180290 bytes, 6_finish.rpt 16548 bytes, 원본 GDS/rpt hash vs PC 사본 일치. 자기 job 종료 로그 확인.
- 실제 `6_report.json` global final setup = 0.603133 ns, hold = 0.000945473 ns, setup/hold violation count 각각 0. `6_finish.rpt` global path max y[3]$_DFF_PN0_→y[3] (0.60ns MET), min a[0]→a_reg[0]$_DFF_PN0_ (0.00ns MET, 실제 JSON margin 양수). **Timing PASS**.
- 양쪽 actual frozen `inputs/`의 RTL/TB/config byte hash 일치, SDC byte-level period 유일 차이(원본 2.0 사본 보존). 두 run 같은 tool/PDK 조건 및 별도 FLOW_VARIANT, 중복 실행 없음. 다음: PC에서 실제 GDS 읽기/화면과 보고서의 global setup/hold 증거 이미지·비교표 생성; G3 최종 판정 전.

### 01:27–01:31 — P-20261207-01 (Verifier / Recorder, Phase 2 완료)

- 실제 두 run 결과 최종 대조:

| variant | Clock(ns) | 목표 주파수(MHz) | make exit | Global setup worst signed slack(ns) | Global hold worst signed slack(ns) | Setup/Hold violations | Timing |
|---|---:|---:|---:|---:|---:|---:|---|
| clk_2p0 | 2.0 | 500 | 0 | +1.60313 | +0.000945473 | 0/0 | PASS |
| clk_1p0 | 1.0 | 1000 | 0 | +0.603133 | +0.000945473 | 0/0 | PASS |

- 실측 setup margin 약 1.0ns 감소, hold margin 동일(정밀 JSON 양수, 보고서 rounded 0.00). Global setup path는 두 run 모두 FF→출력 y[3], hold는 a[0]→입력 FF. 두 target에서 timing 통과를 입증하며 이 둘로 측정 fmax를 주장하지 않음. 2.0ns start/end 01:23:30→01:24:21 KST, 1.0ns start/end 01:25:27→01:26:19 KST(PC SSH 로그), 중첩 없음. 원격 clock timestamp와 PC 시간 차이가 있어 KST 이력은 PC 기록 기준.
- 두 native GDS 및 6_finish.rpt의 서버 원본은 second run 이후에도 각각 이전 hash와 일치(`server_final_check.log`, 4/4). 최종 자기 process 조회에서 sshd/bash/ps만 확인, ORFS job 없음. 서버 active SDC 작업본만 1.0ns이며 원본 PC 2.0ns와 두 frozen SDC는 별도 보존.
- PC `adder4/evidence/physical/P-20261207-01/`: 실제 `server_functional/`(15 files), `clk_2p0/`(55), `clk_1p0/`(56)의 서버 manifest 총 126/126 항목 hash 대조 성공. 각 폴더 native GDS/report/JSON/flow.log/make_exit/inputs/stage logs/synth netlist 원본. 실제 `comparison.csv`(=`comparison_measured.csv`), 사전 NOT RUN 표는 `comparison_preflight.csv`로 별도 보존.
- 실제 GDS를 KLayout Python 0.30.4-1로 PC에 열고 top=adder4, die bbox 0..100µm × 0..100µm(두 파일) 및 실물 DFFR/층 구조 확인. 0.30.4 wheel 없음으로 0.30.4.post1 wheel을 TEMP에 다운로드/추출(시스템 설치 없음, 시각화만 사용; server flow 설정/툴 변경 없음), SHA-256은 `report_evidence/render_environment.txt`. `gds_layout_check.csv`에 실제 GDS hash/geometry와 detail crop 좌표. 두 전체 image 및 두 detail image는 실제 native GDS의 KLayout headless export(텍스트 표시만 off), raw PNG와 label version 별도 저장.
- D-01 보고서 증빙 매핑(`report_evidence/`, 모두 실제 원본에서 생성 및 직접 시각 검토):

| D-01 증빙 항목 | 파일 / 상태 |
|---|---|
| 1.1 | `adder4_sim_pass.png` (서버 actual simulation.log 텍스트 렌더), PASS |
| 1.2–1.3 | `adder4_2p0ns_setup.png`, `adder4_2p0ns_hold.png` (원본 global path report 및 정밀 metrics), PASS |
| 1.4–1.5 | `adder4_1p0ns_setup.png`, `adder4_1p0ns_hold.png`, PASS |
| 1.6 | `comparison_table.png`, 측정 `comparison.csv`, PASS |
| 1.7 | `adder4_2p0ns_layout.png`, `adder4_1p0ns_layout.png` (native GDS), PASS |
| 실습 cell-detail | 양쪽 `adder4_[2p0ns/1p0ns]_cell_detail.png`, PASS |

- `render_physical_evidence.py`, `render_server_summary.py` 생성. PNG 10개 보고용 가독성 직접 확인 및 PIL decode 검증, 파생 evidence manifest 16/16 hash/size 일치. 실제 raw path reporter rounding vs 정확 JSON값 모두 표기하여 0.00 hold 오판 방지. 원본 report/metrics/레이아웃은 임의 편집하지 않음. Phase 1 manifest 24/24 및 기존 프로젝트 원본 13/13 hash 무변경. 독립 Verifier도 server G2, actual timing/순차성/inputs/native/manifest 검증 PASS.
- **G1-P1/G3 PASS, Phase 2 완료.** Part 1의 보고서용 증빙 및 native GDS 2개 확보. 최종 PDF 및 제출 파일 이름 정리는 Phase 6 범위. Part 2(Phase 3) 구현/실험 미착수·미승인, G1-B/P2 및 G4–G8 NOT RUN. STATUS 갱신 후 대기.

## 2026-12-07 — Phase 3 Step 0 baseline RTL / 구조 검증

### 01:45–01:47 — B-20261207-01 (Planner / 승인)

- 사용자 승인: baseline 32-bit CALC RCA, 41-bit DONE RCA, encoder/datapath/FSM/saturation 구현, 고정 interface 9T/10T 및 연산자 제한 구조 확인, RTL 문법/연결 검증. 전체 Test Suite Phase 4, ORFS 성능 측정 Phase 5, 최적화 이후 별도 승인. 원본 및 Part 1 전체 보존. 이번에는 vvp 실행·TB 구현·unit/full functional test·ORFS 없음.
- 최신 사용자 Phase 지시에 따라 PLAN Phase 3=G1-B 구조범위/G4-I, Phase 4=G4-F 전체 기능, Phase 5=G1-P2/G5, 뒤 Phase 6–8 정리. 기존 G4 전체는 G4-I+G4-F가 모두 PASS일 때만 PASS. 역사적 Phase 번호는 수정하지 않음.
- 공식 L pp.163–180/S pp.46–63, A pp.13–20/52–59,31/70, Q-07~12/16, P2-01~06/C-01~03/06 대조. p.172 block diagram, p.173 encoder 식, p.174 gate RCA, p.175 CALC MUX/XOR, pp.176–177 FSM, pp.178–179 final RCA+saturation, p.180 RTL-only compile. E0 S/q capture 및 R/q_prev 초기화, E1–E8 그룹 순서 유지, E9 Result/out_valid, E10 다음 accept. a_r/b_r는 skeleton capture/reset mirror 보존, 실제 계산은 S/q에서 진행. Q-10 E0 선처리나 CSA/순서 변경 미적용.
- 완료 기준 G4-I: 3개 module 적합 구조/폭 검토 및 Verilog-2005 개별 encoder/adder W32·W41와 top elaboration exit0, warning/연결 오류 없음, actual RTL snapshot/hash. 연산·9T/10T는 구조상 설계 계약이며 실제 검증과 coverage는 Phase 4. 기존 `booth_mac/` 원본 RTL/TB/config/SDC/README는 그대로, `booth_mac/work/step0/`에서만 작업.

### 01:48–01:52 — B-20261207-01 (Implementer / G1-B 구조준비)

- 원본 13/13, Phase1 manifest 24/24, Phase2 원격 evidence 126/126 및 파생 증빙 16/16 로컬 해시 일치. 풀린 starter 7개를 `booth_mac/work/step0/`로 각각 byte-identical 복사(`starter_copy_sha256.csv`). 원본 ZIP은 workspace/Downloads 및 공식 서버에서 발견되지 않아 Q-13 미확인 그대로; 사용자가 제공한 풀린 배포 사본 기준으로만 구현.
- 설계 전 `evidence/phase3/architecture.md`로 block diagram, edge table 및 32/41-bit signed/saturation/직접 RCA 구조 확정. 작업본 `rtl/adder.v`(bitwise generate RCA), `rtl/booth_enc.v`(p.173 식), `rtl/booth_mac_seq.v`(p.175~179 연결/FSM/async reset)만 수정. 작업본 TB/README/config/SDC는 original과 동일, SDC reset false path 아직 미적용.
- `audit_static.py` 실제 exit0, `static_audit.log` source-only 34/34 PASS. independent Verifier: top fixed port declaration exact match, 32/41 RCA·encoder 반영, E0~E10 구조, sign extension/saturation/reset 유지; 실제 +는 FSM/generate만, -는 parameter width만, datapath *·+·- 없음, 새로운 optimization 없음. 실측 기능/latency는 판정하지 않음.
- 공식 서버 read-only preflight: DM26_060/home, 자기 ORFS 없는 ps, `~/booth_mac` 부재 및 starter ZIP 부재, /home 29T, Icarus 13.0 devel 경로 실제 확인. `server_preflight.log`. 신규 개인 `/home/DM26_060/booth_mac` mode700로만 생성, `rtl/tb/orfs/seq` 구조 유지. working 7 files SCP 및 server SHA-256 7/7 일치(`server_setup.log`, `expected_work_inputs.sha256`), Part1 서버 디렉터리 변경 없음. **G1-B 구조 범위 PASS**(ZIP 자체는 Q-13 미확인).
- 다음: `server_rtl_elaborate.sh`로 개별 module + top RTL-only compile, 생성 VVP hierarchy 검토 및 증거 회수. vvp 실행·TB 작성·ORFS 미실행.

### 01:53–01:55 — B-20261207-01 (Verifier / Recorder, Phase 3 완료)

- 실제 서버 Icarus 13.0 devel, cwd `/home/DM26_060/booth_mac`. 아래 4개 RTL-only 명령(Verilog-2005, -Wall) 및 실제 compiler/tee 종료 코드가 각각 0, 로그 전부 빈 진단(오류/경고 없음), SSH/SCP exit0. 명령/버전/원본 log/exit는 `booth_mac/work/step0/evidence/phase3/server_compile/`에 보존.

| RTL-only 검증 | 실제 명령 | 결과 |
|---|---|---|
| Encoder | `iverilog -g2005 -Wall -s booth_enc -tnull rtl/booth_enc.v` | exit0 |
| CALC RCA W32 | `iverilog -g2005 -Wall -s adder -P adder.W=32 -tnull rtl/adder.v` | exit0 |
| DONE RCA W41 | `iverilog -g2005 -Wall -s adder -P adder.W=41 -tnull rtl/adder.v` | exit0 |
| Top integration | `iverilog -g2005 -Wall -s booth_mac_seq -o evidence/phase3/rtl_check.vvp rtl/*.v` | exit0 |

- 생성된 `rtl_check.vvp` 텍스트의 elaborated hierarchy를 **실행하지 않고** 읽어 검사(`audit_elaboration.py`, `elaboration_audit.log` exit0): 정확한 top I/O 이름/폭/방향 및 u_enc 포트, u_calc W32와 g_bit[0..31] 32개, u_final W41와 g_bit[0..40] 41개(총 73 stages). 각 서브모듈 actual port 폭 일치. 이는 simulator elaboration 증빙이며 synthesis/netlist 성능이나 기능 PASS를 의미하지 않는다.
- 서버 evidence manifest 19/19 hash 일치, 원격 compiler source snapshot 3/3 동일. `expected_work_inputs.sha256` 7/7 current working input hash. G4-I frozen RTL SHA-256:
  - `rtl/adder.v` `27347f6eba9870ef660cc7d443f9c2b49bf9de2bf3a46ab08dc9ab8b24e12cdc`
  - `rtl/booth_enc.v` `eaf9cd550dd97b586b98c272727eebf552751dd5da07098ed2a9c2eeb77b72a1`
  - `rtl/booth_mac_seq.v` `ed3fe28a2e7e782b15a200d1b5f62520ef7b3b54eed590b3c6b424da3d04d83e`
- `rtl_changes.diff`로 starter 대비 작업본 변경 3개만 확인, 원본 starter 7/7 및 working `README.md`/TB/config/SDC 4/4 동일. `phase3_manifest.csv` 42개 size/hash(자기 자신 제외). Part1/초기 원본 재대조: 13/13, Phase1 24/24, Phase2 126/126 및 derived 16/16 모두 동일. 실제 서버 Part1 native GDS/report 4/4 Phase2 hash 동일. 최종 `server_final_check.log`에서 Part2 working files 7/7 및 자기 job 없음, Part2 VCD/GDS/6_finish.rpt 생성 없음 확인.
- **G1-B 구조 범위 PASS, G4-I PASS, Phase 3 완료.** 전체 G4는 미완료(G4-F NOT RUN). Q-13 실제 ZIP 자체 확인 보류; 사용자가 제공한 풀린 파일을 기준으로만 구현. Step 0 9T/10T·saturation은 source 구조 확인이며 실제 기능/프로토콜 검증은 아직 아님. Golden/TB 미수정, vvp/전체/단위 simulation이나 ORFS/최적화 없음. Phase 4 별도 승인 대기.

## 2026-12-07 — Phase 4 Step 0 Full Functional Test Suite

### 02:00–02:03 — T-20261207-01 (Planner / 승인)

- 사용자 명시 승인: independent golden, op/operand boundaries, saturation 양·음 및 복귀, 정확한 9T/10T 외부 프로토콜, busy ignore/IDLE·CALC·DONE reset, 수천 random/seed, 전체 suite/timeout, 대표 파형·보고서 증거. 실패 시 기능상 최소 RTL 수정 허용, 성능 최적화와 Phase5 ORFS 금지. 공통 TB로 유지.
- L pp.181–191/S pp.64–74, A p25/64, G4-F T-01~08, P2-01~05/V-01 확인. p.174 encoder/RCA 별도 unit 실제 검증 포함. G4-I 동결부터 시작: 기존 원본 13/13, Part1 24/24+126/126+파생16/16, Phase3 manifest 42/42 모두 일치. 작업 TB skeleton 이전 버전은 `evidence/phase4/pre_phase4_inputs/tb_booth_mac.v`에 hash 보존, Phase3 manifest는 역사 보존.
- 전체 계획 `booth_mac/work/step0/evidence/phase4/suite_plan.md`: 독립 signed32 product→signed41 wide→signed40 clamp(behavioral TB arithmetic만), reference history는 DUT 출력에 의존하지 않음. Negedge drive, posedge+1ns sample(E0–E9 모두), next E10 또는 idle clearance 검사. abort/async sample 별도. Full run no DUMP, representative short run DUMP+WAVE_ONLY, Step0 내부 R 관측은 파형 분석만; 공통 기능 TB는 DUT 내부 계층에 의존하지 않음.
- 완료 기준: 예정 그룹별 requests/completions/aborts/edge/literal/async/latency counts와 실제 일치, unit 28/28, full suite FAIL0/TIMEOUT0, actual E9 completions 및 E10 back-to-back, 대표 VCD actual signals, server logs/exit/manifest PC 회수. Q13 ZIP 미확인 유지; original/config/SDC/Part1 보존.

### 02:03–02:11 — T-20261207-01 (Implementer / Verifier)

- 작업본 `booth_mac/work/step0/tb/tb_booth_mac.v`만 공통 TB로 교체, 기존 skeleton TB는 로컬·원격 `evidence/phase4/pre_phase4_inputs/tb_booth_mac.v`에 동일 SHA-256 `536cb688e8d347a6b99bc43eec6ff4dbcebd3d3a5be190c2c3d55e6dbf0ae1bb`로 보존. Golden은 DUT 내부 구조와 독립적인 signed 32-bit 곱 / signed 41-bit 연산 / 40-bit signed 비교 후 clamp / 독립 expected history. 40-bit Result/out_valid를 각 E0~E9와 다음 edge에서 검사, X/Z FAIL, E9 missing valid TIMEOUT, watchdog 2,000,000 ns. `tb_step0_units.v`는 encoder 8, W32/W41 각각 10개. 독립 TB 정적 검토 후 T-06에서 연속 in_valid=1을 E9→E10까지 유지하는 경우를 추가: T-07은 E10 전 deassert하는 별도 경우. 사전 34,045 assertion 및 31 waveform count는 변화 없음.
- 확정 공통 TB SHA-256 `231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a`. Golden/TB 사용·재검증 절차 및 D-02 증거 인덱스 `booth_mac/work/step0/evidence/phase4/README.md`. 나중 Step에서는 동일 TB/seed 및 assertion 수를 유지; 필요 시 승인 및 버전·parent 재검증. 내부 파형/단위 TB는 구조별 별도.
- G1-B 기능 환경 재확인: SSH로 실제 배정 본인 계정/홈, 작업 폴더 mode700, 기존 working inputs 7/7 및 자기 running job 없음, Icarus Verilog 13.0 (devel) `/opt/oss-cad-suite/bin/{iverilog,vvp}`. `server_preflight.log` exit0. Remote 새 `/home/DM26_060/booth_mac/evidence/phase4` 및 원본 TB 백업. 처음 transfer 뒤 cut 구분자 quoting 오류로 active TB copy 전에 중단; grep hash 검사로 교정 후 백업 cmp, 전송 해시 및 active inputs 9/9 성공(`server_stage.log`). 시뮬레이션 오류나 RTL 문제 아님. 기존 deployment 및 Part 1은 건드리지 않음.
- 서버에서 `bash ~/booth_mac/evidence/phase4/server_run_suite.sh run_01` 한 번으로 unit → full (no DUMP) → wave (-DDUMP, +WAVE_ONLY) 순차 simulation. 각 실제 명령, compiler/simulator stdout/stderr, exit 및 tee exit 모두 0, 3개 compile log 빈 진단(0 byte). runner/SSH/SCP exit0. 증거 `booth_mac/work/step0/evidence/phase4/run_01/` 및 `run_01_ssh.log`, actual snapshot으로 compile. Full simulation 종료 시각 309066 ns(기능 TB period 10 ns), 대표 run 236 ns. 이는 물리 clock/성능 수치가 아니다.

| 실제 run | 측정 대상 | 예정/실행 | PASS | FAIL | TIMEOUT |
|---|---|---:|---:|---:|---:|
| unit_sim.log | Booth encoder 8 + W32 RCA 10 + W41 RCA 10 | 28/28 | 28 | 0 | 0 |
| full_sim.log | T-01~08 독립 golden + protocol assertions | 34045/34045 | 34045 | 0 | 0 |
| wave_sim.log | 대표 강의자료 MUL + E10 MAC | 31/31 | 31 | 0 | 0 |

| Test | 요청/정상 완료(실제/계획 모두 일치) | 핵심 실제 결과 | Gate |
|---|---:|---|---|
| T-01 | 10/10 | MUL/MAC/MSUB/CLR 및 signed chain; 81,12,42,38,0,-35,-29,-49,-43,0 | PASS |
| T-02 | 31/31 | MIN/MAX/-1/0/1 Cartesian MUL 25개 + signed 연산 6개, -32768×-32768=1073741824, -32768×32767=-1073709056 | PASS |
| T-03 | 514/514 | 511th MAC=548682072064, 512th clamp=549755813887, MSUB(1,1)=549755813886 | PASS |
| T-04 | 515/515 | 512th MSUB exact=-549755813888, 513th clamp=-549755813888, MAC(1,1)=-549755813887 | PASS |
| T-05 | 2000/2000 | seed 0x13579BDF → 0xC1CA7CEF, MUL475 MAC520 MSUB540 CLR465; sign00=496 sign01=486 sign10=517 sign11=501, zero=0(별도 T-02로 zero 검증) | PASS |
| T-06 | 5/5 | 4개의 정확한 100ns acceptance interval; E1..E9 poison 중 in_valid 유지 후 E10 새 요청 정상 수락. 모든 op 90ns | PASS |
| T-07 | 2/2 | E1..E9 busy poison 시 Result 63→43의 기대값 및 12 idle edges에서 추가 pulse 없음, E10 valid deassert | PASS |
| T-08 | 8/6 (+ abort 2) | IDLE/CALC/DONE 모두 clock edge 전 async Result/out_valid=0, CALC E3/DONE E8 이후 abort; 각 reset release 뒤 12 idle samples, 정상 MUL(2,3)=6 재수락 | PASS |

- 실제 3085 요청/3083 정상 완료/3083 관측 E9/3083 정상 PASS/2 의도적 abort. Edge samples 30907 + async4 + literal39 + latency3083 + extra3 + group8 + final1 = 34045; 실제 assertion 계획과 일치. Back-to-back 3076회, busy poison 18회(2×9). 모든 actual/expected 및 개별 그룹 count, seed, T-06 protocol timestamp, saturation/resets는 raw full log에 보존. 단위 28 checks all PASS, 추정이나 사후 조작 없음.
- 실제 VCD parsing 및 독립 218/218 edge/signal check PASS. `verify_waveform.py`에서 raw VCD의 timescale/definitions/events와 settled post-edge를 파싱(초기 $comment 레코드 처리 누락을 보정한 후 실행, 시뮬레이션 재실행 또는 raw 변경 없음). VCD SHA256 `0b1204518880779c6079f580365640731262eb9624000e7f4ca60758712e757c`; E0=25 ns, E1~E8 35~105 ns에 8 CALC, E9=115 ns Result81/out_valid1, E10=125 ns 새로운 MAC(2,5) 수락·Result81/out_valid0, E19=215 ns Result91/out_valid1, E20=225 ns valid0/Result91. R(E0~E9)=0,-3,-15,81,81,81,81,81,81,81. `derived/waveform_check.txt`, `waveform_edges.csv`, `waveform_checks.csv`, 실제 VCD 기반 `protocol_waveform.png`, `lecture_3x27_waveform.png` 육안 가독성 확인. 외부 검사와 내부 Step0 설명 증거 분리.

### 02:13 — T-20261207-01 (Verifier / Recorder, Phase 4 완료)

- 독립적인 actual raw-log audit [`derived/suite_audit.log`]에서 전체 8 group·39 literal count, 모든 28 unit vector 연산을 별도 계산하여 검증, saturation/regression, seed 및 opcode/sign 분포, 실제 E0/E9/E10 protocol 및 reset 기록, full/wave counts와 exit 모두 일치. 실제 원문 로그 발췌를 보고서용 `derived/full_suite_summary.png`, `unit_component_summary.png`, `protocol_reset_summary.png`로 가독성 있게 렌더링. 두 waveform PNG 포함 5 PNG 직접 시각 검토 완료. 원시 로그는 변경하지 않음.
- 보존 최종 audit(`preservation_audit.log`): 초기 원본 13/13, Phase1 manifest 24/24, Phase2 raw manifest 126/126 및 derived16/16, Phase3 historical 41/41 동일 + 이전 TB 백업1/1으로 42/42 복구 가능. Phase4 source check9/9, 실제 실행 archive manifest local/remote 모두 36/36, actual run snapshot RTL과 Phase3 frozen RTL 3/3 byte-identical. 원격 Part1 native GDS/report4/4 동일. 서버 자기 process는 SSH/bash/ps만, Part2 GDS/6_finish.rpt 없음. Phase4 최종 manifest (활성 작업 입력7개 + Phase4 evidence, 자기 자신 제외) `booth_mac/work/step0/evidence/phase4/phase4_manifest.csv` 65/65 hash/size 재대조, manifest SHA256 `d262892aacc4852711fc1d824ced61b4b5f23280c91f2b7fc0f6f31786fa9001`. Evidence index 및 common TB 고정/후속 Step 검증 지침 `phase4/README.md` 참조.
- D-02 7.1 Step0 datapath/FSM/edge table은 `phase3/architecture.md`, Golden 및 signed clamp 근거는 공통 TB/evidence README에 준비; 최종 보고서 작성 시 diagram으로 정리. 7.2 raw unit/full logs, 실제 full suite PASS 캡처 및 seed/coverage 확보; 7.3 실제 3×27 R update와 E0~E20 protocol waveform, raw VCD·검사 CSV/로그 확보. 7.4~7.7 물리·성능·개선 증거는 별도 승인 전 NOT RUN.
- **G1-B 기능 범위 PASS, G4-F PASS 및 전체 G4 PASS, Phase 4 완료.** 기능 결함 미발견으로 RTL 수정 없음, 32-bit/41-bit RCA 유지. Q-13 원본 ZIP 미확인은 그대로, Q-12/Q-17 미해결 유지. SDC/config 수정 없음. G1-P2/G5~G8 NOT RUN; Tmin/fmax/area/critical path/improvement 미측정. ORFS, synthesis, P&R, 최적화 전혀 실행하지 않음. STATUS 갱신. Phase 5 별도 승인 대기.

## 2026-12-07 — Phase 5 Step 0 RTL-to-GDS 및 baseline

### 21:13 — B-20261207-02 (Planner / 승인)

- 사용자 Phase5 명시 승인: ORFS/QNA 및 Q13 점검, Step0 동일 RTL/TB 물리 실행·Tmin 경계·setup/hold·fmax/area/critical paths, 증빙/기록. 최적화와 Phase6 금지. G4 Phase4 manifest 65/65 로컬 현행 hash 재대조, remote 기존 입력 9/9 및 FULL SUITE PASS 확인. 
- G5 종료 조건: 최초 2.00 ns, ~15% coarse 후 0.05 ns 탐색. 최소 full flow final global setup/hold PASS, 바로 하위 0.05 ns actual Timing FAIL, 각 count 0 및 signed slack >=0인 PASS 증빙. actual area, path start/end/data arrival/required/logic/wire 및 두 loop/near-critical 증거, native GDS/report/metrics/netlist/snapshot. T=1000/Tmin MHz, latency=9T, interval=10T. Flow 오류/CHECK는 정상 timing fail로 대체 금지.
- Q02/Q04: 실제 config 54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98, distributed SDC ed11815f2784fc3fef4ad4eeae64eed6a6dae9d892da711e0a79a5e64b64d070. Skeleton config ABC_AREA=1, ADDER_MAP_FILE empty, core util40, density addon0.20, TNS_END_PERCENT100 유지, orfs/seq 유지. Q03 reset false path는 분리된 run work SDC에 정확히 한 번 마지막 줄로 추가, 기간만 변경. 기존 작업본/원본/Phase4 evidence 변경 없음.
- Q13 local read-only: workspace 압축 파일 0개, Downloads 재귀 2490 files/56 archive 후보 중 booth/adder4/project3 filename hit 0, starter seven original 7/7 Phase3 hash 동일. 서버 개인 홈 maxdepth4 관련 ZIP 파일명 후보 0. 실제 ZIP 확인되지 않아 Q-13 유지; 사용자 제공 압축해제본 및 그 출처 제한을 기록하고 G1-P2 별도 진행.
- 공식 서버 preflight `evidence/phase5/server_preflight.log` exit0: 본인 계정 및 mode700, own ps ssh/bash/ps, 이전 orfs/seq output directory 없음, storage /home 29T free. OpenROAD v2.0-24135-gb57dad1, Yosys0.57, KLayout0.30.4, Make3.82, actual env.sh/Makefile/platform nangate45. 최초 read-only preflight는 PowerShell SSH quoting으로 grep "FULL SUITE PASS" argument 분리되어 code2; `server_preflight_attempt1.log` 보존, regex 인용 없는 재확인 성공. 공유 환경 수정 없음. 동일 own ORFS 하나씩 nice -n19 NUM_CORES=2, 고유 variant, 전체 log/실패 결과 포함 seal 및 PC 회수.
- 물리 전용 `~/booth_mac/phase5_work/{rtl,tb,orfs/seq}`를 기존 Step0에서 byte-identical 복사 후 SDC만 허용 변경. 실행/실험 증거 `~/booth_mac/evidence/phase5/<variant>`, PC `booth_mac/work/step0/evidence/phase5/`. Phase4 historical manifest와 active functional source 유지. Q-06 Python override는 실제 PyYAML 오류 확인 시에만 적용 및 기록.

- G1-P2 PASS(scope): PC C: 42,718,150,656 bytes free(DriveInfo), server 29T free. 기존 Step0 remote와 로컬 활성 파일 보존, 분리 work/source 5/5 hash 일치 및 exactly one Q03 line diff (reference/). Setup exit0, runner Bash syntax/hash 검증. 최초 s0_01_p2p00 2.00ns 승인 범위의 actual flow 시작. `server_setup.log`, `s0_01_p2p00.ssh.log`. 실행 중에는 두 번째 ORFS 미실행.

### 21:16 — B-20261207-02 (Verifier / Recorder: s0_01_p2p00)

- Clock 2.0 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.360527 ns / count=0 / TNS=0 ns; hold worst 0.109862 ns / count=0 / TNS=0 ns. Design area 2029.0 µm² (native report).
- Setup start: op_r[0]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[17]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 85/85 hashes. Server 2026-12-07T21:16:11+0900 to 2026-12-07T21:18:03+0900, actual local archived evidence phase5/s0_01_p2p00/, s0_01_p2p00.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 2.00 ns PASS. 15% reduction to 1.70 ns next.

### 21:19 — B-20261207-02 (Verifier / Recorder: s0_02_p1p70)

- Clock 1.7 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.12608 ns / count=0 / TNS=0 ns; hold worst 0.11001 ns / count=0 / TNS=0 ns. Design area 2034.0 µm² (native report).
- Setup start: op_r[0]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[20]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 85/85 hashes. Server 2026-12-07T21:19:13+0900 to 2026-12-07T21:21:21+0900, actual local archived evidence phase5/s0_02_p1p70/, s0_02_p1p70.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 1.70 ns PASS. Next coarse 1.45 ns (14.7% reduction, 0.05 ns grid).

### 21:22 — B-20261207-02 (Verifier / Recorder: s0_03_p1p45)

- Clock 1.45 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.00155953 ns / count=0 / TNS=0 ns; hold worst 0.111559 ns / count=0 / TNS=0 ns. Design area 2207.0 µm² (native report).
- Setup start: op_r[0]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[9]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 85/85 hashes. Server 2026-12-07T21:21:47+0900 to 2026-12-07T21:24:19+0900, actual local archived evidence phase5/s0_03_p1p45/, s0_03_p1p45.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 1.45 ns PASS with only +0.00155953 ns exact setup headroom; coarse sweep moves to 0.05 ns adjacent probe 1.40 ns.

### 21:25 — B-20261207-02 (Verifier / Recorder: s0_04_p1p40)

- Clock 1.4 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **FAIL**. Setup worst -0.0231956 ns / count=39 / TNS=-0.717423 ns; hold worst 0.11004 ns / count=0 / TNS=0 ns. Design area 2254.0 µm² (native report).
- Setup start: op_r[0]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[13]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 85/85 hashes. Server 2026-12-07T21:24:50+0900 to 2026-12-07T21:27:07+0900, actual local archived evidence phase5/s0_04_p1p40/, s0_04_p1p40.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 1.40 ns completed flow but actual Setup FAIL, 39 violations, adjacent below 1.45 PASS. Tmin grid boundary = 1.45 ns; select s0_03_p1p45 for post-route path analysis and freeze.

### 21:28 — B-20261207-02 (Verifier / 기준 선정 및 실제 경로 분석)

- 실제 4개 trial 전부 make/tee/runner/SSH/SCP exit0, native GDS, final reports/JSON 존재. 각 85/85 hash, 4×85=340/340; `sweep_audit.log`에서 exact input5/5 each, native GDS/report/JSON/log4/4 each, Q03 동일 기준 및 period-only SDC, actual final global setup/hold WS/count/TNS 재파싱 일치. 설정 env/tool 동일, Q06 PYTHON_EXE override 필요 없었음. 2.00→1.70→1.45 coarse, 1.45의 매우 작은 setup margin으로 바로 1.40 인접 0.05ns 시험. 1.40 flow 완료하였지만 setup -0.0231956ns, 39 violations, TNS -0.717423ns 실제 FAIL. 숨기거나 GDS 생성만으로 PASS 선언하지 않음.
- **Selected Step0 baseline s0_03_p1p45 = Tmin 1.45 ns (0.05ns 해상도 실제 측정 범위)**; 바로 작은 1.40 ns FAIL 확인. fmax = 1000/1.45 = 689.655172413793 MHz, 9T latency=13.05 ns, 10T acceptance=14.50 ns. Native final Design area 2207 µm² (fill/tap-inclusive instance/die area가 아님), exact final setup +0.00155953 ns/hold +0.111559 ns, violation 0/0, TNS0/0. Native report 0.00(MET) 표기는 반올림이며 JSON precise WS로 판정. `summary.csv`, `sweep_summary_report.csv`, `improvement_log.csv` Step0 기준 row. Step1~ 미승인, 인정 개선 0.
- `synth_audit_2p00.log/.md`, `synth_audit_baseline.log`: actual Yosys design 정확히 rtl 3개, ABC area script, 32/41 direct RCA frozen. Selected netlist 1195 mapped primitive instances / 38 types / 129 DFFR_X1, final 2926 instances incl fillers / 46 types, register stems R32, Result40, S32, op_r2, q16, q_prev1, multiplier module/type/operator 없음. 실제 RTL source와 합성+final netlist 모두 검토(단순 mapper 추정 아님). 2.00ns critical op_r[0]→Result[17], 1.45ns 실제 selected endpoint Result[9]로 달라짐.
- Selected 실제 supplemental STA: `s0_03_p1p45_sta_01/`, native archived final ODB/SDC/SPEF + Nangate45 liberty, propagated core_clock, same OpenROAD 2 threads, 읽기 전용 `nice -n 19 openroad -threads 2 -exit critical_paths.tcl`; exit/tee=0, raw manifest9/9. Global setup op_r[0]/Q→Result[9]/D, arrival1.520713, required1.522272, slack+0.001560(ns, 6 decimals) = precise JSON +0.00155953 rounded. Global hold cnt[2]→cnt[2] arrival0.222906 required0.111348 slack +0.111559ns 동일. Actual CK→Q 0.112729, launch clock 0.104169, comb cell arcs 1.257347ns (82 arcs, 72 NAND2), interconnect receiver-input arcs 0.046474ns (83 arcs). Source-Q→capture-D delay 중 comb 비율 96.44%; 반올림 residual -0.000006ns. Actual mapped decode→serial final 41-bit RCA carry-related chain→saturation/Result mux. 
- Near-critical actual STA: global top5 모두 op_r[0]→Result[9,11,0,10,20], slack 0.001560/0.003270/0.003857/0.004371/0.004971ns. CALC PP q[1]→R[31] +0.022632ns (arrival1.492699, required1.515331, logic1.267010/wire0.008893ns); S[1]→R[31] +0.065859, R[1] feedback→R[31] +0.175499. DONE R[2]→Result[20] +0.032790; Result[0] feedback→Result[20] +0.076652. 두 32/41-bit 누산 loop 중 현재 DONE decode/final carry/saturation가 가장 긴 경로지만 CALC도 가까운 병목(슬랙 차 약 21.072ps). 측정 기반 비교이며 최적화 미적용. `critical_path_analysis.md`, `critical_path_paths.csv`, parse script, native STA log, exact mapped instance/pin cross-check.
- Hold: 4개 final 모두 count0, WS 양수. `hold_stage_audit.log`에서 실제 보고되는 stage WS 및 count만 읽었으며 negative/positive count 관측 없음, CTS/GRT 명시 No hold violations found. Missing metric은 NOT_REPORTED, tool generic repair buffer를 hold fix라고 허위 표시하지 않음.
- 보고서 D-02 7.4~7.5 모든 기간 실제 global setup/hold PNG 및 raw native evidence, 7.6 sweep table PNG, native Design area+adjacent FAIL 및 9T/10T, 7.7 baseline row+actual critical path. Selected GDS actual KLayout render `derived/gds/s0_03_p1p45_gds_layout.png`, top booth_mac_seq, hierarchy bbox 72.585×72.585µm, native GDS hash 2660b51eba76377920d4bdcbb767a76b9b290d67696e648d8baba9a937b9460c (design area와 구분), before/after hash 동일. D-02 7.1–7.3 Phase3/4 증거 연결, D-03 4–6 Step0 native inputs/common TB/GDS 확보. Final optimized layout/제출은 별도 승인 대기.
- `preservation_audit.log`, `server_final_check.log`: 초기 13/13, Phase1 24/24, Phase2 126/126+16/16, Phase3 역사 42/42, Phase4 그대로 65/65, Phase5 raw 340/340 + supplemental9/9. Remote original G4 inputs9/9, isolated frozen5/5, 모든 raw manifest 및 native 16/16, historical native Part1 4/4, 자기 작업 종료 확인. 분리된 물리 work active SDC만 selected PASS 1.45ns로 복구 후 SHA256 ce58f8d752de63a26f983e3e72a4b720e0e0f14174de5e61e25af0c9e6ade363. PC 및 원격 Phase4 functional working SDC까지 그대로 보존. 해당 selected snapshot 이외 기존 실패/성공 raw archive 수정 없음.

### 21:29 — B-20261207-02 (Recorder / Phase 5 완료)

- 보고서용 실제 경로 비교 PNG `derived/baseline/critical_path_comparison.png`(실제 CSV 43 paths/11 groups에서 선택), 개별 trial timing/area 및 selected sweep/GDS PNG 등 44/44 PIL decode PASS, 주요 이미지 육안 가독성 검토. 원본 capture/metric과 연결된 파생 자료만 생성. 최종 `phase5_manifest.csv` (활성 Step0 입력7개+Phase5 evidence, 자기 제외) **453/453** size/hash 재검증, SHA256 `5051896cec9e19c22e223aa5ed36299b46615190836610596bbc4ddf42d4560c`, PC evidence 약 42.89MiB. 원본 Step0 65/65 G4 manifest 그대로 유지. 
- [Phase5 README](../booth_mac/work/step0/evidence/phase5/README.md) 및 `improvement_log.csv`에 selected PASS 기준과 다음 세션 재현 경로/해시/D-02 7.1–7.7 mapping. **G1-P2 PASS, G5 PASS, Phase 5 완료.** Q-13 미확인 유지 및 QNA Phase5 재확인 기록, Q-12/Q-17 미해결. 물리 baseline 동결 완료. RTL 성능 최적화/추가 run/Phase6/제출/Git push는 수행하지 않음. STATUS 갱신. 사용자 Phase6 별도 승인 대기.

## 2026-12-07 — Phase 6 Attempt S1-20261207-01 (공통 4-bit Block CLA)

### 21:39 — Planner / Step1 승인

- 사용자 Step1 승인: 공통 parameterized `adder.v` 내부 bit-level RCA를 4-bit block carry-lookahead 및 **block 간 serial group carry**로 변경. 최대 4-bit 각 block 내부 expanded C/P/G, W=32/41 및 W mod4 = 0/1/2/3 tail·cout 확인. 공통 W default40/포트 유지, 모든 adder self-designed bit logic, Verilog-2005. 다른 구조(prefix, PP/encoder, FSM, saturation, reset, protocol) 변경 없음. Step2 미승인.
- Step0 parent s0_03_p1p45: 실제 1.45 ns / 689.655172413793 MHz / area2207, setup+0.00155953/hold+0.111559 ns, 1.40 Timing FAIL. G6 5% 목표 <=1.35ns(0.05 grid)이나 **실제 최저 PASS 및 바로 하위 FAIL까지 탐색**. 결과가 목표 미달 시도도 보존, 미인정이며 Step0 parent 유지. 현재 critical DONE op_r[0]→Result[9] 1.257347ns logic/0.046474 wire, near-critical CALC q[1]→R[31] +.022632ns. 두 경로의 21.072ps 차이로 공통 adder 단일 구조 변경 근거. 실제 효과는 미측정.
- 시작 전 Step0 phase5_manifest 453/453 hash/size 재대조, selected actual inputs/rtl,tb,orfs/seq 별도 Step1 복사 6/6 exact. `booth_mac/work/step1/evidence/phase6/parent_inputs.sha256`. 원본/Step0/기존 evidence 보존. Remote step1_work/evidence/phase6_step1 분리, selected Step0 1.45ns Q03 config/SDC copy. Q13/Q12/Q17 유지.
- G4: static C01-03, RTL-only syntax/elaboration, 기존 unit 28/28 + 새 dedicated W/tail/exhaustive/random/cout bitwise golden, 동일 frozen common TB 34045/34045, waveform31/31 및 actual external waveform. FAIL 시 검증 원인 기록, 승인 범위의 기능수정만 허용; G4 FAIL 상태 ORFS 금지.
- G5/G6: 동일 config/SDC/환경/공용 서버 단독 실행, first 1.45ns (parent 동일 period) 이후 약15% coarse 및 0.05ns adjacent tested boundary. 실제 full flow make/tee, global exact setup/hold WS, counts, area, all trial hashes. Selected final ODB/SDC/SPEF read-only additional STA, both-loop path/near paths, comparison/step result row/report evidence. No Step2.

### 21:42 — Implementer/Verifier (Step1 G4 PASS)

- 실제 수정 adder.v 95a1ef49aa92716cf5172b91785fe7cdc93459a1a1ee11094e26be438d11ec85; only adder diff `step1/evidence/phase6/adder_change.diff`, parent unchanged 5/5 non-adder incl TB/config/SDC. P/G direct expansion BW=1..4, group serial carry, W32=8 full, W41=10 full+1-bit tail. `static_audit.log`. Source confirmed no other optimization, Q11 compile-time constant 4*k only.
- Server preflight and stage actual exit0, Stage Step1 personal dir mode700, expected candidate inputs5/5 and functional source5/5 hash; official Icarus13.0/OpenROAD v2.0-24135/Yosys0.57/KLayout0.30.4 same as parent. Own ps no prior job, server Step0 actual baseline raw archive85/85 and Phase4 9/9 verified; immutable copy.
- Actual RTL-only W32/W41/top elaboration exit0. Original unit 28/28, CLA separate 19-width test **50724/50724** (W1..7 exhaust 43688, 12 widths directed+boundary+random 7036; W32 594, W41 612; all remainders 0/1/2/3 covered, base seed c1a047a5 xor W, exact cout/s and X/Z check), common full 34045/34045 and actual output log SHA exactly equal to Step0, 3085 req/3083 complete/2 abort, wave31/31, actual VCD218/218. All FAIL/21:42OUT=0, all 11 compile/elaboration/sim and tee exit0, runner/SSH/SCP exit0. Actual functional raw manifest55/55. `functional/` original logs, exact snapshot; `functional.ssh.log`; `derived/waveform` actual 3×27 R sequence and E0=25/E9=115/E10=125/E19=215 ns, 81/91.
- **Step1 G4-I/G4-F PASS.** Only now authorized physical sweep start: 1.45ns same period as parent first; actual result determines next. No Step2.

### 21:45 — S1-20261207-01 (Verifier / Recorder: s1_01_p1p45)

- Clock 1.45 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.507517 ns / count=0 / TNS=0 ns; hold worst 0.110767 ns / count=0 / TNS=0 ns. Design area 2095.0 µm² (native report).
- Setup start: op_r[1]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[14]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T21:45:09+0900 to 2026-12-07T21:47:08+0900, actual local archived evidence step1/evidence/phase6/s1_01_p1p45/, s1_01_p1p45.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 1.45 ns same-period Step1 PASS, +0.507517 ns setup margin; next coarse 1.25 ns (13.8% reduction), seek actual minimum, do not stop at goal.

### 21:47 — S1-20261207-01 (Verifier / Recorder: s1_02_p1p25)

- Clock 1.25 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.306824 ns / count=0 / TNS=0 ns; hold worst 0.11011 ns / count=0 / TNS=0 ns. Design area 2097.0 µm² (native report).
- Setup start: op_r[1]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[21]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T21:47:39+0900 to 2026-12-07T21:49:48+0900, actual local archived evidence step1/evidence/phase6/s1_02_p1p25/, s1_02_p1p25.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 1.25 ns PASS with +0.306824 setup; 5% target already exceeded but continue 1.05 ns coarse (16% lower) toward actual minimum.

### 21:50 — S1-20261207-01 (Verifier / Recorder: s1_03_p1p05)

- Clock 1.05 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.150047 ns / count=0 / TNS=0 ns; hold worst 0.109718 ns / count=0 / TNS=0 ns. Design area 2098.0 µm² (native report).
- Setup start: op_r[1]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[26]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T21:50:14+0900 to 2026-12-07T21:52:09+0900, actual local archived evidence step1/evidence/phase6/s1_03_p1p05/, s1_03_p1p05.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 1.05 ns PASS with +0.150047 setup; next coarse 0.90 ns (14.3% reduction), approach boundary.

### 21:52 — S1-20261207-01 (Verifier / Recorder: s1_04_p0p90)

- Clock 0.9 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.0429712 ns / count=0 / TNS=0 ns; hold worst 0.110301 ns / count=0 / TNS=0 ns. Design area 2105.0 µm² (native report).
- Setup start: op_r[1]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[38]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → cnt[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T21:52:35+0900 to 2026-12-07T21:54:36+0900, actual local archived evidence step1/evidence/phase6/s1_04_p0p90/, s1_04_p0p90.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 0.90 ns PASS with +0.0429712 ns setup headroom; change from coarse to fine 0.05 ns grid, probe 0.85 ns.

### 21:55 — S1-20261207-01 (Verifier / Recorder: s1_05_p0p85)

- Clock 0.85 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.0269598 ns / count=0 / TNS=0 ns; hold worst 0.101732 ns / count=0 / TNS=0 ns. Design area 2123.0 µm² (native report).
- Setup start: op_r[0]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[10]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: B[15] (input port clocked by core_clock) → q[15]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T21:55:04+0900 to 2026-12-07T21:57:24+0900, actual local archived evidence step1/evidence/phase6/s1_05_p0p85/, s1_05_p0p85.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 0.85 ns PASS with +0.0269598 ns setup; continue adjacent 0.80 ns, not yet true boundary.

### 21:58 — S1-20261207-01 (Verifier / Recorder: s1_06_p0p80)

- Clock 0.8 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.0107865 ns / count=0 / TNS=0 ns; hold worst 0.0929134 ns / count=0 / TNS=0 ns. Design area 2140.0 µm² (native report).
- Setup start: q_prev$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → R[29]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: A[1] (input port clocked by core_clock) → S[1]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T21:57:51+0900 to 2026-12-07T21:59:55+0900, actual local archived evidence step1/evidence/phase6/s1_06_p0p80/, s1_06_p0p80.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 0.80 ns PASS with +0.0107865 ns setup; global critical path now CALC q_prev to R[29]. Continue adjacent 0.75 ns until actual fail boundary.

### 22:00 — S1-20261207-01 (Verifier / Recorder: s1_07_p0p75)

- Clock 0.75 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.00884443 ns / count=0 / TNS=0 ns; hold worst 0.0837823 ns / count=0 / TNS=0 ns. Design area 2189.0 µm² (native report).
- Setup start: op_r[0]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[3]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: B[14] (input port clocked by core_clock) → q[14]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T22:00:22+0900 to 2026-12-07T22:02:31+0900, actual local archived evidence step1/evidence/phase6/s1_07_p0p75/, s1_07_p0p75.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 0.75 ns PASS with +0.00884443 ns setup; global path returned DONE op_r[0] to Result[3]. Continue adjacent 0.70 ns for actual boundary.

### 22:04 — S1-20261207-01 (Verifier / Recorder: s1_08_p0p70)

- Clock 0.7 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **FAIL**. Setup worst -0.0364916 ns / count=39 / TNS=-1.26662 ns; hold worst 0.0739952 ns / count=0 / TNS=0 ns. Design area 2475.0 µm² (native report).
- Setup start: op_r[1]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[2]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: B[15] (input port clocked by core_clock) → q[15]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T22:02:57+0900 to 2026-12-07T22:05:56+0900, actual local archived evidence step1/evidence/phase6/s1_08_p0p70/, s1_08_p0p70.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: 0.70 ns full flow complete but real setup FAIL, 39 setup violations, -0.0364916 ns WS; adjacent 0.75 PASS established. Select s1_07_p0p75 as measured 0.05 ns grid boundary for critical path analysis (not early goal stop).

### 22:08 — Verifier / Recorder: S1-20261207-01 Step 1 최종 인정

- 모든 8개 독립 trial make/tee/runner/SSH/SCP exit0. **7 PASS / 1 실제 Setup FAIL**, 전부 final GDS/report/JSON/native ODB/SDC/SPEF/DEF/V 회수. 1.45→1.25→1.05→0.90 coarse →0.85→0.80→0.75→0.70 fine, 1.35 목표 달성 여부만으로 조기 종료하지 않음. `summary.csv`, `sweep_summary_report.csv`, 각 raw/analysis JSON 및 decision 8개. `audit_sweep_step1.py` 실제 PASS: 776/776 raw, source5/5 각 trial, native4/4+5/5, functional55/55 exact bind, parent85/85. Byte-identical actual tool environment logs SHA c135236bb9cdb37d1e461023d6b598ddbae22bca1ed6042d9066c1783ffb204e, config same, SDC normalized parent + period only; Q03 reset exception 1회, no override, same nice19/NUM_CORES2, no own parallel execution.
- 0.70ns complete flow이나 global setup WS -0.0364916ns, 39 setup violations, TNS -1.26662ns; hold +0.0739952ns/0, native area2475. 실패 원본 전부 보존. 0.75ns global setup +0.00884443/hold +0.0837823ns, 0/0 counts, TNS0/0. 따라서 **selected s1_07_p0p75 Tmin=0.75ns** on tested 0.05 grid (adjacent 0.70 FAIL). fmax=1000/0.75=1333.333333333333MHz vs parent689.655172413793, gain=100*(1.45/0.75−1)=**93.333333333333%**, period decrease48.275862%; native Design area2189µm² vs2207 (−18, −0.8155867694%), 9T=6.75 vs13.05ns, 10T=7.50 vs14.50ns. Actual improvement row appended to copied parent row in `step1/evidence/phase6/improvement_log.csv` (Step0 original ledger remains intact); 5% gate fulfilled, recognized1/3.
- 동일 1.45ns 진단(`same_period_1p45_analysis.md`): actual setup WS +.00155953→+.507517, area2207→2095, actual mapped setup arc 82→18 (selected 0.75ns에서는 26), DFFR_X1 129 unchanged. Selected `synth_audit_selected.log` PASS: actual common block CLA source/hash and 2 adder derivations, only 3 RTL sources, gate-level mapped w/o multiplier, 1413 synthesized cell instances / 40 types, 3291 final instances incl fill/tap / 49 types; register stems unchanged. Actual final netlist evidence of shorter grouped carry path, not setup estimate.
- Selected supplemental native ODB/SDC/SPEF+same Liberty read-only STA actual exit/tee0 raw9/9, `critical_path_paths.csv` 43 paths across11 groups (38 register/reg +5 input/reg), official JSON setup WS+0.00884443/hold+.0837823 matches six-decimal raw+0.008844/+0.083782. Global setup **op_r[0]→Result[3]**, arrival0.810262 required0.819106ns, launch clock .103884 C→Q .118967, logic .575012/wire .012400ns (26/27 arcs), parent 1.257347/.046474 82/83. Logic dominated97.89% of post-Q propagation. 12 consecutive NAND2_X4 path arcs total .169765ns, NAND4 + BUF_X8 place257 25 loads .040793ns and .007159ns receiver wire, remaining mapped serial group carry/decode/output/saturation. Top5 all op_r[0]→Result[3,5,7,4,8] slack+.008844/.009134/.009923/.010787/.013026ns. CALC worst q_prev→R[29] slack+.019173ns, logic .585457/wire .003050 (23 arcs; actual 0.80ns global CALC q_prev→R[29]); S[2]→R[29] +.081654, R[0]→R[29] +.110345; DONE R[0]→Result[34] +.048690, Result[2]→Result[34] +.082425. Selected CALC slack gap10.329ps, potential competing path. Do not preselect Step2; mere analysis of remaining shared group-serial/control/PP bottleneck. Global hold B[14]→q[14] input→reg, input delay anchor .150000 ns, actual arrival.197451/required.113668, logic.047326 wire.000124; no invented C→Q. All final hold PASS, reported stage metrics nonnegative; all CTS/GRT explicitly no hold violations found, missing intermediate metrics NOT_REPORTED (`hold_stage_audit.log`).
- D-02 7.1 architecture, 7.2 CLA/full actual raw/derived, 7.3 actual VCD, 7.4–7.5 all trial native/PNGs and hold, 7.6 actual Tmin/fmax/area/adjacent FAIL, 7.7 selected Improvement Log + [critical path comparison](../booth_mac/work/step1/evidence/phase6/derived/selected/critical_path_comparison.png) & [actual performance comparison](../booth_mac/work/step1/evidence/phase6/derived/selected/performance_comparison.png). Actual selected GDS native SHA fab6ad04bc6de188c6c1c5ed47fad0708b8375507beaf518f1b6c7b495fabe98, KLayout actual hierarchy bbox73.95×73.95µm (not design area). 61/61 PNG decode PASS, key images visually checked. Independent audit compare all 12 native trial archives and exact metrics.
- Preservation: initial13/13, Phase1 24/24, Phase2 126/126+16/16, Phase3 historical42/42, Phase4 65/65, Step0 Phase5 **453/453 unchanged**, raw Step1 776/776+STA9/9+functional55/55. Remote Step0 active and archives/native, Part1 native4/4, no own active process; Step1 separate physical SDC restored selected 0.75ns hash 2507d38cd38b0b5e7e5b1d8a9acc4f0aba30b8ca92836e5bbb8c30d309f6e904. PC local functional reference SDC stays parent1.45ns, actual selected snapshot for future parent. Final `step1_manifest.csv` (active6+Step1 evidence, self excluded) **986/986** verified, manifest SHA 75d9e2589a3691e70d0b4dfe6116eab8bd4532ac79dfe77ce50997c1e1792970, Step1 evidence 75.74MiB. [Step1 README](../booth_mac/work/step1/evidence/phase6/README.md).
- **Step1 G4-I/G4-F, physical G5-common, G6 individual PASS; recognized improvement 1/3.** 전체 Phase6 G6 아직 미완료. Step0 및 유효 Step1 동결, Step2 미승인/미실행, Q13/Q12/Q17 미해결, Git push/제출 없음. [STATUS](STATUS.md) 갱신. 사용자 다음 승인 대기.

## 2026-12-07 — Phase 6 Attempt S2-20261207-01 (group-level Brent-Kung)

### 22:18 — Planner / Step2 승인 및 후보 선정

- 사용자 승인: Block CLA block 간 순차 carry를 Parallel Prefix로 개선 검토 후 단일 주요 변경, 원본/Step0/Step1 보존, common full regression 및 실제 Tmin/area/path/hold, 0.05ns 탐색 0.70 이하 목표이나 최저 PASS까지 계속. Step3 미승인.
- Parent selected Step1 s1_07_p0p75 (0.75ns, 1333.333333333333MHz, 2189µm², +.00884443/.0837823 ns). Parent 실제 DONE op_r[0]→Result[3] logic0.575012/wire0.012400ns, 26 arcs, 12 NAND2_X4 connected chain .169765ns; CALC q_prev→R[29] slack+.019173ns (gap 10.329ps), logic .585457/.003050ns 23 arcs. 0.80ns 실제 global CALC. 두 adder의 shared carry 구조 개선 근거. 0.70ns actual target requires static SAME-layout assumption 만료 시 DONE 약41.156ps/CALC30.827ps 추가 단축(예측 아닌 기준).
- 후보 선택: actual N=8/11 groups, KS prefix merges17/29 and max active depth3/4, BK merge11/15 and depth4/5 (derived symbolic counts including up/down active merges, final cin/local logic excluded). BK selected fewer merge nodes/connectivity area/wire risk, actual short path expected (not measured); no KS or other architecture applied. Preserve local group G/P, intra-block c, 1..3 tail, W32/41, same ports/RTL restrictions. Verilog-2005 and Q07~11 comply. Details `step2/evidence/phase6/plan.md`.
- Step0 manifest453/453 + Step1 manifest986/986 verified; selected immediate parent raw input copy6/6 (adder hash95a1..., selected 0.75ns SDC2507..., common TB231c...). Separate `booth_mac/work/step2/` and planned remote `~/booth_mac/step2_work`, evidence `~/booth_mac/evidence/phase6_step2`; originals and previous Step experiment archives unchanged.
- G4 gate: static/RTL-only compile, legacy28, unchanged CLA dedicated 50724/19 widths (partial groups/nonpower N included), full34045, wave31 + independent waveform218. After actual PASS only 1st 0.75ns identical period and actual fine/coarse search. G6 threshold 100*(.75/newT−1)>=5%, <=0.70ns grid. Preserve any failure/no-gain and only recognize actual full PASS with adjacent lower real Timing FAIL; no Step3.

### 22:21 — Implementer / Verifier (Step2 G4 PASS)

- Candidate `adder.v` new SHA 7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465, selected Step1 parent exact6/6, non-adder5/5 unchanged incl local SDC reference. `adder_change.diff` and `static_audit.log`: exact block-local P/G/tail/c/s code preserved; leaf P/G + sparse aligned truncated Brent-Kung upsweep/down distribution, cin applied once per prefix. Symbolic static interval audit `prefix_graph_audit.log`: source formula clauses22, N1..64 inclusive prefix contiguous [i:0] 2080 each, BK vs KS N8/11 counts confirmed; elaboration constants only, no other structural changes.
- Remote preflight/staged sources+runner hashes actual exit0, no own job, prior Step1 physical SDC .75 and selected raw97/97, all original G4 inputs verified; same official tool versions. `step2_work` mode700 and `evidence/phase6_step2` separate, candidate5/5 and aux5/5 actual hash.
- Actual RTL-only compile W32/W41/top, legacy28/28 + exact frozen Step1 dedicated CLA 50724/50724 (19 widths, nonpower groups and remainder classes), common full34045/34045, wave31/31. All11 command/tee exits0, empty compilation diagnostics, runner SSH/SCP0; functional archive55/55. **All four raw sim logs byte-identical to Step1**, common TB exact. Actual VCD SHA203f50bfd4c9e585fb8d4b65f3ded87d7518055a1b9cba0e70e28be3812b51e4, external & internal representative218/218 PASS; E0/E9/E10/E19 at25/115/125/215 ns, 81/91, original R sequence. No FAIL/TIMEOUT. 
- **Step2 G4-I/G4-F PASS**; first approved same-period0.75ns physical trial s2_01_p0p75 (source frozen), next determined only from actual result. Step3 not authorized.

### 22:24 — S2-20261207-01 (Verifier / Recorder: s2_01_p0p75)

- Clock 0.75 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.00608735 ns / count=0 / TNS=0 ns; hold worst 0.0825839 ns / count=0 / TNS=0 ns. Design area 2339.0 µm² (native report).
- Setup start: op_r[0]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[9]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: B[15] (input port clocked by core_clock) → q[15]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T22:23:41+0900 to 2026-12-07T22:26:00+0900, actual local archived evidence step2/evidence/phase6/s2_01_p0p75/, s2_01_p0p75.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: Actual 0.75ns PASS, only 6.08735ps margin; area 2339. Test adjacent 0.70 directly; no prediction of physical outcome.

### 22:26 — S2-20261207-01 (Verifier / Recorder: s2_02_p0p70)

- Clock 0.7 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.005553 ns / count=0 / TNS=0 ns; hold worst 0.0701015 ns / count=0 / TNS=0 ns. Design area 2382.0 µm² (native report).
- Setup start: op_r[0]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[9]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: B[15] (input port clocked by core_clock) → q[15]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T22:26:30+0900 to 2026-12-07T22:28:34+0900, actual local archived evidence step2/evidence/phase6/s2_02_p0p70/, s2_02_p0p70.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: Actual 0.70ns PASS, 5.553ps margin, 2382 area. Provisional gain 7.142857% but do not stop at threshold; test adjacent 0.65ns.

### 22:30 — S2-20261207-01 (Verifier / Recorder: s2_03_p0p65)

- Clock 0.65 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **FAIL**. Setup worst -0.0385227 ns / count=39 / TNS=-1.20256 ns; hold worst 0.0582402 ns / count=0 / TNS=0 ns. Design area 2798.0 µm² (native report).
- Setup start: op_r[1]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → Result[8]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: B[15] (input port clocked by core_clock) → q[15]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T22:29:01+0900 to 2026-12-07T22:32:17+0900, actual local archived evidence step2/evidence/phase6/s2_03_p0p65/, s2_03_p0p65.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: Actual adjacent 0.65ns final Setup FAIL (-0.0385227ns, 39 violations, TNS -1.20256), Hold PASS. 0.70ns is measured minimum PASS on grid. Select s2_02_p0p70 for read-only extracted STA; no further physical trial.

### 22:34 — S2-20261207-01 (Verifier / Recorder: Step2 selected, G6 individual PASS)

- Actual three physical trials completed serially under same official ORFS Nangate45 env/tool versions, nice -n19, NUM_CORES2, exact config and normalized SDC (only clock period variations; one reset false path retained), frozen TB/source hashes. First same-clock0.75 candidate PASS but +150µm² and setup margin decreased 2.75708ps vs Step1; actual native sweep continued 0.70 PASS then 0.65 actual FAIL (39 setup violations/TNS−1.20256ns; Hold PASS); no flow error or arbitrary eval change. Complete archives each97/97, total291/291. `summary.csv`, `sweep_audit.log`, derived per-trial setup/hold/area PNGs and selected stage CSV/PNG. All available reported hold slacks nonnegative/violation counts0; unspecified fields N/R. 0.65 setup negative at 7 reported stages.
- **Selected s2_02_p0p70, Tmin 0.70ns at 0.05ns grid (adjacent 0.65ns real FAIL).** Exact JSON/rpt setup +0.005553ns (count0,TNS0), hold +0.0701015ns (count0,TNS0). Design area native 2382µm²; actual fmax=1428.571428571429MHz, +7.142857142857% vs frozen accepted Step1 .75/1333.333333333333/2189, actual area+193 (+8.816811329374%), overall fmax+107.142857142857% vs Step0. 9T=6.30ns,10T=7.00ns. Child `improvement_log.csv` retains original Step0/1 rows, Step2 recognized=1. All G4+G5 common+≥5% G6 individual conditions verified: **Step2 individual PASS, accepted lineage Step0→Step1→Step2 with 2/3 improvements.** Not overall Phase6 PASS.
- Actual selected read-only STA official server `run_critical_paths_step2.sh s2_02_p0p70 sta_01` same frozen final ODB/SDC/SPEF, tool/tee/SSH/SCP0, archive9/9. 43 measured paths/11 groups, 38 reg→reg +5 input→reg; exact JSON global timing matches precision and actual mapped pins. Global/DONE op_r[0]→Result[9] arrival .765994 required .771547, clock .105049+C→Q .133303+logic .507778+wire .019863 ns (rounding), 21 cell/22 wire arcs, vs Step1 26/27, .575012/.012400ns. Contiguous NAND2 family12→3 (new .050169ns), largest single XNOR2_X1 .045390, largest wire .013956 to NAND3_X1 from fanout22 buffer. DONE top5 op_r[0]→Result[9/8/14/12/19]. CALC q_prev→R[31] slack+.014160 (only8.607ps above global), logic .520745/wire .003114ns,24 cell arcs; OR2_X1 .054358, six consecutive NAND2 arcs .108068ns. Mapped cone evidence shows DONE sub_final decode and late Result-selection fanout, CALC Booth one decode/PP. Hold B[15]→q[15] input port anchor .14ns, positive. Selected synth audit PASS, no hardware multiplier, mapped instances 1742 vs parent1413, DFFR129 unchanged. Actual reports `critical_path_analysis.md`, `critical_path_paths.csv`, `critical_path_trace.csv`, `critical_path_control_cones.log`, `synth_audit_selected.log`, comparison PNG. No causal isolated adder delay claimed.
- Next recommendation only: ≤0.65ns grid (would gain 7.6923% from Step2), current static need ~44.447ps DONE/~35.840ps CALC; not prediction. Given primary DONE late addition/select + near CALC and measured area/wire increase, prioritize one Q-10 allowed scheduling repartition: E0 group0, E1..E7 remaining7, E8 register intermediate final arithmetic, E9 saturate/commit. Preserve IDLE/CALC8/DONE, 9T/10T, one group/cycle, reset, interface; no simultaneous adder/encoder change. Risk: new E0 input and CALC critical path; not guaranteed .65 PASS. User approval required before implementation.
- Selected native GDS SHA109427981112b0e820f2c8bb4ff4ce53a6fa04ccad59bb130152e2f2d03b8978, actual KLayout render 78.28×78.28µm hierarchy bbox (not design area). Frozen source adder7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465, TB231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a, selected SDC c161819973779ba5d14067c3624f14508269f482aadaf1171099429dc9b2ccd3, config54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98. `server_final_check.log` STEP2_FINAL_PRESERVATION_OK, SSH0, server selected SDC .70 restored; PC local reference .75 unchanged. No own ORFS job. Raw actual Part1 4/4 remote, PC original13/13, Phase1 24/24, Phase2 raw126/126+derived16/16, Phase3 historical42/42, Phase4 65/65, Step0 453/453, Step1 986/986, Step2 functional55/55, physical291/291, supplemental9/9 all preserved (preservation_audit.log). Q-13 ZIP provenance unresolved, extracted config/source identical and no demonstrated impact to relative comparison; Q-12/Q-17 unresolved.
- D-02 7.1–7.7 evidence mapped in `booth_mac/work/step2/evidence/phase6/README.md`; actual source-based architecture graphs, regression/representative wave, measured summary, setup/hold/stage plots, critical path, native GDS and layout; all37 PNG files successfully opened/decoded and README links checked. Final whole Step2 working/evidence manifest **477/477** excluding self, 41,371,831 bytes; SHA `6128638e612a32548443cef533a259a500c25841305e4638592db13646a33c29`. `STATUS.md` updated to accepted Step2 parent. Step3 and G7/G8 not run; stop after result report.

### 22:42 — S3-20261207-01 Planner (Step3 authorized)

- 사용자 Step3 cycle repartition 승인. Parent accepted Step2 s2_02_p0p70 exact selected 6/6 inputs copied to PC separate `booth_mac/work/step3/`; Step2 full manifest477/477 rechecked before edit. Parent metrics .70ns/1428.571428571429MHz/2382µm², setup+.005553/hold+.0701015, adjacent .65 real FAIL39. Selected DONE op_r[0]→Result[9], CALC q_prev→R[31] only8.607ps gap. New single change E0 processing group0 (small W17 neg_A common adder, exact signed extension), E1–E7 groups1..7 unchanged CALC, E8 final_sum_r41 register, E9 saturation/select commit; unchanged external FSM8/9T/10T and reset. Q07–10/C01–06/P2-01..06. Technically one schedule repartition only; no Booth encoder/adder change, no extra major optimization. G4 full + revised internal schedule supplemental mandatory before ORFS. E0, CALC, E8, E9 extracted path families planned. Same .70 then actual 0.05 grid until adjacent FAIL; <=.65 goal does not stop search. `step3/evidence/phase6/plan.md`, `parent_inputs.sha256`. No Phase7 or further optimization.

### 22:45 — S3-20261207-01 Implementer / Verifier (G4 PASS)

- Official server preflight exit0, no own jobs; parent selected raw97/97 +9/9 STA, native hashes4+5, Step2 active SDC .70 matched. Independent 700 step3_work/evidence roots, selected parent6/6 copy. Top-only SHA722b5001f52968ea2cc5e355f41858c87a03d6eb87988d83c7eda6ee4d21c91f, frozen adder/encoder/TB/config/parent SDC unchanged. First source stage hash command failed because newly generated Windows SHA manifest had CRLF (not source change/missing actual file); preserved `server_stage_sources.log` exit1, normalized manifest LF and re-staged, `server_stage_sources_retry.log` 5/5 exit0. Runner/aux6/6 SHA and shell syntax actual exit0. No ORFS yet.
- Actual G4 14 compile/elab/sim and tee exits0, empty compiler logs; raw functional archive 66/66 SHA manifest2dcac379e1220ca89af7089a7aa012c3caf64d0acbce56349fd0c248a86491f1. Frozen suite legacy28/28, CLA50724/50724 19 widths, common full34045/34045, wave31/31, all 4 raw sim logs byte-identical Step2. Supplemental E0 exhaustive 262144/all16-bit A x4 digit patterns, full1175 transactions, reset abort2/async reset3, schedule141192/141192, random128 seed3A17C0DE→c2093fcd; FAIL0/TIMEOUT0. Independent VCD303/303, SHA3023daaece432903b721ceb35cfd5eaebb73ef03e8395290dc1e07664e41c4e1 (actual raw hash in waveform_check.txt); R E0..E10 [-3,-15,81,81,81,81,81,81,81,81,2], final_sum_r E8/E18 81/91, Result E9/E19 81/91, E0/E10 at25/125ns, out_valid at115/215. External spec unchanged; early internal changes verified. Evidence `functional/`, `derived/functional`, `derived/waveform`; actual `STEP3_SCHEDULE_PASS`, G4-I/G4-F PASS. Authorize first same-clock .70ns physical trial only after this observed Gate; next period actual-result-dependent.

### 22:49 — S3-20261207-01 (Verifier / Recorder: s3_01_p0p70)

- Clock 0.7 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.0237172 ns / count=0 / TNS=0 ns; hold worst 0.0669234 ns / count=0 / TNS=0 ns. Design area 2606.0 µm² (native report).
- Setup start: q[1]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → R[29]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: B[15] (input port clocked by core_clock) → q[13]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T22:48:10+0900 to 2026-12-07T22:50:52+0900, actual local archived evidence step3/evidence/phase6/s3_01_p0p70/, s3_01_p0p70.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: Actual same-clock .70ns PASS, setup +23.7172ps, global CALC q[1]→R[29], hold PASS and area2606. Test adjacent .65 directly, no physical prediction.

### 22:51 — S3-20261207-01 (Verifier / Recorder: s3_02_p0p65)

- Clock 0.65 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **PASS**. Setup worst 0.00799771 ns / count=0 / TNS=0 ns; hold worst 0.0604252 ns / count=0 / TNS=0 ns. Design area 2687.0 µm² (native report).
- Setup start: q_prev$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → R[23]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: B[14] (input port clocked by core_clock) → q[12]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T22:51:22+0900 to 2026-12-07T22:53:47+0900, actual local archived evidence step3/evidence/phase6/s3_02_p0p65/, s3_02_p0p65.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: Actual .65ns PASS, setup +7.99771ps, global CALC q_prev→R[23], hold PASS area2687. Provisional gain 7.6923077%; do not stop at target. Test adjacent .60.

### 22:55 — S3-20261207-01 (Verifier / Recorder: s3_03_p0p60)

- Clock 0.6 ns. Flow COMPLETE, make/tee exit 0/0; final Timing **FAIL**. Setup worst -0.0266694 ns / count=38 / TNS=-0.530249 ns; hold worst 0.0484536 ns / count=0 / TNS=0 ns. Design area 3097.0 µm² (native report).
- Setup start: q[0]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock) → R[26]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock); hold start: B[15] (input port clocked by core_clock) → q[13]$_DFFE_PN0P_ (rising edge-triggered flip-flop clocked by core_clock). Exact global JSON + report cross-check, raw archive 97/97 hashes. Server 2026-12-07T22:54:15+0900 to 2026-12-07T22:57:21+0900, actual local archived evidence step3/evidence/phase6/s3_03_p0p60/, s3_03_p0p60.analysis.json, summary.csv and SSH log.
- Validation issues: ; next decision: Actual .60ns final Setup FAIL (-0.0266694ns, 38 violations, TNS -0.530249); Hold PASS. 0.65ns minimum observed PASS with adjacent FAIL; selected s3_02_p0p65 for read-only STA. No further physical trial.

### 22:58 — S3-20261207-01 Verifier / Recorder (Step3 individual and overall G6 PASS)

- Actual three physical runs sequentially with exact same Nangate45 tool environment/config, only SDC period changed, one Q03 reset false path; `nice -n19 NUM_CORES2`, per trial raw97/97, total291/291, exact native4+5 hashes, G4 bound to physical source. Static checker initial false positive timescale slash recorded `static_audit_initial.log`; checker-only fix PASS, no design change. All 3 flows make/tee/SSH/SCP exit0. .70 gain diagnosis: setup+.0237172 vs parent+.005553 (+18.1642ps), area2606 vs2382, global CALC q[1]→R[29]. .65 actual PASS then adjacent .60 actual setup FAIL (−.0266694ns/38/TNS−.530249, hold+.0484536ns/0, area3097). No early stop at .65 goal, actual boundary established, no altered eval conditions. All reported hold metrics nonnegative/zero violations; stage-missing N/R. .65 intermediate DP −.00589828ns setup/3, CTS +.000725531/0, GRT −.00124961/2 then final +.00799771/0; not confused with final Timing. `summary.csv`, `sweep_audit.log`, measured setup/hold/area/stage PNGs and stage CSV.
- **Selected s3_02_p0p65 Tmin 0.65ns (adjacent .60 actual final FAIL)**; exact global JSON setup +.00799771ns count0/TNS0, hold+.0604252ns count0/TNS0. Native area 2687µm². fmax1538.461538461538MHz, +7.692307692308% vs accepted Step2 0.70/1428.571428571429/2382; area+305 (+12.804366078925%), latency5.85ns, acceptance6.50ns. Step0→Step3 total fmax+123.076923076923%, area+21.748981%, period1.45→.65. Child Improvement Log parent rows retained, Step3 recognized=1. All functional, physical, fair-eval and >=5% individual conditions verified and single chain gains Step1+93.333333%, Step2+7.142857%, Step3+7.692308%. **Step3 G6 individual PASS and overall G6 PASS: 3/3.** Selected final PASS variant fixed. G7/G8 NOT RUN.
- Actual selected supplemental read-only official STA same final ODB/SDC/SPEF, 9/9 verified, tool/tee/SSH/SCP0, native global timing matches exact precision; 70 paths in18 families (55 reg-reg/15 input→reg) verified mapped pin arcs. New global CALC q_prev→R[23] arrival .712357 required .720355 ns, launch .104941+CQ .129292+logic .473861+wire .004264ns (rounding), 22 cell/23 wire arcs. Largest XNOR2_X1 .041818ns, max consecutive NAND2 family4/.062146ns. All top5 paths q_prev→R[23/29/22/31/30]; failed .60 q[0]→R[26] CALC. E0 A[1]→R[23] slack+.094308ns, input anchor .130ns (no C→Q), logic .481753/wire .008194ns/21 cells; not bottleneck. E8 op_r[1]→final_sum_r[7] +.011924ns (only3.926ps above CALC), logic .470267/wire .002455ns/16 arcs. E9 op_r[1]→Result[4] +.149447ns, logic .333252/wire .003384ns/8 arcs; final_sum_r[39]→Result[4] +.219714ns/7 arcs. Old Step2 combined DONE21 arcs/.507778logic/.019863wire distinct from new registered separated E8/E9; evidence of separation, no same-layout isolated causality claim. Exact mapped control identities and fanout cone audit. Hold input B[14]→q[12] +.0604252. New limiting family CALC Booth/PP/carry, E8 close; no additional optimization requested or started. Synth files match W17/W32/W41, adder/encoder/TB unchanged, no multiplier/latch, 1786 mapped synth cells vs1742 and async DFFR166 vs129 (41 new sum regs, four constant q/S bits gone). `critical_path_analysis.md`, `critical_path_paths.csv`, `critical_path_trace.csv`, `critical_path_control_cones.log`, `synth_audit_selected.log`, actual comparison PNG.
- Selected native GDS SHA54c55eea7a9097d5a0db40b4de9306b9ce59db8d12dd4bc6b4514ac04b4c599e; actual KLayout hierarchy extent81.76×81.76µm not cell area. Top722b5001f52968ea2cc5e355f41858c87a03d6eb87988d83c7eda6ee4d21c91f, adder7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465, common TB231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a, selected SDC02bbbc13c3f29ec75f82b1572aa852be14b4809e996b35d289792d154845ca15, config54d7925d821d648253a04caf90ac0fa56850bd1813eba8340c3b6844b7d2ba98. Server final `STEP3_FINAL_PRESERVATION_OK` SSH0, selected remote .65 SDC restored, PC parent .70 reference unchanged, no own ORFS job. PC originals13/13, Phase1 24/24, Phase2 raw126/126+derived16/16, Phase3 historical42/42, Phase4 65/65, Step0 453/453, Step1 986/986, Step2 477/477, Step3 functional66/66, physical291/291, selected STA9/9, remote Part1 native4/4 all verified. Q13 original ZIP unresolved, exact extracted/source provenance comparison maintained, Q12/Q17 unresolved.
- D-02 7.1–7.7 actual evidence mapped in `booth_mac/work/step3/evidence/phase6/README.md`; source-based diagrams, supplementary G4 schedule, raw VCD/current internal waveform, native reports and GDS, all trial evidence including .60 failure, cumulative performance and paths. All39 PNG decoded, README links checked. Final full Step3 manifest **496/496** (self excluded), 43,623,870 bytes, SHA `a79eedfc5be7af1713328e2d5909277ada86ffae868ae4819489cf5ab2147b98`. STATUS updated with final selected variant, 3/3/G6 overall PASS and Phase7 approval wait. Stop; no Phase7, extra optimization, or submission work authorized.
