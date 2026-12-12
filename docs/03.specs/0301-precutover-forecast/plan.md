---
title: "Precutover Forecast Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0301-PLAN-0001"
parent_ids: ["SPEC-0301"]
---

# Precutover Forecast Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0301](spec.md). The platform owner and
reviewers use it to follow the work units, their checks and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-forecast.md) owns
execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A10-FORECAST-OBSERVABILITY and the checkout
`2ebe2742`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 binds forecast writes to the identity; WORK-002 keeps reports
read-only and states a cold start.

##### Constraints

Rows stay append-only with their digests, and no hook runs the forecaster.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A report writes to the live store | Reports return before any schema or binding and open the file read-only | platform |
| A write slips past a state change | The identity is checked after `begin immediate` and again before commit | platform |

###### Escalation

Stop if the binding needs a data migration of the live rows.

#### Dependencies

##### Prerequisites

A09-RUNNERS-BOTS merged (SPEC-0300).

##### Shared Resources

The live forecast store, which is not moved.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Identity-bound writes | None | [Task](01.tasks/tsk-0001-precutover-forecast.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | [AC-0002](spec.md#criteria) | Read-only reports and cold start | None | [Task](01.tasks/tsk-0001-precutover-forecast.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Bound writes | none | platform | `scripts/work_forecast.py`, its tests | AC-0001 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | Read-only reports | none | platform | the forecaster, `scripts/work_observe.py`, their tests | AC-0002 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Revert the commit; the live store's `meta` table is ignored by the older code.

##### Dependency Edges

The units are independent.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

Tests and staged QA run locally and the review in a separate agent.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

The forecaster's own description states the binding.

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
| implements | [SPEC-0301](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
