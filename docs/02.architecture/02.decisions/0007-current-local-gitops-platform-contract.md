---
title: "Current Local GitOps Platform Contract"
version: "2.0.3"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0007"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0007: Current Local GitOps Platform Contract

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This ADR fixes the currently implemented local GitOps platform contract as one active architecture decision.
old topology, endpoint, and cluster UI decisions no longer serve as active implementation input.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

The repository has current desired state under `gitops/`, bootstrap and validation assets under `infrastructure/`, and quality gates under `scripts/`.
Several older documents described replaced endpoints or removed UI resources. Active architecture must now describe only the repo-backed current state and leave replaced records out of active input.

##### Decision Scope

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under Chosen Option and Impacts.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Keep Old Decisions Active With Current Notes**

- Good: Preserves narrative context in place.
- Bad: Allows agents and readers to confuse stale contract text with current implementation.

**Delete Old Decisions Without Replacement Routing**

- Good: Maximally reduces stale content.
- Bad: Loses in-tree routing to the replacement.

##### Trade-offs

This record keeps each option's costs and exclusion reasons in its own Bad entry under Considered Options, so no separate cost list is kept here.

#### 선택과 근거

##### Chosen Option

- The active platform contract is a single Linux server with the native Docker Engine ([PROD-ADR-0013](./0013-linux-server-single-host-baseline.md)) + k3d + ArgoCD App-of-Apps.
- Current external service contracts are the `Service` and `EndpointSlice` manifests under `gitops/platform/external-services` ([PROD-ADR-0016](./0016-external-services-over-host-addresses.md)). OpenBao, Prometheus and Grafana are reached through HTTPS gateway names on `192.168.0.13:443`; Loki, Tempo, Alloy OTLP and management Valkey are reached through `Service` and `EndpointSlice` resources to host-published ports.
- Current network-policy egress contracts are under `gitops/platform/network-policies`.
- Headlamp is the current cluster UI surface under `gitops/apps/root/platform-headlamp-app.yaml` and `gitops/platform/headlamp`.
- Kiali, Istio, cert-manager, the Traefik ingress controller ([PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md)), Argo Rollouts, Argo Notifications, monitoring, and ESO/OpenBao integration ([PROD-ADR-0012](./0012-openbao-secret-backend.md)) remain in active scope. The IngressClass `nginx` remains.
- Old replaced decisions are removed from active input and from this log.

**Current-state clarification (2026-12-22).** [PROD-ADR-0023](./0023-authenticated-otlp-trace-and-log-export.md) retired the Loki
interface. Tempo, the authenticated Alloy OTLP receiver (`4322`) and management
Valkey are the current `Service` and `EndpointSlice` resources.

##### Authority and Effect

**Agent decision application**

- Agents must prefer this ADR and the active Requirement, Architecture Description and Spec chain for current platform work. The authority chain is [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) → [PROD-AD-0003](../01.descriptions/0003-current-local-gitops-platform.md) → executable desired state and validators in [gitops](../../../gitops/), [infrastructure](../../../infrastructure/) and [scripts](../../../scripts/). PROD-AD-0003 names the current operating owners.
- Agents must not use deleted or archived documents as design input.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0003-current-local-gitops-platform.md) | N/A — no whole-document supersession | N/A — no active Spec package |

#### 운영 영향 및 이관 대상

##### Impacts

- **Positive**:
  - Active docs point to one current platform decision.
  - Static checks can fail on stale implementation contracts instead of allowing them with old status markers.
  - Replaced docs stay out of current implementation context.
- **Trade-offs**:
  - Old decision body details are no longer available in active docs.
  - Full historical bodies are not kept in active docs.

##### Follow-up

**Explicit Non-goals**

- This ADR does not define live cluster repair or external service startup.
- This ADR does not store secret values or OpenBao runtime state.
- This ADR does not preserve old decision bodies in active docs.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0001, REQ-0004-FR-0002, REQ-0004-IF-0001
- **AD**: [../01.descriptions/0003-current-local-gitops-platform.md](../01.descriptions/0003-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
