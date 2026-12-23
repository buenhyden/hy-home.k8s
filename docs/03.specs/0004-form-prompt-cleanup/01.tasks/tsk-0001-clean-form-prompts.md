---
title: "Clean Form Prompts"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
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
four:

| Former column | Owner now |
| --- | --- |
| ID, Requirement, Evidence, Action, Acceptance | The core column of the same meaning |
| Finding or gap, Fact or hypothesis, Severity | `Finding Detail`, keyed by `Finding ID` |

##### Blockers and Decisions

The registry `schema_version` stays: its shape does not change, which is NO_CHANGE under
WS-ADR-0015. The change level of the audit form is MAJOR, because a table loses required
columns. Its `contract_version` still stays 2.0.0: on a form with a core role that field
names the edition of `COMMON-DOC-FORM-1`, a shared edition that keeps its identity, and the
registry check refuses any other value. The local table lies outside that edition.

The review showed that `Classification` cannot say that a gap is a hypothesis, so
`Fact or hypothesis` stays in the local table.

On 2026-12-23 the operator accepted all three criteria and asked for the Task to be
closed and the package removed (request `4218f664bce9dbb4`). The operator had been told that the
repairs in `68fe98fa` were not reviewed again. No blocker is open.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | EVD-002, EVD-005, EVD-006 and EVD-007 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator request b27915654d3c2808, Claude Code session of 2026-12-23", "scope": ["SPEC-0004", "SPEC-0004-PLAN-0001", "SPEC-0004-TSK-0001"], "reviewed_spec_sha256": "3dad0d98c1b134bc1399e002212334fed2467fe243fe979be84c38dcdb29a38f", "reviewed_plan_sha256": "3a133d9efb1f5979be25ab0f286b36a3e6a0e20b92751f996fbbf667673c68ef", "request_revision": "6dbbb3b9a42cc797bc50f7416573df4719bc0f3c61d6d2ff0c8cea57a76de930", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree on `c0f6f00e` | Python `unittest`, pinned validation environment | Document and form suites; the new prompt test failed before the change | 0 | PASS | Local output, 2026-12-23 | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria) | WORK-001 | review | Candidate diff against `main` | none | Independent read-only review | none | NOT_RUN | none | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator requests b27915654d3c2808 and 5d23b8cb0e0c08b3, Claude Code session of 2026-12-23", "scope": ["SPEC-0004", "SPEC-0004-PLAN-0001", "SPEC-0004-TSK-0001"], "reviewed_spec_sha256": "1d390a0f64d4f8abedf5287b365d83919d0a87c65f91a2ba0571e691419a149a", "reviewed_plan_sha256": "3a133d9efb1f5979be25ab0f286b36a3e6a0e20b92751f996fbbf667673c68ef", "request_revision": "6dbbb3b9a42cc797bc50f7416573df4719bc0f3c61d6d2ff0c8cea57a76de930", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree after the review | Pinned validation environment | `scripts/run-contract-tests.py --root . --suite` for `document`, `document-forms` and `document-tasks`; strict registry, link, profile and lifecycle validators | 0 | PASS | Local output, 2026-12-23; the prompt test refuses a wrong particle and a differing registry prompt | true | none |
| EVD-006 | [AC-0003](../spec.md#criteria) | WORK-001 | review | Commit `a8cff6f8` against `main` | Claude Code, Opus 5.6, `Read` only; source write denied | Independent read-only review | none | PASS | Review output, 2026-12-23: no BLOCK; 5 FIX and 3 NOTE, repaired and not reviewed again | true | EVD-003 |
| EVD-007 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Merged tree of pull request 598 at `68fe98fa`, equal to `3bd612fd` on `main` | GitHub Actions `CI` | Required checks `ci-summary` and `style-pr` | 0 | PASS | Run 51263278422, 2026-12-23 | true | none |
| EVD-008 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator request 4218f664bce9dbb4, Claude Code session of 2026-12-23", "scope": ["SPEC-0004", "SPEC-0004-PLAN-0001", "SPEC-0004-TSK-0001"], "reviewed_spec_sha256": "5ebc43ba4b256c5812e63d8247fdf5ef489f8ccaaa52dd319efe321638e86cdd", "reviewed_plan_sha256": "d5e57cf45765c3add0c964d40530c4f356356c2ab72fcf88a99df83cb0c89899", "request_revision": "6dbbb3b9a42cc797bc50f7416573df4719bc0f3c61d6d2ff0c8cea57a76de930", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |

##### Resolution Links

EVD-006 resolves the open EVD-003.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-005, EVD-007 | Operator request `4218f664bce9dbb4`, 2026-12-23 | operator | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-005, EVD-007 | Operator request `4218f664bce9dbb4`, 2026-12-23 | operator | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-006 | Operator request `4218f664bce9dbb4`, 2026-12-23 | operator | platform | none |

##### Remaining Conditions

None for the criteria. The validator does not refuse the former `ID` table, because it
recognizes a table by its first column; review covers it.

Exit decision for this package, under DOCLIFE-R008 and DOCLIFE-R014:

- **Consumers**: only `docs/03.specs/README.md` links the package; its rows leave with it.
- **Durable obligations**: in the owner the Promotion Receipt names.
- **Holds**: none known.
- **Authority**: operator request `4218f664bce9dbb4`, which includes removing the package.
- **Method**: delete the three files in one commit; Git history keeps them.

#### Handoff

##### Promotion Receipt

The registry that WS-ADR-0013 governs holds the `Finding Detail` table on `main` since
`3bd612fd`. The record itself does not name the table.

| Promotion ID | Reflected in |
| --- | --- |
| Audit finding detail table | `Finding Detail` in the audit definition of `docs/99.templates/registry.json`, governed by WS-ADR-0013 |

##### Next Owner

Risk class `high`: Stage 99 forms changed. Rollback is a revert of the merge commit. The
next owner is platform; no residue is open.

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
