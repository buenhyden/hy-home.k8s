---
title: "OpenBao as the Runtime Secret Backend"
version: "2.0.4"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0012"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0012: OpenBao as the Runtime Secret Backend

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR moves the external backend for runtime secrets from HashiCorp Vault
to OpenBao. The pattern of delivering secrets through the External Secrets
Operator (ESO) and Kubernetes Auth carries over unchanged from a former decision; only
the backend product and its access address change. This decision supersedes
that former decision.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The external services workspace (`hy-home.docker`) retired its Vault
container and runs OpenBao. That workspace's current facts are:

- containers `openbao` and `openbao-agent`, image `openbao/openbao:2.6.2`
- the gateway route `https://openbao.hy.home.arpa` on `192.168.0.13:443`
  ([PROD-ADR-0016](./0016-external-services-over-host-addresses.md))

##### 결정 범위

This repository still kept the removed Vault address (`172.18.0.8`) and host
as its desired state and bootstrap defaults, so ESO pointed at an endpoint that
no longer exists. OpenBao is compatible with the Vault HTTP API, KV v2, and the
Kubernetes auth method, so ESO's `vault` provider and the existing
ClusterSecretStore work unchanged.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| OpenBao with the existing `vault-*` identifiers | Desired state and validation match the actual runtime; the change is limited to the endpoint address and host | The `vault-*` names differ from the product name; a break in Vault API compatibility reopens the ESO provider choice | **Chosen** |
| Rename the Kubernetes identifiers to `openbao-*` too | Product and resource names match | A live cutover changes the ClusterSecretStore, every ExternalSecret, the NetworkPolicy and the validators together | Secret sync can break in between |
| Keep Vault | No repository change | Points at a backend that does not exist | The external workspace retired Vault |

##### 대안 설명

Renaming is the chosen backend with a wider change. Keeping Vault leaves the
repository as it was.

##### 비교와 배제 근거

Vault no longer runs, so the backend had to change. Keeping the identifiers limits that
change to the endpoint and avoids a cutover that could interrupt secret sync.

#### 선택과 근거

##### 결정 내용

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

##### 권한과 효력

- The Kubernetes identifier `vault-backend`, the ESO
  `vault` provider, and the KV paths (`secret/platform/*`,
  `secret/apps/<app>/config`) do not change. These names refer to the API
  contract, not the product.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — a former decision on secret backends; Git history keeps it | Supersedes that decision; the ESO and Kubernetes Auth pattern carries over | N/A — no active Spec package |

#### 결정의 결과

##### 영향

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

##### 후속 조치

**Explicit Non-goals**

- Renaming the Kubernetes ClusterSecretStore or NetworkPolicy
- OpenBao operations such as migrating secret values, unsealing, and setting
  up auth mounts and roles; the external workspace operator owns them
- Forcing apps to call the OpenBao SDK directly

- **Operational**:
  - The external operator keeps OpenBao's Kubernetes auth `kubernetes_host`,
    CA, and role settings aligned with this contract; OpenBao uses no reviewer
    JWT, and ESO's token is used for TokenReview. The
    repository's static PASS does not prove this.

## 관계와 출처

### 관련 문서

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-FR-0003, REQ-0004-NFR-0002)
- **AD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)
- **Operations Policy**: [`../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md`](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
