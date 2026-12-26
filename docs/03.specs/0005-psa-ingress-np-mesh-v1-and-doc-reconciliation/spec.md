---
title: "Platform PSA Restricted Expansion, Ingress NetworkPolicies, Istio v1 Mesh Hardening, and Documentation Reconciliation"
version: "0.2.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0005"
---

# Platform PSA Restricted Expansion, Ingress NetworkPolicies, Istio v1 Mesh Hardening, and Documentation Reconciliation Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec defines the platform security, service-mesh API modernization,
container hardening, and full documentation reconciliation bundle for
`hy-home.k8s` following `SPEC-0004`, giving platform maintainers and reviewers
an auditable contract covering 8/10 PSA `enforce: restricted` namespaces, 9/10
Ingress `NetworkPolicy` coverage, Istio GA `v1` resources plus `traefik`
`Sidecar/default`, Headlamp `readOnlyRootFilesystem: true`, and synchronized
operational and architecture records.

### 책임과 적용 범위

This Spec owns the change contract, scope boundaries, and acceptance criteria
for `SPEC-0005`. Work order, risks, and rollback stay in
[SPEC-0005-PLAN-0001](plan.md), and execution evidence stays in
[SPEC-0005-TSK-0005](01.tasks/tsk-0005-psa-ingress-np-mesh-v1-and-doc-reconciliation.md).

## 내용 계약

### 입력과 전제

Live and repository inspection on `2026-12-26` (`main` `ee98a2eb`,
`k3d-hyhome` 4/4 nodes `Ready`, Argo CD 22/22 `Synced/Healthy`, Prometheus
firing alerts `0`) verified four concrete, non-disruptive improvements:
- Server-side `kubectl label --dry-run=server` confirmed zero PSA warnings for
  `enforce: restricted` (`v1.36`) across `argo-rollouts`, `cert-manager`,
  `external-secrets`, and `headlamp`. Keeping `argocd` on `audit`/`warn`
  restricted preserves the `POL-0001` (`GITOPS-R022`) self-lockout guard, and
  `istio-system` remains `privileged` for `istio-cni-node`.
- Five platform namespaces (`argo-rollouts`, `cert-manager`,
  `external-secrets`, `traefik`, `platform`) still lacked Ingress-direction
  `NetworkPolicy` manifests (`istio-system` retains its `kiali` policy to avoid
  disrupting `istiod` and host-network `istio-cni-node`).
- `gitops/workloads/adminer/{destination-rule,virtual-service,peer-authentication}.yaml`
  still used `v1beta1` while Istio 1.31.4 serves GA `v1` CRDs, and the meshed
  `traefik` namespace lacked a `Sidecar/default` egress scope restriction.
