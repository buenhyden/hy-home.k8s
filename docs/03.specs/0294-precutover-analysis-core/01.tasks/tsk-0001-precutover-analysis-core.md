---
title: "Precutover Analysis Core Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0294-TSK-0001"
parent_ids: ["SPEC-0294-PLAN-0001"]
---

# Task: Precutover Analysis Core

## 문서 개요

### 목적과 독자

This Task records A04A part 3b for the [Plan](../plan.md) and
[Spec](../spec.md): the session analysis store on the shared logical core.
The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001, WORK-002 serves AC-0002. This Task owns the work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator asked to continue ("이어서 계속 진행한다.")
after SPEC-0293. Work starts at `main@8c068761`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 and WORK-002 execute the [Plan work units](../plan.md#work-units)
for the two [Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's messages are the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the Spec in-scope paths and, for WORK-002 only, the
  main checkout's `.workspace-memory/`.
- **Forbidden Paths**: the memory store's schema, the cluster and other
  repositories.
- **Approval Required**: none beyond the current request.
- **Static Validation**: focused tests, the tooling suite, Ruff and staged
  QA.
- **Live Validation**: the live migration report (WORK-002).
- **Secret / Vault Handling**: none.
- **Rollback Plan**: the Plan's rollback.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | completed | none |
| WORK-002 | WORK-002 | platform | completed | none |

- `scripts/session_analysis.py` stores revision 2: `analysis_runs`,
  `analysis_cursors`, `candidates`, `candidate_reviews` and
  `promotion_outbox`, with `recheck`, `lease` and other K8s-only fields
  under `extensions.k8s`; candidate uniqueness is an expression index on the
  extension's window, pattern and subject. Work observation keeps reading
  candidates through the unchanged API.
- A candidate expires at the earliest of 90 days after creation, 90 days
  after its source day and 30 days after its decision; a re-analysis keeps
  its creation time. A changed decision, or a review of changed content,
  writes a new review row at a new revision. The promotion outbox records
  the generation, the reviewed revision and its attempts, and a pending
  entry extends no deadline.
- A delegated tooling engineer implemented it to a fixed design. An
  independent review (EVD-004) found no blocking defect; four findings were
  fixed: a migrated run takes a watermark only from its own day, a migrated
  candidate is never created after its decision, a migrated cursor's
  generation is marked as never recorded, and a re-review of changed content
  keeps the earlier review row.
- Recorded exceptions, unchanged from revision 1: a promoted candidate does
  not expire, and a decided candidate swept by expiry can return as a new
  proposal when its day is re-analyzed. Two legacy candidates were decided
  without a review receipt; the migration invents no review row for them.
- The one-time migration script is untracked under the worktree's
  `.workspace/a04a-3b/`; it refuses any path under `.workspace-memory` and
  reports size and a write probe.

##### Blockers and Decisions

No blocker is open. WORK-002 waits for the merge.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002, EVD-003, EVD-004 |
| WORK-002 | [AC-0002](../spec.md#criteria) | PASS | EVD-006 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to continue A04A-MEMORY-LAYOUT of package workspace-governance-precutover 6.1.0 with part 3b","scope":["SPEC-0294","SPEC-0294-PLAN-0001","SPEC-0294-TSK-0001"],"reviewed_spec_sha256":"9cf5b43ada25eee622ed475167bc2bb810652f55a7ea395f7ea5f5bc988a6914","reviewed_plan_sha256":"7380ce6e32a2f88c70b035e1b19e8fd6f25bdf3920eb906c683c225fc48a3024","request_revision":"ab211f1c8702825510b09a6cf2618eefda832999c3f5404495eb9dbb60a2b79b","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_session_analysis tests.test_work_observe tests.test_session_capture tests.test_workspace_memory`; `run-contract-tests.py --suite tooling`; `ruff check scripts tests` | 0 | PASS | 215 store tests (62 analysis); tooling 240 | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | A consistent SQLite backup-API copy of the live `analysis.sqlite3` in the worktree's ignored `.workspace/a04a-3b/copy2/` | the untracked migration script and this change's code | `migrate_analysis_v2.py` on the copy | 0 | PASS | 37 runs, 23 analyzed days, 26 candidates, 7 rechecks and 1 lease carried over; no deadline shorter or longer than its rule allows; no candidate created after its decision; 9 runs with a watermark marked not recorded; size 102,400 to 118,784 bytes and a write probe under the cap succeeded; integrity `ok` | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The uncommitted diff, the migration script and the migrated copy | separate code-reviewer agent | one review round, the fixes and the EVD-002 command | 0 | PASS | No blocking finding; four findings fixed and two recorded as exceptions. The reviewer had a shell, so this is an ordinary review, not a verified read-only boundary | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-002 | observation | The main checkout's `analysis.sqlite3` after the merge | the untracked migration script, wrapped in a generation rotation with backups | `migrate_analysis_v2.py` on the live store | none | NOT_RUN | Runs once right after the merge, with no writer running | true | none |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-002 | observation | The main checkout's `analysis.sqlite3` after the merge | the untracked migration script, wrapped in a generation rotation with backups | `migrate_analysis_v2.py` on the live store | 0 | PASS | Live run at `main@a8a2cf47`, 2026-12-11 14:39:42 to 14:39:50 UTC: states 2 maintenance, 2 fenced, 3 fenced, 3 verify_only, 3 active; generation-2 backups of the three stores under exclusive locks; a candidate copy migrated and installed by atomic replace; 37 runs, 23 analyzed days, 26 candidates, 7 rechecks and 1 lease accounted for; no deadline moved; 102,400 to 118,784 bytes; all three stores verified at generation 3; verify_only and old-generation writes refused. Afterwards an analysis lease was acquired and released, 26 candidates read, a capture hook wrote and `session_analysis.py status` answered through the merged code | true | EVD-005 |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-004 | User answer of 2026-12-11 in this session accepting both SPEC-0294 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-006 | User answer of 2026-12-11 in this session accepting both SPEC-0294 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- Kept recovery material: `.workspace-memory/backups/generation-2/` (the
  three generation-2 stores), owner platform. The operator accepted AC-0002
  on 2026-12-11, so it may now be deleted, no later than P17.
- A04A part 3c (the memory store).

#### Handoff

##### Promotion Receipt

PRM-001: CTX-R023 in the [Context and Memory Policy](../../../../.agents/governance/context-and-memory.md)
describes the core analysis store.

##### Next Owner

The next input is A04A part 3c (the memory store).

## 적용과 확인

### 적용 방법

Migrate the live store once after the merge and record the report here.

### 확인 기준

Evidence is repository-static plus the rehearsal until the live run.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0294 Plan](../plan.md) |
| verifies | [SPEC-0294](../spec.md) |

### 외부 근거

The Spec lists the sources.
