---
title: "Istio Sidecar Right-Sizing, PriorityClass Assignment, and Traefik Telemetry Hardening"
version: "0.2.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0003"
---

# Istio Sidecar Right-Sizing, PriorityClass Assignment, and Traefik Telemetry Hardening Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec defines the non-disruptive runtime optimization changes for
`k3d-hyhome` following `SPEC-0002`, so platform maintainers and reviewers can
verify Istio sidecar resource right-sizing, actual `PriorityClass` assignment
across GitOps-managed platform and app workloads, and Traefik phone-home
telemetry/version-check disablement before Argo CD reconciles them.

### 책임과 적용 범위

This Spec owns the change contract, scope boundaries, and acceptance criteria
for `SPEC-0003`. Work order, risks, and rollback stay in
[SPEC-0003-PLAN-0001](plan.md), and execution evidence stays in
[SPEC-0003-TSK-0003](01.tasks/tsk-0003-workload-priority-and-sidecar-tuning.md).

## 내용 계약

### 입력과 전제

Live profiling on `2026-12-26` (`k3d-hyhome`, `d4b47155`, Argo CD 22/22
`Synced/Healthy`, `run-all.sh` 6/6 PASS) showed:
- Injected `istio-proxy` containers consume `3m / 55Mi` (`traefik`) and
  `3m / 56Mi` (`apps/adminer`), while Istio's default `global.proxy.resources`
  sets `requests: 100m/128Mi` and `limits: 2000m/1024Mi`, consuming `2000m/1Gi`
  of the `apps` `ResourceQuota` per injected pod (`2200m/1152Mi` total).
- The three `PriorityClass` objects created in `SPEC-0002`
  (`platform-critical`, `platform-standard`, `apps-default`) are live in the
  cluster, but zero platform or app pods currently set `priorityClassName`.
- Traefik (`42.1.3`) defaults to `global.checkNewVersion: true`, generating
  unnecessary outbound version-check attempts blocked by
  `allow-egress-traefik`.
- The operator's 25-hour `k3s-db` write-rate baseline started at
  `2026-12-26T09:03:58+09:00` (`t1` due `2026-12-27T10:03:58+09:00`), so
  `infrastructure/k3d/k3d-cluster.yaml`, cluster rebuild, and
  `--disable=local-storage` remain deferred until `t1`.

### 본문과 규칙

#### Overview

##### Goal

Reduce single-host sidecar CPU/memory over-reservation by 4x, activate
eviction/scheduling priority protection using the platform `PriorityClass`
hierarchy, disable blocked Traefik phone-home traffic, close `SPEC-0002` with
verified Hosted CI and live evidence, and document the `t1` datastore decision
matrix in `RUN-0001`.

###### Owning Requirements

