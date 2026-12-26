---
title: "K3s Stability and Platform Resource Hardening"
version: "0.2.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0001"
---

# K3s Stability and Platform Resource Hardening Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec defines the repository-backed stabilization and platform resource
hardening changes for `k3d-hyhome` following `inc-2026-0002`, so operators and
reviewers can verify every infrastructure and GitOps manifest change statically
before live application after the 25-hour `k3s-db` write-rate measurement
(`t0` to `t1`).

### 책임과 적용 범위

This Spec owns the change contract, boundaries, and acceptance criteria for
control-plane isolation, Kine write-load and overhead reduction, and platform
pod resource requests/limits hardening. Work order, risks, and rollback stay in
[SPEC-0001-PLAN-0001](plan.md), and execution evidence stays in
[SPEC-0001-TSK-0001](01.tasks/tsk-0001-k3s-stability-and-resource-hardening.md).

## 내용 계약

### 입력과 전제

Live read-only observation on `2026-12-26` (`inc-2026-0002`) showed:
- `k3d-hyhome-server-0` exited 87 times over three days (`exitCode=1`) with
  Kine SQLite `level=fatal msg="Transaction commit failed: sql: transaction has already been committed or rolled back"` under host CPU/swap/I/O contention.
- `k3d-hyhome-server-0` had no control-plane taint, so core workloads
  (`traefik`, `argocd-server`, `argo-rollouts`, `cert-manager-webhook`,
  `metallb-controller`) restarted whenever `server-0` crashed.
- `infrastructure/argocd/values-local.yaml` set `timeout.reconciliation: 30s`
  (6x the default `180s`).
- `infrastructure/bootstrap-local.sh` installed MetalLB `0.16.1` with default
  `frrk8s.enabled=true` (21 unused BGP/FRR containers, ~420Mi RAM) despite an
  L2-only (`L2Advertisement`) configuration.
- 14 platform containers across Argo CD, External Secrets Operator,
  cert-manager, Traefik, and MetalLB ran without resource limits (`BestEffort`
  or unbounded), including `argocd-application-controller-0` (353Mi actual,
  OOMKilled on `2026-12-24`).

The operator is running a 25-hour `k3s-db` write-rate baseline (`t0` to `t1`).
Live cluster changes and the datastore choice (SQLite vs embedded etcd
`--cluster-init`) remain deferred until `t1` completes.

### 본문과 규칙

#### Overview

##### Goal

Reduce `k3d-hyhome-server-0` blast radius and Kine write/resource contention
through declarative repository changes, and promote remaining BestEffort
platform controllers to bounded Burstable pods within the single-host resource
budget (`GITOPS-R020`).

###### Owning Requirements

