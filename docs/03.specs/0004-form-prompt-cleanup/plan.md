---
title: "Form Prompt Cleanup Plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-23"
artifact_id: "SPEC-0004-PLAN-0001"
parent_ids: ["SPEC-0004"]
---

# Form Prompt Cleanup Implementation Plan

## 문서 개요

### 목적과 독자

This Plan gives the operator and reviewers the order, checks, risks and rollback
of the change its Spec bounds.

### 책임과 적용 범위

It owns order and verification placement. The contract stays in the
[Spec](spec.md) and execution in the
[Task](01.tasks/tsk-0001-clean-form-prompts.md).

## 내용 계약

### 입력과 전제

The branch starts from `main` at `79ad011d`. The operator asked on 2026-12-23 to find and
finish what earlier requests left open.

### 본문과 규칙

#### Overview

##### Outcome

The forms carry correct prompts, and the audit form asks once per fact.

##### Constraints

[WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) owns the local tables. No runtime manifest is touched.

###### Global Constraints

The [Spec scope](spec.md#scope) applies.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A dropped audit column held a fact of its own | Map each column to the core table before removal | platform |
| Moved registry lines hide a scan finding | Move the baseline line in its own commit first | platform |

###### Escalation

Stop and ask the operator when a column has no owner in the core table.

#### Dependencies

##### Prerequisites

The prepared validation environment.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Correct the prompts and reduce the local audit table | None | [Task](01.tasks/tsk-0001-clean-form-prompts.md) | Suites and independent review |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | One branch with its evidence recorded | none | platform | `docs/`, `tests/`, `.secrets.baseline` | AC-0001, AC-0002, AC-0003 | CHK-FORMS, CHK-REVIEW |

###### Change and Rollback

Revert the merge commit through a new pull request.

##### Dependency Edges

The baseline line moves before the registry. The review precedes a pull request.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-FORMS | Forms, templates and registry agree | Working tree and index | Local only | Each commit | Suites and commit hook |
| CHK-REVIEW | Meaning is tested by a separate reviewer | Copy outside the checkout | Source writes denied and observed | Before a pull request | Findings and write result |

##### Evidence Plan

The Task records each result. `CHK-REVIEW` of the whole diff runs before a pull request.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| Audit finding detail table | [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) | The registry it governs holds the table on `main` | Finding Detail definition |

##### Consumer Updates

The audit template and its registry definition change together.

## 적용과 확인

### 적용 방법

Follow the dependency edges in order and record each result in the Task.

### 확인 기준

The Plan is carried out when its checks have observed results in the Task.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |

### 외부 근거

No external source is adopted; the evidence is repository text and code.
