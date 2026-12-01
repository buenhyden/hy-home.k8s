---
title: "Hook Boundaries Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0253-PLAN-0001"
parent_ids: ["SPEC-0253"]
---

# Hook Boundaries Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C02A-HOOKS work for [SPEC-0253](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the [Task](01.tasks/tsk-0001-hook-boundaries.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C02A-HOOKS, findings K32-01, K32-02 and
K32-08, the hook inventory and the checkout `ddffe5e5`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 bounds the write guard, records lost captures and corrects the
capture wording. Native subagents wrote disjoint files: one the write guard
and its tests, one the capture spool, adapters and tests; the parent wrote
CTX-R022 and this package.

##### Constraints

The change stays within CTX-R022, SAFE-R018 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. The registrations stay
unchanged and nothing becomes asynchronous.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The byte cap refuses a legitimate large write | The cap follows the measured payload sizes; the refusal names the limit | platform |
| Skipping the registry lets a document bypass its route | The skip applies only to paths the registry cannot route; document paths keep fail-closed checks | platform |
| The spool grows or stores content | Content-free fields, a file cap with a drop count, 24 h expiry and bounded drains | platform |

###### Escalation

Stop if a guard refusal changes for a document path or the review requests
changes.

#### Dependencies

##### Prerequisites

PR #399 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Guard bounds, capture spool, wording | None | [Task](01.tasks/tsk-0001-hook-boundaries.md) | CHK-REG, CHK-SUITE, CHK-TIME, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | A bounded guard and visible capture failures | none | platform | `scripts/provider_write_guard.py`, `tests/test_k8s_pre_edit_hook.py`, `scripts/session_capture.py`, `tests/test_session_capture.py`, `.claude/hooks/session-capture.sh`, `.codex/hooks/session-capture.sh`, `scripts/README.md`, `.agents/governance/context-and-memory.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-REG, CHK-SUITE, CHK-TIME, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Revert the commit; the spool directory is untracked runtime data and may be
removed.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-SUITE | Selected suites and governance | Working tree | Repository static | Once | Task Results |
| CHK-TIME | Guard timings | Synthetic payloads | Local | Once | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer context | Once | Task Results |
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

CTX-R022 and `scripts/README.md` state the spool and the selected content.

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
| implements | [SPEC-0253](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
