---
title: "03.specs"
version: "1.0.1"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-02"
---

# 03.specs

## 문서 개요

### 목적과 독자

이 경로의 현행 Spec·Plan·Task를 찾는 사람과 작성자가 Stage 03의 변경 계약과 실행 증거를 구분하도록 안내한다.

### 책임과 적용 범위

Stage 03은 열린 변경 package의 문서와 잔여 포인터를 소유한다. 형식은 Stage 99, 지속 요구와 운영은 각각 해당 단계가 소유한다.

## 내용 계약

### 입력과 전제

문서 작성자는 현재 Requirement·Architecture·사용자 요청과 선택된 Stage 99 profile을 먼저 확인한다.

### 본문과 규칙

#### Responsibility

##### Purpose

> Requirement Package와 Architecture를 구현 가능한 기술 계약과 검증 기준으로 구체화하는 Spec stage다.

이 경로는 Requirement Package, AD, ADR을 구현 가능한 기술 계약으로
구체화하는 Spec stage다. 서비스 동작, API 계약, 변경 한정 설계와 검증
기준은 이곳에서 하위 구현과 추적 가능해야 한다.

Spec은 변경 계약과 수용 기준을, Plan은 그 계약을 실행할 순서·위험·예정
검증을 소유한다. 새 Spec·Plan의 `approved`는 검토된 계약의 현재 권한과
유효성을 뜻하며 구현 완료나 기준 수용의 표지가 아니다. Task의 실행 상태,
검사 사실과 기준별 단일 수용 판정이 실제 완료를 증명한다. `ready` Task는
실행 준비 상태이지 승인이나 실제 착수의 증거가 아니다. package는 변경이
열려 있는 동안만 이 stage에 있다.

###### Stage Readers

이 README의 주요 독자:

- Platform Engineers
- Application Developers
- Documentation Writers

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 기능/서비스 기술 설계와 인터페이스 계약
- 데이터 모델, API 계약, 비기능 요구, 검증 기준
- Agent 역할, 도구, 정책, 평가, 실패 모드 설계
- Requirement Package/AD/ADR과 Plan/Task/Runbook을 잇는 traceability

<a id="out-of-scope"></a>

**Out of Scope**

- 제품 우선순위와 사용자 가치 중심 설명
- 전사 운영 정책
- 실시간 장애 대응 절차
- work-unit 밖의 실행 추적 정본

위 내용은 각각 `01.requirements/`, `05.operations/policies/`,
`05.operations/runbooks/`, 그리고 각 Stage 03 work-unit의
`01.tasks/tsk-####-<slug>.md` records로 분리한다.

##### Excluded Responsibilities

이 stage는 제품 우선순위와 사용자 가치 중심 설명, 전사 운영 정책, 실시간 장애 대응 절차, work-unit 밖의 실행 추적 정본을 소유하지 않는다. 이는 각각 `01.requirements/`, `05.operations/policies/`, `05.operations/runbooks/`, 그리고 각 Stage 03 work-unit의 `01.tasks/tsk-####-<slug>.md` records로 분리한다. 새 Spec·Plan의 `approved`는 구현 완료나 기준 수용의 표지가 아니며, `ready` Task도 승인이나 실제 착수의 증거가 아니다.

#### Current Contents

##### Paths

각 package 폴더는 자신의 탐색을 스스로 소유한다. `spec.md`는 변경 계약을,
`plan.md`는 구현 순서와 위험을, `01.tasks/`는 package-local Task 기록을
소유한다. 이 README는 package 폴더까지만 안내하며, 각 package의 상태와
날짜는 그 package의 `spec.md` frontmatter가 소유한다.

아래 목록은 시점 목록이며 고정 roster나 개수 불변식이 아니다.

```text
03.specs/
├── 0223-work-residue-handoff/
├── 0224-workspace-path-cutover/
├── 0225-q07-history-bound-checks/
├── 0227-docs-sdlc-reconciliation/
├── 0228-independent-review-boundary/
├── 0229-selective-environment/
├── 0230-feedback-routing/
├── 0231-native-request-brief/
├── 0232-shared-memory-meaning/
├── 0233-selected-session-content/
├── 0234-forecast-consumer-link/
├── 0235-contained-provider-workers/
├── 0236-linked-run-observation/
├── 0237-product-test-boundary/
├── 0238-task-artifact-cleanup/
├── 0239-cutover-readiness/
├── 0240-k8s-accepted-feature-review/
├── 0241-k8s-retirement-disposition/
├── 0242-k8s-source-boundary/
├── 0243-gitops-consumer-validation/
├── 0244-k8s-deployment-disposition/
├── 0245-eso-chart-upgrade/
├── 0246-eso-chart-0-17/
├── 0247-istio-1-31-upgrade/
├── 0248-k3d-subnet-pin/
├── 0249-env-example-agent-access/
├── 0250-codex-dotenv-rule/
├── 0251-bootstrap-sidecar-check/
├── 0252-native-environment-boundary/
├── 0253-hook-boundaries/
├── 0254-native-delegation/
├── 0255-skill-contracts/
├── 0256-memory-store-boundaries/
├── 0257-document-ownership/
├── 0258-document-reference-contracts/
├── 0259-governance-prose-selection/
├── 0260-bot-actor-policy/
├── 0261-run-observation-links/
├── 0262-native-unit-start/
├── 0263-gitops-closure-results/
├── 0264-cutover-preparation/
├── 0265-p17-entry-acceptance/
├── 0266-restore-copy-and-forecast-check/
├── 0267-k8s-retirement-recheck/
├── 0268-k8s-feature-reuse-recheck/
├── 0269-k8s-read-contract-binding/
├── 0270-k8s-gate-path-validation/
├── 0271-k8s-wiki-deployment-handoff/
├── 0272-eso-istio-live-check/
├── 0273-c01-c12-audit/
├── 0274-p13-audit/
├── 0275-cutover-renumber-rehearsal/
├── 0276-pre-cutover-reference-repair/
├── 0277-ledger-obligation-owners/
├── 0278-live-and-native-observations/
├── 0279-authenticated-otlp-export/
├── 0280-mesh-metrics-and-endpointslice-sync/
├── 0281-k8s-feature-reuse-v6-7/
├── 0282-supported-component-versions/
├── 0283-k8s-retirement-v6-7/
├── 0284-precutover-reconcile/
├── 0285-precutover-documents/
├── 0286-precutover-ssot-contract/
├── 0287-precutover-native-intake/
├── 0288-precutover-antigravity/
├── 0289-precutover-memory-read/
├── 0290-precutover-state-capture/
├── 0291-precutover-memory-layout/
├── 0292-precutover-workspace-path/
├── 0293-precutover-sessions-core/
├── 0294-precutover-analysis-core/
├── 0295-precutover-memory-core/
├── 0296-precutover-parallel-roles/
├── 0297-precutover-hooks/
├── 0298-precutover-skills/
├── 0299-precutover-quality-git/
├── 0300-precutover-runners-bots/
├── 0301-precutover-forecast/
├── 0302-precutover-product/
├── 0303-precutover-cutover/
├── AGENTS.md
├── CLAUDE.md
├── README.md
└── work-residue-ledger.json
```

