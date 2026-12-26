---
title: "Workload Zero-Trust, Kine Object Hygiene, Alloy Modernization, and Live Guardrail Verification Plan"
version: "0.2.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0004-PLAN-0001"
parent_ids: ["SPEC-0004"]
---

# Workload Zero-Trust, Kine Object Hygiene, Alloy Modernization, and Live Guardrail Verification Plan

## 문서 개요

### 목적과 독자

This Plan gives platform maintainers and reviewers the work order, checks,
risks, rollback sequence, and durable-owner promotion map for
[SPEC-0004](spec.md).

### 책임과 적용 범위

This Plan owns execution order, verification placement, risk mitigation, and
durable-owner promotion tracking. The change contract stays in
[SPEC-0004](spec.md) and observed execution evidence stays in
[SPEC-0004-TSK-0004](01.tasks/tsk-0004-zero-trust-kine-hygiene-and-observability-modernization.md).

## 내용 계약

### 입력과 전제

Branch `feat/zero-trust-kine-hygiene-and-alloy-v1-22` starts from `main`
(`a3d0a811`). During the `2026-12-26` `/grill-me` review, the operator
authorized the 4-pillar `SPEC-0004` delivery across 2 chained PRs (PR 1:
implementation, static/unit/live verification, and merge; PR 2: `SPEC-0004`
`approved` promotion with live evidence) while keeping `k3d-cluster.yaml` and
manual Helm upgrades untouched until `t1` (`2026-12-27T10:03:58+09:00`).

### 본문과 규칙

#### Overview

##### Outcome

Deliver four repository-static and live-verified platform modernizations:
1. `automountServiceAccountToken: false` and `revisionHistoryLimit: 3` on
   `adminer` and `examples/sample-app` Rollouts.
2. `revisionHistoryLimit: 3` on owned monitoring Deployments and all Argo CD
   Applications plus the `apps-generator` ApplicationSet template.
3. `grafana/alloy:v1.22.0` in `alloy-k8s-logs.yaml` (matching host Alloy) with
   updated `gitops/README.md`.
4. `CHECK_PLATFORM_GUARDRAILS=true` in `infrastructure/verify/verify-cluster.sh`,
   updated `infrastructure/verify/README.md`, unit tests in
   `tests/test_infrastructure_tempfiles.py`, and static guards in
   `scripts/validate-infrastructure-contracts.sh`.

##### Constraints

Changes conform to `POL-0001` (`GITOPS-R020`, `GITOPS-R022`) and
`PROD-ADR-0009`. No cluster rebuild, `k3d-cluster.yaml` edit, operator-approved
`helm upgrade`, or secret access occurs.

###### Global Constraints

