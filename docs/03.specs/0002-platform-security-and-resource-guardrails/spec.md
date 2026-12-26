---
title: "Platform Security and Resource Guardrails"
version: "0.2.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0002"
---

# Platform Security and Resource Guardrails Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec defines the non-disruptive security and resource guardrail
improvements deferred from `SPEC-0001` for `k3d-hyhome`, so platform
maintainers and reviewers can verify Pod Security Admission enforcement,
namespace egress NetworkPolicies, `apps` quota/limit guardrails, cluster
`PriorityClass` definitions, and Kiali operator headroom tuning before Argo CD
reconciles them.

### 책임과 적용 범위

This Spec owns the change contract, scope boundaries, and acceptance criteria
for `SPEC-0002`. Work order, risks, and rollback stay in
[SPEC-0002-PLAN-0001](plan.md), and execution evidence stays in
[SPEC-0002-TSK-0002](01.tasks/tsk-0002-platform-security-and-resource-guardrails.md).

## 내용 계약

### 입력과 전제

Live read-only verification on `2026-12-26` (`k3d-hyhome`, `v1.36.6+k3s1`,
Argo CD 22/22 `Synced/Healthy`, `run-all.sh` 6/6 PASS) established:
- Istio CNI (`istio-cni-node`) is live-verified across all four nodes, and
  every container (including `istio-validation` and `istio-proxy`) in `apps`
  and `traefik` already satisfies Pod Security `restricted` (including
  pod-level `seccompProfile: RuntimeDefault`). Under `PROD-ADR-0009`, the
  CNI live-verification gate that held `apps` and `traefik` at
  `audit/warn: baseline` has been met, while Helm-owned namespaces
  (`argo-rollouts`, `cert-manager`, `external-secrets`, `headlamp`) and
  `argocd` (`GITOPS-R022`) intentionally remain `audit/warn: restricted`
  without `enforce`.
- Four platform namespaces (`traefik`, `cert-manager`, `argo-rollouts`,
  `headlamp`) have no egress `NetworkPolicy`, whereas `apps`, `argocd`,
  `external-secrets`, `istio-system` (Kiali), `monitoring`, and `platform`
  already enforce explicit egress allow-lists.
- `apps` has no `LimitRange` or `ResourceQuota`, and the cluster has no custom
  `PriorityClass` objects. Live `adminer` pods consume `150m/192Mi` requests
  and `2200m/1152Mi` limits including the native `istio-proxy` sidecar
  (`2` CPU / `1Gi` default Istio sidecar limit). `appproject-apps.yaml`
  intentionally excludes `LimitRange`, `ResourceQuota`, and cluster resources
  so workload guardrails must be platform-owned.
- `istio-system/kiali-kiali-operator` (`limits: 200m/256Mi`) experienced two
  liveness probe timeouts (`ExitCode=137`) during Ansible reconciliation under
  host I/O contention.

### 본문과 규칙

#### Overview

##### Goal

Close the remaining non-disruptive security and resource-isolation gaps in
`k3d-hyhome` through GitOps-managed manifests without requiring a cluster
rebuild or operator-approved `helm upgrade`, while keeping `t1` datastore
evaluation and `--disable=local-storage` deferred to the cluster-rebuild gate.

###### Owning Requirements

