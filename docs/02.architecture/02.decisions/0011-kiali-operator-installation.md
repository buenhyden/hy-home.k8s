---
title: "Kiali Operator Installation"
version: "2.0.4"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0011"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0011: Kiali Operator Installation

**Current owner:** [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#decisions-in-force). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This decision accepts the Kiali Operator installation already declared in GitOps.
It replaces only PROD-ADR-0004's `kiali-server` installation, fixed Kiali version and
operator non-goal clauses. PROD-ADR-0004 remains accepted for its external backend,
local authentication, certificate and network isolation boundaries; PROD-ADR-0014 and
PROD-ADR-0016 own the later router and endpoint changes.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

PROD-ADR-0004 chose the `kiali-server` Helm chart, pinned Kiali 2.6.x, and listed the
Kiali Operator as a non-goal. A change of 2026-03-30 migrated the
installation to the operator. The repository has declared that install since,
so PROD-ADR-0004's install-mode clauses describe a state the tree no longer has.

##### 결정 범위

No separate scope statement exists in this document; the clauses this decision replaces are named in the Lifecycle Traceability table.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Install Kiali through the `kiali-operator` chart | The decision log matches the desired state; the operator owns the Kiali lifecycle | A controller and a CRD on a local single instance, the complexity PROD-ADR-0004 had avoided | **Chosen** |
| Return to the `kiali-server` chart | Fewer moving parts for one local instance | Reverses a migration in force since 2026-03-30 | No current requirement drives it |
| Leave PROD-ADR-0004 unchanged | No decision-log change | An accepted decision would keep contradicting the implementation it governs | Not recorded |

##### 대안 설명

The first alternative changes the implementation back to match PROD-ADR-0004. The
second changes neither the record nor the implementation.

##### 비교와 배제 근거

The operator install was already in force, so the record had to follow it or the
migration had to be undone. Nothing required undoing it.

#### 선택과 근거

##### 결정 내용

- Install Kiali through the `kiali-operator` Helm chart declared by
  `gitops/apps/root/platform-kiali-app.yaml`. The Application owns the chart
  version (currently `2.10.0`).
- Let the operator create the Kiali custom resource (`cr.create: true`) in
  `istio-system`, with anonymous authentication for the local-only platform.
- Keep the external observability paths selected by PROD-ADR-0016: Prometheus at
  `https://prometheus.hy.home.arpa` with Basic Auth and Grafana at
  `https://grafana.hy.home.arpa` with a Viewer service account token. Both clients
  verify the gateway CA supplied by bootstrap; ESO supplies credentials from
  OpenBao references. The Grafana browser link uses the same HTTPS name.
  Tempo remains `http://tempo-external.platform.svc.cluster.local:3200`.

**Current-state clarification (2026-12-22).** [PROD-ADR-0024](./0024-component-version-clause-amendment.md)
replaces the chart version named above; the Application owns it.

##### 권한과 효력

- Keep PROD-ADR-0004's ingress host, cert-manager TLS and egress NetworkPolicy
  boundary unchanged.

- **Requirement**: [REQ-0004-FR-0004 and REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md)
- **Current architecture**: [PROD-AD-0003](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Implementation source**: [Kiali Application](../../../gitops/apps/root/platform-kiali-app.yaml)

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0004](0004-kiali-external-observability.md) | Replaces only the install-mode/version clauses and operator non-goal; PROD-ADR-0004 stays accepted for its remaining boundaries, with no whole-document supersession | N/A — no affected Spec |

#### 결정의 결과

##### 영향

- **Positive**: the decision log matches the reconciled desired state, and the
  operator owns the Kiali resource lifecycle.
- **Trade-offs**: the operator adds a controller and a CRD to a local
  single-instance install, which is the complexity PROD-ADR-0004 had avoided.

##### 후속 조치

**Explicit Non-goals**

- Changing the external observability stack or its addresses.
- Production-grade authentication.
- Installing Prometheus, Grafana or Tempo inside the cluster.

- **Operational**: an operator chart upgrade can change the Kiali resource
  schema, so upgrades are reviewed as chart changes.

## 관계와 출처

### 관련 문서

The request owner authorized reviewing the platform Spec, since deleted, against implementation and
selecting the standards-aligned contract on 2026-10-03. This accepts the bounded
installation amendment with its documented controller/CRD trade-off. It does not
supersede PROD-ADR-0004 as a whole or claim a new deployment or live verification.
The endpoint and browser-route decisions remain with
[PROD-ADR-0016](./0016-external-services-over-host-addresses.md) and
[PROD-ADR-0014](./0014-dedicated-k8s-ingress-router.md).
