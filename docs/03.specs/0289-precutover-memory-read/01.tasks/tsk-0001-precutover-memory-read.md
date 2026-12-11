---
title: "Precutover Memory Read Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0289-TSK-0001"
parent_ids: ["SPEC-0289-PLAN-0001"]
---

# Task: Precutover Memory Read

## 문서 개요

### 목적과 독자

This Task records A04 part 1 for the [Plan](../plan.md) and
[Spec](../spec.md): read-path safety of the shared SQLite stores. The
operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator asked to continue package 6.1.0 with
A04-MEMORY-SESSIONS ("이어서 계속 진행한다."). Work starts at `main@4d81e351`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the two
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's messages are the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the Spec in-scope paths.
- **Forbidden Paths**: the state control, Antigravity transcripts, the
  shared layout, the cluster and other repositories.
- **Approval Required**: none beyond the current request.
- **Static Validation**: focused tests, Ruff, routing and staged QA.
- **Live Validation**: none; no live store is recovered.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commits.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

- `_read_identity` no longer opens a store read-write after
  `SQLITE_READONLY_ROLLBACK`; it refuses with `MEMORY_RECOVERY_REQUIRED` and
  names the command, leaving the store and its journal untouched.
- `verify_store` proves purpose, schema and workspace read-only and never
  migrates. `recover_store` and `workspace_memory.py recover --file
  <store> --purpose <purpose>` roll back an owned store only on an explicit
  call; a capture or analysis store is matched to the memory store's
  workspace ID. `recover` resolves the workspace root like every other
  command, so it works from a worktree or subdirectory.
- Writers keep refusing at a hot journal, as the package requires; they do not
  roll it back themselves. A capture hook stopped that way now reports
  `MEMORY_RECOVERY_REQUIRED` and the command on stderr instead of failing
  silently. A store without a recorded purpose and workspace is unobserved by
  `work_observe` until its writer migrates it.
- `work_observe` verifies the capture and analysis stores read-only against
  the memory store's workspace before any query, and
  `Analysis.candidates(read_only=True)` reads through a `mode=ro` connection
  with no journal-mode pragma.
- Tests: the journal test now proves byte-identical refusal, then recovery;
  new tests cover `verify_store` refusals and a capture store of another
  workspace; observe fixtures gained the memory store identity; a capture
  hot-journal test checks the named failure and unchanged bytes; recovery is
  run from a subdirectory and refuses a wrong purpose and a missing file.
- A separate code-reviewer agent found two blocking issues (recovery
  ignored the workspace root; a stopped capture hook failed silently) and
  one mislabelled error; all three were fixed (EVD-003).

##### Blockers and Decisions

No blocker is open. A04 part 2 owns the state control, Antigravity
transcripts and the envelope mapping.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-002, EVD-003 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to continue A04-MEMORY-SESSIONS of package workspace-governance-precutover 6.1.0","scope":["SPEC-0289","SPEC-0289-PLAN-0001","SPEC-0289-TSK-0001"],"reviewed_spec_sha256":"b04128c57a224c2bf228061a217d042a316b600beb7241de55ea9db578af9364","reviewed_plan_sha256":"6830a9e09771a0357bafcf52fddba1c814d058d6339b53a3a1f4cdb6778e2dd0","request_revision":"9515e9e64459683591d8619fca8ebdbdec5dbe770a36541d80ca5ce1fb95b8ce","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_workspace_memory tests.test_work_observe tests.test_session_analysis tests.test_session_capture`; `ruff check scripts tests` | 0 | PASS | 171 tests pass | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Uncommitted diff of the three scripts and their tests | separate read-only code-reviewer agent | one review round, then the fixes and the EVD-002 command | 0 | PASS | Two blocking findings and one mislabelled error fixed; residuals kept: rollback before identity inside `recover`, the verify-then-read gap, legacy stores unobserved until migrated; the reviewer's own proof scripts were refused by the guard, so its findings come from reading | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-11 in this session accepting the SPEC-0289 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-11 in this session accepting the SPEC-0289 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- A04 part 2 adds the state control and Antigravity transcripts.

#### Handoff

##### Promotion Receipt

None; no durable contract was introduced.

##### Next Owner

The next input is A04 part 2.

## 적용과 확인

### 적용 방법

Run `recover` only after reading the refusal, with no writer running.

### 확인 기준

Evidence is repository-static; no live store was recovered.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0289 Plan](../plan.md) |
| verifies | [SPEC-0289](../spec.md) |

### 외부 근거

The Spec lists the sources.
