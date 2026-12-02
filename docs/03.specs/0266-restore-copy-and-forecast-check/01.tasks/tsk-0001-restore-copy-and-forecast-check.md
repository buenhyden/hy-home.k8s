---
title: "Restore Copy and Forecast Check Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0266-TSK-0001"
parent_ids: ["SPEC-0266-PLAN-0001"]
---

# Task: Restore Copy and Forecast Check

## 문서 개요

### 목적과 독자

This Task records the work and its evidence for the [Plan](../plan.md) and
[Spec](../spec.md). The operator and reviewers use it before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the user accepted the C12 limits and asked to proceed and
handle them. Codex compaction through the changed adapter and the Codex
setup time cannot be handled by a code change and stay accepted limits; the
missing pre-restore copy and the unchecked forecast-store open are handled
here. Work starts at `main@6eb5ce13` on branch `claude/c12-limits`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the two
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The user's message is the scoped request reference, and EVD-001 records the
execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: real store files, other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: regressions, ruff, profiles, links, lifecycle,
  Markdown lint and staged QA.
- **Live Validation**: read-only table reads of the real forecast stores.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The parent added two failing tests, then `_pre_restore_copy` in
`scripts/workspace_memory.py`, which copies the live store through the
SQLite backup API before a restore and binds an existing copy first, and a
read-only table check in `scripts/work_observe.py` whose expected tables
come from the forecast module's schema. `scripts/README.md` describes the
copy.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- One pre-restore file is kept and replaced on each restore, like the single
  backup file.
- The forecast stores gain no purpose record here; the read check proves
  their shape without writing.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | Regressions (EVD-002) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation accepting the C12 limits and asking to proceed and handle them; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0266","SPEC-0266-PLAN-0001","SPEC-0266-TSK-0001"],"reviewed_spec_sha256":"9c0fc84f4110400116f3f93acd47ce480c9e66e6b2ccc326660285c3a5339c47","reviewed_plan_sha256":"12e87939ad2241889af4163698d58a16161a67196c6953206b5296df9876a8bd","request_revision":"e455fd8812f533d63757fe3270eb9b22e7f08e081a2ee0bc94beb47d2f96f896","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | `tests/test_workspace_memory.py`, `tests/test_work_observe.py`; the real forecast stores read read-only | Pinned validation venv, `unittest`; ruff | Before and after the change; read-only table reads of `forecast.sqlite3` and `forecast.prerelease.sqlite3` | 0 | PASS | Before: the restore-copy test errored and the forecast test failed (2 of 63); after: memory, run report, analysis, capture and forecast suites 179 tests OK; ruff clean; both real forecast stores hold exactly the expected tables | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002 | User answer of 2026-12-02 in this session accepting SPEC-0264 AC-0003, SPEC-0265 AC-0001 to AC-0004, SPEC-0266 AC-0001 and AC-0002 and SPEC-0273 AC-0001 to AC-0003 | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002 | User answer of 2026-12-02 in this session accepting SPEC-0264 AC-0003, SPEC-0265 AC-0001 to AC-0004, SPEC-0266 AC-0001 and AC-0002 and SPEC-0273 AC-0001 to AC-0003 | user | platform | none |

##### Remaining Conditions

These remain:

- A restore has not been run against the real store; it needs its own
  approval reference.
- Codex compaction through the changed adapter and the Codex setup time are
  limits the user accepted on 2026-12-02.

#### Handoff

##### Promotion Receipt

`scripts/README.md` describes the pre-restore copy.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed.
The operator decides the criteria. The next input stays
`prompts/k8s/P17-FINAL-CUTOVER.md` once `P17_READY` is true.

## 적용과 확인

### 적용 방법

The store commands apply the checks on every restore and report.

### 확인 기준

All evidence is repository-static; the real stores were read read-only.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0266 Plan](../plan.md) |
| verifies | [SPEC-0266](../spec.md) |

### 외부 근거

The Spec lists the sources.
