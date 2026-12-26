---
title: "Platform Security and Resource Guardrails Plan"
version: "0.2.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0002-PLAN-0001"
parent_ids: ["SPEC-0002"]
---

# Platform Security and Resource Guardrails Implementation Plan

## 문서 개요

### 목적과 독자

This Plan gives platform maintainers and reviewers the work order, checks,
risks, rollback sequence, and durable-owner promotion map for
[SPEC-0002](spec.md).

### 책임과 적용 범위

This Plan owns execution order, verification placement, risk mitigation, and
durable-owner promotion tracking. The change contract stays in
[SPEC-0002](spec.md) and observed execution evidence stays in
[SPEC-0002-TSK-0002](01.tasks/tsk-0002-platform-security-and-resource-guardrails.md).

## 내용 계약

### 입력과 전제

Branch `feat/platform-security-and-resource-guardrails` starts from `main`
(`b2c455a4`). During the `2026-12-26` `/grill-me` review, the operator approved
updating `inc-2026-0002` (`investigating` → `mitigated`) and
`SPEC-0001-TSK-0001`, implementing `SPEC-0002` (PSA `enforce: restricted` on
`apps`/`traefik`, 4 namespace egress NetworkPolicies, platform-owned `apps`
`LimitRange`/`ResourceQuota` and cluster `PriorityClass`, and Kiali operator
headroom tuning), opening a PR, merging after Hosted CI passes, and verifying
live Argo CD reconciliation, while keeping `t1` datastore evaluation and
`--disable=local-storage` deferred.

### 본문과 규칙

#### Overview

##### Outcome

Deliver reviewed, verified GitOps changes on
`feat/platform-security-and-resource-guardrails`, merged to `main` and
reconciled live by Argo CD:
1. `inc-2026-0002` advanced to `mitigated` and `SPEC-0001-TSK-0001` updated
   with PR #612 Hosted CI and live `run-all.sh` PASS evidence.
2. `apps` and `traefik` namespaces enforcing PSA `restricted` (`v1.36`).
3. Egress `NetworkPolicy` coverage for `traefik`, `cert-manager`,
   `argo-rollouts`, and `headlamp`.
4. Platform-owned `apps` `LimitRange`/`ResourceQuota`, cluster `PriorityClass`
   objects, and `kiali-operator` `500m/512Mi` limits.
5. Updated static contract checks, live `verify-network-policies.sh`, and tests.

##### Constraints

Changes conform to `PROD-ADR-0009`, `PROD-ADR-0014`, `PROD-ADR-0016`,
`PROD-ADR-0018`, `PROD-ADR-0022`, `PROD-ADR-0023`, and `POL-0001`
(`GITOPS-R020`, `GITOPS-R022`). No cluster rebuild, operator-approved
`helm upgrade`, or secret read occurs.

###### Global Constraints