This Spec serves
[REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0014](../../01.requirements/0004-current-local-gitops-platform.md),
and
[REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md).
Its durable operating constraints live in
[POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
(carrying `PROD-ADR-0009`, `PROD-ADR-0014`, `PROD-ADR-0016`, `PROD-ADR-0018`,
`PROD-ADR-0022`, and `PROD-ADR-0023`). No existing decision is departed from:
`apps` and `traefik` follow `PROD-ADR-0009`'s post-CNI enforcement path, while
Helm-owned namespaces and `argocd` retain `audit/warn: restricted`.

##### Consumers

- Argo CD (`platform-cluster-config`, `platform-namespaces`,
  `platform-network-policies`, `platform-kiali`) reconciling `main`.
- Static validation gates (`scripts/qa.py`, `validate-infrastructure-contracts.sh`,
  `validate-gitops-structure.sh`, `validate-k8s-manifests.sh`,
  `validate-policy-gates.sh`, `run-contract-tests.py`).
- Live verification scripts (`infrastructure/verify/run-all.sh`,
  `verify-network-policies.sh`).

#### Scope

##### In Scope

- Update `inc-2026-0002` (`investigating` → `mitigated`) and append PR #612
  Hosted CI and live `run-all.sh` evidence to `SPEC-0001-TSK-0001` (keeping
  `t1` datastore decision and 72-hour stability deferred).
- Promote `gitops/platform/namespaces/namespace-apps.yaml` and
  `gitops/platform/namespaces/namespace-traefik.yaml` to
  `pod-security.kubernetes.io/enforce: restricted`,
  `enforce-version: v1.36`, `audit: restricted`, and `warn: restricted`.
- Add four egress `NetworkPolicy` manifests under
  `gitops/platform/network-policies/` (`traefik-egress.yaml`,
  `cert-manager-egress.yaml`, `argo-rollouts-egress.yaml`,
  `headlamp-egress.yaml`) and register them in
  `gitops/platform/network-policies/kustomization.yaml`.
- Extend `gitops/clusters/local/appproject-platform.yaml` whitelists with
  `scheduling.k8s.io/PriorityClass` (cluster) and core `LimitRange` /
  `ResourceQuota` (namespace) while keeping `appproject-apps.yaml` unchanged.
- Add platform-owned `gitops/platform/namespaces/apps-limit-range.yaml`,
  `gitops/platform/namespaces/apps-resource-quota.yaml`, and
  `gitops/platform/namespaces/priority-classes.yaml` and register them in
  `gitops/platform/namespaces/kustomization.yaml`.
- Raise `kiali-operator` limits in
  `gitops/apps/root/platform-kiali-app.yaml` from `200m/256Mi` to
  `500m/512Mi` (keeping `cr.spec.deployment.resources` at `25m/64Mi` →
  `300m/512Mi`).
- Add static contract assertions in
  `scripts/validate-infrastructure-contracts.sh`, live checks in
  `infrastructure/verify/verify-network-policies.sh`, and update affected
  tests.

##### Out of Scope

- Enforcing PSA on Helm-owned namespaces (`argo-rollouts`, `cert-manager`,
  `external-secrets`, `headlamp`) or `argocd` (`PROD-ADR-0009`, `GITOPS-R022`).
- Disabling `local-path-provisioner` (`--disable=local-storage`), switching
  k3s to `--cluster-init`, or rebuilding `k3d-hyhome` (deferred to the `t1`
  decision / cluster-rebuild gate).
- Mutating `hy-home.docker` or host files outside `hy-home.k8s`.
- Reading or committing secret values.

#### Behavior Contract

##### Inputs and Outputs

- `namespace-apps.yaml` and `namespace-traefik.yaml`: carry
  `pod-security.kubernetes.io/enforce: restricted`,
  `pod-security.kubernetes.io/enforce-version: v1.36`,
  `pod-security.kubernetes.io/audit: restricted`, and
  `pod-security.kubernetes.io/warn: restricted` alongside existing labels.
- `gitops/platform/network-policies/`:
  - `traefik-egress.yaml` (`allow-egress-traefik`, namespace `traefik`):
    allows `kube-dns` (UDP/TCP 53), `kube-apiserver` (`10.250.0.0/24:6443`),
    `istiod` (`istio-system:15010/15012/15014`), in-cluster Alloy OTLP
    (`monitoring/alloy-k8s-logs:4317`), and pod-to-pod (`10.42.0.0/16`);
    blocks arbitrary external internet and host LAN egress.
  - `cert-manager-egress.yaml` (`allow-egress-cert-manager`, namespace
    `cert-manager`): allows `kube-dns` (UDP/TCP 53), `kube-apiserver`
    (`10.250.0.0/24:6443`), and intra-cluster pod-to-pod (`10.42.0.0/16`);
    blocks external internet egress (uses local `mkcert-root-ca`).
  - `argo-rollouts-egress.yaml` (`allow-egress-argo-rollouts`, namespace
    `argo-rollouts`): allows Prometheus via external Traefik
    (`192.168.0.13/32:443`), external Slack HTTPS (`0.0.0.0/0` except
    `10.42.0.0/16` and `10.43.0.0/16`, TCP `443`), `kube-dns` (UDP/TCP 53),
    `kube-apiserver` (`10.250.0.0/24:6443`), and pod-to-pod (`10.42.0.0/16`).
  - `headlamp-egress.yaml` (`allow-egress-headlamp`, namespace `headlamp`):
    allows `kube-dns` (UDP/TCP 53) and `kube-apiserver`
    (`10.250.0.0/24:6443`) only.
- `gitops/platform/namespaces/`:
  - `apps-limit-range.yaml` (`apps-default-limits`, namespace `apps`):
    container `defaultRequest` `50m/64Mi`, `default` `500m/256Mi`, `min`
    `10m/16Mi`, `max` `2/1Gi` (compatible with Istio sidecar `2/1Gi` limits
    and `adminer`/`sample-app`).
  - `apps-resource-quota.yaml` (`apps-resource-quota`, namespace `apps`):
    `pods: "20"`, `requests.cpu: "2"`, `requests.memory: "4Gi"`,
    `limits.cpu: "12"`, `limits.memory: "8Gi"`.
  - `priority-classes.yaml`: cluster-scoped `PriorityClass` objects
    `platform-critical` (`1000000`), `platform-standard` (`100000`), and
    `apps-default` (`10000`, `globalDefault: false`).
- `gitops/apps/root/platform-kiali-app.yaml`: raises operator `resources.limits`
  to `cpu: 500m`, `memory: 512Mi`.

##### Failure Behavior

- Invalid YAML, Kustomize omission, schema violation, or policy regression
  fails static QA before commit.
- If a live NetworkPolicy or quota blocks an expected platform path after
  Argo CD sync, rolling back via Git revert restores prior state cleanly with
  no stateful impact.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | `inc-2026-0002` advances to `mitigated` and `SPEC-0001-TSK-0001` appends PR #612 Hosted CI and live `run-all.sh` PASS evidence while keeping `t1` deferred. |
| AC-0002 | `namespace-apps.yaml` and `namespace-traefik.yaml` enforce PSA `restricted` pinned to `v1.36`, while Helm-owned namespaces and `argocd` keep `audit/warn: restricted` per `PROD-ADR-0009`. |
| AC-0003 | `traefik`, `cert-manager`, `argo-rollouts`, and `headlamp` enforce least-privilege egress `NetworkPolicy` manifests covered by static and live checks. |
| AC-0004 | Platform-owned `apps` `LimitRange`/`ResourceQuota` and cluster `PriorityClass` manifests are whitelisted in `appproject-platform.yaml`, `kiali-operator` limits are raised to `500m/512Mi`, and all static, Hosted CI, and live `run-all.sh` checks pass. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Kustomize, kubeconform, conftest policy gates, GitOps structure, infrastructure contracts, secret handling, and document lifecycle pass | Working tree and staged index | Local `hyhome-validation` venv; proves repository static validity only | Before and during each commit | `qa.py quick`, `cluster-gate`, and commit-hook `staged-qa` |
| CHK-CI | Hosted PR checks (`ci-summary`, `style-pr`, `label`, security scan) pass on PR head | Pull request branch against `main` | GitHub Actions hosted runners | Before `--merge` to `main` | Exact PR head SHA and run/job IDs |
| CHK-LIVE | Argo CD reconciles 22/22 Applications `Synced/Healthy` and `run-all.sh` (with `CHECK_CONTROL_PLANE_ISOLATION=true` and `CHECK_K8S_ROUTER=true`) passes | Live `k3d-hyhome` cluster after merge | Live read-only cluster verification | After merge to `main` | Command outputs and `kubectl` state |

###### Normative and Evidence

- [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
- [Quality Policy](../../00.workspace/04.quality/0001-quality.md)
- [Approval and Safety Policy](../../00.workspace/04.quality/0002-approval-and-safety.md)

###### Historical and Navigation

- [inc-2026-0002](../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md)

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — incident lifecycle governed by `POL-0001` | CHK-STATIC |
| [REQ-0004-FR-0014](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — fulfills `PROD-ADR-0009` post-CNI enforcement path | CHK-STATIC, CHK-LIVE |
| [REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | N/A — extends `PROD-ADR-0022` / `PROD-ADR-0023` egress boundaries | CHK-STATIC, CHK-LIVE |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0004 | N/A — enforces `POL-0001` `GITOPS-R020` resource bounds | CHK-STATIC, CHK-CI, CHK-LIVE |

## 적용과 확인

### 적용 방법

Implement `WORK-001` through `WORK-003` on
`feat/platform-security-and-resource-guardrails` under
[SPEC-0002-PLAN-0001](plan.md), merge via PR after Hosted CI passes, and
verify live Argo CD reconciliation on `k3d-hyhome`.

### 확인 기준

Static checks verify syntax, Kustomize rendering, policy gates, and document
contracts; Hosted CI verifies PR checks; live `run-all.sh` verifies post-merge
Argo CD reconciliation.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |

### 외부 근거

Kubernetes Pod Security Admission (`v1.36`), `NetworkPolicy`, `LimitRange`,
`ResourceQuota`, and `scheduling.k8s.io/v1` `PriorityClass` contracts are
standard Kubernetes APIs validated offline by `kubeconform` and live on
`k3d-hyhome`. External documentation grants no authority over local policy.
