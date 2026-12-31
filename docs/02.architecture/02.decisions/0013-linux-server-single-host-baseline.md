---
title: "Linux Server Single-Host Baseline"
version: "2.0.5"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0013"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0013: Linux Server Single-Host Baseline

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR records the local GitOps platform's host as a Linux server, not WSL2.
This decision takes over only the host clause "WSL2 + WSL-native Docker" of
[PROD-ADR-0007](./0007-current-local-gitops-platform-contract.md); the other clauses,
including k3d, ArgoCD App-of-Apps, and the external service contract, stay in
PROD-ADR-0007 unchanged.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The platform runs on a single Linux server, not on WSL2 over Windows. The
host is Ubuntu 24.04 LTS, runs Docker Engine as a native daemon, and its Docker
context is `default`. The k3d cluster `hyhome` and the containers of the
external services workspace (`hy-home.docker`) shared the host's Docker network
`k3d-hyhome`; the external containers have since left it (see the clarification
in 관련 문서).

##### 결정 범위

Yet PROD-ADR-0007, the Architecture Description, the Stage 05 documents, the
infrastructure README, and the static validators still assume a WSL2 shell,
WSL-native Docker, and a Windows portproxy. That assumption misdirects the
runtime prerequisites an operator must confirm and turns a nonexistent Windows
boundary into a failure boundary.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Replace only the host clause of PROD-ADR-0007 | Prerequisites and failure boundaries match the actual host; nonexistent boundaries leave the operations documents | Bodies written under the WSL2 assumption stay, so readers must read this decision beside them | **Chosen** |
| Supersede all of PROD-ADR-0007 | The current platform contract gathers in one document | Every unchanged clause is rewritten as a new decision and every citing document moves | Only one host clause changes |
| Edit the PROD-ADR-0007 body directly | The smallest diff | Not recorded | It erases the record of the decision as it was made |

##### 대안 설명

All three options carry the same host change. They differ in how much of
PROD-ADR-0007 is rewritten and whether its original text survives.

##### 비교와 배제 근거

One clause changed. Replacing it in a new record keeps the original decision readable
without rewriting the clauses that still hold.

#### 선택과 근거

##### 결정 내용

- The platform host is a single Linux server. Docker is the host's native
  Docker Engine, and the Docker context is confirmed on the host.
- Local UI and external service host names use the `hy.home.arpa` domain. The
  operator owns the DNS, host firewall, and external Traefik gateway that
  resolve these names; they are outside repository static validation.

##### 권한과 효력

- The k3d cluster shape, the `k3d-hyhome` network and context, the
  ingress-nginx LoadBalancer `172.18.0.240`, and the external service
  EndpointSlice contract do not change.
- A constraint an earlier decision wrote as the "WSL2 resource budget" reads
  as the single-host resource budget. This decision changes neither the size
  of the constraint nor any resource request/limit value.
- The infrastructure runtime prerequisite table and its static validation are
  based on the Linux server host, not WSL2.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0007](./0007-current-local-gitops-platform-contract.md) | Carries PROD-ADR-0007's host clause only; PROD-ADR-0007 stays accepted for every other clause | N/A — no affected Spec |

#### 결정의 결과

##### 영향

- **Positive**:
  - The runtime prerequisites and failure boundaries match the actual host.
  - Nonexistent boundaries such as the Windows portproxy and the WSL gateway
    disappear from the operations documents.
- **Trade-offs**:
  - Accepted ADR bodies written under the WSL2 assumption stay as they are,
    so readers must read this decision alongside them.

##### 후속 조치

**Explicit Non-goals**

- Extending to multiple hosts or a remote cluster
- Owning the `hy.home.arpa` DNS server, the host firewall, or the TLS
  certificate issuance procedure
- Changing the k3d cluster settings, node count, or resource requests/limits
- Editing archive records or accepted ADR bodies written under the WSL2
  assumption at the time of their decision

- **Operational**:
  - The operator maintains `*.hy.home.arpa` resolution in host DNS, and a
    repository static PASS does not prove it.

## 관계와 출처

### 관련 문서

**Current-state clarification (2026-12-28).** The host now runs Ubuntu 26.04 LTS;
the 24.04 in 문제와 동인 is the release at the time of the decision. It is still a
single Linux server with a native Docker Engine and the Docker context `default`,
so the decision itself is unchanged.

**Current-state clarification (2026-12-01).** [PROD-ADR-0022](./0022-k3d-network-current-state-amendment.md)
replaces the `172.18.0.240` address in 권한과 효력 and in the 2026-11-05
clarification below. The k3d network `k3d-hyhome` is pinned to `10.250.0.0/24`,
and Service `traefik/traefik` has the MetalLB address
`10.250.0.240`. The decision itself is unchanged.

**Current-state clarification (2026-11-05).** The LoadBalancer `172.18.0.240`
named in 권한과 효력 now belongs to Service `traefik/traefik` under
[PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md); browser entry is
the dedicated router `192.168.0.14` ([PROD-ADR-0014](./0014-dedicated-k8s-ingress-router.md)).
The external services workspace's containers left `k3d-hyhome` under
[PROD-ADR-0016](./0016-external-services-over-host-addresses.md). The cluster is
named `hyhome`; `k3d-hyhome` is its network and context.

**Current-state clarification (2026-09-23).** The host names k8s serves are
`hy-k8s.home.arpa`, not `hy.home.arpa`, and use a dedicated entry point
([PROD-ADR-0014](./0014-dedicated-k8s-ingress-router.md)). `hy.home.arpa` remains
only for the external services workspace's host names. The rest of the host
clause is unchanged.

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0001, REQ-0004-NFR-0001
- **AD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)
- **Infrastructure**: [`../../../infrastructure/README.md`](../../../infrastructure/README.md)
