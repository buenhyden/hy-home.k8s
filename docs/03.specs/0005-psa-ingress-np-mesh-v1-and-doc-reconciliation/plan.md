---
title: "Platform PSA Restricted Expansion, Ingress NetworkPolicies, Istio v1 Mesh Hardening, and Documentation Reconciliation Plan"
version: "0.2.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0005-PLAN-0001"
parent_ids: ["SPEC-0005"]
---

# Platform PSA Restricted Expansion, Ingress NetworkPolicies, Istio v1 Mesh Hardening, and Documentation Reconciliation Plan

## 문서 개요

### 목적과 독자

This Plan gives platform maintainers and reviewers the work order, checks,
risks, rollback sequence, and durable-owner promotion map for
[SPEC-0005](spec.md).

### 책임과 적용 범위

This Plan owns execution order, verification placement, risk mitigation, and
durable-owner promotion tracking. The change contract stays in
[SPEC-0005](spec.md) and observed execution evidence stays in
[SPEC-0005-TSK-0005](01.tasks/tsk-0005-psa-ingress-np-mesh-v1-and-doc-reconciliation.md).

## 내용 계약

### 입력과 전제

Branch `feat/psa-8of10-ingress-np-istio-v1-and-doc-sync` starts from `main`
(`ee98a2eb`). During the `2026-12-26` `/grill-me` review, the operator
authorized delivering all four tracks under `SPEC-0005` across chained PRs
(PR 1: implementation, documentation reconciliation, static/unit validation,
Hosted CI, `--merge`, and live verification; PR 2: `SPEC-0005` `approved` +
`in-progress` with PR 1 Hosted CI and live evidence; PR 3: `SPEC-0005`
`completed` with operator criterion acceptance) while keeping
`k3d-cluster.yaml` and `SPEC-0001` untouched until `t1`
(`2026-12-27T10:03:58+09:00`).

### 본문과 규칙

#### Overview

##### Outcome

Deliver four repository-static and live-verified platform upgrades:
1. Promote `argo-rollouts`, `cert-manager`, `external-secrets`, and `headlamp`
   to PSA `enforce: restricted` (`v1.36`), reaching 8/10 enforced namespaces
   while retaining `argocd` `audit`/`warn` (`POL-0001 GITOPS-R022`) and
   `istio-system` `privileged`.
2. Add 5 Ingress `NetworkPolicy` manifests (`argo-rollouts`, `cert-manager`,
   `external-secrets`, `traefik`, `platform`), reaching 9/10 Ingress-protected
   namespaces plus `istio-system/kiali`.
3. Upgrade `adminer` Istio manifests (`DestinationRule`, `VirtualService`,
   `PeerAuthentication`) to GA `v1`, add `traefik` `Sidecar/default` via
   `platform-traefik` `extraObjects`, and enable `readOnlyRootFilesystem: true`
   on `platform-headlamp`.
4. Extend static/live verification and unit tests, and reconcile
   `inc-2026-0002`, `PROD-ADR-0009`, `AD-0003`, `docs/03.specs/README.md`,
   `gitops/platform/README.md`, `gitops/README.md`, and
   `infrastructure/verify/README.md`.

##### Constraints

Changes conform to `POL-0001` (`GITOPS-R020`, `GITOPS-R022`) and
`PROD-ADR-0009`. `platform-ingress-routes` stays CRD-free for selective test
clusters (`AD-0003`). No cluster rebuild, `k3d-cluster.yaml` edit, or secret
access occurs.

###### Global Constraints

