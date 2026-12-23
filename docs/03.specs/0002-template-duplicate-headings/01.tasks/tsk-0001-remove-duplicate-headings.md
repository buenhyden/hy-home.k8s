---
title: "Remove Duplicate Headings"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "platform"
updated: "2026-12-23"
artifact_id: "SPEC-0002-TSK-0001"
parent_ids: ["SPEC-0002-PLAN-0001"]
---

# Task: Remove Duplicate Headings

## 문서 개요

### 목적과 독자

This record tells the operator and the next owner what was changed, under which
authority, and what was observed.

### 책임과 적용 범위

It owns the execution and evidence of WORK-001 of the [Plan](../plan.md).

## 내용 계약

### 입력과 전제

The operator asked for the cleanup and then chose the option that keeps the
shared contract structure, both on 2026-12-23.

### 본문과 규칙

#### Scope

##### Objective and Parent

Carry out WORK-001 of the [Plan](../plan.md) for criteria AC-0001 to AC-0005 of
the [Spec](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: the write scope of WORK-001 in the Plan
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `gitops/`, `infrastructure/`, settings, hooks and workflows
- **Approval Required**: the operator requested the cleanup and the documents that use the forms, then steps 1 and 2 with three pilots, in the Claude Code session of 2026-12-23 (request `f1d68c7aeb09c1e8`). The draft Spec and Plan bytes were not reviewed separately.
- **Static Validation**: form and document suites, `qa.py quick` and the commit hook
- **Live Validation**: DEFER; no live target is involved
- **Secret / Vault Handling**: no secret value is read
- **Rollback Plan**: revert the merge commit through a new pull request
- **Evidence Location**: this Task

#### Execution Log

##### Work Performed

The common contract, both decision forms, 15 templates and 89 documents were
changed, and three pilot decisions were filled from their own text.

##### Blockers and Decisions

The operator keeps the shared contract structure. Only titles change, because
the core binding fixes section IDs, tree and options table, not titles.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria), [AC-0005](../spec.md#criteria) | NOT_RUN | EVD-002 and EVD-003 passed; the operator has not inspected the pilots and the independent review EVD-004 has not run |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator request f1d68c7aeb09c1e8, Claude Code session of 2026-12-23", "scope": ["SPEC-0002", "SPEC-0002-PLAN-0001", "SPEC-0002-TSK-0001"], "reviewed_spec_sha256": "b5339d462cf52f6bf6dc4981f45da127a33671292ab91693384d7e1aa8f0487d", "reviewed_plan_sha256": "cef0f1c279d0f274a94f816f5c409ddce59c4bbbcafa4fee5263205610ed19dc", "request_revision": "4510ac2dc5242e68ad772dacba1c7d09d4e7abb56528c54aeb0a33cb63c61ff7", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree before the first commit of this branch | Python `unittest`, pinned validation environment | Form, envelope and contract tests, and strict registry, link and profile validators | 0 | PASS | Local output, 2026-12-23 | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | 86 changed documents outside the pilots, compared with `main` | One-use paragraph comparison | Every paragraph absent from the new text, except listed pointer sentences | 0 | PASS | Local output, 2026-12-23: only role responsibility sentences, which `.agents/roles/registry.json` holds | true | none |
| EVD-004 | [AC-0005](../spec.md#criteria) | WORK-001 | review | Candidate diff against `main` | none | Independent read-only review | none | NOT_RUN | none | true | none |
| EVD-005 | [AC-0004](../spec.md#criteria) | WORK-001 | observation | Three pilot decisions of commit `d89b34cc` | none | Operator reply that accepts the pilot style and asks for the other 32 decisions | none | PASS | Claude Code session of 2026-12-23, request `cce682a71a37807d` | true | none |
| EVD-006 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | The other 32 decisions, compared with commit `d89b34cc` | One-use text comparison | No byte changes outside the options section, and no content word of that section is lost | 0 | PASS | Local output, 2026-12-23 | true | none |

##### Resolution Links

EVD-004 is open until the review runs; its PASS row names it.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0002](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0003](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0004](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0005](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |

##### Remaining Conditions

The independent review runs before a pull request. The operator decides the five
criteria.

#### Handoff

##### Promotion Receipt

The two durable owners in the Plan hold their text on the branch only.

##### Next Owner

Risk class `high`: contract authority and accepted decision records change. The
next owner is the operator.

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
