---
title: "OpenBao as the Runtime Secret Backend"
version: "2.0.2"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0012"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0012: OpenBao as the Runtime Secret Backend

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This ADR moves the external backend for runtime secrets from HashiCorp Vault
to OpenBao. The pattern of delivering secrets through the External Secrets
Operator (ESO) and Kubernetes Auth carries over unchanged from a former decision; only
the backend product and its access address change. This decision supersedes
that former decision.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

The external services workspace (`hy-home.docker`) retired its Vault
container and runs OpenBao. That workspace's current facts are:

- containers `openbao` and `openbao-agent`, image `openbao/openbao:2.6.2`
- the gateway route `https://openbao.hy.home.arpa` on `192.168.0.13:443`
  ([PROD-ADR-0016](./0016-external-services-over-host-addresses.md))

##### Decision Scope

This repository still kept the removed Vault address (`172.18.0.8`) and host
as its desired state and bootstrap defaults, so ESO pointed at an endpoint that
no longer exists. OpenBao is compatible with the Vault HTTP API, KV v2, and the
Kubernetes auth method, so ESO's `vault` provider and the existing
ClusterSecretStore work unchanged.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Rename the Kubernetes identifiers to `openbao-*` too**

- Good:
  - Product and resource names match.
- Bad:
  - It needs a live cutover that changes the ClusterSecretStore, every
    ExternalSecret, the NetworkPolicy, and the validators together, and secret
    sync can break in between.

**Keep Vault**

- Good:
  - No repository change.
- Bad:
  - The external workspace retired Vault, so it points at a backend that does
    not exist.

##### Trade-offs

No separate cost-and-risk analysis exists apart from the options; each option's cost, risk and exclusion reason is stated with that option under Considered Options.

#### 선택과 근거

##### Chosen Option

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

##### Authority and Effect

- The Kubernetes identifier `vault-backend`, the ESO
  `vault` provider, and the KV paths (`secret/platform/*`,
  `secret/apps/<app>/config`) do not change. These names refer to the API
  contract, not the product.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — a former decision on secret backends; Git history keeps it | Supersedes that decision; the ESO and Kubernetes Auth pattern carries over | N/A — no active Spec package |

#### 운영 영향 및 이관 대상

##### Impacts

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

##### Follow-up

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

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-FR-0003, REQ-0004-NFR-0002)
- **AD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)
- **Operations Policy**: [`../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md`](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
