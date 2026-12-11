# Project #3 — 추가 공지 및 미확인 사항

기준: 2026-12-06 23:05 (KST)까지 교수님/조교님의 추가 답변을 사용자가 전달한 요약. 아래는 전달된 내용이며 카카오톡 원문 전체를 별도로 확인한 것은 아니다. 시간이 명시되지 않은 항목은 임의로 분 단위를 부여하지 않는다.

PDF 식별자와 페이지 표기는 [REQUIREMENTS](REQUIREMENTS.md)를 따른다. 충돌할 경우 최신 확인된 공식 답변을 적용한다.

## 확인된 정정 및 허용 사항

| ID | 날짜/시각 (KST) | 적용 범위 | 공지 내용 및 운영상 반영 |
|---|---|---|---|
| Q-01 | 2026-12-06 21:31 (추가 배포) | Part 1 | Adder4 `config.mk`, `constraint.sdc`는 전체 강의자료 p.61–65 기준. 해당 파일을 포함한 `adder4.zip` 추가 배포. 현재 로컬에는 `adder4/config.mk`, `adder4/constraint.sdc`가 존재한다. |
| Q-02 | 2026-12-06, 23:05까지 | Part 2 | PDF 설정 예시와 다르면 실제 제공된 `booth_mac_skeleton.zip`의 `config.mk`, `constraint.sdc` 우선 사용. 로컬 배포 구조는 `booth_mac/orfs/seq/`. |
| Q-03 | 2026-12-06, 23:05까지 | Part 2 SDC | 마지막 줄에 `set_false_path -from [get_ports rst_n]` 추가. 이미 있으면 중복 추가 금지. 로컬 Part 2 원본에는 해당 줄이 없으며 Part 1에는 이미 존재한다. 현재 단계에서는 추가하지 않음. |
| Q-04 | 2026-12-06, 23:05까지 | Part 2 ORFS | Q-03 및 `clk_period` 변경을 제외한 ORFS 설정은 그대로 유지. Q-05의 경로 조정을 제외한 임의 튜닝(타이밍 제약 완화, area 목적 설정 변경 등) 금지. |
| Q-05 | 2026-12-06, 23:05까지 | Part 2 디렉터리 | 강의자료처럼 `orfs/`로 옮기거나 `orfs/seq/`를 유지하고 상대 경로를 맞추는 방법 모두 허용. 결과 비교 시 한 구조로 일관되게 관리. 경로 이외의 설정 값은 유지. |
| Q-06 | 2026-12-06, 23:05까지 | ORFS 환경 | PyYAML 오류가 실제로 발생하면 `env.sh` source 이후 `export PYTHON_EXE=/usr/bin/python3` 설정 허용. 정상 실행 여부는 아직 확인되지 않음. |
| Q-07 | 2026-12-06, 23:05까지 | Part 2 설계 | Top port, 9T latency, 10T acceptance interval, IDLE → CALC 8 cycles → DONE 유지 하에 내부 마이크로아키텍처 변경 허용. |
| Q-08 | 2026-12-06, 23:05까지 | Part 2 설계 | Carry-save accumulation, 레지스터 갱신 시점 변경, 이전 Result 사전 로드, Booth group 처리 순서 변경 허용. 구체적인 최적화 채택은 Step 0 병목 측정 후 결정. |
| Q-09 | 2026-12-06, 23:05까지 | Part 2 Booth | Booth group은 cycle당 1개씩 순차 처리. 여러 group을 동일 cycle에 병렬 처리하는 것은 허용되지 않는 것으로 해석하며, 본 프로젝트에서는 금지한다. |
| Q-10 | 2026-12-06 23:05 (최신 답변) | Part 2 Booth | E0에서 첫 group 초기값 처리를 시작, CALC의 7 cycles에 나머지 group 처리, 마지막 CALC cycle 결과 마무리 허용. 단, 외부 프로토콜은 그대로 유지(E9 완료, E10 다음 입력). 기존 8 CALC cycles 자체가 줄어드는 것은 아님. |
| Q-11 | 2026-12-06, 23:05까지 | RTL 연산자 | Generate 블록 내 compile-time 상수 인덱스 계산을 위한 `*` 사용 허용. 실제 하드웨어 multiplier 합성 금지. 산술 연산자 제한을 일반적으로 해제하는 답변이 아님. |

**PDF와 Q-07~10의 관계:** A p.31/70의 FSM·Booth encoder·PP generator 유지 문구, p.33/72의 accumulation feedback 1-cycle 조건 및 L pp.172–180의 baseline 구현은 Step 0 기준으로 보존한다. 후속 Step에는 확인된 최신 허용 범위만 우선 적용한다. 외부 FSM 및 주기, 한 group/cycle, 연산 의미와 reset 정책 유지; 추가 cycle이나 multicycle STA 제약, 미확인 reset 제거를 허용하는 답변으로 확대 해석하지 않는다.

