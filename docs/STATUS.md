# Project #3 — 현재 상태

최종 갱신: 2026-12-07 02:13 KST

| 복구 항목 | 현재 값 |
|---|---|
| 현재 Phase / 승인 범위 | **Phase 4 완료.** Step 0 전체 구조 및 기능 검증 PASS. **Phase 5 시작 승인 대기** — ORFS/성능 측정/최적화 미실행. |
| 마지막 Gate / 이력 | G0, G1-F, G2, G1-P1, G3, G1-B(구조·기능 범위), **G4-I·G4-F 및 전체 G4 PASS**. G1-P2, G5–G8 NOT RUN (G1 전체 PASS 아님). [PROGRESS](PROGRESS.md) T-20261207-01. |
| Local / remote 경로 | 프로젝트 `C:\Users\super\DigitalMicroelectronics_Project3`. Part 1 PC `adder4/evidence/physical/P-20261207-01/`, remote `/home/DM26_060/adder_demo` 보존. Step0 PC `booth_mac/work/step0/`, remote `/home/DM26_060/booth_mac`(mode700). Phase4 검증 증거 PC [phase4](../booth_mac/work/step0/evidence/phase4/README.md), remote `/home/DM26_060/booth_mac/evidence/phase4/run_01/`. |
| Step / parent / variant | Step 0 RCA baseline 그대로 동결. Phase3 RTL hashes 3/3 동일(수정 없음), 공통 TB SHA256 `231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a` ([TB](../booth_mac/work/step0/tb/tb_booth_mac.v), actual run inputs에도 보존). Phase4 manifest 65/65 일치. 물리 variant 없음, 인정 개선 0. |
| 실행 중/중단 job | 없음(서버 자기 ps 및 실행 exit 확인), 모든 simulation 종료와 PC 증거 회수 완료. |
| 완료 / 진행 중 | Unit 28/28, full 34045/34045 assertions, 3085 요청/3083 성공 완료/2 의도적 reset abort, T-01~08 8/8, random 2000 seed 0x13579BDF, 별도 waveform 31/31, actual VCD 218/218, FAIL=0/TIMEOUT=0. 9T/10T, 8 CALC, Result/out_valid hold, busy/reset, signed ± saturation/복귀 검증. 원본·Part1 및 Phase3 증거 보존. 진행 작업 없음. |
| 미해결 | Q-13 실제 배포 ZIP 자체 미확인(사용자 제공 풀린 배포본 보존), Q-17 마감/config 제출 확인, Q-12 reset 제거 허용 미확인. Part2 SDC false path은 Q-03에 따라 Phase5에서 작업본에만 적용 예정(이번 미수정). 실제 Timing, Tmin/fmax/area/critical path NOT RUN/미측정. |
| 다음 단일 작업 | **사용자 Phase 5 명시 승인 대기.** 승인 후 [PLAN](PLAN.md) / [VERIFICATION](VERIFICATION.md) 기준으로 G1-P2 및 Step0 G4 동결 소스 확인 → 허용된 SDC reset false path/최초 2.0 ns부터 물리 baseline 측정. 승인 전 실행 금지. |

구현/실험 현황: Part 1 구현·기능·두 주기 물리 검증 완료. Part 2 본래 skeleton/ORFS config/SDC와 Phase3 RTL 수정 없음. 기능 검증 및 보고서 D-02 7.1~7.3의 원자료 준비 완료; 실제 로그·파형은 [Phase4 증거 인덱스](../booth_mac/work/step0/evidence/phase4/README.md) 참조. Part 2의 기능 simulation clock 10 ns는 물리 period 또는 fmax가 아니다. 후속 Step에서는 frozen common TB를 동일하게 사용한다.

후속 작업 시 승인, 실행/중단/종료, Gate 판정마다 위 항목을 최신 사실로 갱신하고 PROGRESS의 대응 기록 ID를 연결한다. 상세 증거는 중복 복사하지 않고 원본 경로/해시 및 기록 ID로 추적한다.
