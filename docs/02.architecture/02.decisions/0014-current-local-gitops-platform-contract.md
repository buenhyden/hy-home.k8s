---
title: "Current Local GitOps Platform Contract"
version: "1.0.6"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-11-05"
layer: "architecture"
artifact_id: "ADR-0014"
retained_form: "adr-accepted-retained-form"
---

# ADR-0014: Current Local GitOps Platform Contract

## Overview

This ADR fixes the currently implemented local GitOps platform contract as one active architecture decision.
old topology, endpoint, and cluster UI decisions no longer serve as active implementation input.

## Context

The repository has current desired state under `gitops/`, bootstrap and validation assets under `infrastructure/`, and quality gates under `scripts/`.
Several older documents described replaced endpoints or removed UI resources. Active architecture must now describe only the repo-backed current state and leave replaced records out of active input.

## Decision

- The active platform contract is a single Linux server with the native Docker Engine ([ADR-0042](./0042-linux-server-single-host-baseline.md)) + k3d + ArgoCD App-of-Apps.
- Current external service contracts are the `Service` and `EndpointSlice` manifests under `gitops/platform/external-services` ([ADR-0046](./0046-external-services-over-host-addresses.md)). OpenBao, Prometheus and Grafana are reached through HTTPS gateway names on `192.168.0.13:443`; Loki, Tempo, Alloy OTLP and management Valkey are reached through `Service` and `EndpointSlice` resources to host-published ports.
- Current network-policy egress contracts are under `gitops/platform/network-policies`.
- Headlamp is the current cluster UI surface under `gitops/apps/root/platform-headlamp-app.yaml` and `gitops/platform/headlamp`.
- Kiali, Istio, cert-manager, the Traefik ingress controller ([ADR-0050](./0050-ingress-nginx-replacement-with-traefik.md)), Argo Rollouts, Argo Notifications, monitoring, and ESO/OpenBao integration ([ADR-0041](./0041-openbao-secret-backend.md)) remain in active scope. The IngressClass `nginx` remains.
- Old replaced decisions are removed from active input and from this log.

### Agent decision application

- Agents must prefer this ADR and the active Requirement, Architecture Description and Spec chain for current platform work. The authority chain is [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) → [AD-0007](../01.descriptions/0007-current-local-gitops-platform.md) → executable desired state and validators in [gitops](../../../gitops/), [infrastructure](../../../infrastructure/) and [scripts](../../../scripts/). AD-0007 names the current operating owners.
- Agents must not use deleted or archived documents as design input; deleted documents are summarized in the Archived Lineage tables.

## Explicit Non-goals

- This ADR does not define live cluster repair or external service startup.
- This ADR does not store secret values or OpenBao runtime state.
- This ADR does not preserve old decision bodies in active docs.

## Consequences

- **Positive**:
  - Active docs point to one current platform decision.
  - Static checks can fail on stale implementation contracts instead of allowing them with old status markers.
  - Replaced docs stay out of current implementation context.
- **Trade-offs**:
  - Old decision body details are no longer available in active docs.
  - Full historical bodies are not kept in active docs.

## Alternatives

### Keep Old Decisions Active With Current Notes

- Good: Preserves narrative context in place.
- Bad: Allows agents and readers to confuse stale contract text with current implementation.

### Delete Old Decisions Without Replacement Routing

- Good: Maximally reduces stale content.
- Bad: Loses in-tree routing to the replacement.

## Traceability

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0001, REQ-0004-FR-0002, REQ-0004-IF-0001
- **AD**: [../descriptions/0007-current-local-gitops-platform.md](../01.descriptions/0007-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package ([REQ-0004 Archived Lineage](../../01.requirements/0004-current-local-gitops-platform.md#archived-lineage))

### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0007-current-local-gitops-platform.md) | N/A — no whole-document supersession | N/A — no active Spec package |
