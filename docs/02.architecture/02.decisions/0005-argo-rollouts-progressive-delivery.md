---
title: "Argo Rollouts for Progressive Delivery"
version: "2.0.1"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
artifact_id: "PROD-ADR-0005"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0005: Argo Rollouts for Progressive Delivery

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

Argo Rollouts is introduced to the platform to support canary/blue-green delivery strategies.
The Rollouts Dashboard UI is installed alongside it to provide visual rollout state management.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

With only ArgoCD's default Deployment-based delivery, the platform cannot express progressive delivery safety well enough.
Progressive delivery (canary, blue-green), Prometheus metric-based AnalysisRuns, and an automatic abort/rollback boundary on failure are needed.
Argo Rollouts comes from the same ecosystem as ArgoCD (argoproj) and integrates with it natively.

##### Decision Scope

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under Chosen Option and Impacts.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

The feasible options are the rows of the Alternative table under Trade-offs.

##### Trade-offs

| Alternative | Trade-off |
| ------------- | ------------------------------------------------------------ |
| Argo Rollouts | Native ArgoCD integration, Prometheus analysis, Rollouts Dashboard UI |
| Flagger | Flagger depends heavily on the Istio/Nginx controllers, which adds complexity |
| Manual deployment | Safe but not automated |

#### 선택과 근거

##### Chosen Option

- Argo Rollouts v1.9.0 (chart 2.40.9) is installed in the `argo-rollouts` namespace.
- Chart: `argoproj.github.io/argo-helm`, chart name: `argo-rollouts`
- The Rollouts Dashboard is enabled with it and exposed at `rollouts.hy-k8s.home.arpa`.
- Controller metrics are enabled.
- The platform imposes no promotion mode. Each application chooses manual promotion or timed steps gated by an approved Prometheus AnalysisTemplate in its own Rollout, and a failing check aborts the rollout.
- The Prometheus analysis provider uses the external Prometheus endpoint, `https://prometheus.hy.home.arpa` ([PROD-ADR-0016](./0016-external-services-over-host-addresses.md)). The controller's own metrics are scraped by in-cluster Alloy (PROD-ADR-0023).

##### Authority and Effect

**Decision status**

Accepted — 2026-03-30

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0001-argo-rollouts-progressive-delivery.md) | N/A — no whole-document supersession | N/A — no active Spec package |

#### 운영 영향 및 이관 대상

##### Impacts

- The `argo-rollouts` namespace is added
- AppProject `platform` allows the Rollouts chart repo and the `argo-rollouts` namespace, and the AppProject `apps` namespaceResourceWhitelist allows `Rollout` and `AnalysisTemplate` for workload consumption
- The host is served by the dedicated k8s router ([PROD-ADR-0014](./0014-dedicated-k8s-ingress-router.md))
- App teams must convert `Deployment` manifests to `Rollout` (in the apps namespaces)

##### Follow-up

**Explicit Non-goals**

- Imposing a platform-wide promotion mode (manual or automatic)
- Multi-cluster Rollouts
- Standardizing custom Analysis metrics platform-wide

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

- [PROD-ADR-0001](./0001-argocd-helm-install-with-app-of-apps.md) — ArgoCD GitOps model
- [PROD-ADR-0006](./0006-argo-notifications-slack.md) — Rollouts event notifications
- **Requirement**: [REQ-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) — REQ-0001-FR-0001, REQ-0001-FR-0002, REQ-0001-FR-0003, REQ-0001-IF-0001, REQ-0001-IF-0002, REQ-0001-IF-0003
- [ARD](../01.descriptions/0001-argo-rollouts-progressive-delivery.md)
- **Spec**: N/A — no active Spec package

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
