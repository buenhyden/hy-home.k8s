---
title: "Cutover Preparation Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0264-PLAN-0001"
parent_ids: ["SPEC-0264"]
---

# Cutover Preparation Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C11-PREPARE-CUTOVER work for [SPEC-0264](spec.md). The
platform owner and reviewers use it to follow the work unit, its checks and
its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-cutover-preparation.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C11-PREPARE-CUTOVER, designs D11 and D17,
the findings it names and the checkout `77b4411a`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 changes the lifecycle rules, adds the cutover candidate check,
states the rules in their owners and rehearses a cutover. A native
read-only explorer mapped the consumers; three native children worked in
parallel on the code, the policy and rule text, and ADR-0068 with REQ-0003
and AD-0006; the parent fixed the remaining text, ran the rehearsal and
wrote this package.

##### Constraints

The change stays within REQ-0003 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. The real tree keeps its
numbering and history; the rehearsal runs only in a temporary worktree.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| Dropping lineage lets a deleted number return | A new identifier must exceed its kind's base maximum | platform |
| The cutover check becomes a skip switch | Normal checks still run and every mismatch has its own refusal code | platform |
| A renumbered approved document is refused as new | The record pairs it by identity and keeps its lifecycle state | platform |

###### Escalation

Stop if a rule change would let unfinished work leave or let an identifier
collide.

#### Dependencies

##### Prerequisites

PR #422 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Lifecycle rules, cutover check, rule text, rehearsal | None | [Task](01.tasks/tsk-0001-cutover-preparation.md) | CHK-REG, CHK-REHEARSE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Readers ready for the final cutover | none | platform | `scripts/document_lifecycle.py`, `scripts/validate-document-lifecycle.py`, `scripts/document-generator.py`, their tests and suite registration, ADR-0068 and its index row, REQ-0003, AD-0006, the lifecycle and authoring policies, the folder rules, READMEs, roles, skills and registry text named in the Task, this package | AC-0001, AC-0002, AC-0003 | CHK-REG, CHK-REHEARSE, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-REHEARSE | Isolated cutover rehearsal | Temporary worktree of the change | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The selected checks run on the working tree, the temporary worktree and the
staged index before the commit and again in the hosted pull request route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROMO-001 | [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md) | FR-0020 and FR-0023 state the rules in this change | EVD-002, EVD-003 |

##### Consumer Updates

The lifecycle and authoring policies, the folder rules and the role and
skill text state the new rules.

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
| implements | [SPEC-0264](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
