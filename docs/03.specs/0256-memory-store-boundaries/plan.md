---
title: "Memory Store Boundaries Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0256-PLAN-0001"
parent_ids: ["SPEC-0256"]
---

# Memory Store Boundaries Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C04-MEMORY-SESSIONS work for [SPEC-0256](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the [Task](01.tasks/tsk-0001-memory-store-boundaries.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C04-MEMORY-SESSIONS, findings K26-02,
K32-06 and K32-08, designs D04 and D04A and the checkout `2961d606`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 enforces the limits at read and binds the stores. The parent wrote
the shared binding and restore in `workspace_memory.py`, the README and the
context policy; two native subagents of this session then changed disjoint
modules in parallel: child A the capture store, child B the analysis store.

##### Constraints

The change stays within SAFE-R018, SAFE-R019 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Store paths, the
30/90-day values, CAS, leases and the outbox stay unchanged.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A crash leaves a hot journal that a read-only open cannot roll back | SQLite rolls it back with one read-write read before the read-only check repeats; a regression kills a writer mid-transaction | platform |
| Binding refuses the operator's existing stores | The exact pre-purpose layout gains its purpose once; other layouts are refused unchanged | platform |
| Parallel children write the same file | Disjoint write sets per child; the parent integrates | platform |

###### Escalation

Stop if a store suite fails or a child writes outside its set.

#### Dependencies

##### Prerequisites

PR #405 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Read-time limits, store binding, restore | None | [Task](01.tasks/tsk-0001-memory-store-boundaries.md) | CHK-REG, CHK-SUITE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Limits at read; stores bound before write; same-purpose restore | none | platform | `scripts/workspace_memory.py`, `scripts/session_capture.py`, `scripts/session_analysis.py`, `tests/test_workspace_memory.py`, `tests/test_session_capture.py`, `tests/test_session_analysis.py`, `scripts/README.md`, `.agents/governance/context-and-memory.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003, AC-0004 | CHK-REG, CHK-SUITE, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Synthetic stores | Repository static | Once | Task Results |
| CHK-SUITE | Suites, Ruff and governance | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The selected checks run on the staged index before the commit and again in
the hosted pull request route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

`scripts/README.md` and CTX-R009, CTX-R022 and CTX-R023 state the rules.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for all four criteria and the operator's
criterion decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0256](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
