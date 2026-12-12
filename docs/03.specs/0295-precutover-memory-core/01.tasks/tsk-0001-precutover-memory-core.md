---
title: "Precutover Memory Core Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0295-TSK-0001"
parent_ids: ["SPEC-0295-PLAN-0001"]
---

# Task: Precutover Memory Core

## 문서 개요

### 목적과 독자

This Task records A04A part 3c for the [Plan](../plan.md) and
[Spec](../spec.md): the workspace memory store on the shared logical core.
The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001, WORK-002 serves AC-0002. This Task owns the work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-12 the operator asked to continue ("이어서 계속 진행한다.")
after SPEC-0294. Work starts at `main@29aac7cb`.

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
- **Forbidden Paths**: the cluster and other repositories.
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
| WORK-002 | WORK-002 | platform | in-progress | Live store migrated; awaits the operator's decision on AC-0002; next owner user |

- `scripts/workspace_memory.py` stores revision 3: `memory_records`
  (eligibility as `lifecycle`), `memory_revisions` (a canonical envelope of
  body, owner and source refs, with the idempotency key that wrote it),
  `memory_conflicts`, `memory_sources` (one row per source path and digest
  of each revision, written in the same transaction and removed by `erase`)
  and the read-only view `memory_usage`, which equals `usage`; `idempotency`,
  `review` and `erasure` stay K8s tables. The envelope's bytes equal the
  revision-2 payload, so tier accounting is unchanged.
- A delegated tooling engineer implemented it to a fixed design. An
  independent review (EVD-004) found no blocking defect; three findings were
  fixed: the migration checks sources against the legacy refs, conflict
  bytes count the envelope's UTF-8 length so a missing extension can never
  count as zero, and the migration was rehearsed on a synthetic store with a
  conflict, a review and two idempotency keys for one revision.
- Recorded, not changed: a revision-2 `memory.backup.sqlite3` or pre-restore
  file would block a later erase until replaced; the live store has none,
  and the cutover checks for one. Read-back fidelity was checked on SQLite
  3.45.1 only.
- The one-time migration script is untracked under the worktree's
  `.workspace/a04a-3c/`; it refuses any path under `.workspace-memory`.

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
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-12 in this conversation to continue A04A-MEMORY-LAYOUT of package workspace-governance-precutover 6.1.0 with part 3c","scope":["SPEC-0295","SPEC-0295-PLAN-0001","SPEC-0295-TSK-0001"],"reviewed_spec_sha256":"a17c39438b10f0b5a71dd28bc192b1c0110affcf8ad75ca1784c7ad38d8577c6","reviewed_plan_sha256":"ad9816f4c942a948e7132101e72a4783634cd9a3bfd2556c01551277cb7216ee","request_revision":"dbf12f0ea9c6bccad2aca9b6326592d479e63a37ffc311a4ab48cb3457072d55","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_workspace_memory tests.test_session_analysis tests.test_work_observe tests.test_session_capture`; `run-contract-tests.py --suite tooling`; `ruff check scripts tests` | 0 | PASS | 222 store tests (66 memory); tooling 240 | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | A consistent SQLite backup-API copy of the live `memory.sqlite3` in the worktree's ignored `.workspace/a04a-3c/copy2/`, and a synthetic revision-2 store with a conflict, a review and two idempotency keys | the untracked migration and rehearsal scripts and this change's code | `migrate_memory_v3.py` on both | 0 | PASS | Real copy: 1 memory, 1 revision and 1 source carried over, long-term usage 472 bytes unchanged, 53,248 to 61,440 bytes and a write probe under the limit; synthetic: conflict, review, sources and the smaller of two idempotency keys mapped, read parity, a real write, erase, backup and restore | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The uncommitted diff, the migration script and the migrated copy | separate code-reviewer agent | one review round, the fixes and the EVD-002 command | 0 | PASS | No blocking finding; three findings fixed and two recorded. The reviewer had a shell, so this is an ordinary review, not a verified read-only boundary | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-002 | observation | The main checkout's `memory.sqlite3` after the merge | the untracked migration script, wrapped in a generation rotation with backups | `migrate_memory_v3.py` on the live store | none | NOT_RUN | Runs once right after the merge, with no writer running | true | none |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-002 | observation | The main checkout's `memory.sqlite3` after the merge | the untracked migration script, wrapped in a generation rotation with backups | `migrate_memory_v3.py` on the live store | 0 | PASS | Live run at `main@db6329b9`, 2026-12-11 15:24:13 to 15:24:22 UTC, after confirming no revision-2 backup or pre-restore file existed: states 3 maintenance, 3 fenced, 4 fenced, 4 verify_only, 4 active; generation-3 backups of the three stores under exclusive locks; a candidate copy migrated and installed by atomic replace; 1 memory, 1 revision and 1 source accounted for; long-term usage 472 bytes unchanged; 53,248 to 61,440 bytes; all three stores verified at generation 4; verify_only and old-generation writes refused. Afterwards, through the merged code: an empty memory write transaction committed, a fresh memory backup was written, `get` returned the memory (its source `scripts/README.md` reads `changed`, as before the migration, so the default query lists none), an analysis lease was acquired and released and a capture hook wrote | true | EVD-005 |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-004 | User message of 2026-12-12 in this session approving the SPEC-0295 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-006 | User message of 2026-12-12 in this session approving the SPEC-0295 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- Kept recovery material: `.workspace-memory/backups/generation-3/` (the
  three generation-3 stores), owner platform, deleted after the operator
  accepts AC-0002 and no later than P17.

#### Handoff

##### Promotion Receipt

PRM-001: CTX-R009 in the [Context and Memory Policy](../../../../.agents/governance/context-and-memory.md)
describes the core memory store.

##### Next Owner

After WORK-002, A04A-MEMORY-LAYOUT is complete and the next input is
A05-PARALLEL-ROLES.

## 적용과 확인

### 적용 방법

Migrate the live store once after the merge and record the report here.

### 확인 기준

Evidence is repository-static plus the rehearsals until the live run.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0295 Plan](../plan.md) |
| verifies | [SPEC-0295](../spec.md) |

### 외부 근거

The Spec lists the sources.
