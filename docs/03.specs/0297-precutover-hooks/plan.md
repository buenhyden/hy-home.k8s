---
title: "Precutover Hooks Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0297-PLAN-0001"
parent_ids: ["SPEC-0297"]
---

# Precutover Hooks Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0297](spec.md). The platform owner and
reviewers use it to follow the work units, their checks and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-hooks.md) owns
execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A06-HOOKS, design D06, the Antigravity
research and the checkout `00486126`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 settles the Antigravity registrations and their validator, WORK-002
the inventory, WORK-003 the question-blocked paths and WORK-004 waits for an
Antigravity session.

##### Constraints

No hook runs whole QA, analysis or a network call; the Claude and Codex
registrations and timeouts stay as they are.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A launcher outside a checkout prints nothing and the client fails open | The launcher prints a native `deny` or `{}` itself; a test runs it outside any checkout | platform |
| Reading the task ledger on every change slows or blocks writes | Only a change with targets reads it; a corrupt ledger refuses, as the contract's store-failure rule requires | platform |
| PostInvocation adds capture latency | Capture is one bounded pointer row with a 5 s ceiling and prints `{}` | platform |

###### Escalation

Stop if a hook needs QA, analysis or a network call to decide.

#### Dependencies

##### Prerequisites

A05-PARALLEL-ROLES merged (SPEC-0296).

##### Shared Resources

The request-brief state directory shared by every provider guard.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Antigravity registrations, launchers, adapter dispatch and validator | None | [Task](01.tasks/tsk-0001-precutover-hooks.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | [AC-0002](spec.md#criteria) | Hook inventory guide | None | [Task](01.tasks/tsk-0001-precutover-hooks.md) | CHK-DOCS, CHK-REVIEW |
| WORK-003 | [AC-0003](spec.md#criteria) | Question-blocked paths in the write admission | None | [Task](01.tasks/tsk-0001-precutover-hooks.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-004 | [AC-0004](spec.md#criteria) | Native Antigravity hook delivery | An operator Antigravity session | [Task](01.tasks/tsk-0001-precutover-hooks.md) | CHK-NATIVE |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Bounded native hooks | none | platform | `.agents/hooks.json`, the adapter, capture, the validator and their tests | AC-0001 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | One hook inventory | none | platform | GDE-0015 and its README rows | AC-0002 | CHK-DOCS, CHK-REVIEW |
| WORK-003 | Blocked paths refused | none | platform | `scripts/request_brief.py`, `scripts/provider_write_guard.py` and their tests | AC-0003 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-004 | Native record | operator session | platform | This Task | AC-0004 | CHK-NATIVE |

###### Change and Rollback

Revert the commits.

##### Dependency Edges

WORK-004 waits for an operator session; the other units are independent.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions and validators | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-NATIVE | Native hook delivery | Antigravity session | Operator workspace | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

Tests and staged QA run locally, the review in a separate agent, and the
native record in an operator session.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PRM-001 | [Hook Inventory Guide](../../00.workspace/05.environment/0015-hook-inventory.md) | AC-0002 | EVD-003 |

##### Consumer Updates

The Antigravity provider note and the environment README name the
registrations and the guide.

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
| implements | [SPEC-0297](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