The [Spec scope](spec.md#scope) applies to every work unit. Every commit runs
through the active `scripts/githooks` chain without `--no-verify`.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| PSA `enforce: restricted` rejects injected pods in `apps` or `traefik` | Verified live that all containers (`istio-validation`, `istio-proxy`, `adminer`, `traefik`) already satisfy `restricted` including pod-level `seccompProfile: RuntimeDefault` | platform |
| New egress `NetworkPolicy` blocks `traefik`, `cert-manager`, `argo-rollouts`, or `headlamp` | Modeled directly on live service endpoints and existing post-DNAT k3d rules (`10.250.0.0/24:6443`, `kube-dns:53`, `10.42.0.0/16`, `192.168.0.13/32:443`, `istiod:15010/15012/15014`, `alloy:4317`), then verified live with `run-all.sh` and `verify-ingress-tls.sh` | platform |
| `apps` `LimitRange` or `ResourceQuota` rejects Istio-injected pods | Sized from live `adminer` measurements (`istio-proxy` `2` CPU / `1Gi` limit, total pod `2200m/1152Mi` limit) with `LimitRange` max `2/1Gi` and `ResourceQuota` `12` CPU / `8Gi` memory limits | platform |
| `platform-namespaces` syncs before `AppProject/platform` whitelist update | `platform-cluster-config` updates `AppProject/platform` automatically and `platform-namespaces` retries via Argo CD self-heal; verified live until 22/22 `Synced/Healthy` | platform |

###### Escalation

Stop and escalate to the operator if any static validator, Hosted CI gate, or
live Argo CD sync fails unexpectedly.

#### Dependencies

##### Prerequisites

- Clean `main` base (`b2c455a4`) with PR #612 merged and `run-all.sh` passing.
- Prepared validation venv at `$HOME/.venvs/hyhome-validation` and active Git
  hooks (`scripts/githooks`).

##### Shared Resources

- `docs/03.specs/README.md`, `gitops/platform/namespaces/kustomization.yaml`,
  and `gitops/platform/network-policies/kustomization.yaml`.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Advance `inc-2026-0002` to `mitigated`, append PR #612 Hosted CI and live evidence to `SPEC-0001-TSK-0001`, and author `SPEC-0002` package + README | None | [Task](01.tasks/tsk-0002-platform-security-and-resource-guardrails.md) | `qa.py quick` and `staged-qa` |
| WORK-002 | [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Promote `apps`/`traefik` PSA to `enforce: restricted`, add 4 egress NetworkPolicies, add `apps` `LimitRange`/`ResourceQuota` + `PriorityClass` + `appproject-platform` whitelist, and raise `kiali-operator` limits | WORK-001 | [Task](01.tasks/tsk-0002-platform-security-and-resource-guardrails.md) | `validate-gitops-structure.sh`, `validate-k8s-manifests.sh`, `validate-policy-gates.sh`, `qa.py quick` |
| WORK-003 | [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Add static contract guards, extend `verify-network-policies.sh` and tests, run full static QA, merge after Hosted CI, and verify live Argo CD sync + `run-all.sh` | WORK-002 | [Task](01.tasks/tsk-0002-platform-security-and-resource-guardrails.md) | `cluster-gate`, `qa.py quick`, Hosted CI, live `run-all.sh` |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Updated `inc-2026-0002`/`SPEC-0001-TSK-0001` and authored `SPEC-0002` package | none | platform | `docs/03.specs/`, `docs/05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md` | AC-0001 | CHK-STATIC |
| WORK-002 | GitOps PSA `enforce`, 4 NetworkPolicies, `apps` quota/limits, `PriorityClass`, and Kiali operator tuning | WORK-001 | platform | `gitops/clusters/local/appproject-platform.yaml`, `gitops/platform/namespaces/`, `gitops/platform/network-policies/`, `gitops/apps/root/platform-kiali-app.yaml` | AC-0002, AC-0003, AC-0004 | CHK-STATIC |
| WORK-003 | Contract guards, live verifier updates, tests, Hosted CI, merge, and live Argo CD verification | WORK-002 | platform | `scripts/validate-infrastructure-contracts.sh`, `infrastructure/verify/verify-network-policies.sh`, `tests/`, `docs/03.specs/0002-platform-security-and-resource-guardrails/` | AC-0003, AC-0004 | CHK-STATIC, CHK-CI, CHK-LIVE |

###### Change and Rollback

- All GitOps changes roll back cleanly by reverting the PR merge commit on
  `main`, allowing Argo CD to restore previous Namespace labels, NetworkPolicies,
  quotas, PriorityClasses, and Kiali operator limits.

##### Dependency Edges

`WORK-001` records current state and `SPEC-0002` authority before `WORK-002`
modifies `gitops/` and `WORK-003` adds contract guards, runs CI, merges, and
verifies live reconciliation.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | All affected `qa.py quick`, `staged-qa`, and `cluster-gate` checks pass | Working tree and staged index | Local static validation only | Before each commit | Command exit 0 and summary |
| CHK-CI | GitHub Actions PR checks pass | Remote PR branch | GitHub hosted runners | Before `--merge` | PR URL, head SHA, run IDs |
| CHK-LIVE | Argo CD 22/22 `Synced/Healthy` and `run-all.sh` 6/6 PASS | Live `k3d-hyhome` cluster | Read-only live verification | After merge to `main` | Command outputs and `kubectl` status |

##### Evidence Plan

Record exact static QA results in
[SPEC-0002-TSK-0002](01.tasks/tsk-0002-platform-security-and-resource-guardrails.md)
before PR merge and report Hosted CI and live `run-all.sh` outputs in the final
handoff.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

No existing durable policy (`POL-0001`) or ADR (`PROD-ADR-0009`) is
contradicted; `apps` and `traefik` fulfill `PROD-ADR-0009`'s post-CNI
enforcement condition.

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` sequentially on
`feat/platform-security-and-resource-guardrails`, open a PR against `main`,
merge after Hosted CI passes, and verify Argo CD reconciliation live.

### 확인 기준

Every logical commit passes local `qa.py quick` and `staged-qa`; PR passes
Hosted CI; live `k3d-hyhome` passes `run-all.sh` with
`CHECK_CONTROL_PLANE_ISOLATION=true` and `CHECK_K8S_ROUTER=true`.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0002](spec.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |
| cites | [inc-2026-0002](../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
