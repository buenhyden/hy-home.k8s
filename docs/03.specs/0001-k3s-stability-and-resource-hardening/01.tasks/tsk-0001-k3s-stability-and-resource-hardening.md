---
title: "K3s Stability and Platform Resource Hardening Execution"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0001-TSK-0001"
parent_ids: ["SPEC-0001-PLAN-0001"]
---

# Task: K3s Stability and Platform Resource Hardening Execution

## 문서 개요

### 목적과 독자

This Task tracks execution, verification evidence, criterion decisions, and
handoff for `WORK-001`, `WORK-002`, and `WORK-003` of
[SPEC-0001-PLAN-0001](../plan.md).

### 책임과 적용 범위

This Task owns execution state, observed repository-static evidence, and live
deferral records for [SPEC-0001](../spec.md). The change contract stays in
[SPEC-0001](../spec.md) and the work order stays in
[SPEC-0001-PLAN-0001](../plan.md).

## 내용 계약

### 입력과 전제

Branch `fix/k3s-stability-and-resource-hardening` starts from `main` at
`26762f46`. On `2026-12-26` (request `8f1d264490b0922e`), the operator
completed an interactive `/grill-me` alignment and authorized implementing
`inc-2026-0002`, Stage 03 documentation, `infrastructure/` stabilization
changes, and `gitops/apps/root/` resource hardening on this local feature
branch with logical commits, while deferring live cluster mutation,
`--cluster-init`, push, PR creation, and merge until the 25-hour `k3s-db`
measurement (`t1`) completes.

### 본문과 규칙

#### Scope

##### Objective and Parent

