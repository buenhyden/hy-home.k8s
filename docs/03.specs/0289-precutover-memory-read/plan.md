---
title: "Precutover Memory Read Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0289-PLAN-0001"
parent_ids: ["SPEC-0289"]
---

# Precutover Memory Read Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0289](spec.md). The platform owner and
reviewers use it to follow the work unit, its checks and its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-memory-read.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A04-MEMORY-SESSIONS, the SQLite
atomic-commit documentation and the checkout `4d81e351`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 removes the automatic read-write rollback, adds an explicit
recovery command and makes every reader verify a store read-only first.

##### Constraints

Stored data, write-path binding, TTL, outbox and promotion stay unchanged.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A writer that used to self-heal now stops at a hot journal | The refusal names the `recover` command; a test runs it | platform |
| Recovery rolls back a foreign file | `recover` takes only the three store names under `.workspace-memory` and checks the purpose before and after | platform |
| A reader still opens a store read-write | Readers use `verify_store` and a `mode=ro` connection; tests check the bytes stay unchanged | platform |

###### Escalation

Stop if recovery would need to touch a store this workspace does not own.

#### Dependencies

##### Prerequisites

SPEC-0288 merged (PR #498).

##### Shared Resources

The workspace memory, capture and analysis stores.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | Read-only identity, explicit recovery and reader checks | None | [Task](01.tasks/tsk-0001-precutover-memory-read.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Read-path safety | none | platform | The Spec in-scope paths | AC-0001, AC-0002 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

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

No consumer document changes; the refusal message names the command.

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
| implements | [SPEC-0289](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
