---
title: "Istio Default Profile with Traefik Coexistence"
version: "2.0.4"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0003"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0003: Istio Default Profile with Traefik Coexistence

**Current owner:** [POL-0002](../../05.operations/02.policies/0002-service-mesh-cert-manager-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR settles on installing Istio through Helm with the `default` profile, coexisting with the Traefik ingress controller (the former ingress-nginx).

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

A service mesh (mTLS, traffic management, observability) is needed, and the Traefik-based external exposure ([PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md)) must stay.
The platform runs on one Linux server ([PROD-ADR-0013](./0013-linux-server-single-host-baseline.md)) with a limited resource budget, so install complexity must be minimal.
The Istio IngressGateway must coexist with Traefik without port conflicts.

##### 결정 범위

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under 결정 내용 and 영향.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Istio `default` profile with Traefik kept for ingress | Service mesh capabilities managed through GitOps; the Traefik-based external exposure does not change | The CRDs need an AppProject update; injected pods run more containers and use more resources; Istio must precede Kiali | **Chosen** |
| Enable the Istio IngressGateway | Full use of Istio features | Contention for k3d LoadBalancer ports | Port conflicts with the ingress controller |
| Linkerd | Lighter than Istio and simpler to install | Not recorded | The user requirement is Istio/Kiali |
| `istioctl` install | Convenient profile-based install | Not recorded | Cannot be managed declaratively through GitOps |

##### 대안 설명

The IngressGateway option is Istio with its own entry point. Linkerd is a different
mesh, and `istioctl` is a different way to install the same one.

##### 비교와 배제 근거

The requirement names Istio and Kiali, the ingress ports are already taken, and the
platform is managed through GitOps. Each excluded option fails one of these.

#### 선택과 근거

##### 결정 내용

- Istio is installed from the `base`, `cni` and `istiod` Helm charts at `https://blob.istio.io/istio-release/charts`; the version is the one [PROD-ADR-0019](./0019-istio-supported-release-upgrade.md) governs, currently 1.31.4 (a chart pin in Git; whether a cluster runs it is an operator observation).
- Profile: `default` (no ambient mesh; the sidecar model). The Istio CNI node agent runs at sync wave 1 beside `istio-base`, and istiod enables CNI redirection.
- `istiod` resource requests (the single Linux host's resource budget) are a minimal-footprint limit:
  - `pilot.resources.requests.cpu: 100m`
  - `pilot.resources.requests.memory: 128Mi`
- **The Istio IngressGateway stays disabled** because no gateway is declared.
  - Traefik handles external exposure; the Istio Gateway CR is not used.
- Sidecar injection is **namespace opt-in**: it applies only to namespaces labeled `istio-injection=enabled`. `apps` and the ingress controller namespace `traefik` ([`namespace-traefik.yaml`](../../../gitops/platform/namespaces/namespace-traefik.yaml)) are injected; `argo-rollouts` and `istio-system` carry no injection label, and `monitoring` is explicitly `disabled`.

##### 권한과 효력

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under 결정 내용.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | N/A — no supersession; this record states the current decision | N/A — no active Spec |

#### 결정의 결과

##### 영향

- **Positive**:
  - Service mesh capabilities (mTLS, traffic policy) are gained.
  - The Istio lifecycle is managed through GitOps.
  - The Traefik-based external exposure does not change.
  - Sidecar opt-in leaves system namespaces unaffected.
- **Trade-offs**:
  - Registering the Istio CRDs requires updating the AppProject clusterResourceWhitelist.
  - Pods with an injected sidecar run more containers and use more resources.
  - Istio must be installed before Kiali.

##### 후속 조치

**Explicit Non-goals**

- Using the Istio IngressGateway in place of Traefik
- Adopting ambient mesh
- An istioctl-based install (not possible through GitOps)
- Multi-cluster Istio federation

## 관계와 출처

### 관련 문서

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0002, REQ-0004-NFR-0001
- **ARD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0004-kiali-external-observability.md`](./0004-kiali-external-observability.md)