Execute `WORK-001`, `WORK-002`, and `WORK-003` of
[SPEC-0001-PLAN-0001](../plan.md) for criteria `AC-0001` through `AC-0004` of
[SPEC-0001](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: `docs/03.specs/0001-k3s-stability-and-resource-hardening/`, `docs/03.specs/README.md`, `docs/05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md`, `docs/05.operations/04.incidents/README.md`, `infrastructure/k3d/k3d-cluster.yaml`, `infrastructure/argocd/values-local.yaml`, `infrastructure/bootstrap-local.sh`, `gitops/apps/root/platform-cert-manager-app.yaml`, `gitops/apps/root/platform-external-secrets-operator-app.yaml`, `gitops/apps/root/platform-traefik-app.yaml`
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `.github/`, `.agents/hooks.json`, `policy/`, and live cluster state
- **Approval Required**: operator request `8f1d264490b0922e` (`2026-12-26`, Antigravity `/grill-me` session) authorizes feature-branch authoring, local static QA, and local logical commits. Push, PR creation, merge to `main`, live operator-approved `kubectl taint`, operator-approved `helm upgrade`, and cluster rebuild remain unapproved and deferred until `t1` completes.
- **Static Validation**: `scripts/qa.py quick`, commit-hook `scripts/qa.py staged`, `bash scripts/validate-infrastructure-contracts.sh`, `bash scripts/validate-gitops-structure.sh`, `bash scripts/validate-k8s-manifests.sh .`, `bash scripts/check-secret-handling.sh .`, `bash scripts/validate-policy-gates.sh .`, `bash -n infrastructure/bootstrap-local.sh`, offline `helm template`
- **Live Validation**: DEFER until operator completes 25-hour `k3s-db` write-rate baseline (`t1`) and approves live rollout
- **Secret / Vault Handling**: no secret value, token, or kubeconfig content is read or written
- **Rollback Plan**: revert feature-branch commits; if later applied live, untaint `k3d-hyhome-server-0` and run `helm rollback`
- **Evidence Location**: this Task

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | draft | none |
| WORK-002 | WORK-002 | platform | draft | none |
| WORK-003 | WORK-003 | platform | draft | none |
| WORK-004 | WORK-004 | platform | draft | none |

Prepared `inc-2026-0002`, `SPEC-0001`, `SPEC-0001-PLAN-0001`, `SPEC-0001-TSK-0001`,
and README navigation updates (`7890a48`), applied `infrastructure/`
stabilization and resource bounds (`c79d92e`), and applied `gitops/apps/root/`
platform resource bounds (`bb10b73`) on branch
`fix/k3s-stability-and-resource-hardening` (base `main` `26762f46`). Work item
rows remain `draft` pending operator Spec/Plan approval and `t1` datastore
decision.

##### Blockers and Decisions

- Live cluster mutation (operator-approved `kubectl taint`, operator-approved `helm upgrade`, or rebuild) and
  datastore selection (SQLite vs embedded etcd `--cluster-init`) are deferred
  until the operator's 25-hour `k3s-db` write-rate measurement (`t1`) finishes.
- External PostgreSQL Kine backend is excluded under `PROD-ADR-0015`.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | NOT_RUN | Pending static QA |
| WORK-002 | [AC-0002](../spec.md#criteria) | NOT_RUN | Pending infrastructure edits and static QA |
| WORK-003 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | NOT_RUN | Pending GitOps edits and static QA |
| WORK-004 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | NOT_RUN | Pending static QA |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree on `fix/k3s-stability-and-resource-hardening` | `hyhome-validation` venv | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` | none | NOT_RUN | Pending | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria) | WORK-002 | automated | Modified `infrastructure/` files | bash, helm, validators | `bash -n infrastructure/bootstrap-local.sh` and `bash scripts/validate-infrastructure-contracts.sh` | none | NOT_RUN | Pending | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-003 | automated | Modified `gitops/` files and staged index | `hyhome-validation` venv | `qa.py quick` and commit-hook `staged-qa` | none | NOT_RUN | Pending | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree of 12 changed paths before commit `7890a48` (base `26762f46`) | `hyhome-validation` venv (`qa.py quick`, 17 gates) | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` | 0 | PASS | Local output, 2026-12-26: 17/17 affected gates PASS including `document-lifecycle`, `links-and-owners`, `markdown-profiles`, `repository-quality` | true | EVD-001 |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-002 | automated | Commit `c79d92e` (`infrastructure/k3d/k3d-cluster.yaml`, `infrastructure/argocd/values-local.yaml`, `infrastructure/bootstrap-local.sh`) | bash, helm (`argo-cd 10.4.0`, `metallb 0.16.1`), `validate-infrastructure-contracts.sh` | `bash -n infrastructure/bootstrap-local.sh` and `bash scripts/validate-infrastructure-contracts.sh` | 0 | PASS | Local output, 2026-12-26: `bash -n`, offline `helm template` (Argo CD + MetalLB L2-only), and `validate-infrastructure-contracts.sh` PASS; `staged-qa` hook PASS on `c79d92e` | true | EVD-002 |
| EVD-006 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-003 | automated | Commit `bb10b73` (`platform-cert-manager-app.yaml`, `platform-external-secrets-operator-app.yaml`, `platform-traefik-app.yaml`) and staged indexes of `7890a48`, `c79d92e`, `bb10b73` | `hyhome-validation` venv, `conftest`, active `scripts/githooks` | `qa.py quick` and commit-hook `staged-qa` | 0 | PASS | Local output, 2026-12-26: `validate-gitops-structure.sh`, `validate-k8s-manifests.sh`, `check-secret-handling.sh`, `validate-policy-gates.sh` (1620/1620), `qa.py quick` (17/17), and `staged-qa` + `commitizen` hooks PASS on `7890a48`, `c79d92e`, `bb10b73` | true | EVD-003 |
| EVD-007 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-004 | automated | Working tree of 12 `WORK-004` paths (`istio-cni`, `kiali`, `validate-infrastructure-contracts.sh`, `verify-cluster.sh`, `test_infrastructure_tempfiles.py`, `inc-2026-0002`, `RUN-0001`, READMEs, `SPEC-0001` package) | `hyhome-validation` venv (`qa.py quick`, 21 gates; `cluster-gate`, 105 tests) | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` | 0 | PASS | Local output, 2026-12-26: 21/21 affected gates PASS (`validate-infrastructure-contracts.sh`, `cluster-gate` 8 modules / 105 tests, `document-lifecycle`, `repository-quality`, `policy-gates`, `links-and-owners`, `markdown-profiles`) | true | none |

##### Resolution Links

`EVD-004` closes `EVD-001`, `EVD-005` closes `EVD-002`, and `EVD-006` closes `EVD-003`. No earlier failure is open.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0002](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0003](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0004](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |

##### Remaining Conditions

- Static QA execution across `WORK-001`, `WORK-002`, and `WORK-003`.
- Operator completion of 25-hour `k3s-db` write-rate baseline (`t1`) and
  decision on SQLite vs embedded etcd (`--cluster-init`).
- Operator review, acceptance, merge, and live verification after `t1`.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract (`none`); `inc-2026-0002` is tracked separately as an operational incident record.

##### Next Owner

- **Snapshot**: branch `fix/k3s-stability-and-resource-hardening`, base `main` (`26762f46`), verified implementation commits `7890a48`, `c79d92e`, `bb10b73`.
- **Risk class**: `medium` (reversible infrastructure bootstrap and Helm resource limit changes on a feature branch; no secret, workflow, or live cluster mutation). Core-diff checklist completed over exact branch diffs with no unresolved `BLOCK` findings.
- **Lane results**: local repo-static (`qa.py quick` 17/17 PASS, commit-hook `staged-qa` + `commitizen` PASS on all implementation commits); hosted CI (`NOT_RUN` — unpushed); live runtime (`DEFER` — held until 25-hour `k3s-db` `t1` measurement completes).
- **Next owner**: `operator` to complete `t1`, decide SQLite vs embedded etcd (`--cluster-init`), review/approve `SPEC-0001`/`PLAN-0001` and criteria, and authorize push/PR/merge and live rollout.

## 적용과 확인

### 적용 방법

Update this Task as `WORK-001` through `WORK-003` execute and record exact
static QA evidence rows while keeping live validation `DEFER` until `t1`.

### 확인 기준

Static checks verify repository files and staged commits only; live cluster
taint, Helm upgrade, and 72-hour stability remain `DEFER` until after `t1`.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0001-PLAN-0001](../plan.md) |
| cites | [SPEC-0001](../spec.md) |
| cites | [inc-2026-0002](../../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
