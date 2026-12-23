---
title: "Rule Level Ranges Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-23"
artifact_id: "SPEC-0003-PLAN-0001"
parent_ids: ["SPEC-0003"]
---

# Rule Level Ranges Implementation Plan

## 문서 개요

### 목적과 독자

This Plan gives the operator and reviewers the order, checks, risks and rollback
of the change its Spec bounds.

### 책임과 적용 범위

It owns order and verification placement. The contract stays in the
[Spec](spec.md) and execution in the
[Task](01.tasks/tsk-0001-shorten-rule-levels.md).

## 내용 계약

### 입력과 전제

The branch starts from `main` at `6914d437`. The operator asked on 2026-12-23 for both
changes and for the first to follow the common policy.

### 본문과 규칙

#### Overview

##### Outcome

Policies state levels in a few rows, and decision summaries match their records.

##### Constraints

[WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) owns the local level table. No runtime manifest is touched.

###### Global Constraints

The [Spec scope](spec.md#scope) applies. Accepted decisions keep their meaning.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A rule changes its level when rows are merged | Compare every opened row with `main` | platform |
| A range hides a missing or foreign rule | The ID check runs on the opened rows | platform |
| A correction rewrites an author's own text | Trace each finding to the text before SPEC-0002 | platform |

###### Escalation

Stop and ask the operator when a record contradicts itself on the reason for a decision.

#### Dependencies

##### Prerequisites

The prepared validation environment.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Read ranges in the validator, shorten the tables, update the forms and correct the summaries | None | [Task](01.tasks/tsk-0001-shorten-rule-levels.md) | Suites, comparison and independent review |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | One branch with its evidence recorded | none | platform | `docs/`, `.agents/governance/`, `scripts/validate-markdown-profiles.py`, `tests/test_policy_rule_ids.py` | AC-0001, AC-0002, AC-0003, AC-0004 | CHK-RULES, CHK-EQUAL, CHK-REVIEW |

###### Change and Rollback

Revert the merge commit through a new pull request.

##### Dependency Edges

The validator reads ranges before a policy uses one. The review precedes a pull request.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-RULES | Ranges are read and wrong ranges refused | Working tree and index | Local only | Each commit | Suites and commit hook |
| CHK-EQUAL | Level and status are unchanged | Tables of `main` and the candidate | Text only | Before commit | Comparison output |
| CHK-REVIEW | Meaning is tested by a separate reviewer | Copy outside the checkout | Source writes denied and observed | Before a pull request | Findings and write result |

##### Evidence Plan

The Task records each result. `CHK-REVIEW` of the whole diff runs before a pull request.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| Range of rules in the level table | [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) | The registry it governs describes the range on `main` | Rule Levels column meaning |

##### Consumer Updates

The rule and policy templates and the registry column meanings describe the range.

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
