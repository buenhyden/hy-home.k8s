---
title: "Precutover Runners and Bots Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0300-PLAN-0001"
parent_ids: ["SPEC-0300"]
---

# Precutover Runners and Bots Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0300](spec.md). The platform owner and
reviewers use it to follow the work units, their checks and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-runners-bots.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A09-RUNNERS-BOTS, PR 486 and the checkout
`bdf2308f`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 keeps the lock binary-only, WORK-002 adds the policy and checker, and
WORK-003 prepares the P17 procedure.

##### Constraints

No remote setting changes and no validator rule is loosened.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A regenerated lock still drops the directive | A real pip-compile run with the bot's arguments is the evidence | platform |
| The procedure reads as authority to change settings | It states that nothing applies it and P17 needs its own approval | platform |

###### Escalation

Stop if the fix needs a remote setting change.

#### Dependencies

##### Prerequisites

A08-QUALITY-GIT merged (SPEC-0299).

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Binary-only directive in the `.in` | None | [Task](01.tasks/tsk-0001-precutover-runners-bots.md) | CHK-TESTS, CHK-REGEN, CHK-REVIEW, CHK-DOCS |
| WORK-002 | [AC-0002](spec.md#criteria) | Waiting policy and checker | None | [Task](01.tasks/tsk-0001-precutover-runners-bots.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-003 | [AC-0003](spec.md#criteria) | P17 freeze and restore procedure | None | [Task](01.tasks/tsk-0001-precutover-runners-bots.md) | CHK-READBACK, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Directive survives regeneration | none | platform | the `.in`, the CI contract and its tests | AC-0001 | CHK-TESTS, CHK-REGEN, CHK-REVIEW, CHK-DOCS |
| WORK-002 | One policy and its checker | none | platform | the policy, the checker, its tests, the surface and suite | AC-0002 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-003 | Prepared procedure | none | platform | the protection record | AC-0003 | CHK-READBACK, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

The units are independent.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REGEN | Lock regeneration keeps the directive | Scratch pip-tools run | Local scratch | Once | Task Results |
| CHK-READBACK | Current rulesets and protection | GitHub API | Hosted settings | Once | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

Tests and staged QA run locally, the regeneration in a scratch venv, the
read-back through the API and the review in a separate agent.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

The CI contract, the policy file and the protection record are their own
owners.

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
| implements | [SPEC-0300](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
