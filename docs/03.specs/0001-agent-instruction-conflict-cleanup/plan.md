---
title: "Agent Instruction Conflict Cleanup Plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-22"
artifact_id: "SPEC-0001-PLAN-0001"
parent_ids: ["SPEC-0001"]
---

# Agent Instruction Conflict Cleanup Implementation Plan

## 문서 개요

### 목적과 독자

This Plan gives the operator and reviewers the order, checks, risks and
rollback of the change its Spec bounds.

### 책임과 적용 범위

It owns order and verification placement. The change contract stays in the
[Spec](spec.md) and execution in the [Task](01.tasks/tsk-0001-resolve-instruction-conflicts.md).

## 내용 계약

### 입력과 전제

The instruction edits and two independent reviews are on `main` through pull
requests 570 and 571. What remains is the review of the last corrected text, the
operator's decisions and the package exit.

### 본문과 규칙

#### Overview

##### Outcome

Deliver the Spec's change to `main` with a recorded independent review. Accepting
the criteria and removing this package afterwards are outside this Plan's
delivery and stay with the operator.

##### Constraints

[WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md)
bounds the owners. No interface, data or migration is touched.

###### Global Constraints

The [Spec scope](spec.md#scope) applies to the work unit. In addition, only
text that answers a review finding may change after a review, and the changed
text is reviewed again before its pull request.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A reworded safety or review rule loosens a restriction | Independent review compares old and new text of each rule | platform |
| Removed records are needed later | Git history on `main` keeps them | platform |

###### Escalation

Stop and ask the operator when a `BLOCK` finding needs a new rule meaning, or
when the review surface does not deny a source write.

#### Dependencies

##### Prerequisites

The prepared validation environment, an installed and signed-in review client,
and the operator's request for the review, push, pull request and merge.

##### Shared Resources

None is shared; one writer owns the branch.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Correct the instructions, review them independently and deliver them | None | [Task](01.tasks/tsk-0001-resolve-instruction-conflicts.md) | Staged checks, diff inspection and independent review |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | The change merged with its evidence recorded | none | platform | `.agents/`, `.claude/`, `.codex/` and `.github/` Markdown; `docs/00.workspace/`; README and AGENTS files under `docs/`; this package | AC-0001, AC-0002, AC-0003, AC-0004 | CHK-STAGED, CHK-SCOPE, CHK-REVIEW |

###### Change and Rollback

Revert the merge commit through a new pull request. Nothing outside the
repository needs undoing.

##### Dependency Edges

The package commit precedes the review, so the reviewer sees the decisions. The
review result precedes the pull request, and passing hosted checks precede the merge.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STAGED | The exact index passes the selected gates | Staged snapshot | Local only | Each commit | Commit hook result |
| CHK-SCOPE | Changed paths stay in the write scope | Diff against `main` | Names and text only | Before review | Path list |
| CHK-REVIEW | Meaning is tested by a separate reviewer | Diff packet copied outside the checkout | Source writes denied and observed | Before each pull request that changes rule text | Findings and write result |

##### Evidence Plan

`CHK-STAGED` runs in the hook of each commit. `CHK-REVIEW` runs before each pull
request that changes rule text. After it,
only evidence rows are added, which `scripts/review_delta.py` classifies.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| Session capture boundary | [Approval and safety](../../00.workspace/04.quality/0002-approval-and-safety.md) | SAFE-R014 agrees with CTX-R022 on `main` | SAFE-R014 row |
| Required review by risk class | [Git policy](../../00.workspace/03.process/0004-git.md) | GIT-R009 defers to QUAL-R015 on `main` | GIT-R009 row |
| Operator-accepted ADR revision | [Architect role](../../../.agents/roles/architect.md) | The role agrees with AUTHOR-R013 on `main` | Guardrails section |

##### Consumer Updates

The ADR index READMEs, the role index and the quality handoff field QUAL-R048
carry the same meaning. QUAL-R031 repeats the completion sentence of GIT-R009;
QUAL-R015 binds it and it needs no change.

## 적용과 확인

### 적용 방법

Follow the dependency edges in order and record each result in the Task.

### 확인 기준

The Plan is carried out when its checks have observed results in the Task. That
is not criterion acceptance.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |

### 외부 근거

No external source is adopted.