This Spec serves
[REQ-0004-FR-0001](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md),
and
[REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md).
Its durable operating constraints live in
[POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
(carrying the single-host baseline, dedicated k8s router, external stateful
store, Traefik ingress, and fixed `10.250.0.0/24` network contracts of
`PROD-ADR-0013`, `PROD-ADR-0014`, `PROD-ADR-0015`, `PROD-ADR-0018`, and
`PROD-ADR-0022`). No existing decision is departed from; the potential embedded
etcd (`--cluster-init`) transition is explicitly deferred to a `t1` decision
gate and a separate ADR if selected.

##### Consumers

- Platform operators applying bootstrap/Helm/taint changes after `t1`.
- Argo CD reconciling `gitops/apps/root/*.yaml` once merged to `main`.
- Static validation gates (`scripts/qa.py`, `validate-infrastructure-contracts.sh`,
  `validate-gitops-structure.sh`, `validate-k8s-manifests.sh`,
  `validate-policy-gates.sh`).

#### Scope

##### In Scope

- Record `inc-2026-0002` (`status: detected` → `investigating`) and update
  `docs/05.operations/04.incidents/README.md`.
- Add `server:*` taint `--node-taint=node-role.kubernetes.io/control-plane=true:NoSchedule`
  in `infrastructure/k3d/k3d-cluster.yaml`.
- Change `configs.cm.timeout.reconciliation` from `30s` to `180s` and add
  explicit CPU/memory requests and limits for all five Argo CD components in
  `infrastructure/argocd/values-local.yaml`.
- Disable unused FRR (`--set frrk8s.enabled=false --set speaker.frr.enabled=false`)
  and set MetalLB `controller` and `speaker` CPU/memory requests and limits in
  `infrastructure/bootstrap-local.sh`.
- Add explicit CPU/memory requests and limits to
  `gitops/apps/root/platform-cert-manager-app.yaml` (`controller` limits,
  `cainjector`, `webhook`),
  `gitops/apps/root/platform-external-secrets-operator-app.yaml` (main
  controller, `webhook`, `certController`),
  `gitops/apps/root/platform-traefik-app.yaml` (`resources`),
  `gitops/apps/root/platform-istio-cni-app.yaml` (`resources`), and
  `gitops/apps/root/platform-kiali-app.yaml` (`cr.spec.deployment.resources`).
- Add static contract regression guards in
  `scripts/validate-infrastructure-contracts.sh`, opt-in live isolation check
  `CHECK_CONTROL_PLANE_ISOLATION=true` in `infrastructure/verify/verify-cluster.sh`
  with unit tests in `tests/test_infrastructure_tempfiles.py`, and align
  `RUN-0001`, `infrastructure/README.md`, and `infrastructure/verify/README.md`.
- Assumptions: `istio-cni-node` and `metallb-speaker` DaemonSets already carry
  `node-role.kubernetes.io/control-plane:NoSchedule` tolerations (verified by
  live read-only inspection on `2026-12-26`).

##### Out of Scope

- Enabling `--cluster-init` (embedded etcd), rebuilding `k3d-hyhome`, or
  adding an external PostgreSQL Kine datastore before the `t1`
  (`2026-12-27T10:03:58+09:00`) decision gate (external PG is excluded under
  `PROD-ADR-0015`; SQLite + SSD vs embedded etcd is decided at `t1`).
- Disabling `local-path-provisioner` (`--disable=local-storage`, deferred to
  the future cluster-rebuild bundle in `RUN-0001`).
- Promoting Pod Security Admission `enforce` labels, adding new
  NetworkPolicies, or adding `LimitRange`/`ResourceQuota`/`PriorityClass`
  (delivered separately in `SPEC-0002` and `SPEC-0003`).
- `hy-home.docker` host tuning and Prometheus/Alertmanager rule changes (owned
  by the external Docker workspace).
- Reading or committing secret values.

#### Behavior Contract

##### Inputs and Outputs

- `infrastructure/k3d/k3d-cluster.yaml`: keeps `servers: 1`, `agents: 3`,
  subnet `10.250.0.0/24`, API `192.168.0.13:6550`, router `192.168.0.14:80/443`,
  and adds `--node-taint=node-role.kubernetes.io/control-plane=true:NoSchedule`
  under `options.k3s.extraArgs` for `server:*`.
- `infrastructure/argocd/values-local.yaml`: sets `timeout.reconciliation: 180s`
  and configures Burstable CPU/memory requests and limits:
  - `controller`: `100m/512Mi` requests, `500m/1Gi` limits
  - `repoServer`: `50m/128Mi` requests, `500m/512Mi` limits
  - `server`: `50m/64Mi` requests, `250m/256Mi` limits
  - `applicationSet`: `25m/64Mi` requests, `200m/256Mi` limits
  - `notifications`: `25m/64Mi` requests, `200m/256Mi` limits
- `infrastructure/bootstrap-local.sh`: installs `metallb/metallb` `0.16.1` with
  `frrk8s.enabled=false`, `speaker.frr.enabled=false`,
  `controller.resources` (`25m/64Mi` req, `200m/256Mi` lim), and
  `speaker.resources` (`25m/64Mi` req, `200m/128Mi` lim).
- `gitops/apps/root/platform-cert-manager-app.yaml`: keeps controller requests
  `50m/64Mi` and adds limits `200m/256Mi`; adds `cainjector.resources`
  (`25m/64Mi` req, `200m/256Mi` lim) and `webhook.resources` (`25m/32Mi` req,
  `200m/128Mi` lim).
- `gitops/apps/root/platform-external-secrets-operator-app.yaml`: adds Helm
  values `resources` (`25m/64Mi` req, `200m/256Mi` lim),
  `certController.resources` (`25m/64Mi` req, `200m/256Mi` lim), and
  `webhook.resources` (`25m/64Mi` req, `200m/128Mi` lim).
- `gitops/apps/root/platform-traefik-app.yaml`: adds top-level `resources`
  (`50m/64Mi` req, `300m/256Mi` lim).
- `gitops/apps/root/platform-istio-cni-app.yaml`: adds top-level `resources`
  (`50m/64Mi` req, `200m/256Mi` lim).
- `gitops/apps/root/platform-kiali-app.yaml`: adds `cr.spec.deployment.resources`
  (`25m/64Mi` req, `300m/512Mi` lim).

##### Failure Behavior

- Any invalid YAML, broken shell syntax, chart render failure, contract
  mismatch, or secret-handling error fails the corresponding local static gate
  before commit.
- If live reconciliation or Helm upgrade after `t1` reveals a pod OOM or
  scheduling regression, rollback restores the prior values via Git revert,
  `helm rollback`, and removing the `server-0` taint without affecting external
  data stores.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | `inc-2026-0002` records the observed `k3d-hyhome-server-0` 87-restart Kine SQLite incident (`detected` → `investigating`) and passes document profile, link, and lifecycle checks. |
| AC-0002 | `infrastructure/k3d/k3d-cluster.yaml`, `infrastructure/argocd/values-local.yaml`, and `infrastructure/bootstrap-local.sh` declare the `server:*` control-plane taint, Argo CD `180s` reconciliation + 5-component resources, and MetalLB L2-only (`frrk8s.enabled=false`) + controller/speaker resources, passing shell syntax, Helm template render, and infrastructure contract checks. |
| AC-0003 | `platform-cert-manager-app.yaml`, `platform-external-secrets-operator-app.yaml`, and `platform-traefik-app.yaml` declare explicit CPU/memory requests and limits and pass GitOps structure, manifest syntax, secret-handling, and conftest policy checks. |
| AC-0004 | All modified surfaces pass selected local QA (`qa.py quick` and exact-index `qa.py staged` via active commit hooks) with no live cluster mutation and no commits on `main`. |

##### Verification Strategy

All checks in this Spec run in the repository-static lane. Live cluster taint,
Helm upgrade, Argo CD reconciliation, and 72-hour stability remain `DEFER`
until after the operator's `t1` measurement and explicit approval.

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-INFRA | Infrastructure contracts, shell syntax, and MetalLB/Argo CD chart render remain valid | Modified `infrastructure/` files and local Helm charts | Static repository and offline template render; proves no live cluster state | Before commit on `infrastructure/` changes | Command exit 0 and captured summary |
| CHK-GITOPS | GitOps hierarchy, YAML syntax, secret handling, and conftest policy gates pass | Modified `gitops/apps/root/*.yaml` files | Static repository check; proves no live Argo CD sync | Before commit on `gitops/` changes | Command exit 0 and captured summary |
| CHK-QA | Selected affected `quick` and exact-index `staged` QA gates (including document profiles, links, lifecycle, and style) pass | Working tree (`quick`) and staged index (`staged`) | Local validation venv (`hyhome-validation`); does not replace hosted CI or live checks | Before and during each logical commit | `qa.py quick` and commit-hook `staged-qa` output |

###### Normative and Evidence

- [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
- [Quality Policy](../../00.workspace/04.quality/0001-quality.md)
- [Approval and Safety Policy](../../00.workspace/04.quality/0002-approval-and-safety.md)

###### Historical and Navigation

- [inc-2026-0001](../../05.operations/04.incidents/2026/inc-0001-k3d-subnet-api-egress/incident.md)
- [inc-2026-0002](../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md)

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — durable controls live in `POL-0001` (`PROD-ADR-0013` unchanged) | CHK-QA |
| [REQ-0004-FR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — durable controls live in `POL-0001` (`PROD-ADR-0022` unchanged) | CHK-INFRA, CHK-QA |
| [REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | N/A — durable controls live in `POL-0001` (`PROD-ADR-0018` unchanged) | CHK-GITOPS, CHK-QA |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0004 | N/A — durable controls live in `POL-0001` (`PROD-ADR-0015` unchanged) | CHK-QA |

## 적용과 확인

### 적용 방법

Changes from `WORK-001` through `WORK-004` were merged via PR #612 (`b2c455a4`)
and applied in-place on `k3d-hyhome` with operator approval (`EVD-008`,
`EVD-009`). Hold cluster rebuild, `--disable=local-storage`, and the SQLite vs
embedded etcd (`--cluster-init`) decision until the operator completes the
25-hour `k3s-db` measurement (`t1 = 2026-12-27T10:03:58+09:00`) and confirms
72-hour stability.

### 확인 기준

Static checks verify syntax, template rendering, policy gates, and document
contracts on the feature branch only. Live cluster stability, taint isolation,
and resource behavior require separate operator-approved runtime observation
after `t1`.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) |
| cites | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) |

### 외부 근거

Upstream Helm chart value paths (`controller.resources`, `repoServer.resources`,
`server.resources`, `applicationSet.resources`, `notifications.resources`,
`frrk8s.enabled`, `speaker.frr.enabled`, `cainjector.resources`,
`webhook.resources`, `certController.resources`, and Traefik top-level
`resources`) were verified against the pinned chart versions (`argo-cd 10.4.0`,
`metallb 0.16.1`, `cert-manager v1.21.3`, `external-secrets 2.15.0`,
`traefik 42.1.3`). External documentation grants no authority over local policy.