The [Spec scope](spec.md#scope) applies to every work unit. Every commit runs
through active `scripts/githooks` without `--no-verify`.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| Webhook Ingress NetworkPolicies block kube-apiserver admission calls on `cert-manager`/`external-secrets` | Allow both k3d node subnet `10.250.0.0/24` and pod CIDR `10.42.0.0/16` to TCP `10250`, and live-verify webhook admission immediately post-merge | platform |
| `traefik` `Sidecar/default` omits a routed backend namespace | Explicitly list `./*`, `apps/*`, `argo-rollouts/*`, `argocd/*`, `headlamp/*`, `istio-system/*`, and `monitoring/*`, and live-verify all 5 HTTPS endpoints (`200`) | platform |
| `headlamp` `readOnlyRootFilesystem: true` fails if startup attempts rootfs writes | Verify live pod readiness (`0` restarts) and `https://headlamp.hy-k8s.home.arpa/` `200` immediately post-sync; revert via Git if needed | platform |
| `adminer` Istio `v1` GVKs fail `platform-assurance-depth` `UNSUPPORTED` check | Register `networking.istio.io/v1:DestinationRule`, `networking.istio.io/v1:VirtualService`, and `security.istio.io/v1:PeerAuthentication` in `scripts/validation/platform/assurance.py` `KNOWN_CR` | platform |

###### Escalation

Stop and escalate to the operator if any static validator, Hosted CI gate,
admission webhook dry-run, or live Argo CD sync fails unexpectedly.

#### Dependencies

##### Prerequisites

- Clean `main` base (`ee98a2eb`) with `SPEC-0002`, `SPEC-0003`, and `SPEC-0004`
  completed.
- Prepared validation venv at `$HOME/.venvs/hyhome-validation`.

##### Shared Resources

- `docs/03.specs/README.md`, `docs/02.architecture/02.decisions/0009-pod-security-admission-per-namespace-adoption.md`,
  `docs/02.architecture/01.descriptions/0003-current-local-gitops-platform.md`,
  `docs/05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md`,
  `gitops/platform/README.md`, `gitops/README.md`,
  `infrastructure/verify/README.md`,
  `scripts/validation/platform/assurance.py`, and
  `scripts/validate-infrastructure-contracts.sh`.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Author `SPEC-0005` package (`spec.md`, `plan.md`, `tsk-0005`), update `docs/03.specs/README.md`, and reconcile `inc-2026-0002`, `PROD-ADR-0009`, `AD-0003`, and READMEs | None | [Task](01.tasks/tsk-0005-psa-ingress-np-mesh-v1-and-doc-reconciliation.md) | `qa.py staged`, `validate-document-lifecycle.py --mode ci` |
| WORK-002 | [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Promote 4 namespaces to PSA `enforce: restricted` (`v1.36`), add 5 Ingress NetworkPolicies, upgrade `adminer` Istio manifests to GA `v1`, add `traefik` `Sidecar/default`, and enable Headlamp `readOnlyRootFilesystem: true` | WORK-001 | [Task](01.tasks/tsk-0005-psa-ingress-np-mesh-v1-and-doc-reconciliation.md) | `qa.py staged`, `validate-infrastructure-contracts.sh` |
| WORK-003 | [AC-0004](spec.md#criteria) | Extend `verify-network-policies.sh`, `verify-cluster.sh`, static contract guards, and `cluster-gate` unit tests, merge PR after Hosted CI, and verify live cluster | WORK-002 | [Task](01.tasks/tsk-0005-psa-ingress-np-mesh-v1-and-doc-reconciliation.md) | `cluster-gate`, Hosted CI, live `run-all.sh`, 5/5 HTTPS `200`, webhook check |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Authored `SPEC-0005` package and reconciled incident/ADR/AD/README docs | none | platform | `docs/03.specs/`, `docs/02.architecture/`, `docs/05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md`, `gitops/README.md`, `gitops/platform/README.md`, `infrastructure/verify/README.md` | AC-0001 | CHK-STATIC |
| WORK-002 | 8/10 PSA restricted, 9/10 Ingress NetworkPolicies, Istio GA `v1`, `traefik` `Sidecar/default`, and Headlamp `readOnlyRootFilesystem: true` | WORK-001 | platform | `gitops/platform/namespaces/`, `gitops/platform/network-policies/`, `gitops/workloads/adminer/`, `gitops/clusters/local/appproject-platform.yaml`, `gitops/apps/root/platform-traefik-app.yaml`, `gitops/apps/root/platform-headlamp-app.yaml`, `scripts/validation/platform/assurance.py` | AC-0002, AC-0003 | CHK-STATIC |
| WORK-003 | Extended live/static verifiers and unit tests, Hosted CI, and live post-merge verification | WORK-002 | platform | `infrastructure/verify/`, `scripts/validate-infrastructure-contracts.sh`, `tests/test_infrastructure_tempfiles.py`, `docs/03.specs/0005-psa-ingress-np-mesh-v1-and-doc-reconciliation/` | AC-0004 | CHK-STATIC, CHK-CI, CHK-LIVE |

###### Change and Rollback

- Revert the PR merge commit on `main`; Argo CD automatically restores prior
  namespace labels, NetworkPolicies, Istio manifests, and Headlamp securityContext.

##### Dependency Edges

`WORK-001` establishes the Spec package and reconciles canonical documentation
before `WORK-002` updates GitOps manifests and `WORK-003` extends live/static
verifiers and unit tests.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | `qa.py staged`, `validate-infrastructure-contracts.sh`, `cluster-gate`, and `validate-document-lifecycle.py --mode ci` pass | Working tree and staged index | Local static checks only | Before each commit | Command exit 0 |
| CHK-CI | GitHub Actions PR checks pass | PR head | Hosted runners | Before `--merge` | PR URL, SHA, run IDs |
| CHK-LIVE | Live PSA 8/10, 5 new Ingress NPs, Istio `v1` + `traefik` `Sidecar/default`, `headlamp` `ro=true`, 5/5 HTTPS `200`, webhook admission OK, Argo CD 22/22 `Synced/Healthy`, `run-all.sh` 6/6 PASS | Live `k3d-hyhome` | Read-only live verification | After merge | `kubectl`, `curl`, and `run-all.sh` |

##### Evidence Plan

Record observed static QA, Hosted CI, and live verification evidence in
[SPEC-0005-TSK-0005](01.tasks/tsk-0005-psa-ingress-np-mesh-v1-and-doc-reconciliation.md)
across the chained approval and completion PRs.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

`PROD-ADR-0009`, `AD-0003`, `gitops/platform/README.md`, `gitops/README.md`,
`infrastructure/verify/README.md`, and `inc-2026-0002` reflect the reconciled
platform posture.

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` on
`feat/psa-8of10-ingress-np-istio-v1-and-doc-sync`, merge PR 1 after Hosted CI
passes, verify live reconciliation, and advance `SPEC-0005` through `approved`
and `completed` in follow-up PRs.

### 확인 기준

All static QA gates, `cluster-gate` unit tests, Hosted CI checks, and live
`run-all.sh` + HTTPS + webhook admission checks pass.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0005](spec.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
