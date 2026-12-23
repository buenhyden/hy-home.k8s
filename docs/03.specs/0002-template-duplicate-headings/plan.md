---
title: "Template Duplicate Headings Plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-23"
artifact_id: "SPEC-0002-PLAN-0001"
parent_ids: ["SPEC-0002"]
---

# Template Duplicate Headings Implementation Plan

## 문서 개요

### 목적과 독자

This Plan gives the operator and reviewers the order, checks, risks and rollback
of the change its Spec bounds.

### 책임과 적용 범위

It owns order and verification placement. The contract stays in the
[Spec](spec.md) and execution in the
[Task](01.tasks/tsk-0001-remove-duplicate-headings.md).

## 내용 계약

### 입력과 전제

The branch starts from `main` at `69650bb9`. The operator chose on 2026-12-23 to
keep the shared contract structure.

### 본문과 규칙

#### Overview

##### Outcome

Forms, templates and documents carry one heading per meaning, and three pilot
decisions show how an options table is filled.

##### Constraints

[WS-ADR-0003](../../00.workspace/02.architecture/02.decisions/0003-common-document-contract-v9.md) and [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) bound the owners. No runtime manifest is touched.

###### Global Constraints

The [Spec scope](spec.md#scope) applies. Accepted decisions keep their meaning.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A section with its own content is removed | Exact sentence list and a paragraph comparison against `main` | platform |
| A filled table states a fact the record lacks | `Not recorded` cells and operator inspection of three pilots | platform |

###### Escalation

Stop and ask the operator when a record states two reasons that conflict.

#### Dependencies

##### Prerequisites

The prepared validation environment.

##### Shared Resources

Pull request 593 edits `.agents/prompts/` and `.claude/`; this change edits
`.claude/provider.md` too, so the later one takes a version conflict.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria), [AC-0005](spec.md#criteria) | Change the contract, forms, templates and documents, and fill the options tables, three pilots first | None | [Task](01.tasks/tsk-0001-remove-duplicate-headings.md) | Suites, comparison and one independent review |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | One reviewed branch with its evidence recorded | none | platform | `docs/`, `.agents/`, `.claude/provider.md`, `.codex/provider.md`, `tests/`, `.secrets.baseline` | AC-0001, AC-0002, AC-0003, AC-0004, AC-0005 | CHK-FORMS, CHK-LOSS, CHK-REVIEW |

###### Change and Rollback

Revert the merge commit through a new pull request.

##### Dependency Edges

The pilots precede the other options tables. The review precedes a pull request.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-FORMS | Forms, templates and documents agree | Working tree and index | Local only | Each commit | Suites and commit hook |
| CHK-LOSS | Only pointer sentences leave | Diff against `main` | Text only | Before review | Comparison output |
| CHK-REVIEW | Meaning is tested by a separate reviewer | Diff packet outside the checkout | Source writes denied and observed | Before a pull request | Findings and write result |

##### Evidence Plan

The Task records each result. `CHK-REVIEW` runs after the pilots are accepted.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| Omission rule per role | [WS-ADR-0003](../../00.workspace/02.architecture/02.decisions/0003-common-document-contract-v9.md) | Edition 1.3.0 is named on `main` | Governed Markdown envelope |
| Decision form titles | [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) | The registry it governs holds the titles on `main` | Common forms clause |

##### Consumer Updates

The adoption record in the registry and the decision index name edition 1.3.0.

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
