---
title: "Workload Zero-Trust, Kine Object Hygiene, Alloy Modernization, and Live Guardrail Verification"
version: "0.2.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0004"
---

# Workload Zero-Trust, Kine Object Hygiene, Alloy Modernization, and Live Guardrail Verification Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec defines the next modernization and hardening bundle for `hy-home.k8s`
following `SPEC-0001` through `SPEC-0003`, giving platform maintainers and
reviewers a clear contract for workload ServiceAccount token minimization,
Kine/SQLite object history hygiene, in-cluster Grafana Alloy version alignment,
and live guardrail verification coverage.

### 책임과 적용 범위

This Spec owns the change contract, scope boundaries, and acceptance criteria
for `SPEC-0004`. Work order, risks, and rollback stay in
[SPEC-0004-PLAN-0001](plan.md), and execution evidence stays in
[SPEC-0004-TSK-0004](01.tasks/tsk-0004-zero-trust-kine-hygiene-and-observability-modernization.md).

## 내용 계약

### 입력과 전제

Full-workspace inspection on `2026-12-26` (`main` `a3d0a811`, `k3d-hyhome`
Argo CD 22/22 `Synced/Healthy`, `run-all.sh` 6/6 PASS, `k3d-hyhome-server-0`
Up 3 hours with 0 restarts) identified four non-disruptive improvements:
- `apps/adminer` and `examples/sample-app/rollout.yaml` leave
  `automountServiceAccountToken` unset (default `true`), mounting the default
  Kubernetes API ServiceAccount token into app containers that never call the
  Kubernetes API. Live `istio-sidecar-injector` injects its own projected
  `istio-token` volume for `istio-proxy`, so disabling pod-level automount
  preserves STRICT mTLS while removing the API token from app containers.
- Owned Deployments, Rollouts, and Argo CD Applications omit
  `revisionHistoryLimit` (default `10`), leaving 68 historical ReplicaSets in
  Kine SQLite across cluster namespaces.
- In-cluster `gitops/platform/monitoring/alloy-k8s-logs.yaml` runs
  `grafana/alloy:v1.18.1` while the host `hy-home.docker` Alloy runs
  `v1.22.0`; `alloy validate` on `grafana/alloy:v1.22.0` passes cleanly with
  the existing River config.
- `infrastructure/verify/verify-cluster.sh` validates node topology, MetalLB,
  and `CHECK_CONTROL_PLANE_ISOLATION=true`, but does not yet verify live
  PR #613–#617 guardrails (`apps`/`traefik` PSA `enforce=restricted`, `apps`
  `LimitRange`/`ResourceQuota`, `PriorityClass` tiers, `500m/256Mi`
  `istio-proxy`, `adminer` `readOnlyRootFilesystem` + no SA token automount,
  and monitoring `startupProbe` + `revisionHistoryLimit`).

### 본문과 규칙

#### Overview

##### Goal

Eliminate unnecessary Kubernetes API token mounts on app workloads, cap
historical revision objects in Kine SQLite (`revisionHistoryLimit: 3`), align
in-cluster Grafana Alloy with `v1.22.0`, and extend live verification and
static contract guards to cover all platform guardrails continuously.

###### Owning Requirements

