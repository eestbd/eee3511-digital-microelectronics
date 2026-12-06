# Project #3 — Harness 운영 규칙

이 프로젝트는 요구사항 → 계획 → 구현 → 실제 검증 → 기록의 순서로 진행한다. 이 파일은 세션 진입점이며, 세부 과제 요구사항은 별도 문서에서 관리한다.

## 세션 시작 및 승인

1. 새 세션에서는 이 파일과 [STATUS](docs/STATUS.md), [PROGRESS](docs/PROGRESS.md)의 최신 기록을 먼저 읽어 현재 Phase, 마지막 승인 범위, 기준 Step/variant, 마지막 Gate와 다음 단일 작업을 복구한다. 원격 작업이 진행·중단·미확인 상태면 승인된 범위에서 자신의 기존 job과 증거 경로를 먼저 재확인하고, 중복 실행하지 않는다.
2. [REQUIREMENTS](docs/REQUIREMENTS.md), [QNA](docs/QNA.md), [PLAN](docs/PLAN.md), [VERIFICATION](docs/VERIFICATION.md), [PROGRESS](docs/PROGRESS.md)에서 해당 작업의 근거, 완료 조건, 이전 결과를 확인한다.
3. 사용자가 시작을 지시한 Phase만 실행한다. 승인은 해당 Phase의 명시된 작업 범위에만 유효하다. 최적화 Phase(Phase 6, G6)도 한 Step씩 계획·검증·기록하며, 사용자가 더 좁은 범위(특정 Step/작업)만 승인했다면 그 범위를 넘지 않는다. 승인 없이 RTL/TB/config 변경, 서버 실행, 다음 Phase 착수 또는 제출을 하지 않는다. Phase가 끝나면 결과와 미해결 사항을 보고하고 대기한다.
4. 과제의 공식 PDF와 최신 교수님/조교님 답변을 근거로 삼는다. 직접 충돌하면 [QNA](docs/QNA.md)의 최신 공식 답변을 우선하며, 미확인 사항은 추정하지 말고 기록한다. 단순 예시·권장사항·내부 검증 규칙을 공식 필수 조건과 구분한다.

## 역할과 실행 순서

- **Planner:** 승인 범위, 요구사항 ID, 선행 조건, 변경 한도, 검증 Gate/완료 조건을 먼저 확정.
- **Implementer:** 승인된 범위만 작업. 배포 원본 및 이전 유효 버전은 보존하고, 필요한 경우 복사본/분리된 작업 디렉터리에서 작업한다. 승인되지 않은 설정 변경 금지.
- **Verifier:** 실제 실행 결과·파일·보고서를 확인한다. 미실행은 미실행, 누락은 CHECK, 실패는 FAIL로 표시한다. 검증 Gate가 실패하면 원인을 해결하거나 사용자에게 보고하고 다음 Phase로 넘어가지 않는다.
- **Recorder:** 승인·작업 시작 전, 각 검증/물리 trial 종료, 오류·중단 및 Phase 종료마다 변경·명령·환경·로그 위치·결과·오류·결정 근거를 [PROGRESS](docs/PROGRESS.md)에 누적하고, [STATUS](docs/STATUS.md)에는 현재 상태와 복구 포인터·다음 승인 대상을 갱신한다. 과거 결과를 덮어쓰지 않는다.

## 실험 안전과 공정 비교

- Part 2는 Step 0 Ripple Carry baseline의 기능, 외부 프로토콜, 실제 Timing 및 Critical Path를 먼저 검증한다. 이후 실제 병목을 근거로 개선 방법을 고르며 한 Step에서 한 가지 주요 변경만 한다.
- 공용 서버에서는 자신의 ORFS 실행을 한 번에 하나만 수행한다. 이전 자기 작업 종료와 경로를 확인하고, 다른 사람의 파일·프로세스 및 공유 설정을 건드리지 않는다. 서버 접근이 승인되지 않은 문서 작업에서는 원격 확인도 하지 않는다.
- 비교 가능한 동일 ORFS/SDC 조건, 입력 소스 스냅샷과 고유 실행 변형을 사용한다. 원본·기존 유효 결과를 덮어쓰지 않는다. 증거는 수행 중 PC에도 보존·대조하며 삭제나 정리 전 보존 상태 확인.
- 검증 및 성능 수치는 실제 증거에서만 기록한다. 성공한 명령 종료와 기능/Timing PASS는 구별한다. 과제 인정 조건과 검증 증거 없이 개선 성공으로 선언하지 않는다.

## 문서 역할

| 문서 | 역할 |
|---|---|
| [REQUIREMENTS](docs/REQUIREMENTS.md) | 공식 요구사항, 출처/페이지, 평가 및 제출 조건 |
| [QNA](docs/QNA.md) | 최신 정정·허용 범위 및 확인 대기 사항 |
| [PLAN](docs/PLAN.md) | Phase별 범위, 선행 조건, 완료 조건, 산출물 |
| [VERIFICATION](docs/VERIFICATION.md) | 증거 기반 Gate와 향후 자동화 제안 |
| [STATUS](docs/STATUS.md) | 현재 Phase, 완료/진행/미해결, 바로 다음 작업 |
| [PROGRESS](docs/PROGRESS.md) | 시간순 작업·검증·실험·결정 이력 |
