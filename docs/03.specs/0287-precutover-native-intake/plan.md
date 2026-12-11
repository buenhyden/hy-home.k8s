---
title: "Precutover Native Intake Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0287-PLAN-0001"
parent_ids: ["SPEC-0287"]
---

# Precutover Native Intake Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0287](spec.md). The platform owner and
reviewers use it to follow the work unit, its checks and its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-native-intake.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A03-NATIVE, design D03, the operator's
package 6.1.0 delta and the checkout `68e40180`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 adds the handoff, the question ledger and the lock adapter with
their regressions, the policy value and the SDLC meaning.

##### Constraints

The change stays within REQ-0003 and keeps every existing refusal code.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Completed evidence rows
and completed packages are not edited.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A handoff widens authority | Same workspace, owned task branch, current request, re-shown brief and no wider scope are each enforced and tested | platform |
| A budget is reset by a resume or a child | The ledger is keyed by task and follows parent links | platform |
| A trust-boundary defect ships unseen | A separate reviewer reads the diff before merge | platform |

###### Escalation

Stop if the change would weaken an existing refusal.

#### Dependencies

##### Prerequisites

SPEC-0286 merged (PR #492).

##### Shared Resources

The receipt store under the Git common directory.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Handoff, ledger, lock adapter, policy value and meaning | None | [Task](01.tasks/tsk-0001-precutover-native-intake.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Same-request handoff and a task question budget | none | platform | `scripts/request_brief.py`, its tests, `.agents/config/`, the SDLC policy, the ownership register, the surface route, this package and the Stage 03 README | AC-0001, AC-0002, AC-0003 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |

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

Tests and staged QA run locally, the review runs in a separate read-only
agent, and the hosted pull request route runs the selected leaves.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROM-001 | [SDLC policy](../../00.workspace/03.process/sdlc.md) | AC-0001, AC-0002 | Task Results |

##### Consumer Updates

The ownership register names `scripts/request_brief.py` as the consumer of
the question budget.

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
| implements | [SPEC-0287](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
