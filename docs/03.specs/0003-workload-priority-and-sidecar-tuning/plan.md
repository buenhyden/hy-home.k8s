---
title: "Istio Sidecar Right-Sizing, PriorityClass Assignment, and Traefik Telemetry Hardening Plan"
version: "0.2.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0003-PLAN-0001"
parent_ids: ["SPEC-0003"]
---

# Istio Sidecar Right-Sizing, PriorityClass Assignment, and Traefik Telemetry Hardening Plan

## 문서 개요

### 목적과 독자

This Plan gives platform maintainers and reviewers the work order, checks,
risks, rollback sequence, and durable-owner promotion map for
[SPEC-0003](spec.md).

### 책임과 적용 범위

This Plan owns execution order, verification placement, risk mitigation, and
durable-owner promotion tracking. The change contract stays in
[SPEC-0003](spec.md) and observed execution evidence stays in
[SPEC-0003-TSK-0003](01.tasks/tsk-0003-workload-priority-and-sidecar-tuning.md).

## 내용 계약

### 입력과 전제

Branch `feat/k8s-workload-priority-and-sidecar-tuning` starts from `main`
(`d4b47155`). During the `2026-12-26` `/grill-me` review, the operator approved
closing `SPEC-0002`, documenting the `t1` (`2026-12-27T10:03:58+09:00`)
datastore decision matrix in `RUN-0001`, implementing `SPEC-0003`, merging via
PR after Hosted CI passes, and verifying live Argo CD reconciliation while
keeping `k3d-cluster.yaml` untouched until `t1`.

### 본문과 규칙

#### Overview

##### Outcome

Deliver verified GitOps runtime optimizations and documentation closures on
`feat/k8s-workload-priority-and-sidecar-tuning`, merged to `main` and
reconciled live by Argo CD:
1. `SPEC-0002` closed (`approved` + `completed` + `accepted`) and `RUN-0001`
   updated with the `t1` datastore decision matrix and rebuild-bundle
   candidates.
2. `istio-proxy` right-sized (`25m/64Mi` → `500m/256Mi`) and Traefik
   phone-home (`checkNewVersion`, `sendAnonymousUsage`) disabled.
3. `platform-critical`, `platform-standard`, and `apps-default`
   `priorityClassName` assigned across all GitOps-managed platform and app
   workloads.
4. Static contract assertions added in `validate-infrastructure-contracts.sh`.

##### Constraints

Changes conform to `POL-0001` (`GITOPS-R020`), `PROD-ADR-0009`, and
`PROD-ADR-0018`. No cluster rebuild, operator-approved `helm upgrade`,
`k3d-cluster.yaml` change, or secret read occurs.

###### Global Constraints