This Spec serves
[REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md),
and
[REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md).
Its durable operating constraints live in
[POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
(`GITOPS-R020` single-host resource budget). No existing ADR is departed from.

##### Consumers

- Argo CD (`platform-istiod`, `platform-traefik`, `platform-cert-manager`,
  `platform-external-secrets-operator`, `platform-rollouts`,
  `platform-headlamp`, `platform-kiali`, `platform-monitoring`, `adminer`).
- Static validation gates (`scripts/qa.py`, `validate-infrastructure-contracts.sh`).
- Live verification scripts (`infrastructure/verify/run-all.sh`).

#### Scope

##### In Scope

- Transition `SPEC-0002` and `SPEC-0002-PLAN-0001` to `approved`, record
  PR #613 Hosted CI and live `run-all.sh` PASS evidence (`EVD-006`) in
  `SPEC-0002-TSK-0002`, and record operator acceptance (`accepted`) and
  `completed` work rows.
- Document the `t1` (`2026-12-27T10:03:58+09:00`) datastore decision matrix
  (`SQLite + SSD` vs `--cluster-init` embedded etcd) and rebuild-bundle
  candidates (`--disable=local-storage`, kubelet `image-gc` thresholds) in
  `RUN-0001`.
- Set `global.proxy.resources` (`25m/64Mi` → `500m/256Mi`) and
  `global.priorityClassName: platform-critical` in
  `gitops/apps/root/platform-istiod-app.yaml`.
- Set `global.checkNewVersion: false`, `global.sendAnonymousUsage: false`, and
  `priorityClassName: platform-critical` in
  `gitops/apps/root/platform-traefik-app.yaml`.
- Assign `platform-critical` to `cert-manager` (`global.priorityClassName`) and
  `external-secrets` (`priorityClassName`, `certController.priorityClassName`,
  `webhook.priorityClassName`).
- Assign `platform-standard` to `argo-rollouts` (`controller`, `dashboard`),
  `headlamp`, `kiali` (operator + `cr.spec.deployment.priority_class_name`),
  `alloy-k8s-logs`, and `kube-state-metrics`.
- Assign `apps-default` to `gitops/workloads/adminer/rollout.yaml` and
  `examples/sample-app/rollout.yaml`.
- Add static contract assertions in
  `scripts/validate-infrastructure-contracts.sh`.

##### Out of Scope

- Modifying `infrastructure/k3d/k3d-cluster.yaml`, enabling
  `--disable=local-storage`, running operator-approved `helm upgrade` for
  Argo CD or MetalLB, or rebuilding `k3d-hyhome` (deferred until `t1`).
- Adding Istio `Sidecar` CRDs (deferred until workload count grows).
- Modifying `hy-home.docker` or host OS files directly (delivered separately as
  an operator execution guide).

#### Behavior Contract

##### Inputs and Outputs

- `gitops/apps/root/platform-istiod-app.yaml`: configures
  `global.priorityClassName: platform-critical` and
  `global.proxy.resources` (`requests: 25m/64Mi`, `limits: 500m/256Mi`).
- `gitops/apps/root/platform-traefik-app.yaml`: configures
  `global.checkNewVersion: false`, `global.sendAnonymousUsage: false`, and
  `priorityClassName: platform-critical`.
- `gitops/apps/root/platform-cert-manager-app.yaml` and
  `platform-external-secrets-operator-app.yaml`: assign `platform-critical`.
- `gitops/apps/root/platform-rollouts-app.yaml`, `platform-headlamp-app.yaml`,
  `platform-kiali-app.yaml`, `gitops/platform/monitoring/alloy-k8s-logs.yaml`,
  and `gitops/platform/monitoring/kube-state-metrics.yaml`: assign
  `platform-standard`.
- `gitops/workloads/adminer/rollout.yaml` and
  `examples/sample-app/rollout.yaml`: assign `apps-default`.

##### Failure Behavior

- Any invalid Helm value key, YAML syntax error, contract mismatch, or schema
  violation fails static QA before commit.
- If a sidecar limit or priority assignment causes a live regression after
  Argo CD sync, reverting the merge commit restores prior settings cleanly.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | `SPEC-0002` advances to `approved`/`completed` with PR #613 Hosted CI and live `run-all.sh` PASS evidence and operator acceptance, and `RUN-0001` documents the `t1` decision matrix and rebuild-bundle candidates. |
| AC-0002 | `platform-istiod-app.yaml` sets `global.proxy.resources` (`25m/64Mi` → `500m/256Mi`) and `platform-traefik-app.yaml` disables `checkNewVersion`/`sendAnonymousUsage`, verified live on `traefik` and `adminer` `istio-proxy` containers. |
| AC-0003 | GitOps-managed platform and app workloads declare and run with `platform-critical`, `platform-standard`, or `apps-default` `priorityClassName`, protected by static contract guards. |
| AC-0004 | All local static QA, Hosted CI, Argo CD 22/22 `Synced/Healthy`, and live `run-all.sh` (6/6) checks pass without touching `k3d-cluster.yaml` or rebuilding the cluster. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | `qa.py quick`, `staged-qa`, `validate-infrastructure-contracts.sh`, and `cluster-gate` pass | Working tree and staged index | Local static validation only | Before and during each commit | Command exit 0 and summary |
| CHK-CI | GitHub Actions PR checks pass | PR head commit | GitHub hosted runners | Before `--merge` | PR URL, head SHA, run IDs |
| CHK-LIVE | Argo CD 22/22 `Synced/Healthy`, live `priorityClassName` + `500m/256Mi` `istio-proxy` limits, and `run-all.sh` 6/6 PASS | Live `k3d-hyhome` cluster | Read-only live verification | After merge to `main` | `kubectl` and `run-all.sh` outputs |

###### Normative and Evidence

- [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
- [Quality Policy](../../00.workspace/04.quality/0001-quality.md)
- [Approval and Safety Policy](../../00.workspace/04.quality/0002-approval-and-safety.md)

###### Historical and Navigation

- [inc-2026-0002](../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md)

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — governed by `POL-0001` and `RUN-0001` | CHK-STATIC |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — enforces `GITOPS-R020` single-host budget | CHK-STATIC, CHK-LIVE |
| [REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | N/A — activates `SPEC-0002` PriorityClass tiers | CHK-STATIC, CHK-LIVE |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0004 | N/A — full GitOps validation without rebuild | CHK-STATIC, CHK-CI, CHK-LIVE |

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-003` on
`feat/k8s-workload-priority-and-sidecar-tuning` under
[SPEC-0003-PLAN-0001](plan.md), merge via PR after Hosted CI passes, and
verify live Argo CD reconciliation on `k3d-hyhome`.

### 확인 기준

Static QA proves repository contracts; Hosted CI proves PR checks; live
`kubectl` and `run-all.sh` prove runtime `priorityClassName` and sidecar
resource limits.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |

### 외부 근거

Upstream Helm value keys (`global.proxy.resources`, `global.priorityClassName`,
`global.checkNewVersion`, `global.sendAnonymousUsage`, `priorityClassName`,
`controller.priorityClassName`, `dashboard.priorityClassName`,
`certController.priorityClassName`, `webhook.priorityClassName`, and
`cr.spec.deployment.priority_class_name`) were verified with `helm show values`
against the pinned chart versions (`istiod 1.31.4`, `traefik 42.1.3`,
`cert-manager v1.21.3`, `external-secrets 2.15.0`, `argo-rollouts 2.40.9`,
`headlamp 0.41.0`, `kiali-operator 2.35.0`). External documentation grants no
authority over local policy.
