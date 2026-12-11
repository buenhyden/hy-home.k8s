---
title: "Precutover Memory Layout Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0291-PLAN-0001"
parent_ids: ["SPEC-0291"]
---

# Precutover Memory Layout Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0291](spec.md). The platform owner and
reviewers use it to follow the work units, their checks and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-memory-layout.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A04A-MEMORY-LAYOUT, designs D04 and D16,
the shared memory contract blueprint and the checkout `9d1694d7`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 binds the stores to the identity and adopts the layout files;
WORK-002 migrates the live store once after the merge.

##### Constraints

Row data, TTLs, CAS, outbox, backup, forget and erase keep their meaning.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A writer commits after the state changed | The admission is checked again just before commit | platform |
| The migration changes or loses rows | Consistent backups first; per-table row counts and digests before and after; stop on any difference | platform |
| Hooks of the merged code fail before the migration | The migration runs right after the merge; a refused hook leaves a spool record naming the code | platform |
| A one-time migration stays in tracked code | The migration script stays in the session scratchpad and is deleted after the live run | platform |

###### Escalation

Stop if a precondition fails on the live store: an existing identity, a hot
journal, a target collision or mismatched purposes or workspaces.

#### Dependencies

##### Prerequisites

SPEC-0290 merged and accepted (PRs #502 and #503).

##### Shared Resources

The workspace memory, capture, analysis and forecast stores.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | Identity binding and layout files | None | [Task](01.tasks/tsk-0001-precutover-memory-layout.md) | CHK-TESTS, CHK-REHEARSAL, CHK-REVIEW, CHK-DOCS |
| WORK-002 | [AC-0003](spec.md#criteria) | Live migration | WORK-001 merged | [Task](01.tasks/tsk-0001-precutover-memory-layout.md) | CHK-LIVE |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Code, tests, contract, profile, policy | none | platform | The Spec in-scope repository paths | AC-0001, AC-0002 | CHK-TESTS, CHK-REHEARSAL, CHK-REVIEW, CHK-DOCS |
| WORK-002 | Live store at generation 1 | WORK-001 | platform | `.workspace-memory/` of the main checkout | AC-0003 | CHK-LIVE |

###### Change and Rollback

Before cleanup, remove `identity.json`, restore the generation-0 backups and
move the forecast store back, then revert the commits.

##### Dependency Edges

WORK-002 depends on WORK-001 being merged into the main checkout.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REHEARSAL | Migration on a disposable copy of the live store | Scratch copy | Local disposable data | Before the live migration | Task Results |
| CHK-REVIEW | Independent review | Diff and migration script | Separate reviewer | Once | Task Results |
| CHK-LIVE | Live migration report | Live store | Operator workspace | After the merge | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

Tests and staged QA run locally, the review in a separate read-only agent,
the rehearsal and live run from the scratchpad script.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PRM-001 | [Context and Memory Policy](../../../.agents/governance/context-and-memory.md) | AC-0001, AC-0002 | EVD-002 |

##### Consumer Updates

CTX-R009 names the identity, generation and admission rules and points to
`.agents/config/shared-memory-contract.json` and
`.agents/config/workspace-runtime-profile.json`; CTX-R022 and the scripts
README name the new spool path.

## 적용과 확인

### 적용 방법

Follow WORK-001, merge, then WORK-002, and record each check in the Task.

### 확인 기준

Completion needs the evidence for all three criteria and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0291](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
