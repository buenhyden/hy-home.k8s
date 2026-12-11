---
title: "Precutover SSOT Contract Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0286-PLAN-0001"
parent_ids: ["SPEC-0286"]
---

# Precutover SSOT Contract Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0286](spec.md). The platform owner and
reviewers use it to follow the work unit, its checks and its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-ssot-contract.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A02A-SSOT-CONTRACT, design D15, the 1.1.1
core blueprint and its difference, the ownership schema and the K8s seed,
and the checkout `8f205c64`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 adopts the core patch, adds the register with its check, adds the
selection regression and aligns the three policy texts.

##### Constraints

The change stays within REQ-0003 and leaves the core envelope, payloads and
state unchanged.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Completed evidence rows
and completed packages are not edited.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The core patch changes accepted meaning | The three-field difference and the semantic hash are compared before adoption | platform |
| The register becomes a second policy copy | It holds paths, anchors and pointers only, and the check fails on a duplicate rule | platform |
| The check slows every document change | It reads one small register and only the files it names | platform |

###### Escalation

Stop if the patch would change any surface other than the three fields.

#### Dependencies

##### Prerequisites

SPEC-0285 merged (PR #491).

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Core patch, register and check, selection regression, policy text | None | [Task](01.tasks/tsk-0001-precutover-ssot-contract.md) | CHK-TESTS, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Adopted core 1.1.1 and an enforced register | none | platform | `docs/99.templates/`, `scripts/`, `tests/`, the three policy files, this package and the Stage 03 README | AC-0001, AC-0002, AC-0003 | CHK-TESTS, CHK-DOCS |

###### Change and Rollback

Revert the commits.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code or contract change | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

The focused tests and staged QA run locally; the hosted pull request route
runs the selected leaves.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROM-001 | [Document authoring](../../00.workspace/03.process/document-authoring.md) | AC-0002, AC-0003 | Task Results |

##### Consumer Updates

The document contract validator reads the register.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for the three criteria and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0286](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
