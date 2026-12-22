---
title: "Argo Rollouts Progressive Delivery Architecture Description"
version: "4.0.3"
type: "product/architecture-description"
status: "active"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-AD-0001"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# Argo Rollouts Progressive Delivery Architecture Description

## 문서 개요

### 목적과 독자

This architecture description lets architects, GitOps implementers, and reviewers inspect the structural boundary for Argo Rollouts Progressive Delivery. The actual components and flow are under [Structure](#structure) and [Runtime Behavior](#runtime-behavior).

### 책임과 적용 범위

platform maintains the current architecture description. The owned and excluded system boundary is stated in [System Boundary](#system-boundary); constraints remain in [Constraints](#constraints).

## 내용 계약

### 입력과 전제

Inputs and assumptions remain in the cited upstream requirements, boundaries, and payload sections.

### 본문과 규칙

#### 설계 대상과 제품 경계

<a id="system-boundary"></a>

**System Boundary**

- **Owns**:
  - The Argo Rollouts Helm chart deployment boundary
  - The `argo-rollouts` namespace and the controller/dashboard runtime boundary
  - The AppProject allow-list and the boundary for using Rollouts in the `apps` namespaces
  - The Rollouts Dashboard access path `rollouts.hy-k8s.home.arpa`
  - Controller metrics endpoint that in-cluster Alloy scrapes and remote-writes to the external Prometheus
- **Does Not Own**:
  - Choosing an individual application's delivery strategy
  - Application image build and release policy
  - Slack notification templates and credential management
- **Non-goals**:
  - Forcing automatic promotion by default (the platform imposes no promotion mode; see [REQ-0001-IF-0002](../../01.requirements/0001-argo-rollouts-progressive-delivery.md))
  - Multi-cluster Rollouts
  - Standardizing per-app Analysis metrics

**Purpose and Readers**

This document defines the reference architecture and quality attributes of progressive delivery based on Argo Rollouts.
It describes the current GitOps declarations and traces them to the platform requirements. The operational verification scope is recorded under [Normal Flow](#normal-flow).

<a id="current-architecture-summary"></a>

**Current architecture summary**

GitOps declares the Argo Rollouts controller and dashboard in the `argo-rollouts` namespace. The designed workload path combines `Rollout`, `AnalysisTemplate`, Istio routing, Traefik, and cert-manager TLS.
The platform owns the controller install, dashboard access, AppProject permissions, observability exposure, and a default that imposes no promotion mode, with failure safety through an approved `AnalysisTemplate`.

**Context**

- **Consumes**:
  - ArgoCD App-of-Apps reconciliation
  - Traefik and the cert-manager `mkcert-ca-issuer`
  - The external Prometheus and observability stack (analysis queries use `https://prometheus.hy.home.arpa`, [PROD-ADR-0016](../02.decisions/0016-external-services-over-host-addresses.md))
  - Per-application Rollout manifests

<a id="constraints"></a>

**Constraints**

**Agent architecture requirements**

- **Model/Provider Strategy**: Agents may update docs and manifests only through repo-backed GitOps flow.
- **Tooling Boundary**: Direct `kubectl apply` or live promotion is not allowed without explicit human approval.
- **Memory & Context Strategy**: durable change evidence stays in Git history, and common policy refers to `.agents/governance/`.
- **Guardrail Boundary**: the Rollouts controller sends only its completion and abort events to the shared Slack channel; the notification architecture is owned by [PROD-AD-0002](./0002-argo-notifications-slack.md).
- **Latency / Cost Budget**: Not applicable.

#### 컴포넌트 및 데이터 흐름

<a id="structure"></a>

**Building Blocks**

- Platform root app includes `gitops/apps/root/platform-rollouts-app.yaml`.
- The chart source and exact revision are owned by the [Rollouts Application](../../../gitops/apps/root/platform-rollouts-app.yaml); this AD does not maintain a second version pin.
- The Application targets `argo-rollouts` for the controller and dashboard.
- The declared dashboard route uses Traefik TLS behind the dedicated k8s router for browser access ([PROD-ADR-0014](../02.decisions/0014-dedicated-k8s-ingress-router.md)).
- Application teams consume the CRDs through workload manifests, for example `gitops/workloads/adminer/rollout.yaml`.

**Interfaces**

- **Key Entities / Flows**:
  - `Rollout`: application deployment state machine.
  - `AnalysisTemplate` / `AnalysisRun`: application-level metrics-driven safety checks; the current app onboarding pattern requires an `AnalysisTemplate` during canary rollout steps.
  - `Service` stable/canary pair: traffic targets for rollout steps.
  - `VirtualService` / `DestinationRule`: Istio routing for mesh-aware workloads.
- **Storage Strategy**:
  - Rollouts state is Kubernetes API state. No separate database is introduced.
  - Controller metrics are scraped in-cluster by Alloy ([PROD-ADR-0023](../02.decisions/0023-authenticated-otlp-trace-and-log-export.md)) and remote-written to the external Prometheus; no metrics NodePort remains.
- **Data Boundaries**:
  - No credentials are introduced by Rollouts itself; the reference analysis consumes the ESO-synced `prometheus-api-auth` Secret from the app namespace, and the controller trusts the gateway CA from the `hy-home-root-ca` ConfigMap in `argo-rollouts`.

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| Rollouts dashboard `rollouts.hy-k8s.home.arpa` | `argo-rollouts` dashboard | Browser users | [Rollouts Application](../../../gitops/apps/root/platform-rollouts-app.yaml) | DNS, TLS or ingress failure prevents browser access; the operator checks the route and certificate separately from controller health before restoring the declared path. |
| Controller metrics `argo-rollouts:8090` | Argo Rollouts controller | In-cluster Alloy, remote-written to the external Prometheus | [PROD-ADR-0023](../02.decisions/0023-authenticated-otlp-trace-and-log-export.md) | A failed scrape or remote-write leaves telemetry incomplete; inspect the Alloy target and backend path without treating missing metrics as a healthy controller or a failed Rollout. |
| `Rollout` and `AnalysisTemplate` CRDs | Application teams through workload manifests | Argo Rollouts controller | [Reference Rollout](../../../gitops/workloads/adminer/rollout.yaml) | Missing CRDs or a rejected AppProject kind prevents reconciliation; correct the dependency or reviewed allow-list in Git before retrying, without bypassing project admission. |
| Analysis queries to `https://prometheus.hy.home.arpa` | Reference `AnalysisTemplate` | External Prometheus | [Reference analysis](../../../gitops/workloads/adminer/analysis-template.yaml), [PROD-ADR-0016](../02.decisions/0016-external-services-over-host-addresses.md) | Transport, TLS, credential or query errors are not a passing measurement. Inspect the AnalysisRun and restore its dependency; a failed stability measurement follows the declared abort path instead of authorizing promotion. |

#### 배포·운영 토폴로지

<a id="runtime-behavior"></a>

<a id="normal-flow"></a>

**Normal Flow**

- **Runtime / Platform**:
  - Linux server + k3d/k3s local platform managed by ArgoCD.
  - Namespace: `argo-rollouts`.
  - Dashboard host: `rollouts.hy-k8s.home.arpa`.
- **Declared Deployment Model**:
  - `platform-rollouts` ArgoCD Application declares the Helm chart installation.
  - `gitops/apps/root/kustomization.yaml` includes the Application.
  - AppProject `platform` allows the chart repo and destination namespace.
  - AppProject `apps` allows application workloads to use Rollout and Analysis resources.
- **Verification Scope**:
  - Static checks cover Application and kustomization structure and manifest syntax.
  - Controller availability and dashboard reachability remain unobserved in this description. The [operations runbook](../../05.operations/03.runbooks/0004-rollouts-notifications-headlamp-runbook.md) owns runtime verification.

**Failure and Recovery**

The interface table states the failure boundaries of the declared design;
it records no live failure or recovery observation. The
[Rollouts runbook](../../05.operations/03.runbooks/0004-rollouts-notifications-headlamp-runbook.md)
owns authorized status checks, promotion, abort and recovery. Repair the
affected desired-state or external dependency first; a notification or
dashboard response does not establish a successful analysis or rollout.

**Scenarios**

| Quality attribute | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| Performance | The controller and dashboard start | Single-host k3d cluster | Requests and limits stay pinned | Both Deployments declare requests and limits in the chart values |
| Security | An app Application requests Rollouts CRDs or a namespace | AppProject `platform` and `apps` | Only allow-listed kinds, repo and namespaces reconcile | A resource outside the allow-list is rejected by ArgoCD |
| Reliability | The `platform-rollouts` source drifts or a sync fails | ArgoCD reconciliation | Retry and self-heal restore the declared state | The Application returns to Synced and Healthy |
| Scalability | More apps adopt Rollouts | Shared controller, per-app Rollouts in `apps` namespaces | Per-app scaling stays in the workload contract | No controller change per adopting app |
| Observability | An operator inspects controller metrics | In-cluster Alloy scraping `argo-rollouts:8090` with remote-write to the external Prometheus | Controller metrics reach the external Prometheus | The controller target is up in Prometheus |
| Operability | An operator checks progress, promotion, abort or rollback | Dashboard, CLI and runbook | The path is available without platform changes | Each path is listed in the runbook checks |

**Trade-offs**

One shared controller serves every app that adopts Rollouts, so an adopting app needs no controller change, while every app depends on that controller. Pinned requests and limits keep the controller and dashboard inside the single-host k3d cluster, and progress, promotion, abort and rollback stay on the dashboard, CLI and runbook paths without a platform change.

#### 지속 운영 문서 승격 계획

**Decisions**

- **ADR**: [`../02.decisions/0005-argo-rollouts-progressive-delivery.md`](../02.decisions/0005-argo-rollouts-progressive-delivery.md)
- **ADR**: [`../02.decisions/0020-platform-decision-current-state-amendment.md`](../02.decisions/0020-platform-decision-current-state-amendment.md) — current promotion-mode clause

**Requirement Mapping**

- **Requirement**: [`../../01.requirements/0001-argo-rollouts-progressive-delivery.md`](../../01.requirements/0001-argo-rollouts-progressive-delivery.md)

**Adoption Boundaries**

- **Spec**: N/A — no active Spec package

##### Lifecycle Traceability

| Upstream requirement | Quality attribute or boundary | ADR / Spec |
| --- | --- | --- |
| [REQ-0001-FR-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | The GitOps-owned install boundary of the shared controller and dashboard | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |
| [REQ-0001-FR-0002](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | The Dashboard TLS boundary through the Traefik ingress controller ([PROD-ADR-0018](../02.decisions/0018-ingress-nginx-replacement-with-traefik.md)) and cert-manager | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |
| [REQ-0001-FR-0003](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | The external Prometheus observability boundary of controller metrics | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |
| [REQ-0001-IF-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | The AppProject allow-list and ArgoCD health tracking boundary | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |
| [REQ-0001-IF-0002](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | A default that imposes no promotion mode, and failure safety through an approved AnalysisTemplate | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |
| [REQ-0001-IF-0003](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | The route boundary between the k8s router and the cluster ingress | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |
| N/A — [Acceptance criterion 01](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) remains package-owned | Operational evidence of controller Deployment availability | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |
| N/A — [Acceptance criterion 02](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) remains package-owned | The live evidence boundary of the Dashboard HTTPS response and progress display | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |
| N/A — [Acceptance criterion 03](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) remains package-owned | Reconciliation evidence of the ArgoCD Rollout health state | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |
| N/A — [Acceptance criterion 04](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) remains package-owned | The validation boundary that separates repo-static gates from runtime checks | [PROD-ADR-0005](../02.decisions/0005-argo-rollouts-progressive-delivery.md) |

## 적용과 확인

### 적용 방법

Apply the decisions and procedures in the role payload under its stated conditions.

### 확인 기준

Check the role payload acceptance or verification conditions and report observed limits.

## 관계와 출처

### 관련 문서

Follow the current upstream and downstream links in the role payload.

### 외부 근거

External evidence, when used, remains attributed and bounded in the role payload.