현재 package는 다음과 같다. 상태와 인수 여부는 각 문서가 소유한다.

| Path | Purpose |
| --- | --- |
| [SPEC-0223 Work Residue Handoff](./0223-work-residue-handoff/) | SPEC-0161, SPEC-0221, SPEC-0222의 열린 잔여를 넘겨받아 live residue 표를 두고, 세 package를 종료시키는 변경 package다. |
| [SPEC-0224 Workspace Path Cutover](./0224-workspace-path-cutover/) | W 계층 문서를 `docs/00.workspace/`로 옮기고 SAFE·GIT 규칙을 W/A로 나누며 `docs/` 분류 폴더를 번호화하는 변경 package다. |
| [SPEC-0225 Q07 History-Bound Check Conversion](./0225-q07-history-bound-checks/) | Q07-H01이 지목한 이력·번호 의존 검사를 바꾸거나 없애고, 전환 시점에 처리할 데이터를 잔여에 기록하는 변경 package다. |
| [SPEC-0227 Current Documentation and SDLC Reconciliation](./0227-docs-sdlc-reconciliation/) | P05 현행 문서 소유자·SDLC 권위·운영 잔여를 정합화하는 변경 package다. |
| [SPEC-0228 Independent Review and Read-Only Boundary](./0228-independent-review-boundary/) | P06 위험별 독립 검토, 결과 증거 재사용 및 실제 읽기 전용 실행 경계를 보완하는 변경 package다. |
| [SPEC-0229 Selective Validation Environment](./0229-selective-environment/) | P07 선택형 k3d 환경, 여러 실행의 합산 자원 제한과 생산 LAN 격리 경계를 다루는 변경 package다. |
| [SPEC-0230 Feedback Routing Repair](./0230-feedback-routing/) | R01 suite 등록과 일반 workspace guide 변경이 실제 소비자 검사만 선택하도록 검증 경로를 좁히는 변경 package다. |
| [SPEC-0231 Native Request Brief](./0231-native-request-brief/) | P08 provider 요청 접수를 현재 요청·workspace·정책에 결합하고, 사용자에게 보인 브리핑을 기록한 뒤에만 첫 변경을 허용하는 변경 package다. |
| [SPEC-0232 Shared Memory Meaning](./0232-shared-memory-meaning/) | P09 공유 메모리에 공통 의미(범위·상태·출처 상태·보존)와 충돌 항목 기본 제외, 수치 거절, 검토 내용에 결합된 승격 outbox를 기존 저장소 위에 연결하는 변경 package다. |
| [SPEC-0233 Selected Session Content](./0233-selected-session-content/) | P10 세션 수집에 가린 선별 본문(요청·응답·도구 결과)과 30/90일 만료·용량 상한·실패 분류를 더하고, 분석 timer를 workspace별 이름으로 등록하는 변경 package다. |
| [SPEC-0234 Forecast Consumer Link](./0234-forecast-consumer-link/) | P11 작업 예측 도구를 유지한 채 P30/P50/P80을 완료 확률로, 요청 브리핑·작업 단위를 예측 키로, 최종 전환을 새 기준선(N=0)으로 SDLC-R038에 밝히고 실제 작업 한 건을 예측·실측하는 변경 package다. |
| [SPEC-0235 Contained Provider Workers](./0235-contained-provider-workers/) | P12 병렬 dispatcher에 Claude·Codex provider unit을 더하고, 현재 P08 브리핑을 확인한 뒤 systemd user scope와 bwrap 경계 안에서 실행해 `setsid` 후손까지 회수하고 clone 밖 쓰기를 막으며, 실제 Claude worker 2개를 겹쳐 실행·통합하는 변경 package다. |
| [SPEC-0236 Linked Run Observation](./0236-linked-run-observation/) | P13에서 예측 기록·병렬 실행 보고서·세션 분석 후보를 새 저장소 없이 Task key로 읽기 전용 연결하고, 후보 효과를 0이 아닌 상태와 이유로 표시하며, CLI 추정 비용과 실제 청구를 나누고 도래한 W10-H04 보류를 닫는 변경 package다. |
| [SPEC-0237 Product Test Boundary](./0237-product-test-boundary/) | P14에서 제품 아키텍처(AD-0007)에는 제품 정책과 test cluster 격리 경계, 선택 가능한 5/20 Application만 남기고 실행기 세부를 환경 가이드(GDE-0013)의 현재 사실로 옮기며, P07의 실제 LAN 거절 관측으로 W09-H02를 닫고 문서 변경이 rollout을 요구하지 않음을 확인하는 변경 package다. |
| [SPEC-0238 Task Artifact Cleanup](./0238-task-artifact-cleanup/) | P15에서 끝난 일회성 legacy timer 정리 코드와 그 시험을 현재 설치 계약으로 바꾸고, 작업 종료 시 임시물과 영속물을 나누는 정리 규칙을 QUAL-R025와 작업 수명주기에 두며, 이 작업의 임시물과 승인된 1.1.0 입력 패키지를 지우는 변경 package다. |
| [SPEC-0239 Cutover Readiness](./0239-cutover-readiness/) | P16에서 P16까지의 재개 항목을 설계·코드·회귀·실제 환경·사용자 인수로 나눈 준비표와 판정(cutover_ready: false)을 남기고, 사용자 인수를 각 Task에 기록하며, W10-H03을 좁히고 P07 VM 경로 폐기 규칙을 더하는 변경 package다. |
| [SPEC-0240 K8s Accepted Feature Review](./0240-k8s-accepted-feature-review/) | P13-I01에서 K8s 지식 입력·GitOps·선택 배포의 기존 수용을 기능별로 재사용(REUSE_ACCEPTED/NO_CHANGE)으로 판정하고, 재현된 결손인 퇴역 postgres-ha/pg-router 경로의 재도입을 외부 서비스 계약 검사기가 거절하도록 하는 변경 package다. |
| [SPEC-0241 K8s Retirement Disposition](./0241-k8s-retirement-disposition/) | P13-L01에서 K8s 지식 입력·GitOps·선택 배포의 legacy·deprecated·retired 대상을 현재 소비자와 보존 의무에 따라 처분하고, 폐기된 AAD Pod Identity Azure 예시를 복구 확인 후 삭제하며 Workload Identity 대체 경로를 README에 남기는 변경 package다. |
| [SPEC-0242 K8s Source Boundary](./0242-k8s-source-boundary/) | P13-T01에서 이 저장소를 Wiki의 읽기 전용 지식 입력으로 쓰는 계약을 AD-0007에 두고, 고정 commit의 원하는 상태와 승인된 cluster 관측(현재 없음)을 구분하며, 퇴역 경로와 host-loopback DB를 endpoint로 바꾸지 않는 변경 package다. |
| [SPEC-0243 GitOps Consumer Validation](./0243-gitops-consumer-validation/) | P13-T02에서 외부 서비스·NetworkPolicy·secret 참조·검증 registry·필수 check·문서 처분·cutover 상태의 현재 소비자와 정적 계약을 확인하고, 재현된 결손인 퇴역 PG 포트로의 NetworkPolicy egress를 conftest 규칙으로 거절하는 변경 package다. |
| [SPEC-0244 K8s Deployment Disposition](./0244-k8s-deployment-disposition/) | P13-T03에서 Wiki의 Kubernetes 배포를 이번 범위에서 선택하지 않음(NOT_SELECTED_FOR_CURRENT_SCOPE)으로 처분하고, 서버 B 실행·읽기 지식 입력·현재 외부 의존 계약을 인계하며, 배포 전용 항목과 운영 단계 확인을 조건부 미적용·미실행으로 남기는 변경 package다. |
| [SPEC-0245 ESO Chart Upgrade](./0245-eso-chart-upgrade/) | External Secrets Operator chart를 0.14.4에서 0.16.2로 올리고 ESO manifest 13개 문서를 `external-secrets.io/v1`로 옮기며, 두 config Application에 retry를 더하고 reconcile 뒤에는 revert로 downgrade할 수 없다는 복구 경계와 live 사전 확인을 남기는 변경 package다. |
| [SPEC-0246 ESO Chart 0.17](./0246-eso-chart-0-17/) | External Secrets Operator chart를 0.16.2에서 0.17.0으로 올리고(template·values 동일, `v1beta1` 미제공), 0.16.2와 0.14.4에서의 upgrade 경로·rollback 한계와 live 사전·사후 확인을 남기는 변경 package다. |
| [SPEC-0247 Istio 1.31 Upgrade](./0247-istio-1-31-upgrade/) | ADR-0051을 저장소에 반영해 Istio base·cni·istiod chart를 1.25.2에서 1.31.4로 올리고 chart 저장소를 `blob.istio.io`로 옮기며, 운영 중인 mesh에서의 여섯 minor 단계 jump를 피하도록 병합을 재생성과 묶는 조건과 재생성 뒤 확인을 남기는 변경 package다. |
| [SPEC-0248 K3d Subnet Pin](./0248-k3d-subnet-pin/) | 자동 할당된 k3d network가 `172.23.0.0/16`을 받아 Argo CD의 API 접근이 막힌 문제를 고치려고 k3d subnet을 `10.250.0.0/24`로 고정하고, NetworkPolicy·MetalLB·Traefik 주소와 검증기를 그 범위로 옮기며, bootstrap이 다른 subnet의 기존 cluster 재사용을 거부하게 하는 변경 package다. |
| [SPEC-0249 Env Example Agent Access](./0249-env-example-agent-access/) | `.env*` 전체를 막던 Read deny wildcard를 `.env`와 secret 변형 이름 목록으로 바꿔 AI agent가 `.env.example`만 다룰 수 있게 하고, shell deny는 유지하며, `.gitignore`가 example 외 `.env.*`를 무시하게 하고 `.env.example`을 현행 계약에 맞추는 변경 package다. |
| [SPEC-0250 Codex Dotenv Rule](./0250-codex-dotenv-rule/) | Codex execpolicy에 dotenv secret 파일을 첫 인자로 읽는 흔한 reader(`cat`, `less`, `head`, `source` 등)를 금지하는 prefix rule을 더하고, validator digest와 provider 문서를 맞추며, Codex에 file-read deny가 없어 남는 잔여 범위를 밝히는 변경 package다. |
| [SPEC-0251 Bootstrap Sidecar Check](./0251-bootstrap-sidecar-check/) | 재구축 뒤 Traefik이 istiod보다 먼저 떠 sidecar 없이 돌아 STRICT mTLS가 502를 낸 문제를 막으려고, bootstrap 마지막 단계에서 istiod와 주입 webhook을 기다린 뒤 sidecar가 없는 주입 namespace의 Deployment를 다시 시작하게 하는 변경 package다. |
| [SPEC-0252 Native Environment Boundary](./0252-native-environment-boundary/) | C02-NATIVE: GDE-0013을 host 선택 검증과 agent 환경 경계로 정리하고, 퇴역한 VM 경로의 코드·시험을 제거하며, brief 영수증 저장 실패를 `BRIEF-STORE`로 보고하고, 2026-12-01 관측으로 W10-H01과 W08-H03을 닫는 변경 package다. |
| [SPEC-0253 Hook Boundaries](./0253-hook-boundaries/) | C02A-HOOKS: 쓰기 guard 입력에 4 MiB 상한을 두고 문서가 아닌 경로에서는 문서 registry 해석을 생략하며, capture hook의 실패를 본문 없는 spool 기록으로 남겨 `status`와 `expire`가 보고·정리하게 하고, capture가 본문을 저장하지 않는다는 오래된 설명을 바로잡는 변경 package다. |
| [SPEC-0254 Native Delegation](./0254-native-delegation/) | C03-PARALLEL: `work_parallel.py`의 `claude -p`·`codex exec` provider worker 경로를 제거하고 모델 작업을 현재 세션의 native 서브에이전트에 위임하는 절차로 바꾸며, 한 부모 아래 두 native 자식의 실제 ID·실행 구간 중첩·통합을 관측하는 변경 package다. |
| [SPEC-0255 Skill Contracts](./0255-skill-contracts/) | C03A-SKILLS: 공용 skill 절차와 참고자료가 현재 template 제목, 지속 owner, 조건부 기술 사실을 따르게 고치는 변경 package다. 세 native 서브에이전트가 서로 겹치지 않는 skill 묶음을 동시에 고쳤다. |
| [SPEC-0256 Memory Store Boundaries](./0256-memory-store-boundaries/) | C04-MEMORY-SESSIONS: 세션 수집·분석 저장소가 30·90일과 후보 기한을 정리 실행 여부와 무관하게 읽기·검토·승격 시점에 적용하고, `.workspace-memory`의 세 SQLite 파일을 쓰기 전에 읽기 전용으로 목적·schema·workspace에 결속하며, 같은 목적·workspace의 백업만 `restore`로 되돌리는 변경 package다. |
| [SPEC-0257 Document Ownership](./0257-document-ownership/) | C05-DOCUMENT-OWNERSHIP: 지속 문서가 Git history나 임시 Spec 없이 현재 규칙을 스스로 설명하게 하고, Wiki 읽기 계약과 ESO·Istio 운영 점검을 지속 owner(REQ-0004-IF-0002, runbook 0003)로 옮기며, amendment ADR 0054·0055의 유효 조항을 owner ADR에 합친다. 파일 이동·분리·이름 변경은 P17 전환 목록으로 남긴다. |
| [SPEC-0258 Document Reference Contracts](./0258-document-reference-contracts/) | C06-CONTRACTS: 공통 문서 core의 K8s 채택 상태를 지역 binding으로 옮기고, 참조 계약 1.0.0을 채택해 링크 검사기가 지속 문서의 임시 문서 링크를 거절하게 하며, P17에서 지울 package의 기존 링크는 줄 단위 대기 항목으로 보고하는 변경 package다. |
| [SPEC-0259 Governance Prose Selection](./0259-governance-prose-selection/) | C07-QUALITY: 거버넌스 문서의 문구 변경이 문서 계약 회귀 전체를 고르지 않고 해당 문서·거버넌스 검사만 고르게 하며, 회귀가 이름으로 읽는 문서와 계약·reader 변경은 회귀를 유지하는 변경 package다. |
| [SPEC-0260 Bot Actor Policy](./0260-bot-actor-policy/) | C08-RUNNERS-BOTS: 세 봇의 상태·범위·이벤트·권한·검사·병합을 실제 설정과 맞춰 기록하고, actor 이름에 기댄 workflow 조건과 허용 branch prefix 불일치를 검사로 거절하는 변경 package다. |
| [SPEC-0261 Run Observation Links](./0261-run-observation-links/) | C09-OBSERVABILITY: 실행 관측이 native 하위 단위의 시작·종료·실행 시간과 측정되지 않은 queue·setup을 함께 보이고, 세션 분석 상태가 날짜 기록 대신 실제 timer·예약/수동 실행·backlog를 읽게 하며, 예측이 범위를 줄이는 시한이 아님을 밝히는 변경 package다. |
| [SPEC-0262 Native Unit Start](./0262-native-unit-start/) | Claude의 `SubagentStart`를 세션 수집에 등록해 native 하위 단위의 시작을 부모 포인터 행으로 남기고, 실행 관측이 시작부터 첫 활동까지의 setup 시간을 보이며 queue를 해당 없음으로 분류하는 변경 package다. |
| [SPEC-0263 GitOps Closure Results](./0263-gitops-closure-results/) | C10-PRODUCT: GitOps 검사가 Argo CD Application source closure를 따라 영향 root를 고르고, 렌더·schema·server dry-run·rollout을 별도 결과로 남기며, 고정 schema가 없는 kind를 PASS가 아닌 SKIPPED/UNSUPPORTED로 기록하고, 퇴역 VM 잔재를 정리하는 변경 package다. |
| [SPEC-0264 Cutover Preparation](./0264-cutover-preparation/) | C11-PREPARE-CUTOVER: 패키지 종료와 식별자 재사용을 Archived Lineage 대신 현재 namespace로 판정하고, 정확히 승인된 cutover 후보만 `--cutover-candidate`로 받으며, 격리 리허설로 최종 cutover에 남은 차단 요인을 기록한다. |
| [SPEC-0265 P17 Entry Acceptance](./0265-p17-entry-acceptance/) | C12-ACCEPT: C01~C11의 구현·합성 검사·기록된 관측·현재 관측·독립 검토·사용자 인수를 따로 판정하고, 오래된 준비 기록을 바로잡으며, `P17_READY`와 남은 필수 항목·담당·재개 조건을 기록한다. |
| [SPEC-0266 Restore Copy and Forecast Check](./0266-restore-copy-and-forecast-check/) | C12 한계 처리: memory 복구가 살아 있는 저장소를 먼저 복사해 두고, 실행 보고가 forecast 저장소를 열기 전에 읽기 전용으로 형태를 확인한다. |
| [SPEC-0267 K8s Retirement Recheck](./0267-k8s-retirement-recheck/) | P13-L01(llm-wiki v6.5): K8s legacy·deprecated·retired 자산을 현재 소비자로 다시 처분하고, 퇴역 PG 포트를 `endPort` 범위나 클러스터 밖 전체 포트 규칙으로 여는 NetworkPolicy도 거절한다. |
| [SPEC-0268 K8s Feature Reuse Recheck](./0268-k8s-feature-reuse-recheck/) | P13-I01(llm-wiki v6.5): 수용된 K8s 입력·GitOps·선택 배포 기능을 현재 근거로 다시 평가해 재사용하고, 검증된 결손이나 같은 기준선의 이득 없이는 바꾸지 않는다. |
| [SPEC-0269 K8s Read Contract Binding](./0269-k8s-read-contract-binding/) | P13-T01(llm-wiki v6.5): Wiki 수집기의 K8s 읽기 계약(REQ-0004-IF-0002)에 source 정책 digest를 결속하고, 선언·퇴역·미관측 상태를 나눈 입력 경계를 기록한다. |
| [SPEC-0270 K8s Gate Path Validation](./0270-k8s-gate-path-validation/) | P13-T02(llm-wiki v6.5): 퇴역 PG 포트를 여는 NetworkPolicy 모양을 격리 fixture로 전체 gate 경로에 통과시켜 모두 거절됨을 확인하고, 소비자·필수 체크·검토 규칙·준비 상태 경계를 재사용한다. |
| [SPEC-0271 K8s Wiki Deployment Handoff](./0271-k8s-wiki-deployment-handoff/) | P13-T03(llm-wiki v6.5): Wiki의 Kubernetes 배포 미선택을 유지하고, 읽기 계약과 외부 의존을 P17에 사라질 임시 문서가 아닌 지속 정본으로만 인계한다. |
| [SPEC-0272 ESO and Istio Live Check](./0272-eso-istio-live-check/) | runbook 0003의 ESO 0.17.0·Istio 1.31.4 운영 점검을 로컬 클러스터에서 읽기 전용으로 관측해 기록한다. |
| [SPEC-0273 C01 to C12 Audit](./0273-c01-c12-audit/) | 실행된 C01~C12를 다시 실행하지 않고 감사해, 확인된 코드 결손을 고치고 현재 문서의 모순을 바로잡으며, 모든 발견에 처분을 기록한다. |
| [SPEC-0274 P13 Audit](./0274-p13-audit/) | 실행된 P13 업무를 다시 실행하지 않고 감사해, 프로토콜만 적은 NetworkPolicy port 항목의 전체 포트 개방을 거절하고, Wiki 인계를 읽기 허용 경로로 제한하며, 모든 발견에 처분을 기록한다. |
| [SPEC-0275 Cutover Renumber Rehearsal](./0275-cutover-renumber-rehearsal/) | P17 재번호 도구를 만들고, 이 트리의 격리 사본에서 전체 전환을 리허설해 SPEC-0001 허용을 확인하고 P17 전 남은 의무를 기록한다. |
| [SPEC-0276 Pre-Cutover Reference Repair](./0276-pre-cutover-reference-repair/) | SPEC-0275 리허설이 드러낸 의무를 P17 전에 고쳐, 고아 참조를 실제 트리에서 바로잡고 도구가 새 고아를 거부하게 하며 남은 P17 의무를 기록한다. |
| [SPEC-0277 Ledger Obligation Owners](./0277-ledger-obligation-owners/) | 잔여 원장의 조건부 열린 항목이 가진 아직 유효한 조건을 현재 소유 문서로 옮기고, W06-H02 재개 조건 충족을 hosted 실행으로 보이며, 원장 행 종결을 P17 의무로 기록한다. |
| [SPEC-0278 Live and Native Observations](./0278-live-and-native-observations/) | 2026-12-02 운영자 실행 live 점검(ESO·Istio·tracing)과 외부 chart render, native skill 실행과 guard 허용 경로 관측을 현재 소유 문서에 기록하고, `k8s-validate`가 검증 환경 interpreter를 쓰도록 고친다. |
| [SPEC-0279 Authenticated OTLP Export](./0279-authenticated-otlp-export/) | k8s trace와 log를 in-cluster Alloy에서 HOME 인증 OTLP 수신기(`4322`, bearer token)로 보내고, 익명 `4317`·Loki `3100` 소비자를 은퇴시키며, metric remote write는 유지한다. HOME 선행 작업이 끝난 뒤 병합한다. |
| [SPEC-0280 Mesh Metrics and EndpointSlice Sync](./0280-mesh-metrics-and-endpointslice-sync/) | istiod의 mesh 기본 metrics provider(`prometheus`)를 되살려 `istio_requests_total`을 복구하고, Argo CD `resource.exclusions`에서 EndpointSlice를 빼 `platform-external-services`가 EndpointSlice를 관리하게 한다. Argo CD 값은 운영자의 values upgrade 뒤에 반영된다. |
| [SPEC-0281 K8s Feature Reuse Review v6.7](./0281-k8s-feature-reuse-v6-7/) | P13-I01(llm-wiki v6.7): SPEC-0268 이후 변경(SPEC-0280 포함)을 현재 근거로 다시 평가해 수용된 K8s 입력·GitOps·선택 배포 기능을 재사용하고, 검증된 결손이나 같은 기준선의 이득 없이는 바꾸지 않는다. |
| [SPEC-0282 Supported Component Versions](./0282-supported-component-versions/) | 지원이 끝난 cert-manager, ESO, Kiali, kube-state-metrics와 보안 수정이 멈춘 Adminer를 지원되는 버전으로 차례로 올리고, 단계마다 클러스터 상태를 확인한다. |
| [SPEC-0283 K8s Retirement Review v6.7](./0283-k8s-retirement-v6-7/) | P13-L01(llm-wiki v6.7): SPEC-0267 이후 새로 생긴 폐기 예정·퇴역 대상을 소비자와 보존 의무에 따라 처분하고, 퇴역한 경로와 검사는 되살리지 않는다. |
| [SPEC-0284 Precutover Reconcile](./0284-precutover-reconcile/) | A01-RECONCILE(workspace-governance-precutover 6.0.0): 이전 입력 14개의 수용 범위를 보존하고, 새 차이·인벤토리·질문 상태를 이후 프롬프트에 연결한다. |
| [SPEC-0285 Precutover Documents](./0285-precutover-documents/) | A02-DOCUMENTS(workspace-governance-precutover 6.0.0): 기존 문서 본문을 세 제공자·참조 방향·이력 비의존으로 정합하고, 제품 AD/ADR의 현재 의미를 운영 정본으로 승격하며, 77개 문서의 최종 처분 원장을 준비한다. |
| [SPEC-0286 Precutover SSOT Contract](./0286-precutover-ssot-contract/) | A02A-SSOT-CONTRACT(workspace-governance-precutover 6.0.0): 공통 계약 core 1.1.1을 채택하고, 정본 소유권 등록부와 그 검사를 추가하며, 인수 기록만 바뀐 변경이 문서 검사만 선택하도록 고정한다. |
| [SPEC-0287 Precutover Native Intake](./0287-precutover-native-intake/) | A03-NATIVE(workspace-governance-precutover 6.1.0) 1부: 같은 요청을 task worktree로 인계하고, 질문 항목별 예약 원장(작업당 5개, policy 2.0.0)과 잠금 adapter를 추가한다. Antigravity는 2부에서 다룬다. |
| [SPEC-0288 Precutover Antigravity](./0288-precutover-antigravity/) | A03-NATIVE(workspace-governance-precutover 6.1.0) 2부: Antigravity 도구 호출을 공통 쓰기 경계로 판정하는 adapter와 hooks·rule·provider 문서를 추가한다. 실제 세션 관측은 운영자 세션 이후다. |
| [SPEC-0289 Precutover Memory Read](./0289-precutover-memory-read/) | A04-MEMORY-SESSIONS(workspace-governance-precutover 6.1.0) 1부: 저장소를 쓰기 모드로 다시 여는 자동 복구를 없애고, 읽기 전에 용도와 작업공간을 읽기 전용으로 확인하며, 중단된 쓰기의 journal은 명시적 `recover` 명령으로만 되돌린다. |
| [SPEC-0290 Precutover State Capture](./0290-precutover-state-capture/) | A04-MEMORY-SESSIONS(workspace-governance-precutover 6.1.0) 2부: 저장소 상태 다섯 가지의 허용·전이 통제와 Antigravity 세션 수집(공통 봉투, 정본 루트로 고른 작업공간)을 추가한다. 전사 내용 해석과 실제 저장소 결속은 각각 관측 이후와 A04A다. |
| [SPEC-0291 Precutover Memory Layout](./0291-precutover-memory-layout/) | A04A-MEMORY-LAYOUT(workspace-governance-precutover 6.1.0) 1부: `identity.json`과 저장소 세대로 세 저장소의 모든 쓰기를 `active` 상태에 묶고, 공유 메모리 계약과 이 워크스페이스의 실행 profile을 채택하며, 실제 저장소를 세대 1로 한 번 옮긴다. `.workspace` 전환과 공통 논리 core는 2·3부다. |
| [SPEC-0292 Precutover Workspace Path](./0292-precutover-workspace-path/) | A04A-MEMORY-LAYOUT(workspace-governance-precutover 6.1.0) 2부: 임시 작업 경로를 `_workspace/`에서 아무것도 추적하지 않는 `.workspace/<request-id>/`로 옮기고, Workspace README profile·form·template와 README 7개를 폐기하며, 규칙을 quality 정책으로 옮긴다. 기존 임시 자료는 지우지 않고 그대로 옮긴다. |
| [SPEC-0293 Precutover Sessions Core](./0293-precutover-sessions-core/) | A04A-MEMORY-LAYOUT(workspace-governance-precutover 6.1.0) 3a부: `sessions.sqlite3`를 공통 논리 core 2.0.0(저장 revision 3)의 `sessions`·`events`·`capture_cursors`·`session_relations`와 필드별 관측 기록으로 옮기고, 실제 저장소를 세대 2로 이전한다. `.workspace/` 쓰기 경로 결함도 고친다. |
| [SPEC-0294 Precutover Analysis Core](./0294-precutover-analysis-core/) | A04A-MEMORY-LAYOUT(workspace-governance-precutover 6.1.0) 3b부: `analysis.sqlite3`를 공통 논리 core 2.0.0(저장 revision 2)의 `analysis_runs`·`analysis_cursors`·`candidates`·`candidate_reviews`·`promotion_outbox`로 옮기고, 실제 저장소를 세대 3으로 이전한다. |
| [SPEC-0295 Precutover Memory Core](./0295-precutover-memory-core/) | A04A-MEMORY-LAYOUT(workspace-governance-precutover 6.1.0) 3c부: `memory.sqlite3`를 공통 논리 core 2.0.0(저장 revision 3)의 `memory_records`·`memory_revisions`·`memory_conflicts`·`memory_sources`와 `memory_usage` view로 옮기고, 실제 저장소를 세대 4로 이전한다. |
| [SPEC-0296 Precutover Parallel Roles](./0296-precutover-parallel-roles/) | A05-PARALLEL-ROLES(workspace-governance-precutover 6.1.0): 병렬 실행을 작업공간 세대에 묶고, 등록된 역할 전체의 Antigravity native 투영을 추가하며, 한 부모 아래 native 자식 둘의 실제 중첩 실행을 기록한다. Antigravity native 실행은 운영자 세션이 필요하다. |
| [SPEC-0297 Precutover Hooks](./0297-precutover-hooks/) | A06-HOOKS(workspace-governance-precutover 6.1.0): Antigravity 후크를 문서화된 event와 초 단위 timeout, native JSON 출력으로 맞추고, 예산이 없어 묻지 못한 질문이 막은 경로의 변경을 거절하며, 모든 공급자·Git·CI 후크의 인벤토리를 둔다. Antigravity native 관측은 운영자 세션이 필요하다. |
| [SPEC-0298 Precutover Skills](./0298-precutover-skills/) | A07-SKILLS(workspace-governance-precutover 6.1.0): 계획·라우팅·감사·외부계약 스킬이 native 자식과 비중첩 쓰기, 임시 문서, 세 실행 표면, 질문 예산과 계약 범위를 현재 owner로 가리키게 하고, Antigravity의 스킬 발견을 기록한다. native 관측은 운영자 세션이 필요하다. |
| [SPEC-0299 Precutover Quality and Git](./0299-precutover-quality-git/) | A08-QUALITY-GIT(workspace-governance-precutover 6.1.0): 없는 base와 무관한 이력을 이름 있는 QA 거절로 구분하고, 최근 PR의 CI 시간을 대기·준비·검사로 나누어 병목을 기록하며, 이전 단계에서 넘어온 두 문구 결함을 owner에서 닫는다. |
| [SPEC-0300 Precutover Runners and Bots](./0300-precutover-runners-bots/) | A09-RUNNERS-BOTS(workspace-governance-precutover 6.1.0): 봇이 lock을 다시 만들어도 binary-only 지시가 남게 하고, 의존성 대기 기간을 한 정책과 판정기로 두며, P17 동결·예외·복원 절차를 준비한다. 원격 설정은 바꾸지 않는다. |
| [SPEC-0301 Precutover Forecast](./0301-precutover-forecast/) | A10-FORECAST-OBSERVABILITY(workspace-governance-precutover 6.1.0): 예측 저장소를 작업공간 신원과 세대에 묶어 쓰기를 승인하고, 조회는 저장소를 만들거나 바꾸지 않으며, 표본이 없는 cold start를 밝힌다. |
| [SPEC-0302 Precutover Product](./0302-precutover-product/) | A11-PRODUCT(workspace-governance-precutover 6.1.0): 12/03 인수 뒤 제품 pin 변화가 없음을 확인하고, Git 계보에 기대는 제품 의존과 외부 의무를 owner와 함께 기록한다. 제품 파일과 클러스터는 바꾸지 않는다. |
| [SPEC-0303 Precutover Cutover Preparation](./0303-precutover-cutover/) | A12-PREPARE-CUTOVER(workspace-governance-precutover 6.1.0): P17 이력 초기화의 실행 불가 준비안과 폐기용 저장소 리허설을 기록한다. 원격 ref·운영 DB·문서 번호는 바꾸지 않는다. |
| [work-residue-ledger.json](./work-residue-ledger.json) | 열린 인계·충돌·채택·조사 잔여 항목을 포인터로만 담는 work residue ledger다. 실행 상태, 증거, 수용은 담지 않고 Task가 소유한다. 종결된 항목은 그 Task가 속한 package의 종료 commit까지 삭제한다. |
| [AGENTS.md](./AGENTS.md) | 이 stage에 적용되는 AI 에이전트 지시다. |
| [CLAUDE.md](./CLAUDE.md) | Claude가 그 지시를 불러오게 하는 한 줄 `@AGENTS.md` import다. |

