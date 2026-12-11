---
title: "Precutover Memory Layout Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0291-TSK-0001"
parent_ids: ["SPEC-0291-PLAN-0001"]
---

# Task: Precutover Memory Layout

## 문서 개요

### 목적과 독자

This Task records A04A part 1 for the [Plan](../plan.md) and
[Spec](../spec.md): the workspace identity, the store generation, the layout
files and the live migration. The operator reads it before deciding the
criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002, WORK-002 serves AC-0003. This Task owns
the work state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator asked to continue from the interrupted point
("중단된 지점에서부터 이어서 계속 진행한다."), which after A04 is the
package input A04A-MEMORY-LAYOUT. Work starts at `main@9d1694d7`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 and WORK-002 execute the [Plan work units](../plan.md#work-units)
for the three [Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Spec in-scope paths and, for WORK-002 only, the
  main checkout's `.workspace-memory/`.
- **Forbidden Paths**: `_workspace/`, the request brief store, the cluster
  and other repositories.
- **Approval Required**: none beyond the current request.
- **Static Validation**: focused tests, Ruff, the governance check and
  staged QA.
- **Live Validation**: the live migration report (WORK-002).
- **Secret / Vault Handling**: none; the migration hashes rows and prints no
  row content.
- **Rollback Plan**: the Plan's rollback.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | completed | none |
| WORK-002 | WORK-002 | platform | completed | none |

- `scripts/workspace_memory.py` adds `identity.json` (`load_identity`,
  `write_identity`, `require_write`, `move_state`) and a `generation` key in
  every store's meta; `bind_store`, `verify_store`, `recover_store`, backup
  and restore check it. Store, capture and analysis writes, and `erase`,
  call `require_write` after `begin immediate` and again before commit, so
  the A04 `admit` now governs every write. `init` writes an active
  generation-1 identity. New commands `identity` and `state --to`.
- The pre-purpose binding branch of `bind_store` is deleted with its three
  tests: all three live stores already record their purpose, and the
  scripts rules keep no compatibility branch for an older format.
- The forecast store moves to `runtime/forecast.sqlite3` and the capture
  spool to `spool/capture/`; a refused capture hook names its D16 code
  (`WRITE_FENCED`, `STALE_GENERATION`, `MIGRATION_REQUIRED`) and still exits
  non-zero so the adapter spools it. `work_observe` readers prove workspace
  and generation from `identity.json`.
- `.agents/config/shared-memory-contract.json` is the package blueprint
  2.0.0 rendered in English with status `adopted`; its capture metadata,
  provider identity and legacy sections, which name other workspaces'
  programs, are listed as deferred to part 3; `.agents/config/workspace-runtime-profile.json` maps it
  to this workspace and lists what is pending (store `contract_version`,
  `backups/` for the memory backup, the request brief location, spool record
  binding, the logical core). A regression ties both files to the code.
- The live migration is a one-time script in the session scratchpad, not
  tracked. On a consistent copy of the live store it moved generation 0 to 1
  through maintenance, fenced, verify_only and active, kept every non-meta
  table equal by row count and digest, refused a verify_only write and an
  old-generation write, and moved the forecast store (EVD-003). On that copy
  an active capture hook recorded a row and a maintenance hook was refused.
- `forecast.prerelease.sqlite3` in the live store has no consumer in the
  code; it is left in place and reported, not moved or deleted.
- A separate code-reviewer agent (EVD-004) found three blocking defects in
  the migration script: old-code writers were not excluded, the forecast
  move had no checks, and a stop between stores could not be resumed. The
  script now holds an exclusive lock on all three stores from the before
  snapshot to the commit, checks the forecast store's journal and integrity
  before moving it, and takes `--resume` for a run stopped after its
  backups. Rehearsing it found two further defects, both fixed: SQLite's
  backup API never finishes on a source connection holding a write
  transaction, and copying the locked file with ordinary file calls dropped
  the process's POSIX locks, which let ten concurrent writes in (caught by
  the after-check). The backup now reads the pages through the locked
  connection (`serialize`).
- From the same review: capture and analysis no longer create a missing
  store outside `active`; restore refuses another workspace's backup before
  creating anything; `write_identity` syncs its directory; `load_identity`
  opens without following links, reads at most 4 KiB, survives deep nesting
  and requires a zoned `started_at`. Recorded, not fixed here: forecast
  writes have no admission (that store carries no identity meta),
  `state --to` does not authenticate the operator or wait for an admitted
  writer, and a crash inside `init` needs manual cleanup.

##### Blockers and Decisions

No blocker is open. WORK-002 waits for the merge.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-002, EVD-003, EVD-004 |
| WORK-002 | [AC-0003](../spec.md#criteria) | PASS | EVD-007 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to continue from the interrupted point, which is A04A-MEMORY-LAYOUT of package workspace-governance-precutover 6.1.0","scope":["SPEC-0291","SPEC-0291-PLAN-0001","SPEC-0291-TSK-0001"],"reviewed_spec_sha256":"43210e8245a8e074dae1406dfa3317f454604978d3269d1603bfbcb8f2de6d12","reviewed_plan_sha256":"fc4822b3d584d70a78f13753689db6afb7dfd30ff82ca5feac2ea5ac003512c4","request_revision":"9ca93d20d180cd193fad467a08bcd074a80fba16d8eba6eae177a4d4f2963b9b","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_session_capture tests.test_session_analysis tests.test_work_observe tests.test_work_forecast tests.test_workspace_memory`; `ruff check scripts tests`; `validate-agent-governance.py --root .` | 0 | PASS | 205 tests pass; the new layout regressions reference symbols absent from `main`, so they fail there | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | A consistent SQLite backup-API copy of the live store in a disposable repository in the session scratchpad | the untracked migration script and the worktree code | `migrate_layout.py --apply` on the copy, then `identity`, `state --to`, `usage`, `session_analysis.py status`, `work_forecast.py list` and two capture hooks | 0 | PASS | States 0 maintenance, 0 fenced, 1 fenced, 1 verify_only, 1 active; memory 1 memory row, sessions 306,639 records, 1,705 events, 494 sessions, analysis 26 candidates and 37 runs, every non-meta table equal by count and digest; verify_only and old-generation writes refused; forecast moved to `runtime/`; an active hook recorded `SessionStart` and a maintenance hook exited 1 | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | Staged diff of this change and the untracked migration script | separate read-only code-reviewer agent | one review round, the fixes, then five more rehearsals on fresh consistent copies | 0 | PASS | Three blocking migration defects fixed and rehearsed: with a writer retrying every 0.5 s, 16 straight attempts were refused while the locks were held, the backup equalled the before snapshot with integrity `ok`, and every non-meta table was unchanged; a store changed after its backup and an unusable backup stop `--resume`, and a stop after the first store resumes to generation 1 on all three. The reviewer could not verify a source-write denial for itself, so this is an ordinary review, not a verified read-only boundary | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria) | WORK-002 | observation | The main checkout's `.workspace-memory/` after the merge | the untracked migration script and the merged code | `migrate_layout.py --apply` | none | NOT_RUN | Runs once right after the merge, with no writer running | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria) | WORK-001 | review | Pushed commit `e15cab60` of PR #504 | automated security review, then the pinned `hyhome-validation` venv | the two fixes, the EVD-002 command and `run-contract-tests.py --suite agent-governance` | 0 | PASS | A zero-length store file was initialized without admission and a linked `spool/` parent was followed by the drain; both are fixed with regressions (207 tests). Hosted `style-pr` found the governance test fixture missing the two new config files; the fixture now carries them | true | none |
| EVD-007 | [AC-0003](../spec.md#criteria) | WORK-002 | observation | The main checkout's `.workspace-memory/` after the merge | the untracked migration script and the merged code | `migrate_layout.py --apply` | 0 | PASS | Live run at `main@f737c07e`, 2026-12-11 09:37:04 to 09:37:21 UTC, after a dry run. States 0 maintenance, 0 fenced, 1 fenced, 1 verify_only, 1 active; backups under `backups/generation-0/` equal to the locked before snapshot; memory 1 memory and 1 revision rows, sessions 306,639 records, 1,709 events, 495 sessions and 10,364 content rows, analysis 26 candidates and 37 runs, every non-meta table equal by count and digest, and only `meta` gained `generation` 1; verify_only and old-generation writes refused; the forecast store moved to `runtime/`. Afterwards `workspace_memory.py identity` and `usage`, `session_analysis.py status`, `work_forecast.py list` (21 records) and one capture hook worked, the hook recording one row | true | EVD-005 |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-11 in this session accepting the SPEC-0291 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002 | User message of 2026-12-11 in this session accepting the SPEC-0291 criteria on their recorded evidence | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-007 | User message of 2026-12-11 in this session accepting the SPEC-0291 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- A04A parts 2 and 3.
- Kept recovery material: `.workspace-memory/backups/generation-0/` (the
  three generation-0 stores). Owner platform; it is the rollback before
  cleanup. The operator accepted AC-0003 on 2026-12-11, so it may now be
  deleted; the agent cannot delete it here, and it goes no later than P17.
- Residue: one synthetic `Stop` row for session `migration-check` in the
  live capture store, written by the post-migration hook check. Removing it
  takes `forget` with the operator's approval; otherwise its metadata leaves
  with the 90-day limit.
- `.workspace-memory/forecast.sqlite3` moved; `forecast.prerelease.sqlite3`
  has no consumer and stays for the operator to keep or delete.

#### Handoff

##### Promotion Receipt

PRM-001: CTX-R009 in the [Context and Memory Policy](../../../../.agents/governance/context-and-memory.md) carries the identity, generation and admission rules and names the two config files.

##### Next Owner

The next input is A04A part 2 (`_workspace` to `.workspace`).

## 적용과 확인

### 적용 방법

Run the migration once after the merge and record its report here.

### 확인 기준

Evidence is repository-static plus the rehearsal until the live run.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0291 Plan](../plan.md) |
| verifies | [SPEC-0291](../spec.md) |

### 외부 근거

The Spec lists the sources.
