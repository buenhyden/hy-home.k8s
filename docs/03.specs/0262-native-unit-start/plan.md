---
title: "Native Unit Start Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0262-PLAN-0001"
parent_ids: ["SPEC-0262"]
---

# Native Unit Start Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the follow-up work for [SPEC-0262](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the [Task](01.tasks/tsk-0001-native-unit-start.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the operator's request of 2026-12-02, design D09, the Claude
Code 2.1.334 hook events and the checkout `3072a4ea`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 captures a native unit's start and reports its setup time. Two
native children of this session worked in parallel: one on the hook
registration, capture and governance check, one on the run observation; the
parent added forget cleanup, observed the event live and wrote this package;
a native read-only reviewer checked the result.

##### Constraints

The change stays within CTX-R022, the pointer-only capture and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Codex hooks and all
other registrations stay unchanged.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The start hook captures content | It stores only the validated agent ID on the parent row | platform |
| A new hook slows or blocks a sub-agent | It uses the existing bounded, fail-safe capture adapter | platform |
| A forgotten child leaves a pointer | Forget removes its start row | platform |

###### Escalation

Stop if the event carries no agent ID or the adapter would block.

#### Dependencies

##### Prerequisites

PR #419 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Start capture, observation setup time, live check | None | [Task](01.tasks/tsk-0001-native-unit-start.md) | CHK-REG, CHK-LIVE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Native start captured and setup measured | none | platform | `.claude/settings.json`, `.claude/hooks/session-capture.sh`, `.claude/provider.md`, `.agents/governance/context-and-memory.md`, `scripts/session_capture.py`, `scripts/validate-agent-governance.py`, `scripts/work_observe.py`, their tests, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-REG, CHK-LIVE, CHK-DOCS |

###### Change and Rollback

Revert the commit; the hook registration leaves with it.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-LIVE | Live delivery of the new event | This Claude session and the capture store | Provider runtime | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The selected checks run on the working tree and the staged index before the
commit and again in the hosted pull request route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

The Claude provider note and CTX-R022 describe the new event.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for all three criteria and the operator's
criterion decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0262](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
