---
title: "Precutover Product"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0302"
---

# Precutover Product Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A11-PRODUCT of package
`workspace-governance-precutover` 6.1.0: the product's current boundaries
agree with the governance work, and every product dependency on the Git
lineage is known before P17. The platform owner and reviewers use it before
the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-product.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The product was last rebuilt and accepted live on 2026-12-03 with
cert-manager v1.21.3, ESO 2.15.0, Istio 1.31.4 and Kiali 2.35.0; the Wiki
stays not selected; P17 will replace the Git history.

### 본문과 규칙

#### Overview

##### Goal

- Confirm no product pin changed since the accepted rebuild, so no new render
  or cluster action is needed.
- Inventory every product dependency on a commit, tag, LFS object or
  submodule, and route each to its owner.
- Record the external obligations and whether any blocks P17.

###### Owning Requirements

[REQ-0004-FR-0001](../../01.requirements/0004-current-local-gitops-platform.md) keeps the current platform scope.

##### Consumers

The operator who runs P17 and the A12 cutover preparation.

#### Scope

##### In Scope

- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- any GitOps, infrastructure or cluster change, a render that no pin change
  calls for, or starting every service;
- removing the own-repository commit references, which A12 owns;
- a Wiki deployment or a Blog or Docker obligation.

#### Behavior Contract

##### Inputs and Outputs

The Task records the inventory and each dependency's owner.

##### Failure Behavior

A dependency without an owner, or an incomplete required external
obligation, would set P17 readiness to false.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | No product pin changed since the 2026-12-03 accepted rebuild; Argo CD tracks `main` and the charts pin versions; there are no LFS objects or submodules; each commit reference has an owner: own-repository ones go to A12, other repositories' revisions stay dated provenance. |
| AC-0002 | The Wiki stays not selected, the server-B read-only collection and the narrow earlier probe scopes are kept, and no required external obligation blocks P17. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-INVENTORY | Lineage and pin inventory | Repository | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A11-PRODUCT defines the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Repository inventory |
| [REQ-0004-FR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Repository inventory |

## 적용과 확인

### 적용 방법

A12 takes the own-repository commit references; P17 reads AC-0002.

### 확인 기준

The repository inventory is the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |

### 외부 근거

No external source is adopted.
