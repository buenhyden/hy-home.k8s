---
title: "Shorten Rule Levels"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-23"
artifact_id: "SPEC-0003-TSK-0001"
parent_ids: ["SPEC-0003-PLAN-0001"]
---

# Task: Shorten Rule Levels

## 문서 개요

### 목적과 독자

This record tells the operator and the next owner what was changed, under which
authority, and what was observed.

### 책임과 적용 범위

It owns the execution and evidence of WORK-001 of the [Plan](../plan.md).

## 내용 계약

### 입력과 전제

The operator asked on 2026-12-23 to shorten the level tables within the common policy
and to align the decision summaries.

### 본문과 규칙

#### Scope

##### Objective and Parent

Carry out WORK-001 of the [Plan](../plan.md) for criteria AC-0001 to AC-0004 of
the [Spec](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: the write scope of WORK-001 in the Plan
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `gitops/`, `infrastructure/`, settings, hooks and workflows
- **Approval Required**: operator request `a0d4c71a95478538` of 2026-12-23 covers both changes and local commits, and accepts the revision of decision summaries that AUTHOR-R013 requires. It covers no push, pull request or merge. The hashes in EVD-001 bind the Spec and Plan bytes that the work used; the operator did not review those bytes separately.
- **Static Validation**: rule table, history, document and form suites and the commit hook
- **Live Validation**: DEFER; no live target is involved
- **Secret / Vault Handling**: no secret value is read
- **Rollback Plan**: revert the merge commit through a new pull request
- **Evidence Location**: this Task

#### Execution Log

##### Work Performed

The validator opens a range before its other checks. The tables of 17 policies went from
366 rows to 39. Two templates, the Stage 99 README and four registry column meanings
describe the range.

Three isolated read-only sessions compared all 42 decisions with their records. Summaries
that departed were corrected in 9 workspace and 11 product decisions. Option text that
stood before SPEC-0002 was left alone, for example the cells of PROD-ADR-0014 and
PROD-ADR-0023, `No extra component` in PROD-ADR-0006 and the tables of WS-ADR-0017 and
WS-ADR-0018.

##### Blockers and Decisions

A table of exceptions only was rejected, because the common Policy form asks for the
level of each rule. The registry `schema_version` stays: only the meaning text of a column
changes, which is NO_CHANGE under WS-ADR-0015. The two workspace policy forms move from
contract 2.0.0 to 2.1.0, a MINOR step, because a level row accepts one more form. The
version of `COMMON-DOC-FORM-1` stays: it names the shared source, and the level table is
a local table outside it.

On 2026-12-23 the operator accepted all four criteria and asked for the Task to be
closed and the package removed (request `7e0a0df6fa5a3ddc`). The operator had been told that the
repairs in `720d815f` were not reviewed again. No blocker is open.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | PASS | EVD-002, EVD-003, EVD-004, EVD-007, EVD-008, EVD-009 and EVD-010 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator request a0d4c71a95478538, Claude Code session of 2026-12-23", "scope": ["SPEC-0003", "SPEC-0003-PLAN-0001", "SPEC-0003-TSK-0001"], "reviewed_spec_sha256": "c06c34b10cac75ee9e4e918ef1de67bf44778106014e6d57ac5ea060f6bb77fc", "reviewed_plan_sha256": "cc20c89306b2913d00334a2c8bb4e6ace4525edbf51c497de70497411d2afa03", "request_revision": "c972379c19ebd28db361aa0e40e0bbdef803debe44d89a76ef23ebfa247ec2da", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree before the first commit | Python `unittest`, pinned validation environment | Rule table and history tests, failing before the change and passing after it | 0 | PASS | Local output, 2026-12-23 | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Level tables of 17 policies, compared with `6914d437` | One-use comparison | Every opened row equals the earlier row: 366 rules | 0 | PASS | Local output, 2026-12-23 | true | none |
| EVD-004 | [AC-0003](../spec.md#criteria) | WORK-001 | review | All 42 decisions at `6914d437` | Claude Code, Opus 5.6, three sessions with `Read` only; source write denied | Each summary compared with its whole record | none | PASS | Session output, 2026-12-23; departures corrected on this branch, corrections not reviewed again | true | none |
| EVD-005 | [AC-0004](../spec.md#criteria) | WORK-001 | review | Candidate diff against `main` | none | Independent read-only review | none | NOT_RUN | none | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator requests a0d4c71a95478538 and 05c55638926eb56b, Claude Code session of 2026-12-23", "scope": ["SPEC-0003", "SPEC-0003-PLAN-0001", "SPEC-0003-TSK-0001"], "reviewed_spec_sha256": "4aa4e782ce7e6ca08516f4d0bc126bad2cb210e52d62a1f28b2e9d96fe36cf27", "reviewed_plan_sha256": "9b8e1dfb2489b0e55646925f744ae362dbc505fbd4fe3b4a0e818949fb940764", "request_revision": "c972379c19ebd28db361aa0e40e0bbdef803debe44d89a76ef23ebfa247ec2da", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree after the review | Python `unittest`, pinned validation environment | History tests with a range over the same, a retired and a missing rule | 0 | PASS | Local output, 2026-12-23. Corrects EVD-002: only the rule table tests failed before the change | true | none |
| EVD-008 | [AC-0003](../spec.md#criteria) | WORK-001 | review | The 20 corrected decisions at `3e1d0a86` | Claude Code, Opus 5.6, `Read` only; source write denied | Each corrected text compared with its whole record | none | PASS | Review output, 2026-12-23: 1 FIX, repaired and not reviewed again, and 3 NOTE | true | none |
| EVD-009 | [AC-0004](../spec.md#criteria) | WORK-001 | review | Commit `3e1d0a86` against `main` | Claude Code, Opus 5.6, `Read` only; source write denied, two sessions | Independent read-only review | none | PASS | Review output, 2026-12-23: no BLOCK; 6 FIX and 5 NOTE; the FIX findings were repaired and not reviewed again | true | EVD-005 |
| EVD-010 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Merged tree of pull request 596 at `720d815f`, equal to `9d70962a` on `main` | GitHub Actions `CI` | Required checks `ci-summary` and `style-pr` | 0 | PASS | Run 51231797972, 2026-12-23 | true | none |
| EVD-011 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator request 7e0a0df6fa5a3ddc, Claude Code session of 2026-12-23", "scope": ["SPEC-0003", "SPEC-0003-PLAN-0001", "SPEC-0003-TSK-0001"], "reviewed_spec_sha256": "b074f651246eb23e8dc45fcbf9b6934e2e041806a8b9afbd23da582d099023a1", "reviewed_plan_sha256": "106799d1ecdc38b7b6520517278296f05791b96f51377f0e4a1630e0815bdda9", "request_revision": "c972379c19ebd28db361aa0e40e0bbdef803debe44d89a76ef23ebfa247ec2da", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |

##### Resolution Links

EVD-009 resolves the open EVD-005.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-007, EVD-010 | Operator request `7e0a0df6fa5a3ddc`, 2026-12-23 | operator | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-010 | Operator request `7e0a0df6fa5a3ddc`, 2026-12-23 | operator | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-004, EVD-008 | Operator request `7e0a0df6fa5a3ddc`, 2026-12-23 | operator | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-009 | Operator request `7e0a0df6fa5a3ddc`, 2026-12-23 | operator | platform | none |

##### Remaining Conditions

None for the criteria. No recurring check compares the level of a rule with an earlier
revision; that limit is older than this change, and review covers it.

Exit decision for this package, under DOCLIFE-R008 and DOCLIFE-R014:

- **Consumers**: only `docs/03.specs/README.md` links the package; its rows leave with it.
- **Durable obligations**: in the owner the Promotion Receipt names.
- **Holds**: none known.
- **Authority**: operator request `7e0a0df6fa5a3ddc`, which includes removing the package.
- **Method**: delete the three files in one commit; Git history keeps them.

#### Handoff

##### Promotion Receipt

The durable owner in the Plan holds its text on `main` since `9d70962a`.

| Promotion ID | Reflected in |
| --- | --- |
| Range of rules in the level table | WS-ADR-0013, current-state clarification of 2026-12-23 |

##### Next Owner

Risk class `high`: a policy validator, forms and accepted decision records changed.
Rollback is a revert of the merge commit. The next owner is platform; no residue is open.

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
