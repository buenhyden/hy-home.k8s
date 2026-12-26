---
title: "K3s Stability and Platform Resource Hardening Plan"
version: "0.2.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0001-PLAN-0001"
parent_ids: ["SPEC-0001"]
---

# K3s Stability and Platform Resource Hardening Implementation Plan

## 문서 개요

### 목적과 독자

This Plan gives platform maintainers and reviewers the work order, checks,
risks, rollback sequence, and durable-owner promotion map for
[SPEC-0001](spec.md).

### 책임과 적용 범위

This Plan owns execution order, verification placement, risk mitigation, and
durable-owner promotion tracking. The change contract stays in
[SPEC-0001](spec.md) and observed execution evidence stays in
[SPEC-0001-TSK-0001](01.tasks/tsk-0001-k3s-stability-and-resource-hardening.md).

## 내용 계약

### 입력과 전제

Branch `fix/k3s-stability-and-resource-hardening` starts from `main` at
`26762f46`. On `2026-12-26`, the operator approved implementing `inc-2026-0002`,
Stage 03 documentation, infrastructure stabilization changes, and GitOps
platform resource hardening on this feature branch with local logical commits,
while keeping `main` untouched and deferring live application and
`--cluster-init` until the 25-hour `k3s-db` write-rate measurement (`t1`)
finishes.

### 본문과 규칙

#### Overview

##### Outcome

Deliver reviewed, verified repository changes on
`fix/k3s-stability-and-resource-hardening` (merged via PR #612 `b2c455a4` and
applied in-place on `k3d-hyhome` per operator approval) covering:
1. `inc-2026-0002` incident record (`detected` → `investigating` → `mitigated`)
   and index update.
2. Control-plane taint (`k3d-cluster.yaml`), Argo CD `180s` reconciliation +
   5-component resource bounds (`values-local.yaml`), and MetalLB L2-only +
   controller/speaker resource bounds (`bootstrap-local.sh`).
3. Platform Application Helm resource bounds for `cert-manager`,
   `external-secrets-operator`, `traefik`, `istio-cni`, and `kiali`.

Excluded: cluster rebuild and `--cluster-init` datastore switch (pending the
`t1` `2026-12-27T10:03:58+09:00` decision gate and 72-hour stability
confirmation).

##### Constraints

Changes conform to `PROD-ADR-0013`, `PROD-ADR-0014`, `PROD-ADR-0015`,
`PROD-ADR-0018`, `PROD-ADR-0022`, and `POL-0001` (`GITOPS-R020` single-host
resource budget). No secret values are read or committed.

###### Global Constraints

