---
title: "OpenBao as the Runtime Secret Backend"
version: "1.1.1"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-02"
layer: "architecture"
artifact_id: "ADR-0041"
retained_form: "adr-accepted-retained-form"
---

# ADR-0041: OpenBao as the Runtime Secret Backend

## Overview

This ADR moves the external backend for runtime secrets from HashiCorp Vault
to OpenBao. The pattern of delivering secrets through the External Secrets
Operator (ESO) and Kubernetes Auth carries over unchanged from a former decision; only
the backend product and its access address change. This decision supersedes
that former decision.

## Context

The external services workspace (`hy-home.docker`) retired its Vault
container and runs OpenBao. That workspace's current facts are:

- containers `openbao` and `openbao-agent`, image `openbao/openbao:2.6.2`
- the gateway route `https://openbao.hy.home.arpa` on `192.168.0.13:443`
  ([ADR-0046](./0046-external-services-over-host-addresses.md))

This repository still kept the removed Vault address (`172.18.0.8`) and host
as its desired state and bootstrap defaults, so ESO pointed at an endpoint that
no longer exists. OpenBao is compatible with the Vault HTTP API, KV v2, and the
Kubernetes auth method, so ESO's `vault` provider and the existing
ClusterSecretStore work unchanged.

## Decision

- The single source of runtime secrets is the external OpenBao. Plaintext
  secrets are kept out of Git, manifests, documents, and logs.
- Secrets sync through the ESO `vault` provider, and authentication keeps the
  Kubernetes Auth role `eso-read-platform`. The ServiceAccount token requests
  the `vault` and API-server audiences, not `vault` alone. Policy applies
  least privilege per namespace/path.
- ESO reaches OpenBao over HTTPS at `https://openbao.hy.home.arpa` with the
  `openbao-ca` CA provider through the `vault-backend` ClusterSecretStore. ESO
  egress allows `192.168.0.13/32:443`. No HTTP local-only path remains. OpenBao
  uses no reviewer JWT (`disable_local_ca_jwt`), so ESO's own token goes to
  TokenReview. Host-side administration and bootstrap use the same address
  with a verified CA.
- The Kubernetes identifier `vault-backend`, the ESO
  `vault` provider, and the KV paths (`secret/platform/*`,
  `secret/apps/<app>/config`) do not change. These names refer to the API
  contract, not the product.

## Explicit Non-goals

- Renaming the Kubernetes ClusterSecretStore or NetworkPolicy
- OpenBao operations such as migrating secret values, unsealing, and setting
  up auth mounts and roles; the external workspace operator owns them
- Forcing apps to call the OpenBao SDK directly

## Consequences

- **Positive**:
  - The desired state, bootstrap, and static validation match the actual
    external runtime again.
  - The ESO, ClusterSecretStore, and ExternalSecret configuration and the KV
    path contract do not change, so the change is limited to the endpoint
    address and host.
- **Trade-offs**:
  - The `vault-*` Kubernetes names now differ from the product name, so
    documents must state how the two relate.
  - If an upstream change breaks OpenBao's Vault API compatibility, the ESO
    provider choice must be reconsidered.
- **Operational**:
  - The external operator keeps OpenBao's Kubernetes auth `kubernetes_host`,
    CA, and role settings aligned with this contract; OpenBao uses no reviewer
    JWT, and ESO's token is used for TokenReview. The
    repository's static PASS does not prove this.

## Alternatives

### Rename the Kubernetes identifiers to `openbao-*` too

- Good:
  - Product and resource names match.
- Bad:
  - It needs a live cutover that changes the ClusterSecretStore, every
    ExternalSecret, the NetworkPolicy, and the validators together, and secret
    sync can break in between.

### Keep Vault

- Good:
  - No repository change.
- Bad:
  - The external workspace retired Vault, so it points at a backend that does
    not exist.

## Traceability

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-FR-0003, REQ-0004-NFR-0002)
- **AD**: [`../descriptions/0007-current-local-gitops-platform.md`](../01.descriptions/0007-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package ([REQ-0004 Archived Lineage](../../01.requirements/0004-current-local-gitops-platform.md#archived-lineage))
- **Related ADR**: [`./0014-current-local-gitops-platform-contract.md`](./0014-current-local-gitops-platform-contract.md)
- **Operations Policy**: [`../../05.operations/policies/0001-k8s-gitops-operations-policy.md`](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)

### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| A former decision on secret backends | Supersedes that decision; the ESO and Kubernetes Auth pattern carries over | N/A — no active Spec package |
