---
title: "Precutover Skills Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0298-PLAN-0001"
parent_ids: ["SPEC-0298"]
---

# Precutover Skills Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0298](spec.md). The platform owner and
reviewers use it to follow the work units, their checks and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-skills.md) owns
execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A07-SKILLS, the installed `skill-creator`
procedure and the checkout `eafd28ce`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 updates the skills and the Antigravity note; WORK-002 waits for an
Antigravity session.

##### Constraints

No skill is added, removed or copied, and no policy value moves into a skill.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A skill restates a policy value that later drifts | Each edit links the owner and gives only the reason | platform |
| Wording reads differently to an agent than intended | A native child answers representative, near-miss and bad-input prompts | platform |

###### Escalation

Stop if a needed rule has no current owner.

#### Dependencies

##### Prerequisites

A06-HOOKS merged (SPEC-0297).

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Skill and provider-note edits | None | [Task](01.tasks/tsk-0001-precutover-skills.md) | CHK-TESTS, CHK-EVAL, CHK-DOCS |
| WORK-002 | [AC-0002](spec.md#criteria) | Native Antigravity skill discovery | An operator Antigravity session | [Task](01.tasks/tsk-0001-precutover-skills.md) | CHK-NATIVE |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Skills point to owners | none | platform | five skills and the Antigravity note | AC-0001 | CHK-TESTS, CHK-EVAL, CHK-DOCS |
| WORK-002 | Native record | operator session | platform | This Task | AC-0002 | CHK-NATIVE |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

WORK-002 waits for an operator session.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Governance validator and skill checks | Working tree | Repository static | Every change | Task Results |
| CHK-EVAL | Representative, near-miss and bad-input prompts | Edited skills | Native child agent | Once | Task Results |
| CHK-NATIVE | Antigravity skill discovery | Antigravity session | Operator workspace | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

The validator and staged QA run locally and the evaluation in a native
child agent.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PRM-001 | [Delegated Development](../../../.agents/workflows/delegated-development.md) | AC-0001 | EVD-002 |

##### Consumer Updates

The skills link their owners; no consumer changes.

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
| implements | [SPEC-0298](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