## 미확인·추가 확인 항목

| ID | 상태 | 내용/처리 방침 |
|---|---|---|
| Q-12 | 미확인 | 2026-12-06 23:05까지 datapath register reset 제거에 대한 답변 전문이 확인되지 않음. 공식적으로 허용된 최적화로 판단하지 않는다. 허용 범위를 명확히 확인하기 전 이 방법 사용 금지. |
| Q-13 | 확인 필요 | 12월 6일 추가 배포된 adder4.zip과 제공된 booth_mac_skeleton.zip 원본 자체는 현재 workspace에 없고 풀린 파일들만 존재한다. booth skeleton 최초 배포 날짜는 확인되지 않았다. 해당 단계 환경 준비(G1-P1/G1-B)에서 실제 starter ZIP 확인(L p.170/S p.53), 가능하면 두 ZIP의 파일 목록/내용을 로컬 배포본과 대조한다. ZIP 미확보·내용 불일치를 임의로 공식 확인 완료로 간주하지 않는다. |
| Q-14 | 확인 필요 | 공용 서버의 배정 계정(학번으로 추정 금지), 실제 경로, 도구 버전, 서버·PC 저장 가능 용량, 자기 실행 상태는 해당 범위 G1 하위 Gate에서 실제 확인하고 PROGRESS에 기록한다. 현재 파일 존재는 서버 실행 가능성의 증거가 아니다. |
| Q-15 | PDF 내부 오기 확인 | A p.5/44 MAC 수식 RHS에 Result[n] 표기, 같은 페이지 연산 예시 및 A p.36/75, L p.164의 명시된 계약과 불일치. 이전 값 Result[n−1]+A×B를 P2-02 기준으로 사용. |
| Q-16 | PDF 표기 차이 | A p.31/70은 DONE accumulation 40-bit RCA, A p.8/47의 도식 및 L pp.174,178–180은 41-bit wide operation/RCA로 overflow/40-bit saturation 처리. 결과 폭은 40-bit로 동일하므로 공식 도식과 강의의 구체 구현대로 40-bit 결과+1-bit 확장 ripple 계산을 적용. 별도 40-bit 모듈 폭을 반드시 요구한다는 추가 답변은 없음. |
| Q-17 | 제출 확인 필요 | A p.2/41 개요에는 ORFS config도 deliverable이라고 쓰여 있으나 A p.39/78, L pp.209–214의 최종 7개 명세에는 별도 config 파일이 없다. config snapshot을 보존하고 Phase 1부터 제출 위치/포함 여부 및 정확한 마감 일시(마지막 슬라이드에 날짜 미기재)를 LearnUs/공식 공지에서 권한 범위 내 조기 확인. 미확인은 추적하고 실제 업로드 전 반드시 해소; 명시된 7개 파일의 준비 자체를 보류할 이유는 아님. 임의로 8번째 파일 추가하지 않음. |
| Q-18 | 예시 구분 | L p.58의 100 MHz는 10 ns TB 예시 설명. Part 1 실제 물리적 측정 주기는 L pp.64,76 및 A p.2/41의 2.0 ns/1.0 ns. TB 주기를 달성된 fmax로 보고하지 않는다. |

새로운 공식 답변이 들어오면 날짜/시각, 원문 또는 확인된 요약, 변경되는 요구사항 ID 및 영향 Gate를 추가하고 관련 문서를 함께 갱신한다. 이전 결정을 조용히 삭제하지 않는다.

## Phase 5 재확인 (2026-12-07, B-20261207-02)

- **Q-13 미해결 유지:** PC 프로젝트 및 Downloads에서 대상 ZIP 파일명 후보 미발견, 교육용 서버 본인 홈 maxdepth 4에서도 booth/adder4 ZIP 파일명 후보 미발견. 이는 원본 archive의 존재/무결성 확인이 아니며, 이름이 다른 미확인 자료 및 공식 LearnUs 재다운로드 가능성은 배제하지 않는다. 사용자가 제공한 압축해제 배포본 7개는 Phase 3의 원본 hash와 모두 일치한다. 공식 ZIP을 확보하면 별도로 대조해야 한다.
- **Q-02~05 적용 확인:** `booth_mac/orfs/seq/` 원본 및 Step 0 기능 작업본 보존. 물리 전용 복사본 `~/booth_mac/phase5_work/orfs/seq`의 실제 config는 배포 config와 byte-identical, SDC는 Q-03 reset false path 1개 마지막 줄 append + 각 run의 clk_period 값 변경만 허용. 증거는 `booth_mac/work/step0/evidence/phase5/reference/q03.diff` 및 각 trial의 `sdc_changes.diff`에 보존한다.