완료된 package는 README를 갱신하고 지속 의무를 현재 소유 문서에 둔 채 tree를 떠나며, `Archived Lineage` 항목이나 `commit:path` 복구 증거를 요구하지 않는다.
기존 `Archived Lineage` 표는 P17이 제거할 때까지 남아 있다. 그중 최근 것은 SPEC-0162부터 SPEC-0220까지, SPEC-0154부터 SPEC-0160까지와 SPEC-0153, SPEC-0152다. 이들의 요약은
[REQ-0003의 Archived Lineage](../01.requirements/0003-workspace-agent-governance-platform.md#archived-lineage)에 있다.
SPEC-0141의 요약은 [REQ-0002](../01.requirements/0002-argo-notifications-slack.md#archived-lineage)에 있다.

##### Owners

분류: 해당 없음 — 이 stage README는 하위 유형을 따로 나누지 않는다.

#### Usage

##### Entry Points

1. 관련 Requirement Package, AD, ADR 링크를 확인하고 Spec의 입력으로 고정한다.
2. 새 Spec은 `../99.templates/02.templates/03.specs/spec.template.md`에서 시작하고, canonical target pattern은 `docs/03.specs/<####-slug>/spec.md`다.
3. 변경 한정 설계와 수용 기준은 `spec.md`, 실행 순서·위험·예정 검증·rollback은 `plan.md`, 실제 실행·검사 사실·기준별 수용 판정은 package-local Task record가 소유한다. 범위나 근거가 승인 계약을 바꾸면 영향을 받는 Spec·Plan을 재검토한다.
4. 장기 구조는 Stage 02 Architecture Description으로, 중요한 장기 결정은 ADR로 승격한다. 폐기된 Stage 04 경로는 새 문서에서 사용하지 않는다.

###### Relative Link Rules

이 README의 링크 기준 위치는 `docs/03.specs/`다.

- 상위 문서는 `../`로 시작하는 상대 경로를 사용한다.
- 같은 stage의 package는 `./<####-numbering>-<feature-id>/` 폴더로 연결한다.
- 실행 문서는 같은 work-unit의 `plan.md`와 `01.tasks/tsk-####-<slug>.md`, 운영 문서는 `../05.operations/`로 연결한다.

###### Spec Authoring Rules

1. 모든 활성 Spec은 관련 Requirement Package와 Architecture 입력을 링크하거나 부재를 명시한다.
2. Verification은 필수다.
3. Acceptance Contract와 테스트 의도는 Requirement Package에서 이어지고, 구현 검증은 Task record와 연결된다.
4. 실행 가능한 인터페이스 계약은 실제 구현 소유 경로에 두고 Spec에서 그 owner와 검증을 추적한다.
5. Agent 변경은 목표·동작·경계·실패 조건을 Spec에, 구현 순서와 rollback을 Plan에 기록한다.
6. Feature-local Task records가 해당 work-unit의 실행과 evidence를 소유한다. Validator의 독립 실행 테스트와 fixture는 top-level `tests/`와 `tests/fixtures/` 아래에 두고, production module은 이를 import하거나 runtime data로 읽지 않는다. `validation/tests/` 또는 Spec-package-local test control plane은 만들지 않는다.
7. Spec의 `Lifecycle Traceability` 표(Acceptance Criteria 아래)는 Requirement ID를 기준에 잇고, Plan의 `Work Breakdown` 표(Work Breakdown > Work Units 아래)는 각 work unit을 Task에 잇는다. Spec의 core `spec.checks` 표는 Verification Strategy 아래에, Plan의 core `plan.work_units` 표는 `Work Breakdown` 표 뒤에, core `plan.checks` 표는 Selected Checks 아래에 둔다(SPEC-0222).

###### Helper Templates

아래 템플릿은 `docs/03.specs/<####-slug>/` package의 Spec, Plan, Task에 사용한다.

- `../99.templates/02.templates/03.specs/spec.template.md`
- `../99.templates/02.templates/03.specs/plan.template.md`
- `../99.templates/02.templates/03.specs/task.template.md`

###### Upstream and Downstream

- [Docs README](../README.md)
- [01.requirements](../01.requirements/README.md)
- `docs/02.architecture/01.descriptions/`
- `docs/02.architecture/02.decisions/`
- [05.operations/runbooks](../05.operations/03.runbooks/README.md)
- [Archive Index](../98.archive/README.md)

###### Policy and Templates

정책과 template: 해당 없음 — 이 stage README는 정책과 template 링크를 관련 문서로 따로 나열하지 않는다.

##### Checks

1. 끝난 package는 지속 계약을 현재 소유 문서로 승격한 뒤 README를 갱신하고 tree를 떠난다. `Archived Lineage` 항목이나 `commit:path` 복구 증거는 요구하지 않는다. 삭제 전에는 [문서 수명주기 정책](../00.workspace/03.process/document-lifecycle.md)의 처분 조건을 확인하며, 원본은 Git 이력에 남는다([ADR-0053](../00.workspace/02.architecture/02.decisions/0053-unvalidated-archive.md)). 개별 단순 처분마다 새 Spec을 만들지 않는다.

## 적용과 확인

### 적용 방법

아래 package 색인에서 해당 Spec을 열고 Plan의 의존성을 확인한 뒤 Task의 실제 결과를 읽는다.

### 확인 기준

링크와 문서 profile 검사는 현재 트리를 확인한다. 인수와 live 동작은 각 Task의 실제 근거를 따른다.

## 관계와 출처

### 관련 문서

[요구사항](../01.requirements/README.md), Architecture(`docs/02.architecture/`), [Stage 99](../99.templates/README.md)가 이 색인의 입력과 형식 소유자다.

### 외부 근거

이 색인은 외부 규범을 직접 채택하지 않는다. 출처와 채택 판단은 연결된 Spec과 정식 소유 문서에서 확인한다.
