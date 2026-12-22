---
title: "Kiali Operator Installation"
version: "2.0.2"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0011"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0011: Kiali Operator Installation

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This decision accepts the Kiali Operator installation already declared in GitOps.
It replaces only PROD-ADR-0004's `kiali-server` installation, fixed Kiali version and
operator non-goal clauses. PROD-ADR-0004 remains accepted for its external backend,
local authentication, certificate and network isolation boundaries; PROD-ADR-0014 and
PROD-ADR-0016 own the later router and endpoint changes.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

PROD-ADR-0004 chose the `kiali-server` Helm chart, pinned Kiali 2.6.x, and listed the
Kiali Operator as a non-goal. A change of 2026-03-30 migrated the
installation to the operator. The repository has declared that install since,
so PROD-ADR-0004's install-mode clauses describe a state the tree no longer has.

##### Decision Scope

No separate scope statement exists in this document; the clauses this decision replaces are named in the Lifecycle Traceability table under Chosen Option.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Return to the `kiali-server` chart**

- Good: fewer moving parts for one local instance.
- Bad: reverses a migration that has been in force since 2026-03-30, with no
  current requirement driving it.

**Leave PROD-ADR-0004 unchanged**

- Good: no decision-log change.
- Bad: an accepted decision would keep contradicting the implementation it
  governs.

##### Trade-offs

No separate cost-and-risk analysis exists apart from the options; each option's cost, risk and exclusion reason is stated with that option under Considered Options.

#### 선택과 근거

##### Chosen Option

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

##### Authority and Effect

- Keep PROD-ADR-0004's ingress host, cert-manager TLS and egress NetworkPolicy
  boundary unchanged.

- **Requirement**: [REQ-0004-FR-0004 and REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md)
- **Current architecture**: [PROD-AD-0003](../01.descriptions/0003-current-local-gitops-platform.md)
- **Implementation source**: [Kiali Application](../../../gitops/apps/root/platform-kiali-app.yaml)

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0004](0004-kiali-external-observability.md) | Replaces only the install-mode/version clauses and operator non-goal; PROD-ADR-0004 stays accepted for its remaining boundaries, with no whole-document supersession | N/A — no affected Spec |

#### 운영 영향 및 이관 대상

##### Impacts

- **Positive**: the decision log matches the reconciled desired state, and the
  operator owns the Kiali resource lifecycle.
- **Trade-offs**: the operator adds a controller and a CRD to a local
  single-instance install, which is the complexity PROD-ADR-0004 had avoided.

##### Follow-up

**Explicit Non-goals**

- Changing the external observability stack or its addresses.
- Production-grade authentication.
- Installing Prometheus, Grafana or Tempo inside the cluster.

- **Operational**: an operator chart upgrade can change the Kiali resource
  schema, so upgrades are reviewed as chart changes.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

The request owner authorized reviewing the platform Spec, since deleted, against implementation and
selecting the standards-aligned contract on 2026-10-03. This accepts the bounded
installation amendment with its documented controller/CRD trade-off. It does not
supersede PROD-ADR-0004 as a whole or claim a new deployment or live verification.
The endpoint and browser-route decisions remain with
[PROD-ADR-0016](./0016-external-services-over-host-addresses.md) and
[PROD-ADR-0014](./0014-dedicated-k8s-ingress-router.md).

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
