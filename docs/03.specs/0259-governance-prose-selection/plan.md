---
title: "Governance Prose Selection Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0259-PLAN-0001"
parent_ids: ["SPEC-0259"]
---

# Governance Prose Selection Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C07-QUALITY work for [SPEC-0259](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-governance-prose-selection.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C07-QUALITY, design D07, finding K26-06
and the checkout `45420d9b`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 splits the governance route, updates its regressions and QUAL-R026,
and measures the PR363 input before and after. The parent wrote the change;
a native read-only reviewer of this session checked the routing boundary.

##### Constraints

The change stays within the validation registry's single routing owner and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No regression is
weakened; a test that encodes the earlier route is rewritten to the new one.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A regression reads a governance file that leaves its route | Real reads are found by a test that scans the suite for opened paths, and those paths keep the regressions | platform |
| A prose edit breaks a real-tree test that is no longer selected | Those tests repeat the strict profile and link validators, which stay selected; the independent review checks this | platform |
| A path loses coverage | The coverage check requires every path in exactly one surface | platform |

###### Escalation

Stop if a suite test is found to depend on a governance file that the new
route no longer covers.

#### Dependencies

##### Prerequisites

PR #411 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Route split, regressions, QUAL-R026, measurement | None | [Task](01.tasks/tsk-0001-governance-prose-selection.md) | CHK-REG, CHK-TIME, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Governance prose selects only its checks | none | platform | `scripts/validation/registry.json`, `tests/test_validation_profiles.py`, `tests/test_validate_affected_surfaces.py`, `tests/fixtures/validation-surfaces.json`, `docs/00.workspace/04.quality/quality.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-REG, CHK-TIME, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing routing regressions | Tests | Repository static | Once | Task Results |
| CHK-TIME | Before and after selection and latency | PR363 input on this host | Local runtime | Once | Task Results |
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

QUAL-R026 states the selection rule that the registry implements.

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
| implements | [SPEC-0259](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
