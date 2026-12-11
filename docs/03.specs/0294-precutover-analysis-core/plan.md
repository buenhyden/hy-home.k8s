---
title: "Precutover Analysis Core Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0294-PLAN-0001"
parent_ids: ["SPEC-0294"]
---

# Precutover Analysis Core Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0294](spec.md). The platform owner and
reviewers use it to follow the work units, their checks and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-analysis-core.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A04A-MEMORY-LAYOUT, design D16, the
shared contract's analysis store and retention sections, and the checkout
`8c068761`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 changes the code and tests; WORK-002 migrates the live store after
the merge.

##### Constraints

Review, promotion, recheck and expiry keep their meaning; no deadline is
extended or restarted.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A deadline is extended or a review invented | The migration checks deadlines and digests and invents no review row; tests cover the expiry rule and a re-analysis | platform |
| A promotion runs twice | The outbox keeps one idempotency key per intent; tests cover a retry after a crash | platform |
| The migrated store is unwritable | The rehearsal checks size and a write against the cap | platform |

###### Escalation

Stop if a count, digest or deadline differs in the rehearsal or the live run.

#### Dependencies

##### Prerequisites

SPEC-0293 merged and accepted.

##### Shared Resources

The live session analysis store.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria) | Code and tests | None | [Task](01.tasks/tsk-0001-precutover-analysis-core.md) | CHK-TESTS, CHK-REHEARSAL, CHK-REVIEW, CHK-DOCS |
| WORK-002 | [AC-0002](spec.md#criteria) | Live migration | WORK-001 merged | [Task](01.tasks/tsk-0001-precutover-analysis-core.md) | CHK-LIVE |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Core analysis code and tests | none | platform | The Spec in-scope repository paths | AC-0001 | CHK-TESTS, CHK-REHEARSAL, CHK-REVIEW, CHK-DOCS |
| WORK-002 | Live store at revision 2 | WORK-001 | platform | `.workspace-memory/` of the main checkout | AC-0002 | CHK-LIVE |

###### Change and Rollback

Before cleanup, restore the generation-2 backups and identity, then revert
the commits.

##### Dependency Edges

WORK-002 depends on WORK-001 being merged into the main checkout.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REHEARSAL | Migration of a real-data copy with size and a write | Scratch copy | Local disposable data | Before the live migration | Task Results |
| CHK-REVIEW | Independent review | Diff and migration script | Separate reviewer | Once | Task Results |
| CHK-LIVE | Live migration report | Live store | Operator workspace | After the merge | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

Tests and staged QA run locally, the review in a separate agent, the
rehearsal and live run from the untracked migration script.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PRM-001 | [Context and Memory Policy](../../../.agents/governance/context-and-memory.md) | AC-0001 | EVD-002 |

##### Consumer Updates

CTX-R023 describes the core analysis store; the runtime profile records
revision 2.

## 적용과 확인

### 적용 방법

Follow WORK-001, merge, then WORK-002, and record each check in the Task.

### 확인 기준

Completion needs the evidence for both criteria and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0294](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
