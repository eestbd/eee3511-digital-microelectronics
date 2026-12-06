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
