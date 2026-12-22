---
title: "ArgoCD Helm Install with App-of-Apps and ApplicationSet"
version: "2.0.2"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0001"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0001: ArgoCD Helm Install with App-of-Apps and ApplicationSet

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This ADR settles on a Helm-based ArgoCD install and adopts the App-of-Apps + ApplicationSet + AppProject scoping model.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

Given the external Valkey backend settings, version upgrades, and declarative reproducibility, managing Helm values is better than raw manifests.

##### Decision Scope

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under Chosen Option and Impacts.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Raw install.yaml + kustomize patch**

- Good:
  - Directly tied to the official manifests
- Bad:
  - Patch complexity grows as external backends and settings are added

**Operator-centered ArgoCD install**

- Good:
  - operator-managed lifecycle
- Bad:
  - More learning and operating complexity, excessive for the local scope

##### Trade-offs

This record keeps each option's costs and exclusion reasons in its own Bad entry under Considered Options, so no separate cost list is kept here.

#### 선택과 근거

##### Chosen Option

- ArgoCD is installed and upgraded with its Helm chart.
- A root App-of-Apps application manages the child platform and app applications.
- The ApplicationSet Git generator automates app declarations.
- AppProjects are split into `platform` and `apps`, with least privilege applied to `sourceRepos/destinations/roles`.

##### Authority and Effect

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under Chosen Option.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0003-current-local-gitops-platform.md) | N/A — first decision; no whole-document supersession | N/A — no affected Spec |

#### 운영 영향 및 이관 대상

##### Impacts

- **Positive**:
  - Install, upgrade, and rollback are standardized
  - Permission separation along project boundaries becomes clear
- **Trade-offs**:
  - The Helm values schema must keep being tracked

##### Follow-up

**Explicit Non-goals**

- Extending to multi-cluster management
- Extending the ArgoCD plugin ecosystem

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0001, REQ-0004-FR-0002
- **ARD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
