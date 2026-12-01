---
title: "Argo Rollouts for Progressive Delivery"
version: "1.0.3"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-11-05"
layer: "architecture"
artifact_id: "ADR-0011"
retained_form: "adr-accepted-retained-form"
---

# ADR-0011: Argo Rollouts for Progressive Delivery

## Overview

Argo Rollouts is introduced to the platform to support canary/blue-green delivery strategies.
The Rollouts Dashboard UI is installed alongside it to provide visual rollout state management.

## Context

With only ArgoCD's default Deployment-based delivery, the platform cannot express progressive delivery safety well enough.
Progressive delivery (canary, blue-green), Prometheus metric-based AnalysisRuns, and an automatic abort/rollback boundary on failure are needed.
Argo Rollouts comes from the same ecosystem as ArgoCD (argoproj) and integrates with it natively.

## Decision

- Argo Rollouts v1.9.0 (chart 2.40.9) is installed in the `argo-rollouts` namespace.
- Chart: `argoproj.github.io/argo-helm`, chart name: `argo-rollouts`
- The Rollouts Dashboard is enabled with it and exposed at `rollouts.hy-k8s.home.arpa`.
- Controller metrics are enabled.
- The platform imposes no promotion mode. Each application chooses manual promotion or timed steps gated by an approved Prometheus AnalysisTemplate in its own Rollout, and a failing check aborts the rollout.
- The Prometheus analysis provider uses the external Prometheus endpoint, `https://prometheus.hy.home.arpa` ([ADR-0046](./0046-external-services-over-host-addresses.md)). The controller's own metrics are scraped by in-cluster Alloy ([ADR-0045](./0045-in-cluster-telemetry-collection.md)).

### Decision status

Accepted — 2026-03-30

## Explicit Non-goals

- Imposing a platform-wide promotion mode (manual or automatic)
- Multi-cluster Rollouts
- Standardizing custom Analysis metrics platform-wide

## Consequences

- The `argo-rollouts` namespace is added
- AppProject `platform` allows the Rollouts chart repo and the `argo-rollouts` namespace, and the AppProject `apps` namespaceResourceWhitelist allows `Rollout` and `AnalysisTemplate` for workload consumption
- The host is served by the dedicated k8s router ([ADR-0043](./0043-dedicated-k8s-ingress-router.md))
- App teams must convert `Deployment` manifests to `Rollout` (in the apps namespaces)

## Alternatives

| Option | Assessment |
| ------------- | ------------------------------------------------------------ |
| Argo Rollouts | Native ArgoCD integration, Prometheus analysis, Rollouts Dashboard UI |
| Flagger | Flagger depends heavily on the Istio/Nginx controllers, which adds complexity |
| Manual deployment | Safe but not automated |

## Traceability

- [ADR-0002](./0002-argocd-helm-and-gitops-model.md) — ArgoCD GitOps model
- [ADR-0012](./0012-argo-notifications-slack.md) — Rollouts event notifications
- **Requirement**: [REQ-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) — REQ-0001-FR-0001, REQ-0001-FR-0002, REQ-0001-FR-0003, REQ-0001-IF-0001, REQ-0001-IF-0002, REQ-0001-IF-0003
- [ARD](../01.descriptions/0004-argo-rollouts-progressive-delivery.md)
- **Spec**: N/A — no active Spec package

### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0004-argo-rollouts-progressive-delivery.md) | N/A — no whole-document supersession | N/A — no active Spec package |