The [Spec scope](spec.md#scope) applies to every work unit. Every commit runs
through the active `scripts/githooks` chain without `--no-verify`.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| Tainting `server-0` blocks required DaemonSets | Verified live tolerations on `istio-cni-node` and `metallb-speaker`; verify live pod placement after `t1` | platform |
| Disabling MetalLB `frr-k8s` breaks L2 Service IP allocation | Verified rendered manifests with `helm template metallb/metallb --version 0.16.1 --set frrk8s.enabled=false --set speaker.frr.enabled=false` retaining `metallb-controller`, `metallb-speaker`, and L2 CRDs; verify `10.250.0.240` live after `t1` | platform |
| Memory limits cause OOM on platform controllers under load | Sized above observed live usage (e.g., `argocd-application-controller` 353Mi actual → 512Mi/1Gi limit; `repo-server` 59Mi → 128Mi/512Mi); rollback via `helm rollback` or Git revert | platform |
| Merging `gitops/` changes before `t1` contaminates the 25-hour `k3s-db` measurement | Keep all commits strictly on the local feature branch; no push or merge before `t1` | operator |

###### Escalation

Stop and escalate to the operator if any static contract check fails due to an
unexpected validator assumption, or if a change would require modifying a
protected workflow, secret, or live cluster state.

#### Dependencies

##### Prerequisites

- Prepared validation environment at `$HOME/.venvs/hyhome-validation`.
- Active Git hooks (`core.hooksPath = scripts/githooks`).
- Clean starting base on `main` (`26762f46`).

##### Shared Resources

- `docs/03.specs/README.md` and `docs/05.operations/04.incidents/README.md` are
  updated in sequence with the incident and Spec package documents.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Author `inc-2026-0002`, `SPEC-0001`, `PLAN-0001`, `TSK-0001`, and README updates | None | [Task](01.tasks/tsk-0001-k3s-stability-and-resource-hardening.md) | `qa.py quick` and `staged-qa` document checks |
| WORK-002 | [AC-0002](spec.md#criteria) | Update `k3d-cluster.yaml`, `values-local.yaml`, and `bootstrap-local.sh` | WORK-001 | [Task](01.tasks/tsk-0001-k3s-stability-and-resource-hardening.md) | `bash -n`, `helm template`, `validate-infrastructure-contracts.sh`, `qa.py quick` |
| WORK-003 | [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Update `cert-manager`, `external-secrets-operator`, and `traefik` Application resources and complete final QA | WORK-002 | [Task](01.tasks/tsk-0001-k3s-stability-and-resource-hardening.md) | `validate-gitops-structure.sh`, `validate-k8s-manifests.sh`, `validate-policy-gates.sh`, `qa.py quick`, `staged-qa` |
| WORK-004 | [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Bound `istio-cni` and `kiali` CR resources, add static contract guards, add `verify-cluster.sh` `CHECK_CONTROL_PLANE_ISOLATION=true` + unit tests, transition `inc-2026-0002` to `investigating`, and sync `RUN-0001`/READMEs | WORK-003 | [Task](01.tasks/tsk-0001-k3s-stability-and-resource-hardening.md) | `cluster-gate` suite, `ruff check tests`, `validate-infrastructure-contracts.sh`, `qa.py quick`, `staged-qa` |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Recorded `inc-2026-0002` and Stage 03 package | none | platform | `docs/03.specs/`, `docs/05.operations/04.incidents/` | AC-0001 | CHK-QA |
| WORK-002 | Control-plane taint, Argo CD `180s` + resources, MetalLB L2-only + resources | WORK-001 | platform | `infrastructure/k3d/k3d-cluster.yaml`, `infrastructure/argocd/values-local.yaml`, `infrastructure/bootstrap-local.sh` | AC-0002 | CHK-INFRA, CHK-QA |
| WORK-003 | Bounded Burstable resources for `cert-manager`, ESO, and Traefik plus final task evidence | WORK-002 | platform | `gitops/apps/root/platform-cert-manager-app.yaml`, `gitops/apps/root/platform-external-secrets-operator-app.yaml`, `gitops/apps/root/platform-traefik-app.yaml`, `docs/03.specs/0001-k3s-stability-and-resource-hardening/01.tasks/tsk-0001-k3s-stability-and-resource-hardening.md` | AC-0003, AC-0004 | CHK-GITOPS, CHK-QA |
| WORK-004 | Complete remaining platform resource bounds (`istio-cni`, `kiali`), static contract guards, live isolation verifier + unit tests, `inc-2026-0002` `investigating`, and runbook/README alignment | WORK-003 | platform | `gitops/apps/root/platform-istio-cni-app.yaml`, `gitops/apps/root/platform-kiali-app.yaml`, `scripts/validate-infrastructure-contracts.sh`, `infrastructure/verify/verify-cluster.sh`, `infrastructure/verify/README.md`, `tests/test_infrastructure_tempfiles.py`, `infrastructure/README.md`, `docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md`, `docs/05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md`, `docs/03.specs/0001-k3s-stability-and-resource-hardening/` | AC-0002, AC-0003, AC-0004 | CHK-INFRA, CHK-GITOPS, CHK-QA |

###### Change and Rollback

- `WORK-001`: adds incident and Spec package documents; rollback by reverting
  the commit.
- `WORK-002`: updates bootstrap infrastructure files; rollback by reverting the
  commit (and if later applied live, untainting `server-0` and running
  `helm rollback`).
- `WORK-003`: updates Helm values in three root Applications; rollback by
  reverting the commit so Argo CD reconciles the previous values.

##### Dependency Edges

`WORK-001` establishes the incident and Spec/Plan/Task authority before
`WORK-002` edits `infrastructure/` and `WORK-003` edits `gitops/apps/root/` and
records final QA evidence.

#### Verification Plan

##### Selected Checks

Architecture compliance: every change remains within `PROD-ADR-0013`,
`PROD-ADR-0014`, `PROD-ADR-0015`, `PROD-ADR-0018`, and `PROD-ADR-0022`; no
stateful external DB is introduced and no cluster subnet/address changes.
Repository work closes on static PASS; live verification remains `DEFER` until
after `t1`.

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-INFRA | Shell syntax, offline MetalLB/Argo CD Helm template render, and `validate-infrastructure-contracts.sh` pass | Modified `infrastructure/` files | Local static check; does not prove live cluster runtime | Before committing `WORK-002` | Command output and exit code 0 |
| CHK-GITOPS | `validate-gitops-structure.sh`, `validate-k8s-manifests.sh`, `check-secret-handling.sh`, and `validate-policy-gates.sh` pass | Modified `gitops/apps/root/*.yaml` | Local static check; does not prove live Argo CD sync | Before committing `WORK-003` | Command output and exit code 0 |
| CHK-QA | `qa.py quick` (affected checks + regressions) and commit-hook `qa.py staged` (exact index + style/nonstyle) pass | Working tree and staged Git index | Local `hyhome-validation` venv; does not prove hosted CI or live cluster | At each logical commit | `qa.py quick` and `staged-qa` hook output |

##### Evidence Plan

- Run focused checks (`CHK-INFRA` / `CHK-GITOPS`) and `qa.py quick` over the
  uncommitted working tree before staging each logical unit.
- Commit through `scripts/githooks`, letting `staged-qa`, `commitizen`, and
  `commit-message-exceptions` validate the exact index and message once per
  commit without replaying identical leaves.
- Record all observed results and remaining `t1` live deferrals in
  [SPEC-0001-TSK-0001](01.tasks/tsk-0001-k3s-stability-and-resource-hardening.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

No existing durable policy (`POL-0001`) or runbook (`RUN-0001`) rule is
invalidated by these changes; if `t1` leads to selecting embedded etcd
(`--cluster-init`), a follow-up ADR (`PROD-ADR-0025`) and `POL-0001`/`RUN-0001`
update will be authored in that decision pass.

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` sequentially on
`fix/k3s-stability-and-resource-hardening`, recording evidence in
[SPEC-0001-TSK-0001](01.tasks/tsk-0001-k3s-stability-and-resource-hardening.md).

### 확인 기준

Each logical commit must pass `qa.py quick` (pre-stage) and the active
`staged-qa` and commit-message hooks. Live runtime checks stay explicitly
marked `DEFER` until `t1` completes.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0001](spec.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |
| cites | [inc-2026-0002](../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
