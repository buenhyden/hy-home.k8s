---
title: "Strict Kube-Linter Enforcement, Traefik TLS and Security Headers, Istio L7 Default-Deny, and Platform Namespace Quotas Plan"
version: "0.2.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0006-PLAN-0001"
parent_ids: ["SPEC-0006"]
---

# Strict Kube-Linter Enforcement, Traefik TLS and Security Headers, Istio L7 Default-Deny, and Platform Namespace Quotas Plan

## 문서 개요

### 목적과 독자

This Plan gives platform maintainers and reviewers the work order, checks,
risks, rollback sequence, and durable-owner promotion map for
[SPEC-0006](spec.md).

### 책임과 적용 범위

This Plan owns execution order, verification placement, risk mitigation, and
durable-owner promotion tracking. The change contract stays in
[SPEC-0006](spec.md) and observed execution evidence stays in
[SPEC-0006-TSK-0006](01.tasks/tsk-0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas.md).

## 내용 계약

### 입력과 전제

Branch `feat/strict-lint-traefik-headers-l7-deny-and-quotas` starts from `main`
(`9e438e8b`). During the `2026-12-26` `/grill-me` review, the operator
authorized Phase 1 hardening (`SPEC-0006`) followed by completed package exit
(`SPEC-0002` through `SPEC-0006` per `WS-ADR-0019`), deferring Phase 2 upstream
Helm chart upgrades to a separate follow-up phase.

### 본문과 규칙

#### Overview

##### Outcome

Deliver four repository-static and live-verified defense-in-depth upgrades:
1. Remove five legacy security/resource exclusions from `.kube-linter.yaml` and
   harden `examples/azure/kubernetes/sample-app.yaml` so strict `kube-linter`
   passes across all tracked manifests.
2. Enforce TLS 1.2+ (`tls.options.default.minVersion: VersionTLS12`) and
   `security-headers@file` alongside `hsts@file` on `platform-traefik`.
3. Add namespace-level Istio L7 `AuthorizationPolicy/deny-all` in `apps`.
4. Add burst-safe `ResourceQuota` and `LimitRange` guardrails to `monitoring`,
   `headlamp`, `argo-rollouts`, `traefik`, `cert-manager`, and
   `external-secrets`, and extend live/static/unit verification and canonical
   documentation.

##### Constraints

Changes conform to `POL-0001`, `POL-0005`, and `scripts/validation/platform/ingress.py`
(`hsts@file` contract preserved). No cluster rebuild, `k3d-cluster.yaml` edit,
Helm chart version bump, or secret access occurs.

###### Global Constraints