The [Spec scope](spec.md#scope) applies to every work unit. Every commit runs
through active `scripts/githooks` without `--no-verify`.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| Disabling `automountServiceAccountToken` breaks Istio sidecar token injection | Verified `istio-sidecar-injector` injects its own projected `istio-token` volume (`audience: istio-ca`) independently; `adminer` Argo Rollout canary automatically aborts on any failure | platform |
| `grafana/alloy:v1.22.0` rejects existing River config | Pre-validated `config.alloy` directly inside `grafana/alloy:v1.22.0` (`alloy validate` PASS); `startupProbe` guards rollout | platform |
| Adding `CHECK_PLATFORM_GUARDRAILS` breaks existing `verify-cluster.sh` tests | Gate new checks behind opt-in `CHECK_PLATFORM_GUARDRAILS=true` (default `false`) and add dedicated pass/fail unit tests in `tests/test_infrastructure_tempfiles.py` | platform |

###### Escalation

Stop and escalate to the operator if any static validator, Hosted CI gate, or
live Argo CD sync fails unexpectedly.

#### Dependencies

##### Prerequisites

- Clean `main` base (`a3d0a811`) with `SPEC-0002` and `SPEC-0003` completed.
- Prepared validation venv at `$HOME/.venvs/hyhome-validation`.

##### Shared Resources

- `docs/03.specs/README.md`, `gitops/README.md`,
  `infrastructure/verify/README.md`, and
  `scripts/validate-infrastructure-contracts.sh`.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Author `SPEC-0004` package (`spec.md`, `plan.md`, `tsk-0004`) and update `docs/03.specs/README.md` | None | [Task](01.tasks/tsk-0004-zero-trust-kine-hygiene-and-observability-modernization.md) | `qa.py staged` |
| WORK-002 | [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Set `automountServiceAccountToken: false` on workload Rollouts, `revisionHistoryLimit: 3` on Deployments/Rollouts/Argo CD Applications, and upgrade `grafana/alloy` to `v1.22.0` + `gitops/README.md` | WORK-001 | [Task](01.tasks/tsk-0004-zero-trust-kine-hygiene-and-observability-modernization.md) | `alloy validate`, `qa.py staged`, `validate-infrastructure-contracts.sh` |
| WORK-003 | [AC-0004](spec.md#criteria) | Add `CHECK_PLATFORM_GUARDRAILS=true` to `verify-cluster.sh`, update `infrastructure/verify/README.md`, add static guards and `cluster-gate` unit tests, merge PR after Hosted CI, and verify live cluster | WORK-002 | [Task](01.tasks/tsk-0004-zero-trust-kine-hygiene-and-observability-modernization.md) | `cluster-gate`, Hosted CI, live `run-all.sh` |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Authored `SPEC-0004` package and updated `docs/03.specs/README.md` | none | platform | `docs/03.specs/` | AC-0001 | CHK-STATIC |
| WORK-002 | Workload SA token minimization, Kine `revisionHistoryLimit: 3`, and Alloy `v1.22.0` | WORK-001 | platform | `gitops/`, `examples/sample-app/rollout.yaml` | AC-0002, AC-0003 | CHK-STATIC |
| WORK-003 | Live guardrail verifier, static guards, unit tests, Hosted CI, and live verification | WORK-002 | platform | `infrastructure/verify/`, `scripts/validate-infrastructure-contracts.sh`, `tests/test_infrastructure_tempfiles.py`, `docs/03.specs/0004-zero-trust-kine-hygiene-and-observability-modernization/` | AC-0004 | CHK-STATIC, CHK-CI, CHK-LIVE |

###### Change and Rollback

- Revert the PR merge commit on `main`; Argo CD automatically restores prior
  Alloy image, `automountServiceAccountToken`, and `revisionHistoryLimit`
  settings.

##### Dependency Edges

`WORK-001` establishes the Spec package before `WORK-002` updates GitOps
manifests and `WORK-003` adds live verifier coverage, static contract guards,
and unit tests.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | `alloy validate`, `qa.py staged`, `validate-infrastructure-contracts.sh`, and `cluster-gate` pass | Working tree and staged index | Local static checks only | Before each commit | Command exit 0 |
| CHK-CI | GitHub Actions PR checks pass | PR head | Hosted runners | Before `--merge` | PR URL, SHA, run IDs |
| CHK-LIVE | Live `alloy:v1.22.0`, `adminer` without SA mount, 22/22 `Synced/Healthy`, `run-all.sh` (`CHECK_PLATFORM_GUARDRAILS=true`) 6/6 PASS | Live `k3d-hyhome` | Read-only live verification | After merge | `kubectl` and `run-all.sh` |

##### Evidence Plan

Record observed static QA results in
[SPEC-0004-TSK-0004](01.tasks/tsk-0004-zero-trust-kine-hygiene-and-observability-modernization.md)
before PR merge and append Hosted CI and live verification evidence in PR 2
alongside `SPEC-0004` `approved` promotion.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

`gitops/README.md` updates the current raw platform Alloy image pin, and
`infrastructure/verify/README.md` documents `CHECK_PLATFORM_GUARDRAILS=true`.

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` on
`feat/zero-trust-kine-hygiene-and-alloy-v1-22`, merge PR 1 after Hosted CI
passes, verify live reconciliation, and promote `SPEC-0004` to `approved` in
PR 2.

### 확인 기준

All static QA gates, `cluster-gate` unit tests, Hosted CI checks, and live
`run-all.sh` (`CHECK_PLATFORM_GUARDRAILS=true`) checks pass.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0004](spec.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
