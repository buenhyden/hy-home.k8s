---
title: "Dedicated Kubernetes Ingress Router on hy-k8s.home.arpa"
version: "2.0.4"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0014"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0014: Dedicated Kubernetes Ingress Router on hy-k8s.home.arpa

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR gives the UIs and apps that k8s serves an entry point and domain
separate from the external services workspace's Traefik. k8s host names are
`<name>.hy-k8s.home.arpa`, and the entry point is the k3d serverlb bound to the
dedicated host IP `192.168.0.14`. The ArgoCD UI is `argo.hy-k8s.home.arpa`.
`hy.home.arpa`, which [PROD-ADR-0013](./0013-linux-server-single-host-baseline.md)
set as the local UI domain, remains only for the external services workspace's
host names.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

- The Traefik of the external services workspace (`hy-home.docker`) holds the
  host's `0.0.0.0:80` and `0.0.0.0:443`. The k3d configuration also maps
  `80:80` and `443:443` on the serverlb, so the two entry points cannot coexist
  on the same host address.
- ingress-nginx is a LoadBalancer Service on MetalLB `172.18.0.240`. That
  address sits on the Docker bridge `k3d-hyhome`, so only the server itself can
  reach it; LAN clients cannot.
- The host uses the static address `192.168.0.13/24` on `enp4s0`, and at the
  time of the decision `192.168.0.14` gave no ARP reply.

##### 결정 범위

- k8s routes reached k3d through dynamic config placed in that Traefik's file
  provider. This repository's `traefik/` reference files and the external
  workspace's actual files named different backends, and every k8s route
  change had to touch both repositories.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Dedicated host address `192.168.0.14` on the k3d serverlb | A k8s route takes only this repository's Ingress; the entry points no longer conflict on host ports; the domain tells which router answers | The host needs a second address; LAN clients must resolve the new names and move to them | **Chosen** |
| Keep the external Traefik forwarding k8s routes | No host address or DNS change | Every k8s route needs both repositories changed together | The request owner explicitly ruled it out |
| An alternate port (`8443`) on the same host address | No host network change | Every URL carries a port | It complicates clients that expect standard ports and OAuth redirect settings |
| Resolve names directly to the MetalLB address | No extra router | It is a Docker bridge address | LAN clients cannot reach it |

##### 대안 설명

The first alternative keeps the arrangement in use when this decision was made:
dynamic config in the external Traefik's file provider. The other two leave that
Traefik alone and change only how a client reaches k3d.

##### 비교와 배제 근거

A LAN client must reach k8s services on standard ports, and one repository must
be able to change a route alone. The bridge address fails the first condition
for every LAN client, the alternate port gives up standard ports, and the
external Traefik fails the second.

#### 선택과 근거

##### 결정 내용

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

##### 권한과 효력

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

#### 결정의 결과

##### 영향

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

##### 후속 조치

**Explicit Non-goals**

- Changing the host names of external services (OpenBao, Grafana, Keycloak, and others)
- Replacing the ingress controller or adopting the Gateway API
- Public certificates, ACME, or running a wildcard DNS server
- Changing the MetalLB address pool

- **Operational**:
  - The k3d serverlb's host address is fixed when the cluster is created.
    Changing it means recreating the cluster.

## 관계와 출처

### 관련 문서

**Current-state clarification (2026-12-01).** [PROD-ADR-0022](./0022-k3d-network-current-state-amendment.md)
replaces the `172.18.0.240` address in 맥락과 제약, 권한과 효력 and the 2026-10-27
clarification below. The k3d network `k3d-hyhome` is pinned to `10.250.0.0/24`,
and Service `traefik/traefik` has the MetalLB address
`10.250.0.240`. The decision itself is unchanged.

**Current-state clarification (2026-10-27).** The k8s router's backend controller is now Traefik (Service `traefik/traefik`, MetalLB `172.18.0.240`, NodePorts `30080/30443`) per [PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md). The router contract for clients is unchanged; the ingress-nginx wording below is preserved as history. The controller-replacement non-goal is replaced by PROD-ADR-0018; Gateway API remains a non-goal.

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-FR-0004, REQ-0004-FR-0010)
- **AD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0013-linux-server-single-host-baseline.md`](./0013-linux-server-single-host-baseline.md)
