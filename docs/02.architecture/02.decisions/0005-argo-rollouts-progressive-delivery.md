---
title: "Argo Rollouts for Progressive Delivery"
version: "2.0.3"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0005"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0005: Argo Rollouts for Progressive Delivery

**Current owner:** [POL-0003](../../05.operations/02.policies/0003-rollouts-notifications-headlamp-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

Argo Rollouts is introduced to the platform to support canary/blue-green delivery strategies.
The Rollouts Dashboard UI is installed alongside it to provide visual rollout state management.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

With only ArgoCD's default Deployment-based delivery, the platform cannot express progressive delivery safety well enough.
Progressive delivery (canary, blue-green), Prometheus metric-based AnalysisRuns, and an automatic abort/rollback boundary on failure are needed.
Argo Rollouts comes from the same ecosystem as ArgoCD (argoproj) and integrates with it natively.

##### 결정 범위

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under 결정 내용 and 영향.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Argo Rollouts | Native ArgoCD integration, Prometheus analysis, Rollouts Dashboard UI | App teams must convert `Deployment` manifests to `Rollout` | **Chosen** |
| Flagger | Not recorded | Depends heavily on the Istio/Nginx controllers | That dependency adds complexity |
| Manual deployment | Safe | Not recorded | Not automated |

##### 대안 설명

Argo Rollouts and Flagger both automate progressive delivery. Manual deployment
leaves promotion to an operator.

##### 비교와 배제 근거

Automation excludes manual deployment. Between the two controllers, Argo Rollouts
integrates natively with the ArgoCD already in use, while Flagger adds a dependency
on the ingress and mesh controllers.

#### 선택과 근거

##### 결정 내용

- Argo Rollouts v1.9.0 (chart 2.40.9) is installed in the `argo-rollouts` namespace.
- Chart: `argoproj.github.io/argo-helm`, chart name: `argo-rollouts`
- The Rollouts Dashboard is enabled with it and exposed at `rollouts.hy-k8s.home.arpa`.
- Controller metrics are enabled.
- The platform imposes no promotion mode. Each application chooses manual promotion or timed steps gated by an approved Prometheus AnalysisTemplate in its own Rollout, and a failing check aborts the rollout.
- The Prometheus analysis provider uses the external Prometheus endpoint, `https://prometheus.hy.home.arpa` ([PROD-ADR-0016](./0016-external-services-over-host-addresses.md)). The controller's own metrics are scraped by in-cluster Alloy (PROD-ADR-0023).

##### 권한과 효력

**Decision status**

Accepted — 2026-03-30

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | N/A — no whole-document supersession | N/A — no active Spec package |

#### 결정의 결과

##### 영향

- The `argo-rollouts` namespace is added
- AppProject `platform` allows the Rollouts chart repo and the `argo-rollouts` namespace, and the AppProject `apps` namespaceResourceWhitelist allows `Rollout` and `AnalysisTemplate` for workload consumption
- The host is served by the dedicated k8s router ([PROD-ADR-0014](./0014-dedicated-k8s-ingress-router.md))
- App teams must convert `Deployment` manifests to `Rollout` (in the apps namespaces)

##### 후속 조치

**Explicit Non-goals**

- Imposing a platform-wide promotion mode (manual or automatic)
- Multi-cluster Rollouts
- Standardizing custom Analysis metrics platform-wide

## 관계와 출처

### 관련 문서

- [PROD-ADR-0001](./0001-argocd-helm-install-with-app-of-apps.md) — ArgoCD GitOps model
- [PROD-ADR-0006](./0006-argo-notifications-slack.md) — Rollouts event notifications
- **Requirement**: [REQ-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) — REQ-0001-FR-0001, REQ-0001-FR-0002, REQ-0001-FR-0003, REQ-0001-IF-0001, REQ-0001-IF-0002, REQ-0001-IF-0003
- [ARD](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
