---
title: "Workload Zero-Trust, Kine Object Hygiene, Alloy Modernization, and Live Guardrail Verification Execution"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0004-TSK-0004"
parent_ids: ["SPEC-0004-PLAN-0001"]
---

# Task: Workload Zero-Trust, Kine Object Hygiene, Alloy Modernization, and Live Guardrail Verification Execution

## 문서 개요

### 목적과 독자

This Task tracks execution, verification evidence, criterion decisions, and
handoff for `WORK-001` through `WORK-003` of
[SPEC-0004-PLAN-0001](../plan.md).

### 책임과 적용 범위

This Task owns execution state and observed verification evidence for
[SPEC-0004](../spec.md). The change contract stays in [SPEC-0004](../spec.md)
and the work order stays in [SPEC-0004-PLAN-0001](../plan.md).

## 내용 계약

### 입력과 전제

Branch `feat/zero-trust-kine-hygiene-and-alloy-v1-22` starts from `main` at
`a3d0a811`. On `2026-12-26`, following an interactive `/grill-me` review, the
operator authorized implementing `SPEC-0004` across 2 chained PRs (PR 1:
implementation, static/unit validation, Hosted CI, `--merge`, and live
verification; PR 2: `SPEC-0004` `approved` promotion with live evidence).

### 본문과 규칙

#### Scope

##### Objective and Parent

Execute `WORK-001`, `WORK-002`, and `WORK-003` of
[SPEC-0004-PLAN-0001](../plan.md) for criteria `AC-0001` through `AC-0004` of
[SPEC-0004](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: `docs/03.specs/`, `gitops/README.md`, `gitops/apps/root/`, `gitops/clusters/local/`, `gitops/platform/monitoring/`, `gitops/workloads/adminer/rollout.yaml`, `examples/sample-app/rollout.yaml`, `infrastructure/verify/`, `scripts/validate-infrastructure-contracts.sh`, `tests/test_infrastructure_tempfiles.py`
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `.github/`, `.agents/hooks.json`, `policy/`, `infrastructure/k3d/k3d-cluster.yaml`, and any path outside `hy-home.k8s`
- **Approval Required**: operator `/grill-me` authorization (`2026-12-26`) covers `SPEC-0004` implementation, PR creation, `--merge` after Hosted CI, branch cleanup, read-only live verification, and PR 2 `approved` promotion.
- **Static Validation**: `alloy validate`, `scripts/qa.py staged`, `bash scripts/validate-infrastructure-contracts.sh`, `scripts/run-contract-tests.py --root . --suite cluster-gate`, `scripts/validate-document-lifecycle.py --mode ci`
- **Live Validation**: read-only `kubectl` inspection and `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh`
- **Secret / Vault Handling**: no secret value, token, or kubeconfig content is read or written
- **Rollback Plan**: revert the merge commit on `main` so Argo CD restores prior manifests
- **Evidence Location**: this Task

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | draft | none |
| WORK-002 | WORK-002 | platform | draft | none |
| WORK-003 | WORK-003 | platform | draft | none |

Initialized `SPEC-0004`, `SPEC-0004-PLAN-0001`, `SPEC-0004-TSK-0004`, and
`docs/03.specs/README.md` entry.

##### Blockers and Decisions

- `infrastructure/k3d/k3d-cluster.yaml` and operator-approved `helm upgrade`
  for Argo CD/MetalLB remain deferred until `t1`
  (`2026-12-27T10:03:58+09:00`, `RUN-0001`).
- Istio `AuthorizationPolicy` and Ingress-direction `NetworkPolicy` manifests
  remain deferred to a separate follow-up Spec.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | NOT_RUN | Pending static QA |
| WORK-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | NOT_RUN | Pending manifest edits and static QA |
| WORK-003 | [AC-0004](../spec.md#criteria) | NOT_RUN | Pending verifier, unit tests, CI, and live verification |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | `SPEC-0004` package and `docs/03.specs/README.md` | `hyhome-validation` venv | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` | none | NOT_RUN | Pending | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-002 | automated | Modified `gitops/` and `examples/` manifests | `grafana/alloy:v1.22.0`, `hyhome-validation` venv | `alloy validate`, `qa.py staged`, `validate-infrastructure-contracts.sh` | none | NOT_RUN | Pending | true | none |
| EVD-003 | [AC-0004](../spec.md#criteria) | WORK-003 | automated | `verify-cluster.sh`, unit tests, PR CI, and live cluster | `cluster-gate`, GitHub Actions, `run-all.sh` | `run-contract-tests.py --suite cluster-gate`, `gh pr checks`, `run-all.sh` | none | NOT_RUN | Pending | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Commit `da6d0dc` (`SPEC-0004` package and `docs/03.specs/README.md`) | `hyhome-validation` venv (`staged-qa` 7/7) | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` | 0 | PASS | Local output, 2026-12-26: document contract registry, lifecycle, links, profiles, style, and nonstyle checks PASS on `da6d0dc` | true | EVD-001 |
| EVD-005 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-002 | automated | Commit `c267071` (27 files: `automountServiceAccountToken: false` on `adminer`/`sample-app`, `revisionHistoryLimit: 3` across owned Deployments/Rollouts/Argo CD Applications, `grafana/alloy:v1.22.0`, `gitops/README.md`) | `grafana/alloy:v1.22.0`, `hyhome-validation` venv (`staged-qa`) | `alloy validate`, `qa.py staged`, `validate-infrastructure-contracts.sh` | 0 | PASS | Local output, 2026-12-26: `alloy validate` on `grafana/alloy:v1.22.0` PASS, `staged-qa` PASS on `c267071`, `validate-infrastructure-contracts.sh` PASS | true | EVD-002 |

##### Resolution Links

`EVD-004` closes `EVD-001` and `EVD-005` closes `EVD-002`; `EVD-003` closes in PR 2 after PR 1 Hosted CI and live `CHECK_PLATFORM_GUARDRAILS=true` verification.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0002](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0003](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0004](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |

##### Remaining Conditions

- Complete `WORK-001` through `WORK-003`, pass local static QA and Hosted CI,
  merge PR 1, verify live cluster sync, and promote `SPEC-0004` to `approved`
  in PR 2.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract (`none`).

##### Next Owner

- **Snapshot**: branch `feat/zero-trust-kine-hygiene-and-alloy-v1-22`, base `main` (`a3d0a811`).
- **Next owner**: `platform` to execute `WORK-002` and `WORK-003`.

## 적용과 확인

### 적용 방법

Append observed static QA, Hosted CI, and live verification evidence rows as
`WORK-001` through `WORK-003` complete.

### 확인 기준

Static checks verify repository contracts and unit tests; Hosted CI verifies PR
checks; live `run-all.sh` with `CHECK_PLATFORM_GUARDRAILS=true` verifies
post-merge reconciliation.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0004-PLAN-0001](../plan.md) |
| cites | [SPEC-0004](../spec.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
