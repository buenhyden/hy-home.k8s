---
title: "ArgoCD Helm Install with App-of-Apps and ApplicationSet"
version: "2.0.5"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0001"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0001: ArgoCD Helm Install with App-of-Apps and ApplicationSet

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR settles on a Helm-based ArgoCD install and adopts the App-of-Apps + ApplicationSet + AppProject scoping model.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

Given the external Valkey backend settings, version upgrades, and declarative reproducibility, managing Helm values is better than raw manifests.

##### 결정 범위

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under 결정 내용 and 영향.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Helm install with App-of-Apps and ApplicationSet | Install, upgrade and rollback are standardized; permission separation along project boundaries becomes clear | The Helm values schema must keep being tracked | **Chosen** |
| Raw `install.yaml` with a kustomize patch | Directly tied to the official manifests | Patch complexity grows as external backends and settings are added | Managing Helm values is better than raw manifests here |
| Operator-centered ArgoCD install | Operator-managed lifecycle | More learning and operating complexity | Excessive for the local scope |

##### 대안 설명

The three options differ in what owns the ArgoCD install: a Helm chart, patched upstream
manifests, or an operator.

##### 비교와 배제 근거

Patch complexity grows as external backends and settings are added, and an operator is
more than the local scope needs. The Helm chart standardizes install, upgrade and
rollback.

#### 선택과 근거

##### 결정 내용

- ArgoCD is installed and upgraded with its Helm chart.
- A root App-of-Apps application manages the child platform and app applications.
- The ApplicationSet Git generator automates app declarations.
- AppProjects are split into `platform` and `apps`, with least privilege applied to `sourceRepos/destinations/roles`.

##### 권한과 효력

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under 결정 내용.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | N/A — first decision; no whole-document supersession | N/A — no affected Spec |

#### 결정의 결과

##### 영향

- **Positive**:
  - Install, upgrade, and rollback are standardized
  - Permission separation along project boundaries becomes clear
- **Trade-offs**:
  - The Helm values schema must keep being tracked

##### 후속 조치

**Explicit Non-goals**

- Extending to multi-cluster management
- Extending the ArgoCD plugin ecosystem

## 관계와 출처

### 관련 문서

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0001, REQ-0004-FR-0002
- **ARD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)
