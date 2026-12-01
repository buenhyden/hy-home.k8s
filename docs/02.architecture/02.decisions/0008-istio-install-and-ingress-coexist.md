---
title: "Istio Default Profile with Traefik Coexistence"
version: "1.1.0"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-02"
layer: "architecture"
artifact_id: "ADR-0008"
retained_form: "adr-accepted-retained-form"
---

# ADR-0008: Istio Default Profile with Traefik Coexistence

## Overview

This ADR settles on installing Istio through Helm with the `default` profile, coexisting with the Traefik ingress controller (the former ingress-nginx).

## Context

A service mesh (mTLS, traffic management, observability) is needed, and the Traefik-based external exposure ([ADR-0050](./0050-ingress-nginx-replacement-with-traefik.md)) must stay.
The platform runs on one Linux server ([ADR-0042](./0042-linux-server-single-host-baseline.md)) with a limited resource budget, so install complexity must be minimal.
The Istio IngressGateway must coexist with Traefik without port conflicts.

## Decision

- Istio is installed from the `base`, `cni` and `istiod` Helm charts at `https://blob.istio.io/istio-release/charts`; the version is the one [ADR-0051](./0051-istio-supported-release-upgrade.md) governs, currently 1.31.4 (a chart pin in Git; whether a cluster runs it is an operator observation).
- Profile: `default` (no ambient mesh; the sidecar model). The Istio CNI node agent runs at sync wave 1 beside `istio-base`, and istiod enables CNI redirection.
- `istiod` resource requests (the single Linux host's resource budget) are a minimal-footprint limit:
  - `pilot.resources.requests.cpu: 100m`
  - `pilot.resources.requests.memory: 128Mi`
- **The Istio IngressGateway stays disabled** because no gateway is declared.
  - Traefik handles external exposure; the Istio Gateway CR is not used.
- Sidecar injection is **namespace opt-in**: it applies only to namespaces labeled `istio-injection=enabled`. `apps` and the ingress controller namespace `traefik` ([`namespace-traefik.yaml`](../../../gitops/platform/namespaces/namespace-traefik.yaml)) are injected; `argo-rollouts` and `istio-system` carry no injection label, and `monitoring` is explicitly `disabled`.

## Explicit Non-goals

- Using the Istio IngressGateway in place of Traefik
- Adopting ambient mesh
- An istioctl-based install (not possible through GitOps)
- Multi-cluster Istio federation

## Consequences

- **Positive**:
  - Service mesh capabilities (mTLS, traffic policy) are gained.
  - The Istio lifecycle is managed through GitOps.
  - The Traefik-based external exposure does not change.
  - Sidecar opt-in leaves system namespaces unaffected.
- **Trade-offs**:
  - Registering the Istio CRDs requires updating the AppProject clusterResourceWhitelist.
  - Pods with an injected sidecar run more containers and use more resources.
  - Istio must be installed before Kiali.

## Alternatives

### Enable the Istio IngressGateway

- Good: full use of Istio features
- Bad: port conflicts with the ingress controller and contention for k3d LoadBalancer ports

### Linkerd

- Good: lighter than Istio and simpler to install
- Bad: rejected because the user requirement is Istio/Kiali

### istioctl install

- Good: convenient profile-based install
- Bad: cannot be managed declaratively through GitOps

## Traceability

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0002, REQ-0004-NFR-0001
- **ARD**: [`../descriptions/0007-current-local-gitops-platform.md`](../01.descriptions/0007-current-local-gitops-platform.md)
- **Spec**: N/A — the delivery record is summarized in the [REQ-0004 Archived Lineage](../../01.requirements/0004-current-local-gitops-platform.md#archived-lineage)
- **Related ADR**: [`./0009-kiali-external-observability.md`](./0009-kiali-external-observability.md)

### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0007-current-local-gitops-platform.md) | N/A — no supersession; this record states the current decision | N/A — no active Spec |
