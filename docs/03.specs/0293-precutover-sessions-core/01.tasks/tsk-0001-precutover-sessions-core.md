---
title: "Precutover Sessions Core Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0293-TSK-0001"
parent_ids: ["SPEC-0293-PLAN-0001"]
---

# Task: Precutover Sessions Core

## 문서 개요

### 목적과 독자

This Task records A04A part 3a for the [Plan](../plan.md) and
[Spec](../spec.md): the session capture store on the shared logical core.
The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002, WORK-002 serves AC-0003. This Task owns
the work state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator asked to continue ("이어서 계속 진행한다.") and
chose one core event per transcript line. Work starts at `main@4022d177`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 and WORK-002 execute the [Plan work units](../plan.md#work-units)
for the three [Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's messages are the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the Spec in-scope paths and, for WORK-002 only, the
  main checkout's `.workspace-memory/`.
- **Forbidden Paths**: the analysis and memory stores' schemas, the cluster
  and other repositories.
- **Approval Required**: none beyond the current request.
- **Static Validation**: focused tests, contract suites, Ruff and staged QA.
- **Live Validation**: the live migration report (WORK-002).
- **Secret / Vault Handling**: none; rehearsals hash and count rows and print
  no content.
- **Rollback Plan**: the Plan's rollback.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | completed | none |
| WORK-002 | WORK-002 | platform | completed | none |

- `scripts/session_capture.py` stores revision 3: `sessions`, `events` (one
  row per hook delivery and per transcript line), `capture_cursors`,
  `session_relations` and the K8s `forgotten` table, with a validated
  `field_observations` map per row and K8s-only fields under
  `extensions.k8s`. Session analysis and work observation read the new
  tables. Write admission and binding are unchanged.
- A delegated tooling engineer implemented it to a fixed design; its first
  run stopped on two guard refusals. One was a part 2 defect: the router
  refused every `.workspace/` path, so the write guard refused temporary
  work there. The `workspace-boundary` surface now routes `.workspace/` and
  `_workspace/` paths again; a tracked file there still fails the boundary
  check.
- An independent review (EVD-004) found two blocking regressions, both
  fixed with regressions: expiry deleted cursors, so an expired session that
  resumed was stored again; forget left a forgotten sub-agent's ID in the
  parent's events. It also led to agent-aware event IDs for stops, native
  status tokens (`is_error:true`, `exit:<code>`), a required real receipt
  reference for task bindings, and stricter migration checks.
- The one-time migration script is untracked under the worktree's
  `.workspace/a04a-3a/`; it refuses any path under `.workspace-memory`.
- Residual, recorded rather than changed: cursors outlive the 90-day
  metadata limit by design (CTX-R022 keeps them so expired lines are never
  stored again); a child's lineage note can stay `observed` after its parent
  expires; some reads load a session's whole content; capture hooks report
  `MEMORY_UNAVAILABLE` between the merge and the live migration.

##### Blockers and Decisions

No blocker is open. WORK-002 waits for the merge.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-002, EVD-003, EVD-004 |
| WORK-002 | [AC-0003](../spec.md#criteria) | PASS | EVD-006 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to continue A04A-MEMORY-LAYOUT of package workspace-governance-precutover 6.1.0, with the choice of one core event per transcript line","scope":["SPEC-0293","SPEC-0293-PLAN-0001","SPEC-0293-TSK-0001"],"reviewed_spec_sha256":"93a5bb1db3a18ba4690663e792bee0b0d6f88ee14f07fe55e757a6983bee7a23","reviewed_plan_sha256":"a226e7c131c0f1f9d354983d1d0876751f86fededa629e61b91f0aba6d93e4f4","request_revision":"cc1bc6948ca1a6d2bec975f8d9846ec369e94b5346688a3518a7bc29c48c7a4c","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_session_capture tests.test_session_analysis tests.test_work_observe tests.test_workspace_memory tests.test_validate_affected_surfaces`; `run-contract-tests.py --suite tooling` and `--suite validation-routing`; `ruff check scripts tests` | 0 | PASS | 207 tests in the four store suites and 32 router tests; tooling 240 and validation-routing 182; a structured write under `.workspace/` admitted | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | A consistent SQLite backup-API copy of the live `sessions.sqlite3` in the worktree's ignored `.workspace/a04a-3a/copy2/` | the untracked migration script and this change's code | `migrate_sessions_v3.py` on the copy, then every observation map through `validate_observations` | 0 | PASS | 501 sessions, 308,376 events (1,737 hook rows and 306,639 transcript lines), 265 cursors, 329 relations and 10,364 content parts accounted for; integrity `ok`; 0 invalid maps; 932 failed tool results as `is_error:true`; nothing else claims an outcome, model, task or exit code | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The uncommitted diff, the migration script and the migrated copy | separate code-reviewer agent | two review rounds, the fixes in between and the EVD-002 command | 0 | PASS | Round 1: two blocking regressions and six further findings; round 2: every fix verified against its failure case, no blocking finding. The reviewer had a shell, so this is an ordinary review, not a verified read-only boundary | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria) | WORK-002 | observation | The main checkout's `sessions.sqlite3` after the merge | the untracked migration script, wrapped in a generation rotation with backups | `migrate_sessions_v3.py` on the live store | none | NOT_RUN | Runs once right after the merge, with no writer running | true | none |
| EVD-006 | [AC-0003](../spec.md#criteria) | WORK-002 | observation | The main checkout's `sessions.sqlite3` after the merge | the untracked migration script, wrapped in a generation rotation with backups | `migrate_sessions_v3.py` on the live store | 0 | PASS | Live run at `main@7bed8cc7`, 2026-12-11 13:38:16 to 13:39:45 UTC: states 1 maintenance, 1 fenced, 2 fenced, 2 verify_only, 2 active; generation-1 backups of the three stores under exclusive locks; a candidate copy migrated and installed by atomic replace; 501 sessions, 308,379 events (1,740 hook rows and 306,639 lines), 265 cursors, 329 relations and 10,364 content parts accounted for; integrity `ok`, 0 invalid observation maps; all three stores verified at generation 2; verify_only and old-generation writes refused. The migrated file measured 1,278 MB, above the 256 MiB store cap, so capture writes were refused (`database or disk is full`) until the 2 GiB cap in this change; the rehearsal had checked counts and maps but not size or a write | true | EVD-005 |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-004 | User message of 2026-12-11 in this session accepting the SPEC-0293 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002 | User message of 2026-12-11 in this session accepting the SPEC-0293 criteria on their recorded evidence | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-006 | User message of 2026-12-11 in this session accepting the SPEC-0293 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- The capture store is about eight times larger than at revision 2, mostly
  per-row observation maps (about 1.9 KB each); the operator chose to raise
  the cap to 2 GiB now. Storing repeated observation maps once is a
  follow-up.
- Kept recovery material: `.workspace-memory/backups/generation-1/` (the
  three generation-1 stores), owner platform, deleted after the operator
  accepts AC-0003 and no later than P17; the operator accepted AC-0003 on
  2026-12-11, so it may now be deleted. The worktree `.worktrees/a04a-core`
  with its ignored rehearsal copies was removed by the operator.
- A04A parts 3b (analysis store) and 3c (memory store).

#### Handoff

##### Promotion Receipt

PRM-001: CTX-R022 in the [Context and Memory Policy](../../../../.agents/governance/context-and-memory.md)
describes the core store.

##### Next Owner

The next input is A04A part 3b (the analysis store).

## 적용과 확인

### 적용 방법

Migrate the live store once after the merge and record the report here.

### 확인 기준

Evidence is repository-static plus the rehearsal until the live run.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0293 Plan](../plan.md) |
| verifies | [SPEC-0293](../spec.md) |

### 외부 근거

The Spec lists the sources.
