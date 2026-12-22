---
title: "Linux Server Single-Host Baseline"
version: "2.0.2"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0013"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0013: Linux Server Single-Host Baseline

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This ADR records the local GitOps platform's host as a Linux server, not WSL2.
This decision takes over only the host clause "WSL2 + WSL-native Docker" of
[PROD-ADR-0007](./0007-current-local-gitops-platform-contract.md); the other clauses,
including k3d, ArgoCD App-of-Apps, and the external service contract, stay in
PROD-ADR-0007 unchanged.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

The platform runs on a single Linux server, not on WSL2 over Windows. The
host is Ubuntu 24.04 LTS, runs Docker Engine as a native daemon, and its Docker
context is `default`. The k3d cluster `hyhome` and the containers of the
external services workspace (`hy-home.docker`) shared the host's Docker network
`k3d-hyhome`; the external containers have since left it (see the clarification
in Traceability).

##### Decision Scope

Yet PROD-ADR-0007, the Architecture Description, the Stage 05 documents, the
infrastructure README, and the static validators still assume a WSL2 shell,
WSL-native Docker, and a Windows portproxy. That assumption misdirects the
runtime prerequisites an operator must confirm and turns a nonexistent Windows
boundary into a failure boundary.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Supersede all of PROD-ADR-0007**

- Good:
  - The current platform contract gathers in one document.
- Bad:
  - Changing one host clause would mean rewriting every unchanged clause as a
    new decision and moving every document that cites PROD-ADR-0007.

**Edit the PROD-ADR-0007 body directly**

- Good:
  - The smallest diff.
- Bad:
  - Changing an accepted decision's body erases the record of the decision as
    it was made.

##### Trade-offs

No separate cost-and-risk analysis exists apart from the options; each option's cost, risk and exclusion reason is stated with that option under Considered Options.

#### 선택과 근거

##### Chosen Option

- The platform host is a single Linux server. Docker is the host's native
  Docker Engine, and the Docker context is confirmed on the host.
- Local UI and external service host names use the `hy.home.arpa` domain. The
  operator owns the DNS, host firewall, and external Traefik gateway that
  resolve these names; they are outside repository static validation.

##### Authority and Effect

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

#### 운영 영향 및 이관 대상

##### Impacts

- **Positive**:
  - The runtime prerequisites and failure boundaries match the actual host.
  - Nonexistent boundaries such as the Windows portproxy and the WSL gateway
    disappear from the operations documents.
- **Trade-offs**:
  - Accepted ADR bodies written under the WSL2 assumption stay as they are,
    so readers must read this decision alongside them.

##### Follow-up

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

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

**Current-state clarification (2026-12-01).** [PROD-ADR-0022](./0022-k3d-network-current-state-amendment.md)
replaces the `172.18.0.240` address in the Decision and in the 2026-11-05
clarification below. The k3d network `k3d-hyhome` is pinned to `10.250.0.0/24`,
and Service `traefik/traefik` has the MetalLB address
`10.250.0.240`. The decision itself is unchanged.

**Current-state clarification (2026-11-05).** The LoadBalancer `172.18.0.240`
named in the Decision now belongs to Service `traefik/traefik` under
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
- **AD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)
- **Infrastructure**: [`../../../infrastructure/README.md`](../../../infrastructure/README.md)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
