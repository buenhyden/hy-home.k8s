---
title: "Current Local GitOps Platform Contract"
version: "2.0.5"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0007"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0007: Current Local GitOps Platform Contract

**Current owner:** [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#decisions-in-force) and [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR fixes the currently implemented local GitOps platform contract as one active architecture decision.
old topology, endpoint, and cluster UI decisions no longer serve as active implementation input.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The repository has current desired state under `gitops/`, bootstrap and validation assets under `infrastructure/`, and quality gates under `scripts/`.
Several older documents described replaced endpoints or removed UI resources. Active architecture must now describe only the repo-backed current state and leave replaced records out of active input.

##### 결정 범위

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under 결정 내용 and 영향.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Record one current platform contract | Active docs point to one decision; static checks can fail on stale contracts | Old decision bodies are no longer available in active docs | **Chosen** |
| Keep old decisions active with current notes | Preserves narrative context in place | Agents and readers can confuse stale contract text with the current implementation | Active architecture must describe only the current state |
| Delete old decisions without replacement routing | Maximally reduces stale content | Loses in-tree routing to the replacement | Not recorded |

##### 대안 설명

The alternatives are the two ends of the same question: keep every old decision with
notes, or remove them and name no successor.

##### 비교와 배제 근거

Notes leave stale text readable as current, and deletion alone leaves no path to the
replacement. One current record avoids both, at the cost of the old bodies.

#### 선택과 근거

##### 결정 내용

- The active platform contract is a single Linux server with the native Docker Engine ([PROD-ADR-0013](./0013-linux-server-single-host-baseline.md)) + k3d + ArgoCD App-of-Apps.
- Current external service contracts are the `Service` and `EndpointSlice` manifests under `gitops/platform/external-services` ([PROD-ADR-0016](./0016-external-services-over-host-addresses.md)). OpenBao, Prometheus and Grafana are reached through HTTPS gateway names on `192.168.0.13:443`; Loki, Tempo, Alloy OTLP and management Valkey are reached through `Service` and `EndpointSlice` resources to host-published ports.
- Current network-policy egress contracts are under `gitops/platform/network-policies`.
- Headlamp is the current cluster UI surface under `gitops/apps/root/platform-headlamp-app.yaml` and `gitops/platform/headlamp`.
- Kiali, Istio, cert-manager, the Traefik ingress controller ([PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md)), Argo Rollouts, Argo Notifications, monitoring, and ESO/OpenBao integration ([PROD-ADR-0012](./0012-openbao-secret-backend.md)) remain in active scope. The IngressClass `nginx` remains.
- Old replaced decisions are removed from active input and from this log.

**Current-state clarification (2026-12-22).** [PROD-ADR-0023](./0023-authenticated-otlp-trace-and-log-export.md) retired the Loki
interface. Tempo, the authenticated Alloy OTLP receiver (`4322`) and management
Valkey are the current `Service` and `EndpointSlice` resources.

##### 권한과 효력

**Agent decision application**

- Agents must prefer this ADR and the active Requirement, Architecture Description and Spec chain for current platform work. The authority chain is [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) → [PROD-AD-0003](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) → executable desired state and validators in [gitops](../../../gitops/), [infrastructure](../../../infrastructure/) and [scripts](../../../scripts/). PROD-AD-0003 names the current operating owners.
- Agents must not use deleted or archived documents as design input.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | N/A — no whole-document supersession | N/A — no active Spec package |

#### 결정의 결과

##### 영향

- **Positive**:
  - Active docs point to one current platform decision.
  - Static checks can fail on stale implementation contracts instead of allowing them with old status markers.
  - Replaced docs stay out of current implementation context.
- **Trade-offs**:
  - Old decision body details are no longer available in active docs.
  - Full historical bodies are not kept in active docs.

##### 후속 조치

**Explicit Non-goals**

- This ADR does not define live cluster repair or external service startup.
- This ADR does not store secret values or OpenBao runtime state.
- This ADR does not preserve old decision bodies in active docs.

## 관계와 출처

### 관련 문서

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0001, REQ-0004-FR-0002, REQ-0004-IF-0001
- **AD**: [../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
