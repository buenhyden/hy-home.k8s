---
title: "Precutover Workspace Path Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0292-PLAN-0001"
parent_ids: ["SPEC-0292"]
---

# Precutover Workspace Path Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0292](spec.md). The platform owner and
reviewers use it to follow the work units, their checks and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-workspace-path.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A04A-MEMORY-LAYOUT, design D16 section 8,
decision Q12 and the checkout `e41e28ce`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 changes the repository; WORK-002 moves the untracked folders after
the merge.

##### Constraints

No request package is deleted; `.workspace-memory/` and `.worktrees/` are
untouched.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| Moved material is lost or changed | Move by rename inside one file system and compare file lists and digests before and after | platform |
| Tracked READMEs and untracked files are mixed in one move | Only untracked entries move; the merge deletes the tracked READMEs | platform |
| A staged temporary file reaches Git | The router refuses any staged path under `.workspace/` and the boundary check refuses a tracked one | platform |

###### Escalation

Stop if a target under `.workspace/` already exists.

#### Dependencies

##### Prerequisites

SPEC-0291 merged (PRs #504 and #505).

##### Shared Resources

The main checkout's temporary folders.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | Repository change | None | [Task](01.tasks/tsk-0001-precutover-workspace-path.md) | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | [AC-0003](spec.md#criteria) | Move the untracked folders | WORK-001 merged | [Task](01.tasks/tsk-0001-precutover-workspace-path.md) | CHK-MOVE |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Ignore rule, validators, registry, policy | none | platform | The Spec in-scope repository paths | AC-0001, AC-0002 | CHK-TESTS, CHK-REVIEW, CHK-DOCS |
| WORK-002 | Content under `.workspace/` | WORK-001 | platform | `_workspace/` and `.workspace/` of the main checkout | AC-0003 | CHK-MOVE |

###### Change and Rollback

Move the folders back, then revert the commits.

##### Dependency Edges

WORK-002 depends on WORK-001 being merged into the main checkout.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-MOVE | Moved content equal by file list and digest | Main checkout | Operator workspace | After the merge | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

##### Evidence Plan

Tests and staged QA run locally, the review in a separate read-only agent,
the move from the main checkout after the merge.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PRM-001 | [Quality Policy](../../00.workspace/04.quality/quality.md) | AC-0002 | EVD-002 |

##### Consumer Updates

Document authoring, runbook 0011, the root README and the template catalog
name the new path or drop the retired form.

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
| implements | [SPEC-0292](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
