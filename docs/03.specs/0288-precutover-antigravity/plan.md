---
title: "Precutover Antigravity Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0288-PLAN-0001"
parent_ids: ["SPEC-0288"]
---

# Precutover Antigravity Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0288](spec.md). The platform owner and
reviewers use it to follow the work unit, its checks and its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-antigravity.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A03-NATIVE, design D03, the official
Antigravity hooks page and the checkout `2947d6b4`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 adds the adapter, the provider ID, the native files and their
checks.

##### Constraints

Claude and Codex behaviour and their evidence stay unchanged.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The adapter allows a change the guard did not admit | Only a guard exit 0 answers allow; every other path answers deny and is tested | platform |
| A model call is taken as a new request | Intake runs only when the user input digest differs from the current request | platform |
| Undocumented hook failure modes | Recorded as UNKNOWN; no fail-closed claim is made for Antigravity itself | platform |

###### Escalation

Stop if a native setting would widen the operator's approval boundary.

#### Dependencies

##### Prerequisites

SPEC-0287 merged (PR #497).

##### Shared Resources

The receipt store.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | Adapter, provider ID, native files and checks | None | [Task](01.tasks/tsk-0001-precutover-antigravity.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Antigravity surface | none | platform | The Spec in-scope paths | AC-0001, AC-0002 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Revert the commits.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

Tests and staged QA run locally, the review in a separate read-only agent.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

The provider note records the observation state.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for both criteria and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0288](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