The [Spec scope](spec.md#scope) applies to every work unit. Every commit runs
through active `scripts/githooks` without `--no-verify`.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| `istio-proxy` `256Mi` memory limit too tight under traffic burst | Observed live usage is `55-56Mi` (`4.5x` headroom at `256Mi`, `166x` CPU headroom at `500m` vs `3m` observed); reversible via Git revert | platform |
| Rolling `istiod` and injected workloads (`traefik`, `adminer`) causes transient `Progressing` | `traefik` and `adminer` roll out via Argo CD / Argo Rollouts with existing readiness probes and `verify-ingress-tls.sh` checks post-sync | platform |
| Invalid Helm value key silently ignored by chart | Verified every key against `helm show values` for all pinned chart versions and verify live pod `spec.priorityClassName` and `istio-proxy` resources post-sync | platform |

###### Escalation

Stop and escalate to the operator if any static validator, Hosted CI gate, or
live Argo CD sync fails unexpectedly.

#### Dependencies

##### Prerequisites

- Clean `main` base (`d4b47155`) with `SPEC-0002` live (`PriorityClass` objects
  `platform-critical`, `platform-standard`, `apps-default` already reconciled).
- Prepared validation venv at `$HOME/.venvs/hyhome-validation`.

##### Shared Resources

- `docs/03.specs/README.md`, `docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md`,
  and `scripts/validate-infrastructure-contracts.sh`.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Close `SPEC-0002` (`approved`/`completed`/`accepted`), add `t1` decision matrix to `RUN-0001`, and author `SPEC-0003` package + README | None | [Task](01.tasks/tsk-0003-workload-priority-and-sidecar-tuning.md) | `qa.py quick` and `staged-qa` |
| WORK-002 | [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Configure Istio `global.proxy.resources`, Traefik phone-home disablement, and `priorityClassName` across GitOps platform and app manifests | WORK-001 | [Task](01.tasks/tsk-0003-workload-priority-and-sidecar-tuning.md) | `qa.py quick` and `staged-qa` |
| WORK-003 | [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Add static contract assertions in `validate-infrastructure-contracts.sh`, record static QA evidence, merge PR after Hosted CI, and verify live cluster | WORK-002 | [Task](01.tasks/tsk-0003-workload-priority-and-sidecar-tuning.md) | `qa.py quick`, `cluster-gate`, Hosted CI, live `run-all.sh` |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Closed `SPEC-0002`, updated `RUN-0001` with `t1` matrix, authored `SPEC-0003` | none | platform | `docs/03.specs/`, `docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md` | AC-0001 | CHK-STATIC |
| WORK-002 | Right-sized Istio sidecars, disabled Traefik phone-home, assigned `priorityClassName` across GitOps workloads | WORK-001 | platform | `gitops/apps/root/`, `gitops/platform/monitoring/`, `gitops/workloads/adminer/rollout.yaml`, `examples/sample-app/rollout.yaml` | AC-0002, AC-0003 | CHK-STATIC |
| WORK-003 | Static contract guards, PR Hosted CI, merge, and live `k3d-hyhome` verification | WORK-002 | platform | `scripts/validate-infrastructure-contracts.sh`, `docs/03.specs/0003-workload-priority-and-sidecar-tuning/` | AC-0003, AC-0004 | CHK-STATIC, CHK-CI, CHK-LIVE |

###### Change and Rollback

- Revert the PR merge commit on `main`; Argo CD automatically restores prior
  sidecar defaults, Traefik globals, and `priorityClassName` values.

##### Dependency Edges

`WORK-001` closes `SPEC-0002` and establishes `SPEC-0003` before `WORK-002`
updates `gitops/` and `examples/` and `WORK-003` adds contract guards, merges,
and verifies live reconciliation.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | `qa.py quick`, `staged-qa`, and `cluster-gate` pass | Working tree and staged index | Local static checks only | Before each commit | Command exit 0 |
| CHK-CI | GitHub Actions PR checks pass | PR head | Hosted runners | Before `--merge` | PR URL, SHA, run IDs |
| CHK-LIVE | Live `priorityClassName`, `500m/256Mi` `istio-proxy`, 22/22 `Synced/Healthy`, `run-all.sh` 6/6 PASS | Live `k3d-hyhome` | Read-only live verification | After merge | `kubectl` and `run-all.sh` |

##### Evidence Plan

Record observed static QA results in
[SPEC-0003-TSK-0003](01.tasks/tsk-0003-workload-priority-and-sidecar-tuning.md)
before PR merge and report Hosted CI and live verification results in the
final handoff.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

`RUN-0001` adds the `t1` datastore decision matrix and rebuild-bundle
checklist; no existing durable policy (`POL-0001`) or ADR is invalidated.

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` sequentially on
`feat/k8s-workload-priority-and-sidecar-tuning`, merge after Hosted CI passes,
and verify live Argo CD sync and `run-all.sh`.

### 확인 기준

All static QA gates, Hosted CI checks, and live `run-all.sh` checks pass.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0003](spec.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |
| cites | [RUN-0001](../../05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
