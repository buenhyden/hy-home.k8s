---
title: "Kiali with External Observability Stack"
version: "2.0.2"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0004"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0004: Kiali with External Observability Stack

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This ADR records the decision to install Kiali from the `kiali-server` Helm chart and connect it to the external Docker-hosted observability stack (Prometheus/Grafana/Tempo).

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

Kiali is needed to visualize the Istio service mesh's traffic topology and metrics.
Prometheus, Grafana, and Tempo run as an external Docker-hosted observability stack and are connected through GitOps Service/EndpointSlice objects without a separate install inside K8s.
Docker Traefik proxies `kiali.hy-k8s.home.arpa` to the k3d ingress.

##### Decision Scope

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under Chosen Option and Impacts.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Kiali Operator**

- Good: operational automation and better lifecycle management
- Bad: excessive complexity for a single local instance

**Install Prometheus inside K8s**

- Good: the cluster is self-contained
- Bad: an external stack already runs, so resources would be duplicated

**Use Grafana alone**

- Good: reuses the existing Grafana
- Bad: cannot visualize the Istio service mesh topology

##### Trade-offs

This record keeps each option's costs and exclusion reasons in its own Bad entry under Considered Options, so no separate cost list is kept here.

#### 선택과 근거

##### Chosen Option

- The Kiali `kiali-server` Helm chart (`https://kiali.org/helm-charts`) is installed in the `istio-system` namespace.
  - It runs as a single instance without a separate Kiali Operator.
- Kiali version: v2.6.x
- External observability integration:
  - Prometheus: `http://172.18.0.10:9090`
  - Grafana: `http://172.18.0.14:3000`
  - Tracing (Tempo): `http://172.18.0.12:3200`
- Ingress: `ingress-nginx`, hostname `kiali.hy-k8s.home.arpa`.
- TLS: issued by the cert-manager `ClusterIssuer` (mkcert CA).
- Authentication: anonymous (local environment only).
- External exposure: a Docker Traefik router `kiali-k3d` is added (managed in the separate Traefik repo).
- Kiali egress NetworkPolicy: allows only the Prometheus/Grafana/Tempo EndpointSlice addresses and the required Kubernetes/DNS/Istio control-plane egress.

##### Authority and Effect

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under Chosen Option.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0003-current-local-gitops-platform.md) | [PROD-ADR-0011](0011-kiali-operator-installation.md) replaces the install-mode/version clauses and operator non-goal; no whole-document supersession, and scoped current-state clarifications above remain preserved | N/A — no affected Spec |

#### 운영 영향 및 이관 대상

##### Impacts

- **Positive**:
  - Service mesh traffic topology, metrics, and tracing are visible in one UI.
  - Reusing the existing external observability stack saves resources inside K8s.
  - cert-manager TLS automates HTTPS.
- **Trade-offs**:
  - The network path to the external Prometheus/Grafana/Tempo must be kept.
  - The Kiali egress NetworkPolicy must state the observability scope.
  - Istio must be installed first.

##### Follow-up

**Explicit Non-goals**

- An operator-based Kiali install
- Production-grade authentication hardening (this is local only)
- Installing Prometheus/Grafana inside K8s
- Jaeger integration (Tempo is used instead)

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

**Current-state clarification (2026-11-03).** The ingress controller named
here as `ingress-nginx` is the Traefik ingress controller under
[PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md). The Kiali
hostname and the external observability boundary are unchanged.

**Current-state clarification (2026-10-03).**
[PROD-ADR-0011](0011-kiali-operator-installation.md) is accepted for the Kiali Operator
installation and replaces only this record's install-mode/version clauses and
operator non-goal. This record remains accepted for the external backend, local
authentication, certificate and network isolation boundaries. Prometheus and
Grafana now use the verified HTTPS gateway names defined by
[PROD-ADR-0016](0016-external-services-over-host-addresses.md); only Tempo keeps its
`tempo-external` service path. The earlier clarifications below record the
intermediate states and confer no current authority on retired service names.

**Current-state clarification (2026-09-23).** The `172.18.0.x`
container addresses above are replaced by host-published ports on
`192.168.0.13` under [PROD-ADR-0016](./0016-external-services-over-host-addresses.md), and the Grafana browser link is
`https://grafana.hy.home.arpa`. Kiali still calls the backends through the
`*-external` services; the rest of this decision is unchanged.

**Current-state clarification (2026-09-23).** The browser route this decision
assigns to the external Docker Traefik is retired. The host is served by the
dedicated k8s router under
[PROD-ADR-0014](./0014-dedicated-k8s-ingress-router.md); the rest of this decision
is unchanged.

**Current-state clarification (2026-09-14).** The install-mode clauses of this
decision no longer describe the implementation. Since 2026-03-30 `gitops/apps/root/platform-kiali-app.yaml` installs the
`kiali-operator` chart `2.10.0` with an operator-created Kiali CR
(`cr.create: true`), and Kiali reaches Prometheus, Grafana and Tempo through
`platform` service DNS names rather than the IP URLs listed above. The
external-observability boundary itself is unchanged.
[PROD-ADR-0011](0011-kiali-operator-installation.md) proposes the successor decision.

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0003, REQ-0004-FR-0004, REQ-0004-NFR-0001
- **ARD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0003-istio-install-and-ingress-coexist.md`](./0003-istio-install-and-ingress-coexist.md)
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
