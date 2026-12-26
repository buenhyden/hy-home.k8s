---
title: "03.specs"
version: "1.0.13"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-26"
---

# 03.specs

## 내용 계약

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
├── 0001-k3s-stability-and-resource-hardening/
├── 0002-platform-security-and-resource-guardrails/
├── 0003-workload-priority-and-sidecar-tuning/
├── 0004-zero-trust-kine-hygiene-and-observability-modernization/
├── 0005-psa-ingress-np-mesh-v1-and-doc-reconciliation/
├── 0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas/
├── AGENTS.md
├── CLAUDE.md
├── README.md
└── work-residue-ledger.json
```

현재 package는 다음과 같다. 상태와 인수 여부는 각 문서가 소유한다.

| Path | Purpose |
| --- | --- |
| [0001-k3s-stability-and-resource-hardening/](./0001-k3s-stability-and-resource-hardening/) | `k3d-hyhome` control-plane 격리, Kine 부하 감축 및 플랫폼 파드 리소스 하드닝 변경 패키지 (`SPEC-0001`). |
| [0002-platform-security-and-resource-guardrails/](./0002-platform-security-and-resource-guardrails/) | `apps`/`traefik` PSA `enforce: restricted`, 4개 네임스페이스 egress NetworkPolicy, `apps` 리소스 가드레일·`PriorityClass` 및 Kiali operator 튜닝 변경 패키지 (`SPEC-0002`). |
| [0003-workload-priority-and-sidecar-tuning/](./0003-workload-priority-and-sidecar-tuning/) | Istio 사이드카 리소스 적정화, `PriorityClass` 실전 배정, Traefik 폰홈 비활성화 및 `t1` 판정 매트릭스 반영 패키지 (`SPEC-0003`). |
| [0004-zero-trust-kine-hygiene-and-observability-modernization/](./0004-zero-trust-kine-hygiene-and-observability-modernization/) | 워크로드 SA 토큰 자동 마운트 차단, Kine 이력 경량화(`revisionHistoryLimit: 3`), Grafana Alloy `v1.22.0` 최신화 및 라이브 가드레일 검증 확장 패키지 (`SPEC-0004`). |
| [0005-psa-ingress-np-mesh-v1-and-doc-reconciliation/](./0005-psa-ingress-np-mesh-v1-and-doc-reconciliation/) | PSA `enforce: restricted` 8/10 확대, 잔여 Ingress NetworkPolicy 5종, Istio GA `v1`·`traefik` `Sidecar`, Headlamp `readOnlyRootFilesystem: true` 및 전수 문서 정합화 패키지 (`SPEC-0005`). |
| [0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas/](./0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas/) | `.kube-linter.yaml` 엄격화, Traefik TLS 1.2+·보안 응답 헤더, `apps` L7 `deny-all` 및 6개 플랫폼 네임스페이스 `ResourceQuota`/`LimitRange` 확대 패키지 (`SPEC-0006`). |
| [work-residue-ledger.json](./work-residue-ledger.json) | 열린 인계·충돌·채택·조사 잔여 항목을 포인터로만 담는 work residue ledger다. 실행 상태, 증거, 수용은 담지 않고 Task가 소유한다. 종결된 항목은 그 Task가 속한 package의 종료 commit까지 삭제한다. |
| [AGENTS.md](./AGENTS.md) | 이 stage에 적용되는 AI 에이전트 지시다. |
| [CLAUDE.md](./CLAUDE.md) | Claude가 그 지시를 불러오게 하는 한 줄 `@AGENTS.md` import다. |

완료된 package는 README를 갱신하고 지속 의무를 현재 소유 문서에 둔 채 tree를 떠나며, `Archived Lineage` 항목이나 `commit:path` 복구 증거를 요구하지 않는다.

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
7. Spec의 `Lifecycle Traceability` 표(Acceptance Criteria 아래)는 Requirement ID를 기준에 잇고, Plan의 `Work Breakdown` 표(Work Breakdown > Work Units 아래)는 각 work unit을 Task에 잇는다. Spec의 core `spec.checks` 표는 Verification Strategy 아래에, Plan의 core `plan.work_units` 표는 `Work Breakdown` 표 뒤에, core `plan.checks` 표는 Selected Checks 아래에 둔다.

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
- [Stage 99 양식 안내](../99.templates/README.md)
- [Archive Index](../98.archive/README.md)

###### Policy and Templates

정책과 template: 해당 없음 — 이 stage README는 정책과 template 링크를 관련 문서로 따로 나열하지 않는다.

##### Checks

1. 끝난 package는 지속 계약을 현재 소유 문서로 승격한 뒤 README를 갱신하고 tree를 떠난다. `Archived Lineage` 항목이나 `commit:path` 복구 증거는 요구하지 않는다. 삭제 전에는 [문서 수명주기 정책](../00.workspace/03.process/0003-document-lifecycle.md)의 처분 조건을 확인하며, 원본은 Git 이력에 남는다([WS-ADR-0008](../00.workspace/02.architecture/02.decisions/0008-unvalidated-archive.md)). 개별 단순 처분마다 새 Spec을 만들지 않는다.
2. 링크와 문서 profile 검사는 현재 트리만 확인한다. 인수와 live 동작은 각 Task의 실제 근거를 따른다.
