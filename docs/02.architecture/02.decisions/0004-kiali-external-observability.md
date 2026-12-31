---
title: "Kiali with External Observability Stack"
version: "2.0.5"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0004"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0004: Kiali with External Observability Stack

**Current owner:** [POL-0002](../../05.operations/02.policies/0002-service-mesh-cert-manager-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR records the decision to install Kiali from the `kiali-server` Helm chart and connect it to the external Docker-hosted observability stack (Prometheus/Grafana/Tempo).

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

Kiali is needed to visualize the Istio service mesh's traffic topology and metrics.
Prometheus, Grafana, and Tempo run as an external Docker-hosted observability stack and are connected through GitOps Service/EndpointSlice objects without a separate install inside K8s.
Docker Traefik proxies `kiali.hy-k8s.home.arpa` to the k3d ingress.

##### 결정 범위

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under 결정 내용 and 영향.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| `kiali-server` chart with the external observability stack | Topology, metrics and tracing are visible in one UI; reusing the external stack saves resources in K8s | The network path to Prometheus, Grafana and Tempo must be kept; the egress NetworkPolicy must state the scope; Istio comes first | **Chosen** |
| Kiali Operator | Operational automation and better lifecycle management | Not recorded | Excessive complexity for a single local instance |
| Install Prometheus inside K8s | The cluster is self-contained | Resources would be duplicated | An external stack already runs |
| Use Grafana alone | Reuses the existing Grafana | Not recorded | Cannot visualize the Istio service mesh topology |

##### 대안 설명

The first alternative changes how Kiali is installed, the second where metrics come
from, and the third drops Kiali.

##### 비교와 배제 근거

The mesh topology must be visible, which needs Kiali, and the platform is one local
instance beside an observability stack that already runs. That excludes a second
Prometheus and, at the time of this decision, excluded an operator.

#### 선택과 근거

##### 결정 내용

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

##### 권한과 효력

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under 결정 내용.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | [PROD-ADR-0011](0011-kiali-operator-installation.md) replaces the install-mode/version clauses and operator non-goal; no whole-document supersession, and scoped current-state clarifications above remain preserved | N/A — no affected Spec |

#### 결정의 결과

##### 영향

- **Positive**:
  - Service mesh traffic topology, metrics, and tracing are visible in one UI.
  - Reusing the existing external observability stack saves resources inside K8s.
  - cert-manager TLS automates HTTPS.
- **Trade-offs**:
  - The network path to the external Prometheus/Grafana/Tempo must be kept.
  - The Kiali egress NetworkPolicy must state the observability scope.
  - Istio must be installed first.

##### 후속 조치

**Explicit Non-goals**

- An operator-based Kiali install
- Production-grade authentication hardening (this is local only)
- Installing Prometheus/Grafana inside K8s
- Jaeger integration (Tempo is used instead)

## 관계와 출처

### 관련 문서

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
- **ARD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0003-istio-install-and-ingress-coexist.md`](./0003-istio-install-and-ingress-coexist.md)
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)
