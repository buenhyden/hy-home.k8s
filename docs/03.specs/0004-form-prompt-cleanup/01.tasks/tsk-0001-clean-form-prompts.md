---
title: "Clean Form Prompts"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "platform"
updated: "2026-12-23"
artifact_id: "SPEC-0004-TSK-0001"
parent_ids: ["SPEC-0004-PLAN-0001"]
---

# Task: Clean Form Prompts

## 문서 개요

### 목적과 독자

This record tells the operator and the next owner what was changed, under which
authority, and what was observed.

### 책임과 적용 범위

It owns the execution and evidence of WORK-001 of the [Plan](../plan.md).

## 내용 계약

### 입력과 전제

The operator asked on 2026-12-23 to review the earlier requests for open work and to
continue with it.

### 본문과 규칙

#### Scope

##### Objective and Parent

Carry out WORK-001 of the [Plan](../plan.md) for criteria AC-0001 to AC-0003 of
the [Spec](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: the write scope of WORK-001 in the Plan
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `gitops/`, `infrastructure/`, settings, hooks and workflows
- **Approval Required**: operator request `b27915654d3c2808` of 2026-12-23 covers the open part of the earlier template cleanup and local commits. It covers no push, pull request or merge. The hashes in EVD-001 bind the Spec and Plan bytes that the work used; the operator did not review those bytes separately.
- **Static Validation**: document and form suites, strict validators and the commit hook
- **Live Validation**: DEFER; no live target is involved
- **Secret / Vault Handling**: no secret value is read; one baseline line number moves
- **Rollback Plan**: revert the merge commit through a new pull request
- **Evidence Location**: this Task

#### Execution Log

##### Work Performed

66 prompts now carry the right particle. The registry prompt for the consequences of a
product decision equals its template. The local audit table went from eight columns to
three:

| Former column | Owner now |
| --- | --- |
| ID, Requirement, Evidence, Action, Acceptance | The core column of the same meaning |
| Fact or hypothesis | `Classification` in the core table |
| Finding or gap, Severity | `Finding Detail`, keyed by `Finding ID` |

##### Blockers and Decisions

The registry `schema_version` stays: its shape does not change, which is NO_CHANGE under
WS-ADR-0015. The version of `COMMON-DOC-FORM-1` stays, because the local audit table is
outside the shared source and no current document uses the form. No blocker is open.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | NOT_RUN | EVD-002 passed; the review EVD-003 has not run |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator request b27915654d3c2808, Claude Code session of 2026-12-23", "scope": ["SPEC-0004", "SPEC-0004-PLAN-0001", "SPEC-0004-TSK-0001"], "reviewed_spec_sha256": "3dad0d98c1b134bc1399e002212334fed2467fe243fe979be84c38dcdb29a38f", "reviewed_plan_sha256": "3a133d9efb1f5979be25ab0f286b36a3e6a0e20b92751f996fbbf667673c68ef", "request_revision": "6dbbb3b9a42cc797bc50f7416573df4719bc0f3c61d6d2ff0c8cea57a76de930", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree on `c0f6f00e` | Python `unittest`, pinned validation environment | Document and form suites; the new prompt test failed before the change | 0 | PASS | Local output, 2026-12-23 | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria) | WORK-001 | review | Candidate diff against `main` | none | Independent read-only review | none | NOT_RUN | none | true | none |

##### Resolution Links

EVD-003 is open until the review runs; its PASS row names it.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0002](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0003](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |

##### Remaining Conditions

The independent review runs before a pull request. The operator decides the three
criteria.

#### Handoff

##### Promotion Receipt

The durable owner in the Plan holds its text on the branch only.

##### Next Owner

Risk class `high`: Stage 99 forms change. The next owner is the operator.

## 적용과 확인

### 적용 방법

Append a new evidence row for each later observation; do not edit a recorded row.

### 확인 기준

Static results show repository state only.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |

### 외부 근거

No external source is adopted; the evidence is repository text and code.