The [Spec scope](spec.md#scope) applies to every work unit. Every commit runs
through active `scripts/githooks` without `--no-verify`.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| Strict `.kube-linter.yaml` fails on an unhardened example manifest | Pre-verified across all files matching `.pre-commit-config.yaml`; only `examples/azure/kubernetes/sample-app.yaml` needed hardening, fixed in the same PR | platform |
| Platform namespace `ResourceQuota`/`LimitRange` blocks a rolling update or job | Sized quotas at 3x–5x live steady usage with generous `LimitRange` `min`/`max` covering all initContainers, sidecars, and startupapicheck jobs | platform |
| `AuthorizationPolicy/deny-all` in `apps` blocks `adminer` | `adminer-allow-traefik` (`action: ALLOW`, principal `cluster.local/ns/traefik/sa/traefik`, TCP `8080`) explicitly permits `adminer`; verified live via HTTPS `200` | platform |
| Traefik `security-headers@file` conflicts with `_controller_values_ok` | Kept `hsts@file` unchanged with `stsSeconds: 31536000` and appended `security-headers@file`; verified via `platform-assurance` and live `curl -I` | platform |

###### Escalation

Stop and escalate to the operator if any static validator, Hosted CI gate, or
live Argo CD sync fails unexpectedly.

#### Dependencies

##### Prerequisites

- Clean `main` base (`9e438e8b`) with `SPEC-0002` through `SPEC-0005` completed.
- Prepared validation venv at `$HOME/.venvs/hyhome-validation`.

##### Shared Resources

- `.kube-linter.yaml`, `gitops/apps/root/platform-traefik-app.yaml`,
  `gitops/platform/namespaces/kustomization.yaml`,
  `gitops/workloads/adminer/kustomization.yaml`, `POL-0005`, `AD-0003`,
  `docs/03.specs/README.md`, `gitops/platform/README.md`,
  `infrastructure/verify/README.md`, `scripts/validate-infrastructure-contracts.sh`,
  and `tests/test_infrastructure_tempfiles.py`.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Author `SPEC-0006` package and update `docs/03.specs/README.md`, `POL-0005`, `AD-0003`, `gitops/platform/README.md`, and `infrastructure/verify/README.md` | None | [Task](01.tasks/tsk-0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas.md) | `qa.py staged`, `validate-document-lifecycle.py --mode ci` |
| WORK-002 | [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Tighten `.kube-linter.yaml`, harden `examples/azure/kubernetes/sample-app.yaml`, add Traefik TLS 1.2+ & security headers, add `apps/AuthorizationPolicy/deny-all`, and add 6 platform namespace `ResourceQuota`/`LimitRange` manifests | WORK-001 | [Task](01.tasks/tsk-0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas.md) | `qa.py staged` (strict `kube-linter`), `validate-infrastructure-contracts.sh` |
| WORK-003 | [AC-0004](spec.md#criteria) | Extend `verify-cluster.sh`, static contract guards, and `cluster-gate` unit tests, merge PR after Hosted CI, and verify live cluster | WORK-002 | [Task](01.tasks/tsk-0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas.md) | `cluster-gate`, Hosted CI, live `curl -I` headers, `run-all.sh` |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Authored `SPEC-0006` package and synchronized canonical docs | none | platform | `docs/03.specs/`, `docs/02.architecture/01.descriptions/0003-current-local-gitops-platform.md`, `docs/05.operations/02.policies/0005-app-gitops-onboarding-policy.md`, `gitops/platform/README.md`, `infrastructure/verify/README.md` | AC-0001 | CHK-STATIC |
| WORK-002 | Strict `.kube-linter.yaml`, hardened Azure example, Traefik TLS 1.2+/security headers, `apps/deny-all`, and 6 platform namespace quotas/LimitRanges | WORK-001 | platform | `.kube-linter.yaml`, `examples/azure/kubernetes/sample-app.yaml`, `gitops/apps/root/platform-traefik-app.yaml`, `gitops/workloads/adminer/`, `gitops/platform/namespaces/` | AC-0002, AC-0003 | CHK-STATIC |
| WORK-003 | Extended live/static verifiers and unit tests, Hosted CI, and live verification | WORK-002 | platform | `infrastructure/verify/verify-cluster.sh`, `scripts/validate-infrastructure-contracts.sh`, `tests/test_infrastructure_tempfiles.py`, `docs/03.specs/0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas/` | AC-0004 | CHK-STATIC, CHK-CI, CHK-LIVE |

###### Change and Rollback

- Revert the PR merge commit on `main`; Argo CD automatically restores prior
  Traefik middleware, namespace quotas, and `apps` policies.

##### Dependency Edges

`WORK-001` establishes the Spec package and canonical documentation updates
before `WORK-002` tightens CI lint and platform/workload manifests and
`WORK-003` extends live/static verifiers and unit tests.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | `qa.py staged` (including strict `kube-linter`), `validate-infrastructure-contracts.sh`, `cluster-gate`, and `validate-document-lifecycle.py --mode ci` pass | Working tree and staged index | Local static checks only | Before each commit | Command exit 0 |
| CHK-CI | GitHub Actions PR checks pass | PR head | Hosted runners | Before `--merge` | PR URL, SHA, run IDs |
| CHK-LIVE | Live 5/5 HTTPS `200` with security headers, `apps/deny-all`, 7-namespace quotas/LimitRanges, Argo CD 22/22 `Synced/Healthy`, `run-all.sh` 6/6 PASS | Live `k3d-hyhome` | Read-only live verification | After merge | `kubectl`, `curl -I`, and `run-all.sh` |

##### Evidence Plan

Record observed static QA, Hosted CI, and live verification evidence in
[SPEC-0006-TSK-0006](01.tasks/tsk-0006-strict-lint-traefik-headers-l7-deny-and-platform-quotas.md)
across the chained approval and completion PRs.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

`POL-0005`, `AD-0003`, `gitops/platform/README.md`, and
`infrastructure/verify/README.md` reflect the tightened lint, Traefik security
headers, `apps` L7 default-deny, and 7-namespace resource guardrails.

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` on
`feat/strict-lint-traefik-headers-l7-deny-and-quotas`, merge PR 1 after Hosted
CI passes, verify live reconciliation, and advance `SPEC-0006` through
`approved` and `completed`.

### 확인 기준

All static QA gates (including strict `kube-linter`), `cluster-gate` unit
tests, Hosted CI checks, live security header probes, and `run-all.sh` pass.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0006](spec.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |
| cites | [POL-0005](../../05.operations/02.policies/0005-app-gitops-onboarding-policy.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
