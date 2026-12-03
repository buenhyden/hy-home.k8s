---
title: "K8s Retirement Review v6.7"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0283"
---

# K8s Retirement Review v6.7 Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt P13-L01 of package
`llm-wiki-v6_7`: what became legacy, deprecated or retired after SPEC-0267 gets
one disposition with its consumers, retention and evidence. The platform owner
and reviewers use it.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-k8s-retirement-v6-7.md) owns the
disposition table and evidence.

## 내용 계약

### 입력과 전제

SPEC-0267 decided the earlier rows at `82c2c019` and was accepted. Since then
SPEC-0279 retired `loki-external`, SPEC-0282 replaced five components, and the
cluster moved to Kubernetes 1.36.6. The review starts at `main@db67d2d1`.

### 본문과 규칙

#### Overview

##### Goal

- Record one disposition for each asset that became legacy since SPEC-0267.
- Restore no retired route, check or example.

###### Owning Requirements

[REQ-0004-FR-0011](../../01.requirements/0004-current-local-gitops-platform.md) owns ordered review units and
[REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md) owns versions read from the executable source.

##### Consumers

The consumers are the operator and the later P13 inputs.

#### Scope

##### In Scope

- The dispositions and their record.

##### Out of Scope

These are out of scope:

- deleting documents that the P17 owner disposes of;
- P17 execution and the Wiki deployment, which stays NOT_SELECTED;
- reads of other repositories before P01-W00.

#### Behavior Contract

##### Inputs and Outputs

The inputs are the tree, the delta since `82c2c019` and the pinned CRD schemas;
the output is the disposition table.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each asset that became legacy since SPEC-0267 has a disposition with its consumers, retention, replacement and evidence; earlier accepted rows are reused; nothing retired is restored. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-GATE | Current gate readings | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompt P13-L01 and its acceptance cases define the scope.

###### Historical and Navigation

SPEC-0267 holds the previous review.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0011](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Read review |
| [REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Source read |

## 적용과 확인

### 적용 방법

The operator reads the disposition table before the later P13 inputs.

### 확인 기준

Static results and the live reading after the merge are recorded separately.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Kubernetes deprecation policy](https://kubernetes.io/docs/reference/deprecation-policy/) | A served, non-deprecated version needs no change (RS-K8S-DEPRECATION) |
