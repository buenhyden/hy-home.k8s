---
title: "Istio Default Profile with Traefik Coexistence"
version: "2.0.2"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0003"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0003: Istio Default Profile with Traefik Coexistence

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This ADR settles on installing Istio through Helm with the `default` profile, coexisting with the Traefik ingress controller (the former ingress-nginx).

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

A service mesh (mTLS, traffic management, observability) is needed, and the Traefik-based external exposure ([PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md)) must stay.
The platform runs on one Linux server ([PROD-ADR-0013](./0013-linux-server-single-host-baseline.md)) with a limited resource budget, so install complexity must be minimal.
The Istio IngressGateway must coexist with Traefik without port conflicts.

##### Decision Scope

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under Chosen Option and Impacts.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Enable the Istio IngressGateway**

- Good: full use of Istio features
- Bad: port conflicts with the ingress controller and contention for k3d LoadBalancer ports

**Linkerd**

- Good: lighter than Istio and simpler to install
- Bad: rejected because the user requirement is Istio/Kiali

**istioctl install**

- Good: convenient profile-based install
- Bad: cannot be managed declaratively through GitOps

##### Trade-offs

This record keeps each option's costs and exclusion reasons in its own Bad entry under Considered Options, so no separate cost list is kept here.

#### 선택과 근거

##### Chosen Option

- Istio is installed from the `base`, `cni` and `istiod` Helm charts at `https://blob.istio.io/istio-release/charts`; the version is the one [PROD-ADR-0019](./0019-istio-supported-release-upgrade.md) governs, currently 1.31.4 (a chart pin in Git; whether a cluster runs it is an operator observation).
- Profile: `default` (no ambient mesh; the sidecar model). The Istio CNI node agent runs at sync wave 1 beside `istio-base`, and istiod enables CNI redirection.
- `istiod` resource requests (the single Linux host's resource budget) are a minimal-footprint limit:
  - `pilot.resources.requests.cpu: 100m`
  - `pilot.resources.requests.memory: 128Mi`
- **The Istio IngressGateway stays disabled** because no gateway is declared.
  - Traefik handles external exposure; the Istio Gateway CR is not used.
- Sidecar injection is **namespace opt-in**: it applies only to namespaces labeled `istio-injection=enabled`. `apps` and the ingress controller namespace `traefik` ([`namespace-traefik.yaml`](../../../gitops/platform/namespaces/namespace-traefik.yaml)) are injected; `argo-rollouts` and `istio-system` carry no injection label, and `monitoring` is explicitly `disabled`.

##### Authority and Effect

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under Chosen Option.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0003-current-local-gitops-platform.md) | N/A — no supersession; this record states the current decision | N/A — no active Spec |

#### 운영 영향 및 이관 대상

##### Impacts

- **Positive**:
  - Service mesh capabilities (mTLS, traffic policy) are gained.
  - The Istio lifecycle is managed through GitOps.
  - The Traefik-based external exposure does not change.
  - Sidecar opt-in leaves system namespaces unaffected.
- **Trade-offs**:
  - Registering the Istio CRDs requires updating the AppProject clusterResourceWhitelist.
  - Pods with an injected sidecar run more containers and use more resources.
  - Istio must be installed before Kiali.

##### Follow-up

**Explicit Non-goals**

- Using the Istio IngressGateway in place of Traefik
- Adopting ambient mesh
- An istioctl-based install (not possible through GitOps)
- Multi-cluster Istio federation

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0002, REQ-0004-NFR-0001
- **ARD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0004-kiali-external-observability.md`](./0004-kiali-external-observability.md)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
