---
title: "Precutover State Capture Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0290-PLAN-0001"
parent_ids: ["SPEC-0290"]
---

# Precutover State Capture Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0290](spec.md). The platform owner and
reviewers use it to follow the work unit, its checks and its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-state-capture.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A04-MEMORY-SESSIONS, designs D04 and D16,
the Antigravity research and the checkout `e5b34799`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 adds the state control and Antigravity capture.

##### Constraints

Stored data, write-path binding, TTL, outbox and promotion stay unchanged.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A state admits work it should refuse | A table of admitted work per state and tests for every refusal | platform |
| Capture keeps prompt text or another workspace's session | Only a digest is kept and the workspace must match by canonical root; tests check the stored bytes | platform |
| A guessed transcript schema stores wrong content | No Antigravity content is selected until a row schema is observed | platform |

###### Escalation

Stop if capture would need content from an unobserved schema.

#### Dependencies

##### Prerequisites

SPEC-0289 merged (PR #501).

##### Shared Resources

The workspace memory, capture and analysis stores.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | State control and Antigravity capture | None | [Task](01.tasks/tsk-0001-precutover-state-capture.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | State control and capture | none | platform | The Spec in-scope paths | AC-0001, AC-0002 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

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

CTX-R009, CTX-R022 and the Antigravity provider notes describe the change.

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
| implements | [SPEC-0290](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
