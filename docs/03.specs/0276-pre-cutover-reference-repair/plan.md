---
title: "Pre-Cutover Reference Repair Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0276-PLAN-0001"
parent_ids: ["SPEC-0276"]
---

# Pre-Cutover Reference Repair Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the repair work for [SPEC-0276](spec.md). The platform owner
and reviewers use it to follow the work unit, its checks and its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-pre-cutover-reference-repair.md) owns
execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the operator's decisions of 2026-12-02 and the SPEC-0275
Task's remaining conditions.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 repairs the orphan references, adds the guard and exemptions test
first, moves fixtures to synthetic identifiers and records the remaining P17
obligations.

##### Constraints

The change stays within REQ-0003 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. The real tree is not
renumbered and no history is rewritten.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A rewrite changes a released section | The tool never rewrites `CHANGELOG.md` or published members; the release history check runs in the real tree and in r6 | platform |
| The guard refuses a legitimate exempt place | The exempt places are listed in the Spec and each has a test | platform |
| The rehearsal touches the real tree | It runs only in a temporary worktree that is removed | platform |

###### Escalation

Stop if a step would renumber or rewrite the real tree.

#### Dependencies

##### Prerequisites

SPEC-0275 and its tool.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Reference repair, guard, fixtures and obligation record | None | [Task](01.tasks/tsk-0001-pre-cutover-reference-repair.md) | CHK-REG, CHK-REHEARSE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Repaired references, guard and obligation record | none | platform | the reference repairs in the real tree, `scripts/cutover_renumber.py`, the shared mapping, `tests/git_fixture.py`, the cutover tests, the Stage 03 README and this package | AC-0001, AC-0002, AC-0003 | CHK-REG, CHK-REHEARSE, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-REHEARSE | Isolated rehearsal r6 | Temporary worktree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The tests run on the working tree, rehearsal r6 in a temporary worktree, and
the document checks on the staged index and in the hosted route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROMO-001 | [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md) | No REQ-0003 rule changes: FR-0020 and FR-0023 keep disposition and identity; the orphan refusal, exempt places and other-repository form are stated in the Spec and `scripts/cutover_renumber.py`; AD-0006 cites REQ-0003-FR-0032 | EVD-002, EVD-003 |

##### Consumer Updates

The cutover tests use the `ident(kind, number)` helper in `tests/git_fixture.py`.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for all three criteria and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0276](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
