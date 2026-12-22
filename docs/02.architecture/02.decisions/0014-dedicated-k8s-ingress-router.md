---
title: "Dedicated Kubernetes Ingress Router on hy-k8s.home.arpa"
version: "2.0.2"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0014"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0014: Dedicated Kubernetes Ingress Router on hy-k8s.home.arpa

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This ADR gives the UIs and apps that k8s serves an entry point and domain
separate from the external services workspace's Traefik. k8s host names are
`<name>.hy-k8s.home.arpa`, and the entry point is the k3d serverlb bound to the
dedicated host IP `192.168.0.14`. The ArgoCD UI is `argo.hy-k8s.home.arpa`.
`hy.home.arpa`, which [PROD-ADR-0013](./0013-linux-server-single-host-baseline.md)
set as the local UI domain, remains only for the external services workspace's
host names.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

- The Traefik of the external services workspace (`hy-home.docker`) holds the
  host's `0.0.0.0:80` and `0.0.0.0:443`. The k3d configuration also maps
  `80:80` and `443:443` on the serverlb, so the two entry points cannot coexist
  on the same host address.
- ingress-nginx is a LoadBalancer Service on MetalLB `172.18.0.240`. That
  address sits on the Docker bridge `k3d-hyhome`, so only the server itself can
  reach it; LAN clients cannot.
- The host uses the static address `192.168.0.13/24` on `enp4s0`, and at the
  time of the decision `192.168.0.14` gave no ARP reply.

##### Decision Scope

- k8s routes reached k3d through dynamic config placed in that Traefik's file
  provider. This repository's `traefik/` reference files and the external
  workspace's actual files named different backends, and every k8s route
  change had to touch both repositories.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Keep the external Traefik forwarding k8s routes**

- Good:
  - No host address or DNS change.
- Bad:
  - Every k8s route needs both repositories changed together, and the request
    owner explicitly ruled it out.

**An alternate port (`8443`) on the same host address**

- Good:
  - No host network change.
- Bad:
  - Every URL carries a port, which complicates clients that expect standard
    ports and OAuth redirect settings.

**Resolve names directly to the MetalLB address**

- Good:
  - No extra router.
- Bad:
  - It is a Docker bridge address, so LAN clients cannot reach it.

##### Trade-offs

No separate cost-and-risk analysis exists apart from the options; each option's cost, risk and exclusion reason is stated with that option under Considered Options.

#### 선택과 근거

##### Chosen Option

- The host names k8s serves are `<name>.hy-k8s.home.arpa`. The current names
  are `argo` (ArgoCD), `kiali`, `headlamp`, `rollouts`, and `adminer`; a new app
  uses `<appname>.hy-k8s.home.arpa`. That subdomain is the reference address the
  app answers on.
- A request to the apex `hy-k8s.home.arpa/<name>` is sent with a 301 to
  `https://<name>.hy-k8s.home.arpa/` through the ingress-nginx
  `permanent-redirect` annotation. Apps' root path settings do not change, and
  no snippet annotation is used. The TLS certificate's SAN carries both the
  apex and the app subdomains.
- The dedicated k8s entry point is the k3d serverlb. The serverlb binds only
  the host's `192.168.0.14:80` and `192.168.0.14:443` and forwards them to the
  fixed ingress-nginx NodePorts `30080` and `30443`. ingress-nginx terminates
  TLS.

##### Authority and Effect

- The ingress-nginx Service keeps its LoadBalancer (`172.18.0.240`). That
  address is the server-internal validation path.
- The external services workspace's Traefik carries no k8s routes. This
  repository's `traefik/` reference files and the sample app's Traefik example
  are retired.
- The operator and the external workspace own assigning the host address
  `192.168.0.14`, resolving `*.hy-k8s.home.arpa`, and binding the external
  Traefik only to `192.168.0.13`. Repository static validation does not prove
  this state.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0013](./0013-linux-server-single-host-baseline.md) | Narrows PROD-ADR-0013's `hy.home.arpa` clause to external service hosts; k8s hosts move to `hy-k8s.home.arpa` | N/A — no affected Spec |

#### 운영 영향 및 이관 대상

##### Impacts

- **Positive**:
  - Adding or changing a k8s route takes only this repository's Ingress
    declarations.
  - The two entry points have different host addresses, so host port conflicts
    disappear.
  - k8s and external services have separate domains, so the name tells which
    router answers.
- **Trade-offs**:
  - The host needs a second address, and LAN clients must resolve
    `hy-k8s.home.arpa` names to `192.168.0.14`.
  - Clients that used the old `*.hy.home.arpa` k8s addresses must move to the
    new names.

##### Follow-up

**Explicit Non-goals**

- Changing the host names of external services (OpenBao, Grafana, Keycloak, and others)
- Replacing the ingress controller or adopting the Gateway API
- Public certificates, ACME, or running a wildcard DNS server
- Changing the MetalLB address pool

- **Operational**:
  - The k3d serverlb's host address is fixed when the cluster is created.
    Changing it means recreating the cluster.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

**Current-state clarification (2026-12-01).** [PROD-ADR-0022](./0022-k3d-network-current-state-amendment.md)
replaces the `172.18.0.240` address in Context, Decision and the 2026-10-27
clarification below. The k3d network `k3d-hyhome` is pinned to `10.250.0.0/24`,
and Service `traefik/traefik` has the MetalLB address
`10.250.0.240`. The decision itself is unchanged.

**Current-state clarification (2026-10-27).** The k8s router's backend controller is now Traefik (Service `traefik/traefik`, MetalLB `172.18.0.240`, NodePorts `30080/30443`) per [PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md). The router contract for clients is unchanged; the ingress-nginx wording below is preserved as history. The controller-replacement non-goal is replaced by PROD-ADR-0018; Gateway API remains a non-goal.

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-FR-0004, REQ-0004-FR-0010)
- **AD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0013-linux-server-single-host-baseline.md`](./0013-linux-server-single-host-baseline.md)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
