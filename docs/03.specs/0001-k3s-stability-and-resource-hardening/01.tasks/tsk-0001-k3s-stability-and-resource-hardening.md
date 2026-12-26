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
handoff for `WORK-001` through `WORK-004` of
[SPEC-0001-PLAN-0001](../plan.md).

### 책임과 적용 범위

This Task owns execution state, observed repository-static and live
verification evidence, and `t1` deferral records for [SPEC-0001](../spec.md).
The change contract stays in [SPEC-0001](../spec.md) and the work order stays
in [SPEC-0001-PLAN-0001](../plan.md).

## 내용 계약

### 입력과 전제

Branch `fix/k3s-stability-and-resource-hardening` started from `main` at
`26762f46`. On `2026-12-26`, following operator `/grill-me` review and explicit
live-rollout authorization, PR #612 (`b2c455a4`) merged to `main` after Hosted
CI passed, in-place control-plane isolation and resource hardening were applied
and verified live on `k3d-hyhome` (`EVD-008`, `EVD-009`), and `SPEC-0001` /
`SPEC-0001-PLAN-0001` entered `approved` in PR #615 (`d498c3e0`). Datastore
selection (`SQLite` vs `--cluster-init`) and cluster rebuild remain deferred
until `t1` (`2026-12-27T10:03:58+09:00`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Execute `WORK-001` through `WORK-004` of
[SPEC-0001-PLAN-0001](../plan.md) for criteria `AC-0001` through `AC-0004` of
[SPEC-0001](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: `docs/03.specs/0001-k3s-stability-and-resource-hardening/`, `docs/03.specs/README.md`, `docs/05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md`, `docs/05.operations/04.incidents/README.md`, `docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md`, `infrastructure/k3d/k3d-cluster.yaml`, `infrastructure/argocd/values-local.yaml`, `infrastructure/bootstrap-local.sh`, `infrastructure/verify/verify-cluster.sh`, `gitops/apps/root/`, `scripts/validate-infrastructure-contracts.sh`, `tests/`
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `.github/`, `.agents/hooks.json`, `policy/`, and any workspace outside `hy-home.k8s`
- **Approval Required**: operator `/grill-me` authorizations (`2026-12-26`) covered feature-branch authoring, PR #612 merge (`b2c455a4`), operator-approved `kubectl taint`, operator-approved `helm upgrade` (`argocd` rev 2 / `metallb` rev 4), and live `run-all.sh` verification. Cluster rebuild and `--cluster-init` remain deferred until `t1` completes.
- **Static Validation**: `scripts/qa.py quick`, commit-hook `scripts/qa.py staged`, `bash scripts/validate-infrastructure-contracts.sh`, `bash scripts/validate-gitops-structure.sh`, `bash scripts/validate-k8s-manifests.sh .`, `bash scripts/check-secret-handling.sh .`, `bash scripts/validate-policy-gates.sh .`, `bash -n infrastructure/bootstrap-local.sh`, offline `helm template`, `cluster-gate`
- **Live Validation**: completed for PR #612 in-place rollout (`EVD-009`, `run-all.sh` 6/6 PASS); 72-hour post-SSD stability and `t1` datastore decision remain open with operator
- **Secret / Vault Handling**: no secret value, token, or kubeconfig content is read or written
- **Rollback Plan**: untaint `k3d-hyhome-server-0`, roll back `argocd` / `metallb` Helm releases, and revert `b2c455a4`
- **Evidence Location**: this Task

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | ready | none |
| WORK-002 | WORK-002 | platform | ready | none |
| WORK-003 | WORK-003 | platform | ready | none |
| WORK-004 | WORK-004 | platform | ready | none |

Completed `WORK-001` (`7890a48`), `WORK-002` (`c79d92e`), `WORK-003`
(`bb10b73`), and `WORK-004`, merged PR #612 (`b2c455a4`) after Hosted CI
(`EVD-008`), and verified live in-place rollout (`EVD-009`). With `SPEC-0001`
and `SPEC-0001-PLAN-0001` approved on `main` (`d498c3e0`), Task rows advance
along the declared `draft -> ready` lifecycle edge while `t1` datastore
evaluation and 72-hour stability remain open operator conditions.

##### Blockers and Decisions

- Cluster rebuild and datastore selection (`SQLite` vs embedded etcd
  `--cluster-init`) remain deferred until the operator's 25-hour `k3s-db`
  write-rate measurement (`t1 = 2026-12-27T10:03:58+09:00`) finishes; canonical
  decision criteria and operator commands live in `RUN-0001`.
- External PostgreSQL Kine backend is excluded under `PROD-ADR-0015`.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | NOT_RUN | EVD-004 |
| WORK-002 | [AC-0002](../spec.md#criteria) | NOT_RUN | EVD-005 |
| WORK-003 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | NOT_RUN | EVD-006 |
| WORK-004 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | NOT_RUN | EVD-007, EVD-008, EVD-009 |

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
| EVD-008 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-004 | automated | PR #612 (`head=673762bd`, merged to `main` as `b2c455a4`) | GitHub Actions hosted runners and GitGuardian | `gh pr checks 612` and `gh pr merge 612 --merge` | 0 | PASS | Hosted CI 2026-12-26: `ci-summary` PASS (run `51878570856` / job `160392289351`), `style-pr` PASS (run `51878570837` / job `160392289142`), `label` PASS (run `51878570862` / job `160392289422`), `GitGuardian Security Checks` PASS | true | none |
| EVD-009 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-004 | automated | Live `k3d-hyhome` cluster after operator-approved `kubectl taint`, operator-approved `helm upgrade` (`argocd` rev 2, `metallb` rev 4), workload migration, and Argo CD sync of `b2c455a4` | `kubectl`, `helm`, `infrastructure/verify/run-all.sh` | `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` | 0 | PASS | Live output, 2026-12-26 11:31 KST: 4/4 nodes Ready, 22/22 Argo CD Applications `Synced/Healthy`, 0 non-ready pods, `metallb-frr-k8s` absent, all platform pods `Burstable`, 6/6 verify scripts PASS (`[PASS] all verification scripts completed`) | true | none |

##### Resolution Links

`EVD-004` closes `EVD-001`, `EVD-005` closes `EVD-002`, and `EVD-006` closes `EVD-003`. `EVD-008` and `EVD-009` record Hosted CI and live in-place rollout verification after PR #612 merge (`b2c455a4`). No earlier failure is open.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0002](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0003](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0004](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |

##### Remaining Conditions

- Operator completion of 25-hour `k3s-db` write-rate baseline (`t1`), host SSD
  bind mount (`/srv/k3d-hyhome/server-db`), and final datastore decision
  (SQLite vs embedded etcd `--cluster-init`).
- Operator criterion acceptance and 72-hour `k3d-hyhome-server-0` stability
  verification before closing `inc-2026-0002` (`mitigated` → `resolved`) and
  exiting `SPEC-0001`.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract (`none`); `inc-2026-0002` is tracked separately as an operational incident record (`mitigated`).

##### Next Owner

- **Snapshot**: PR #612 merged to `main` (`b2c455a4`); live in-place rollout verified on `k3d-hyhome` (`2026-12-26 11:31 KST`).
- **Lane results**: local repo-static (`EVD-004`–`EVD-007` PASS); hosted CI (`EVD-008` PASS); live runtime (`EVD-009` PASS, `run-all.sh` 6/6 PASS, 22/22 `Synced/Healthy`).
- **Next owner**: `operator` to complete `t1` datastore decision, host SSD bind mount (`/srv/k3d-hyhome/server-db`), 72-hour stability confirmation, and final criterion acceptance.

## 적용과 확인

### 적용 방법

PR #612 (`b2c455a4`) static and live in-place rollout evidence is recorded in
`EVD-004` through `EVD-009`. Advance this Task (`ready -> in-progress ->
completed`) after the operator completes the `t1` datastore decision
(`RUN-0001`), host SSD bind mount (`/srv/k3d-hyhome/server-db`), and 72-hour
`k3d-hyhome-server-0` stability confirmation.

### 확인 기준

Static checks verify repository files and staged commits; Hosted CI verifies
PR #612 checks (`EVD-008`); live `run-all.sh` verifies in-place isolation and
reconciliation (`EVD-009`); `t1` datastore decision and 72-hour stability
remain open with the operator.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0001-PLAN-0001](../plan.md) |
| cites | [SPEC-0001](../spec.md) |
| cites | [inc-2026-0002](../../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
