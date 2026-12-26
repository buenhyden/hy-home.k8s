---
title: "Platform PSA Restricted Expansion, Ingress NetworkPolicies, Istio v1 Mesh Hardening, and Documentation Reconciliation Execution"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0005-TSK-0005"
parent_ids: ["SPEC-0005-PLAN-0001"]
---

# Task: Platform PSA Restricted Expansion, Ingress NetworkPolicies, Istio v1 Mesh Hardening, and Documentation Reconciliation Execution

## 문서 개요

### 목적과 독자

This Task tracks execution, verification evidence, criterion decisions, and
handoff for `WORK-001` through `WORK-003` of
[SPEC-0005-PLAN-0001](../plan.md).

### 책임과 적용 범위

This Task owns execution state and observed verification evidence for
[SPEC-0005](../spec.md). The change contract stays in [SPEC-0005](../spec.md)
and the work order stays in [SPEC-0005-PLAN-0001](../plan.md).

## 내용 계약

### 입력과 전제

Branch `feat/psa-8of10-ingress-np-istio-v1-and-doc-sync` starts from `main` at
`ee98a2eb`. On `2026-12-26`, following an interactive `/grill-me` review, the
operator authorized implementing `SPEC-0005` across chained PRs (PR 1:
implementation, documentation reconciliation, static/unit validation, Hosted
CI, `--merge`, and live verification; PR 2: `SPEC-0005` `approved` +
`in-progress` with PR 1 Hosted CI and live evidence; PR 3: `SPEC-0005`
`completed` with operator acceptance).

### 본문과 규칙

#### Scope

##### Objective and Parent

Execute `WORK-001`, `WORK-002`, and `WORK-003` of
[SPEC-0005-PLAN-0001](../plan.md) for criteria `AC-0001` through `AC-0004` of
[SPEC-0005](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: `docs/03.specs/`, `docs/02.architecture/`, `docs/05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md`, `gitops/`, `infrastructure/verify/`, `scripts/validation/platform/assurance.py`, `scripts/validate-infrastructure-contracts.sh`, `tests/test_infrastructure_tempfiles.py`
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `.github/`, `.agents/hooks.json`, `policy/`, `infrastructure/k3d/k3d-cluster.yaml`, and any path outside `hy-home.k8s`
- **Approval Required**: operator `/grill-me` authorization (`2026-12-26`) covers `SPEC-0005` implementation, PR creation, `--merge` after Hosted CI, branch cleanup, read-only live verification, and follow-up approval/completion PRs.
- **Static Validation**: `scripts/qa.py staged`, `bash scripts/validate-infrastructure-contracts.sh`, `scripts/run-contract-tests.py --root . --suite cluster-gate`, `scripts/validate-document-lifecycle.py --mode ci`
- **Live Validation**: read-only `kubectl` inspection, 5/5 HTTPS `200` checks, cert-manager/ESO webhook dry-runs, and `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh`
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

Initial Task scaffold created in `draft` state alongside `SPEC-0005` (`draft`).

##### Blockers and Decisions

- `infrastructure/k3d/k3d-cluster.yaml`, `SPEC-0001`, and cluster rebuild
  remain deferred until `t1` (`2026-12-27T10:03:58+09:00`, `RUN-0001`).
- `argocd` namespace intentionally stays on `audit`/`warn: restricted` to
  prevent Argo CD self-lockout (`POL-0001 GITOPS-R022`).
- `istio-system` retains its existing `kiali` Ingress `NetworkPolicy` without a
  blanket `podSelector: {}` Ingress policy to preserve `istiod` and
  host-network `istio-cni-node` availability.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | NOT_RUN | EVD-001 |
| WORK-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | NOT_RUN | EVD-002 |
| WORK-003 | [AC-0004](../spec.md#criteria) | NOT_RUN | EVD-003 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | `SPEC-0005` package and reconciled docs (`inc-2026-0002`, `PROD-ADR-0009`, `AD-0003`, READMEs) | `hyhome-validation` venv | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py staged` | none | NOT_RUN | Pending | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-002 | automated | Modified `gitops/` manifests and `assurance.py` `KNOWN_CR` | `hyhome-validation` venv | `qa.py staged`, `validate-infrastructure-contracts.sh` | none | NOT_RUN | Pending | true | none |
| EVD-003 | [AC-0004](../spec.md#criteria) | WORK-003 | automated | `verify-network-policies.sh`, `verify-cluster.sh`, unit tests, PR CI, and live cluster | `cluster-gate`, GitHub Actions, `run-all.sh` | `run-contract-tests.py --suite cluster-gate`, `gh pr checks`, `run-all.sh` | none | NOT_RUN | Pending | true | none |

##### Resolution Links

Pending execution; `EVD-004` through `EVD-006` will resolve `EVD-001` through `EVD-003`.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | undecided | pending | EVD-001 | Pending verification | none | platform | none |
| [AC-0002](../spec.md#criteria) | undecided | pending | EVD-002 | Pending verification | none | platform | none |
| [AC-0003](../spec.md#criteria) | undecided | pending | EVD-002 | Pending verification | none | platform | none |
| [AC-0004](../spec.md#criteria) | undecided | pending | EVD-003 | Pending verification | none | platform | none |

##### Remaining Conditions

Execute `WORK-001` through `WORK-003`, verify static QA, Hosted CI, and live
post-merge reconciliation, then promote `SPEC-0005` to `approved` and
`completed` with operator acceptance.

#### Handoff

##### Promotion Receipt

The Plan promotes no new durable contract (`none`); durable owners
(`PROD-ADR-0009`, `AD-0003`, `inc-2026-0002`, READMEs) are updated in place.

##### Next Owner

- **Snapshot**: Initial `SPEC-0005` scaffold created on `2026-12-26` from `main` `ee98a2eb`.
- **Next owner**: `platform` (implement PR 1, verify live, then promote `SPEC-0005` through `approved` and `completed`).

## 적용과 확인

### 적용 방법

Append observed static QA, Hosted CI, and live verification evidence rows as
`WORK-001` through `WORK-003` execute.

### 확인 기준

Static checks verify repository contracts and unit tests; Hosted CI verifies PR
checks; live `run-all.sh`, HTTPS probes, and webhook checks verify post-merge
reconciliation.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0005-PLAN-0001](../plan.md) |
| cites | [SPEC-0005](../spec.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