- `headlamp` (`0.41.0`) omitted `readOnlyRootFilesystem: true`, while
  `inc-2026-0002`, `PROD-ADR-0009`, `AD-0003`, `gitops/platform/README.md`,
  `gitops/README.md`, and `infrastructure/verify/README.md` required full
  reconciliation (including PR #617–#623 completion and the `2026-12-26 18:59
  KST` operator-initiated `k3d-hyhome-server-0` restart note).

### 본문과 규칙

#### Overview

##### Goal

Raise Pod Security Admission enforcement to 8/10 namespaces (`enforce:
restricted` pinned to `v1.36`), expand Ingress-direction `NetworkPolicy`
coverage to 9/10 namespaces (plus `istio-system/kiali`), unify workload Istio
manifests on GA `v1` while scoping `traefik` Envoy xDS egress with
`Sidecar/default`, enable `readOnlyRootFilesystem: true` on Headlamp, extend
static/live guardrail verification, and reconcile all architecture, incident,
and README documentation without duplication or contradiction.

###### Owning Requirements

This Spec serves
[REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0014](../../01.requirements/0004-current-local-gitops-platform.md),
and
[REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md).
Its durable operating constraints live in
[POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
(`GITOPS-R020`, `GITOPS-R022`) and `PROD-ADR-0009`.

##### Consumers

- Argo CD (`root-platform`, `platform-namespaces`, `platform-network-policies`,
  `platform-traefik`, `platform-headlamp`, `platform-cluster-config`,
  `adminer`).
- Static validation gates (`scripts/qa.py`, `scripts/validation/platform/assurance.py`,
  `scripts/validate-infrastructure-contracts.sh`).
- Live verification scripts (`infrastructure/verify/verify-network-policies.sh`,
  `infrastructure/verify/verify-cluster.sh`, `run-all.sh`) and unit tests
  (`tests/test_infrastructure_tempfiles.py`).

#### Scope

##### In Scope

- Promote `namespace-argo-rollouts.yaml`, `namespace-cert-manager.yaml`,
  `namespace-external-secrets.yaml`, and `namespace-headlamp.yaml` to
  `pod-security.kubernetes.io/enforce: restricted` pinned to `v1.36` while
  preserving `argocd` `audit`/`warn` (`Prune=false`) and `istio-system`
  `privileged`.
- Add 5 Ingress `NetworkPolicy` manifests under
  `gitops/platform/network-policies/` (`argo-rollouts-ingress.yaml`,
  `cert-manager-ingress.yaml`, `external-secrets-ingress.yaml`,
  `traefik-ingress.yaml`, `platform-ingress.yaml`) and register them in
  `kustomization.yaml`.
- Upgrade `gitops/workloads/adminer/{destination-rule,virtual-service,peer-authentication}.yaml`
  to Istio GA `v1`, register those GA `v1` GVKs in
  `scripts/validation/platform/assurance.py` `KNOWN_CR`, whitelist
  `networking.istio.io/Sidecar` in `gitops/clusters/local/appproject-platform.yaml`,
  and declare `Sidecar/default` in `traefik` via `platform-traefik-app.yaml`
  `extraObjects` (preserving `platform-ingress-routes` as CRD-free for
  selective test clusters).
- Enable `readOnlyRootFilesystem: true` in `gitops/apps/root/platform-headlamp-app.yaml`.
- Extend `infrastructure/verify/verify-network-policies.sh`,
  `infrastructure/verify/verify-cluster.sh`,
  `scripts/validate-infrastructure-contracts.sh`, and
  `tests/test_infrastructure_tempfiles.py`.
- Reconcile `docs/05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md`,
  `docs/02.architecture/02.decisions/0009-pod-security-admission-per-namespace-adoption.md`,
  `docs/02.architecture/01.descriptions/0003-current-local-gitops-platform.md`,
  `docs/03.specs/README.md`, `gitops/platform/README.md`, `gitops/README.md`,
  and `infrastructure/verify/README.md`.

##### Out of Scope

- Modifying `infrastructure/k3d/k3d-cluster.yaml`, `SPEC-0001` (`in-progress`),
  or cluster rebuild prior to `t1 = 2026-12-27T10:03:58+09:00` (`RUN-0001`).
- Enforcing PSA on `argocd` (prohibited by `POL-0001 GITOPS-R022`) or adding a
  blanket `podSelector: {}` Ingress `NetworkPolicy` in `istio-system`.
- Upstream chart-unsupported fields (`argo-rollouts` dashboard probes/volumes,
  `headlamp`/`istiod`/`kiali`/`metallb` `revisionHistoryLimit` overrides not
  exposed by pinned charts) and multi-replica `PodDisruptionBudget` manifests.
- Modifying `hy-home.docker` or host OS files.

#### Behavior Contract

##### Inputs and Outputs

- `gitops/platform/namespaces/namespace-{argo-rollouts,cert-manager,external-secrets,headlamp}.yaml`:
  enforce `restricted` (`v1.36`) alongside unpinned `audit`/`warn: restricted`.
- `gitops/platform/network-policies/{argo-rollouts,cert-manager,external-secrets,traefik,platform}-ingress.yaml`:
  restrict ingress to declared Traefik, Alloy metrics, kube-apiserver webhook
  (`10.250.0.0/24` + `10.42.0.0/16` TCP `10250`), external/MetalLB Traefik
  entry (`8000`/`8443`), and empty default-deny on `platform`.
- `gitops/workloads/adminer/{destination-rule,virtual-service,peer-authentication}.yaml`:
  use `networking.istio.io/v1` and `security.istio.io/v1`.
- `gitops/apps/root/platform-traefik-app.yaml`: renders `Sidecar/default` in
  `traefik` scoping egress to `./*`, `apps/*`, `argo-rollouts/*`, `argocd/*`,
  `headlamp/*`, `istio-system/*`, and `monitoring/*`.
- `gitops/apps/root/platform-headlamp-app.yaml`: sets
  `securityContext.readOnlyRootFilesystem: true`.
- `infrastructure/verify/verify-cluster.sh` (`CHECK_PLATFORM_GUARDRAILS=true`)
  and `verify-network-policies.sh`: verify all 6 enforced app/platform PSA
  namespaces, all 8 explicit Ingress NetworkPolicies, `traefik`
  `Sidecar/default`, and `headlamp` `readOnlyRootFilesystem=true`.

##### Failure Behavior

- Any schema error, unsupported CR GVK, policy gate failure, shell lint issue,
  or unit test failure blocks static QA before commit.
- If any live Ingress `NetworkPolicy`, `Sidecar`, or Headlamp
  `readOnlyRootFilesystem` setting impairs routes or admission webhooks,
  reverting the merge commit on `main` restores prior manifests via Argo CD.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | `SPEC-0005` package (`spec.md`, `plan.md`, `tsk-0005`), `docs/03.specs/README.md`, `inc-2026-0002`, `PROD-ADR-0009`, `AD-0003`, `gitops/platform/README.md`, `gitops/README.md`, and `infrastructure/verify/README.md` are reconciled and pass all document validators. |
| AC-0002 | `argo-rollouts`, `cert-manager`, `external-secrets`, and `headlamp` enforce PSA `restricted` (`v1.36`) while `argocd` retains `audit`/`warn`, and all 5 new Ingress `NetworkPolicy` manifests (`argo-rollouts`, `cert-manager`, `external-secrets`, `traefik`, `platform`) pass static and live checks. |
| AC-0003 | `adminer` Istio resources use GA `v1` (`KNOWN_CR` updated), `traefik` renders `Sidecar/default` via `platform-traefik` `extraObjects` (`appproject-platform` whitelisted), and `headlamp` runs with `readOnlyRootFilesystem: true`. |
| AC-0004 | Static contract guards, `cluster-gate` unit tests, Hosted CI, and live post-merge verification (Argo CD 22/22 `Synced/Healthy`, all 5 HTTPS routes `200`, cert-manager/ESO webhook admission check, and `run-all.sh` 6/6 PASS) all pass. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | `qa.py staged`, `validate-infrastructure-contracts.sh`, `cluster-gate`, and `validate-document-lifecycle.py --mode ci` pass | Working tree and staged index | Local static validation only | Before and during each commit | Command exit 0 and summary |
| CHK-CI | GitHub Actions PR checks pass | PR head commit | GitHub hosted runners | Before `--merge` | PR URL, head SHA, run IDs |
| CHK-LIVE | Live PSA 8/10, 5 new Ingress NPs, Istio `v1` + `traefik` `Sidecar/default`, `headlamp` `ro=true`, 5/5 HTTPS `200`, webhooks OK, Argo CD 22/22 `Synced/Healthy`, `run-all.sh` 6/6 PASS | Live `k3d-hyhome` cluster | Read-only live verification | After merge to `main` | `kubectl`, `curl`, and `run-all.sh` outputs |

###### Normative and Evidence

- [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
- [Quality Policy](../../00.workspace/04.quality/0001-quality.md)
- [Approval and Safety Policy](../../00.workspace/04.quality/0002-approval-and-safety.md)

###### Historical and Navigation

- [inc-2026-0002](../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md)

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — governed by `POL-0001` and `AD-0003` | CHK-STATIC |
| [REQ-0004-FR-0014](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — governed by `PROD-ADR-0009` and `POL-0001` | CHK-STATIC, CHK-LIVE |
| [REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | N/A — governed by `POL-0001` and `AD-0003` | CHK-STATIC, CHK-LIVE |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0004 | N/A — live guardrail regression detection | CHK-STATIC, CHK-CI, CHK-LIVE |

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` on
`feat/psa-8of10-ingress-np-istio-v1-and-doc-sync` under
[SPEC-0005-PLAN-0001](plan.md), merge via PR after Hosted CI passes, verify
live reconciliation, and advance `SPEC-0005` through `approved` and `completed`
in follow-up PRs.

### 확인 기준

Static checks verify repository contracts and unit tests; Hosted CI verifies PR
checks; live `run-all.sh`, HTTPS probes, and admission dry-runs verify
post-merge runtime enforcement.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |

### 외부 근거

Live PSA `enforce: restricted` (`v1.36`) compatibility across `argo-rollouts`,
`cert-manager`, `external-secrets`, and `headlamp` and Istio 1.31.4 GA `v1` CRD
support were verified directly against `k3d-hyhome`. External documentation
grants no authority over local policy.
