---
title: "Precutover Parallel Roles Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0296-PLAN-0001"
parent_ids: ["SPEC-0296"]
---

# Precutover Parallel Roles Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0296](spec.md). The platform owner and
reviewers use it to follow the work units, their checks and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-parallel-roles.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A05-PARALLEL-ROLES, the Antigravity
research and the checkout `73ba6279`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 and WORK-002 run as two native children of one parent with
disjoint write sets; WORK-003 records that run; WORK-004 waits for an
Antigravity session.

##### Constraints

The runner keeps its non-model execution and its refusal of model-worker
keys; the Claude and Codex projections keep their rules.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A unit is promoted after a fence | The identity is re-read before start, promotion and integration; tests rotate the identity mid-run | platform |
| A projection claims enforcement Antigravity does not provide | Only documented fields; the provider note states the ceiling is not enforced natively | platform |
| Two children write the same file | Disjoint write sets named in each child's prompt | platform |

###### Escalation

Stop if a child's write set overlaps another's.

#### Dependencies

##### Prerequisites

A04A-MEMORY-LAYOUT merged (SPEC-0291 to SPEC-0295).

##### Shared Resources

The worktree shared by the two children.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Generation-bound runner (child A) | None | [Task](01.tasks/tsk-0001-precutover-parallel-roles.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | [AC-0002](spec.md#criteria) | Antigravity projections and validator (child B) | None | [Task](01.tasks/tsk-0001-precutover-parallel-roles.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-003 | [AC-0003](spec.md#criteria) | Native Claude parallel record (parent) | WORK-001, WORK-002 | [Task](01.tasks/tsk-0001-precutover-parallel-roles.md) | CHK-NATIVE |
| WORK-004 | [AC-0004](spec.md#criteria) | Native Antigravity parallel record | An operator Antigravity session | [Task](01.tasks/tsk-0001-precutover-parallel-roles.md) | CHK-NATIVE |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Runner bound to the generation | none | platform | `scripts/work_parallel.py`, its tests | AC-0001 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | Projections, binding, validator | none | platform | `.agents/agents/`, `.agents/providers/antigravity/`, the validator and its tests | AC-0002 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-003 | Native record | WORK-001, WORK-002 | platform | This Task | AC-0003 | CHK-NATIVE |
| WORK-004 | Native record | operator session | platform | This Task | AC-0004 | CHK-NATIVE |

###### Change and Rollback

Revert the commits.

##### Dependency Edges

WORK-003 follows WORK-001 and WORK-002; WORK-004 waits for an operator
session.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions and validators | Working tree | Repository static | Code change | Task Results |
| CHK-NATIVE | Native parent and child records | Capture store | Operator workspace | Once per provider | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

Tests and staged QA run locally, the native record from the capture store,
the review in a separate agent.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PRM-001 | [Delegated Development](../../../.agents/workflows/delegated-development.md) | AC-0001 | EVD-002 |

##### Consumer Updates

The Antigravity provider note and the `.agents` README name the
projections.

## 적용과 확인

### 적용 방법

Follow the work units and record each check in the Task.

### 확인 기준

Completion needs the evidence for each criterion and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0296](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
