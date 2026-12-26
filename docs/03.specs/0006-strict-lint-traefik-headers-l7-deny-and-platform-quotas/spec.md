---
title: "Strict Kube-Linter Enforcement, Traefik TLS and Security Headers, Istio L7 Default-Deny, and Platform Namespace Quotas"
version: "0.2.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0006"
---

# Strict Kube-Linter Enforcement, Traefik TLS and Security Headers, Istio L7 Default-Deny, and Platform Namespace Quotas Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec defines the next platform defense-in-depth hardening bundle for
`hy-home.k8s` following `SPEC-0005`, locking in shift-left CI lint rules,
enforcing TLS 1.2+ and browser security headers across all HTTPS endpoints,
completing Istio L7 default-deny zero-trust in `apps`, and expanding
`ResourceQuota` and `LimitRange` guardrails to six core platform namespaces.

### 책임과 적용 범위

This Spec owns the change contract, scope boundaries, and acceptance criteria
for `SPEC-0006`. Work order, risks, and rollback stay in
[SPEC-0006-PLAN-0001](plan.md), and execution evidence stays in
[SPEC-0006-TSK-0006](01.tasks/tsk-0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas.md).

## 내용 계약

### 입력과 전제

Repository and live inspection on `2026-12-26` (`main` `9e438e8b`, `k3d-hyhome`
4/4 nodes `Ready`, Argo CD 22/22 `Synced/Healthy`, `run-all.sh` 6/6 PASS)
verified three concrete defense-in-depth gaps:
- `.kube-linter.yaml` still excluded five legacy security/resource checks
  (`no-read-only-root-fs`, `run-as-non-root`, `unset-cpu-requirements`,
  `unset-memory-requirements`, `latest-tag`) even though `gitops/`,
  `infrastructure/`, and `examples/sample-app/` already pass all five with 0
  findings; only `examples/azure/kubernetes/sample-app.yaml` needed hardening.
- `gitops/apps/root/platform-traefik-app.yaml` configured only `hsts@file`
  without an explicit minimum TLS version (`VersionTLS12`) or browser security
  response headers (`X-Content-Type-Options: nosniff`,
  `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`).
- `apps` had workload-scoped `AuthorizationPolicy/adminer-allow-traefik`
  without a namespace-level default-deny `AuthorizationPolicy/deny-all`, and
  only `apps` (1 of 7 non-system workload/platform namespaces) declared
  `ResourceQuota` and `LimitRange` guardrails.

### 본문과 규칙

#### Overview

##### Goal

Remove five obsolete `.kube-linter.yaml` security exclusions (hardening the
Azure sample manifest), enforce TLS 1.2+ and HTTP security headers on Traefik,
add namespace-level Istio L7 `AuthorizationPolicy/deny-all` in `apps`, deploy
burst-safe `ResourceQuota` and `LimitRange` guardrails across six platform
namespaces, and extend live/static/unit verification and canonical docs.

###### Owning Requirements

