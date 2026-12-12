---
title: "Precutover Quality and Git Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0299-PLAN-0001"
parent_ids: ["SPEC-0299"]
---

# Precutover Quality and Git Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0299](spec.md). The platform owner and
reviewers use it to follow the work units, their checks and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-quality-git.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A08-QUALITY-GIT and the checkout
`35a56d04`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 names the base refusals; WORK-002 measures CI time and closes the
carried wording gaps.

##### Constraints

No check is added to commit, push or pull request, and no failure becomes a
silent empty baseline.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A tool failure is read as an absent base | Only a non-zero Git exit counts as absent; a timeout still raises | platform |
| A different workload is read as a speed-up | Timings are reported per pull request and phase, not compared as an improvement | platform |

###### Escalation

Stop if a fix needs a new suite or the operator's Git configuration.

#### Dependencies

##### Prerequisites

A07-SKILLS merged (SPEC-0298).

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Named QA base refusals | None | [Task](01.tasks/tsk-0001-precutover-quality-git.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | [AC-0002](spec.md#criteria) | CI timing and carried wording | None | [Task](01.tasks/tsk-0001-precutover-quality-git.md) | CHK-CI, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Named refusals | none | platform | `scripts/qa.py`, its tests | AC-0001 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | Measured time and closed wording | none | platform | the delegation workflow, the hook inventory, this Task | AC-0002 | CHK-CI, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

The units are independent.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused QA regressions | Working tree | Repository static | Code change | Task Results |
| CHK-CI | Job and step timings | GitHub Actions API | Hosted CI | Once | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

Tests and staged QA run locally, timings come from the Actions API and the
review from a separate agent.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PRM-001 | [Delegated Development](../../../.agents/workflows/delegated-development.md) | AC-0002 | EVD-003 |

##### Consumer Updates

The hook inventory guide states the worktree hook path.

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
| implements | [SPEC-0299](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