This Spec serves
[REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md),
and
[REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md).
Its durable operating constraints live in
[POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
(`GITOPS-R020`, `GITOPS-R022`). No existing ADR is departed from.

##### Consumers

- Argo CD (`root-platform`, `platform-*`, `apps-generator`, `adminer`).
- Static validation gates (`scripts/qa.py`, `validate-infrastructure-contracts.sh`).
- Live verification scripts (`infrastructure/verify/verify-cluster.sh`, `run-all.sh`) and unit tests (`tests/test_infrastructure_tempfiles.py`).

#### Scope

##### In Scope

- Set `automountServiceAccountToken: false` and `revisionHistoryLimit: 3` on
  `gitops/workloads/adminer/rollout.yaml` and `examples/sample-app/rollout.yaml`.
- Set `revisionHistoryLimit: 3` on `gitops/platform/monitoring/alloy-k8s-logs.yaml`,
  `gitops/platform/monitoring/kube-state-metrics.yaml`,
  `gitops/clusters/local/root-application.yaml`,
  `gitops/clusters/local/applicationset-apps.yaml`, and all
  `gitops/apps/root/platform-*-app.yaml` Applications.
- Upgrade `gitops/platform/monitoring/alloy-k8s-logs.yaml` from
  `grafana/alloy:v1.18.1` to `grafana/alloy:v1.22.0` and refresh
  `gitops/README.md`.
- Add opt-in `CHECK_PLATFORM_GUARDRAILS=true` live verification in
  `infrastructure/verify/verify-cluster.sh`, update
  `infrastructure/verify/README.md`, add unit tests in
  `tests/test_infrastructure_tempfiles.py`, and add static contract assertions
  in `scripts/validate-infrastructure-contracts.sh`.

##### Out of Scope

- Modifying `infrastructure/k3d/k3d-cluster.yaml`, running operator-approved
  `helm upgrade` for Argo CD/MetalLB, or rebuilding `k3d-hyhome` (deferred
  until `t1 = 2026-12-27T10:03:58+09:00`).
- Adding Istio `AuthorizationPolicy` (requires separate `appproject-apps.yaml`
  whitelist and onboarding policy update) or Ingress-direction
  `NetworkPolicy` manifests (deferred to a separate follow-up Spec).
- Modifying `hy-home.docker` or host OS files.

#### Behavior Contract

##### Inputs and Outputs

- `gitops/workloads/adminer/rollout.yaml` and
  `examples/sample-app/rollout.yaml`: set `spec.revisionHistoryLimit: 3` and
  `spec.template.spec.automountServiceAccountToken: false`.
- `gitops/platform/monitoring/alloy-k8s-logs.yaml`: runs
  `grafana/alloy:v1.22.0` with `spec.revisionHistoryLimit: 3`.
- `gitops/platform/monitoring/kube-state-metrics.yaml`: sets
  `spec.revisionHistoryLimit: 3`.
- `gitops/apps/root/platform-*-app.yaml`,
  `gitops/clusters/local/root-application.yaml`, and
  `gitops/clusters/local/applicationset-apps.yaml`: set
  `revisionHistoryLimit: 3`.
- `infrastructure/verify/verify-cluster.sh`: when
  `CHECK_PLATFORM_GUARDRAILS=true`, verifies live `apps`/`traefik` PSA
  `enforce=restricted`, `apps` `LimitRange`/`ResourceQuota`, `PriorityClass`
  3-tier objects, `traefik`/`adminer` `istio-proxy` `500m/256Mi`, `adminer`
  `readOnlyRootFilesystem=true` + `automountServiceAccountToken=false`, and
  monitoring `startupProbe` + `revisionHistoryLimit=3`.

##### Failure Behavior

- Any schema error, River config error, policy gate failure, shell lint issue,
  or unit test regression fails static QA before commit.
- If `grafana/alloy:v1.22.0` or `adminer` `automountServiceAccountToken: false`
  fails readiness/canary probes live, Argo Rollouts automatically aborts
  `adminer` and reverting the merge commit restores all prior manifests.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | `SPEC-0004` package (`spec.md`, `plan.md`, `tsk-0004`), `docs/03.specs/README.md`, `gitops/README.md`, and `infrastructure/verify/README.md` are authored and pass all document validators. |
| AC-0002 | `adminer` and `examples/sample-app` set `automountServiceAccountToken: false` and `revisionHistoryLimit: 3`, and owned monitoring Deployments plus all Argo CD Applications set `revisionHistoryLimit: 3`. |
| AC-0003 | `alloy-k8s-logs` runs `grafana/alloy:v1.22.0` (validated with `alloy validate`) and reconciles cleanly live with 0 restarts. |
| AC-0004 | `verify-cluster.sh` supports `CHECK_PLATFORM_GUARDRAILS=true` with passing `cluster-gate` unit tests, static contract guards pass, Hosted CI passes, and live `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` passes 6/6 with Argo CD 22/22 `Synced/Healthy`. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | `alloy validate`, `qa.py staged`, `validate-infrastructure-contracts.sh`, and `cluster-gate` pass | Working tree and staged index | Local static validation only | Before and during each commit | Command exit 0 and summary |
| CHK-CI | GitHub Actions PR checks pass | PR head commit | GitHub hosted runners | Before `--merge` | PR URL, head SHA, run IDs |
| CHK-LIVE | Argo CD 22/22 `Synced/Healthy`, `alloy:v1.22.0` 0 restarts, `adminer` canary `Healthy` without SA token mount, and `run-all.sh` (`CHECK_PLATFORM_GUARDRAILS=true`) 6/6 PASS | Live `k3d-hyhome` cluster | Read-only live verification | After merge to `main` | `kubectl` and `run-all.sh` outputs |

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
| [REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — reduces workload token exposure and Kine history bloat | CHK-STATIC, CHK-LIVE |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | N/A — aligns in-cluster Alloy with host `v1.22.0` | CHK-STATIC, CHK-LIVE |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0004 | N/A — live guardrail regression detection | CHK-STATIC, CHK-CI, CHK-LIVE |

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` on
`feat/zero-trust-kine-hygiene-and-alloy-v1-22` under
[SPEC-0004-PLAN-0001](plan.md), merge via PR after Hosted CI passes, verify
live reconciliation and `CHECK_PLATFORM_GUARDRAILS=true`, and promote
`SPEC-0004` to `approved` in the follow-up PR.

### 확인 기준

Static checks verify repository contracts and unit tests; Hosted CI verifies PR
checks; live `run-all.sh` with `CHECK_PLATFORM_GUARDRAILS=true` verifies
post-merge runtime enforcement.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |

### 외부 근거

`grafana/alloy:v1.22.0` compatibility was verified locally with `alloy validate`
against `gitops/platform/monitoring/alloy-k8s-logs.yaml` ConfigMap contents.
Istio projected `istio-token` sidecar injection behavior was verified directly
against live `istio-system/cm/istio-sidecar-injector`. External documentation
grants no authority over local policy.