This Spec serves
[REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0014](../../01.requirements/0004-current-local-gitops-platform.md),
and
[REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md).
Its durable operating constraints live in
[POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
(`GITOPS-R020`, `GITOPS-R022`) and
[POL-0005](../../05.operations/02.policies/0005-app-gitops-onboarding-policy.md).

##### Consumers

- Pre-commit and Hosted CI (`kube-linter`, `scripts/qa.py`,
  `scripts/validate-infrastructure-contracts.sh`).
- Argo CD (`platform-namespaces`, `platform-traefik`, `adminer`).
- Live verification scripts (`infrastructure/verify/verify-cluster.sh`,
  `run-all.sh`) and unit tests (`tests/test_infrastructure_tempfiles.py`).

#### Scope

##### In Scope

- Remove `no-read-only-root-fs`, `run-as-non-root`, `unset-cpu-requirements`,
  `unset-memory-requirements`, and `latest-tag` exclusions from
  `.kube-linter.yaml` (keeping `no-anti-affinity` and `dangling-service`) and
  harden `examples/azure/kubernetes/sample-app.yaml`.
- Add `tls.options.default.minVersion: VersionTLS12` and
  `security-headers@file` (`contentTypeNosniff: true`,
  `customFrameOptionsValue: SAMEORIGIN`,
  `referrerPolicy: strict-origin-when-cross-origin`) to
  `gitops/apps/root/platform-traefik-app.yaml` alongside `hsts@file`.
- Add `gitops/workloads/adminer/authorization-policy-deny-all.yaml`
  (`AuthorizationPolicy/deny-all`, empty `spec: {}` in `apps`) and register it
  in `gitops/workloads/adminer/kustomization.yaml`.
- Add `gitops/platform/namespaces/platform-resource-guardrails.yaml` declaring
  `ResourceQuota` and `LimitRange` for `monitoring`, `headlamp`,
  `argo-rollouts`, `traefik`, `cert-manager`, and `external-secrets` (sized
  with 3x–5x rolling-update burst headroom) and register it in
  `gitops/platform/namespaces/kustomization.yaml`.
- Extend `infrastructure/verify/verify-cluster.sh`,
  `scripts/validate-infrastructure-contracts.sh`, and
  `tests/test_infrastructure_tempfiles.py`.
- Update `docs/03.specs/README.md`, `POL-0005`, `AD-0003`,
  `gitops/platform/README.md`, and `infrastructure/verify/README.md`.

##### Out of Scope

- Upstream Helm chart version upgrades (tracked as a separate follow-up phase).
- Modifying `infrastructure/k3d/k3d-cluster.yaml`, `SPEC-0001`, or cluster
  rebuild prior to `t1 = 2026-12-27T10:03:58+09:00`.
- Adding `ResourceQuota`/`LimitRange` to `argocd` or `istio-system`.
- Modifying `hy-home.docker` or host OS files.

#### Behavior Contract

##### Inputs and Outputs

- `.kube-linter.yaml`: enforces `no-read-only-root-fs`, `run-as-non-root`,
  `unset-cpu-requirements`, `unset-memory-requirements`, and `latest-tag`
  across all tracked Kubernetes manifests.
- `gitops/apps/root/platform-traefik-app.yaml`: enforces TLS 1.2+ and sends
  `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`,
  `X-Frame-Options: SAMEORIGIN`, and
  `Referrer-Policy: strict-origin-when-cross-origin` on `websecure`.
- `gitops/workloads/adminer/authorization-policy-deny-all.yaml`: denies L7
  traffic to any workload in `apps` unless explicitly matched by an `ALLOW`
  `AuthorizationPolicy`.
- `gitops/platform/namespaces/platform-resource-guardrails.yaml`: applies
  burst-safe `ResourceQuota` and `LimitRange` objects to `monitoring`,
  `headlamp`, `argo-rollouts`, `traefik`, `cert-manager`, and
  `external-secrets`.

##### Failure Behavior

- Any strict `kube-linter`, schema, policy, contract, or unit test violation
  fails static QA before commit.
- If any live policy, header, or quota impairs workload operation, reverting
  the merge commit on `main` restores prior manifests via Argo CD.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | `SPEC-0006` package, `docs/03.specs/README.md`, `POL-0005`, `AD-0003`, `gitops/platform/README.md`, and `infrastructure/verify/README.md` are updated and pass all document validators. |
| AC-0002 | `.kube-linter.yaml` removes all 5 legacy security/resource exclusions and passes with 0 findings across all tracked manifests including hardened `examples/azure/kubernetes/sample-app.yaml`. |
| AC-0003 | `platform-traefik` enforces TLS 1.2+ and `security-headers@file` alongside `hsts@file`, `apps` deploys `AuthorizationPolicy/deny-all`, and 6 platform namespaces enforce `ResourceQuota`/`LimitRange`. |
| AC-0004 | Static contract guards, `cluster-gate` unit tests, Hosted CI, and live post-merge verification (Argo CD 22/22 `Synced/Healthy`, 5/5 HTTPS `200` with security headers verified, 7-namespace quotas/LimitRanges live, `deny-all` live, `run-all.sh` 6/6 PASS) all pass. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | `qa.py staged` (including strict `kube-linter`), `validate-infrastructure-contracts.sh`, `cluster-gate`, and `validate-document-lifecycle.py --mode ci` pass | Working tree and staged index | Local static validation only | Before and during each commit | Command exit 0 and summary |
| CHK-CI | GitHub Actions PR checks pass | PR head commit | GitHub hosted runners | Before `--merge` | PR URL, head SHA, run IDs |
| CHK-LIVE | Live 5/5 HTTPS `200` + security headers, `apps/deny-all`, 7-namespace quotas/LimitRanges, Argo CD 22/22 `Synced/Healthy`, `run-all.sh` 6/6 PASS | Live `k3d-hyhome` cluster | Read-only live verification | After merge to `main` | `kubectl`, `curl -I`, and `run-all.sh` outputs |

###### Normative and Evidence

- [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
- [POL-0005](../../05.operations/02.policies/0005-app-gitops-onboarding-policy.md)
- [Quality Policy](../../00.workspace/04.quality/0001-quality.md)
- [Approval and Safety Policy](../../00.workspace/04.quality/0002-approval-and-safety.md)

###### Historical and Navigation

- [inc-2026-0002](../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md)

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — governed by `POL-0001`, `POL-0005`, and `AD-0003` | CHK-STATIC |
| [REQ-0004-FR-0014](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — shift-left CI enforcement via `.kube-linter.yaml` | CHK-STATIC, CHK-CI |
| [REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | N/A — governed by `POL-0001` and `POL-0005` | CHK-STATIC, CHK-LIVE |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0004 | N/A — live guardrail regression detection | CHK-STATIC, CHK-CI, CHK-LIVE |

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` on
`feat/strict-lint-traefik-headers-l7-deny-and-quotas` under
[SPEC-0006-PLAN-0001](plan.md), merge via PR after Hosted CI passes, verify
live reconciliation, and advance `SPEC-0006` through `approved` and `completed`.

### 확인 기준

Static checks verify strict `kube-linter`, repository contracts, and unit tests;
Hosted CI verifies PR checks; live `run-all.sh` and HTTPS response header
probes verify post-merge runtime enforcement.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |
| cites | [POL-0005](../../05.operations/02.policies/0005-app-gitops-onboarding-policy.md) |

### 외부 근거

Strict `kube-linter` compatibility across `gitops/`, `infrastructure/`, and
`examples/sample-app/` and live pod resource footprints across the six target
platform namespaces were verified directly against this repository and
`k3d-hyhome`. External documentation grants no authority over local policy.
