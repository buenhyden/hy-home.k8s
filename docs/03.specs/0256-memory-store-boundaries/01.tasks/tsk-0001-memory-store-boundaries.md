---
title: "Memory Store Boundaries Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0256-TSK-0001"
parent_ids: ["SPEC-0256-PLAN-0001"]
---

# Task: Memory Store Boundaries

## 문서 개요

### 목적과 독자

This Task records the C04-MEMORY-SESSIONS work and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0004. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator entered prompt `prompts/k8s/C04-MEMORY-SESSIONS.md`
of package `workspace_governance_precutover_3_2_0_20261201`, authorizing
bounded work, verification and commit, push, pull request and merge. Work
starts at `main@2961d606` on branch `claude/c04-memory-sessions`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the four
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: the operator's runtime stores under `.workspace-memory`,
  provider configuration and other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery; a real restore needs the operator's approval reference.
- **Static Validation**: the memory, capture and analysis suites, the tooling
  suite, Ruff, affected surfaces, governance and staged QA.
- **Live Validation**: none; no test opens a runtime store.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit; the earlier code reads the added meta
  rows without using them.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The parent wrote the shared binding in `scripts/workspace_memory.py`: a
read-only read of tables and meta, a hot-journal rollback that is followed
by a second read-only read, a once-only purpose record for the pre-purpose
layout, empty-file initialization under a write lock, and `restore`. It
also updated `scripts/README.md` and CTX-R009, CTX-R022 and CTX-R023. Two
native children of this session then changed disjoint modules in parallel:

- Child A (`a663b3aa2ac2f815d`) bound `sessions.sqlite3` before any write,
  created it only when absent, and applied the 30-day and 90-day limits in
  `contents`, `status` and `sessions` at the time of the call.
- Child B (`ad710f96acd5769fa`) bound `analysis.sqlite3` to the memory
  workspace, added one candidate expiry rule for listing, review, promotion
  and the sweep, rechecked it inside the promotion transaction, cancelled an
  expired pending intent and ended the pending exemption.
- Both reported that a killed creation leaves an empty file; the parent moved
  creation into the shared binding, which initializes an empty file under a
  write lock, and passed the analysis run's clock to the capture status read.

K32-08 needed no change: C02A had already corrected the adapters and the
README, and a search finds no remaining denial of the selected content.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The existing `meta` table carries `store_purpose`; no application ID
  pragma is added and no store is renamed, merged or moved.
- Error codes stay `MEMORY_UNAVAILABLE` and `ANALYSIS_UNAVAILABLE` with a
  purpose, workspace, schema or identity detail, so callers keep their
  handling.
- No Wiki store, mount, environment override or exporter is added; the K8s
  Wiki stays not selected.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | PASS | Regressions (EVD-002, EVD-003), suites (EVD-004), native observation (EVD-005) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation entering prompts/k8s/C04-MEMORY-SESSIONS.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0256","SPEC-0256-PLAN-0001","SPEC-0256-TSK-0001"],"reviewed_spec_sha256":"53a74545ca105a6dc50c6f928d841873f7f2a9db5f753f8b09c0a48a5e36231e","reviewed_plan_sha256":"62d799313064227074370489c05f01ec8f9d417d6421cf61ac2da109949a0640","request_revision":"e238cd2f8b412394b330cf9720b8bbaaa01a12c1d24878b17cb99d43ff176a2f","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | automated | New regressions against the code at `main` | Pinned validation venv, `unittest` | `python -m unittest tests.test_workspace_memory tests.test_session_capture tests.test_session_analysis` | 1 | FAIL | Memory: foreign and wrong-purpose files, the pre-purpose layout and both restore cases failed; capture: the foreign WAL file, wrong purpose, pre-purpose layout, private creation and the expiry boundaries failed; analysis: the 2025 window promoted in 2026, both limit boundaries, expiry before promotion, pending retries, binding and creation failed; both empty-file cases failed | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | automated | Working tree after the change | Pinned validation venv, `unittest` | `python -m unittest tests.test_workspace_memory tests.test_session_capture tests.test_session_analysis` | 0 | PASS | 135 tests pass on synthetic stores: refused files keep their bytes and tables, expired items are absent and refused without a sweep, valid review and idempotent promotion succeed, a killed writer's journal and a killed creation's empty file recover | true | EVD-002 |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | automated | Working tree | Pinned validation venv; Ruff | `run-contract-tests.py --suite tooling`; `validate-affected-surfaces.py`; `validate-agent-governance.py`; `ruff check` and `ruff format --check`; `git grep` for capture-denial wording | 0 | PASS | 194 tooling tests; 850 paths with none uncovered; governance passes; no lint or format finding; no remaining text denies the selected-content capture | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Claude Code session `7ee93fb0-68d8-4fad-ac9b-8c7ce7fcb9cc` on 2026-12-01; the provider's subagent transcripts and metadata | Claude Code native Agent delegation | Two units delegated in one message; first and last record times read from the provider's `subagents/agent-<id>.jsonl` | 0 | PASS | Child `a663b3aa2ac2f815d` 14:26:36.349Z to 14:30:22.559Z and child `ad710f96acd5769fa` 14:26:36.557Z to 14:30:15.092Z, both with session `7ee93fb0`, overlapped 218.535 s; each changed only its own module and tests, and the parent integrated them | false | none |
| EVD-006 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | observation | Pull request #406, head `8bf65ad1` | GitHub Actions CI run 46670340462; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label, greeting and GitGuardian passed | true | none |

##### Resolution Links

EVD-003 closes EVD-002.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-003, EVD-006 | User answer of 2026-12-01 in this session accepting the SPEC-0256 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-006 | User answer of 2026-12-01 in this session accepting the SPEC-0256 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003, EVD-006 | User answer of 2026-12-01 in this session accepting the SPEC-0256 criteria | user | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-006 | User answer of 2026-12-01 in this session accepting the SPEC-0256 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- This change is pull request buenhyden/hy-home.k8s#406, merged as
  `ae80297b`.
- The user accepted AC-0001 to AC-0004 on 2026-12-01, and the Task is
  completed.
- The operator's runtime stores gain their purpose record on their next open;
  that is unobserved until a session or the analysis timer opens them.
- No real restore has run; it needs the operator's approval reference.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract beyond CTX-R009, CTX-R022 and
CTX-R023, which this change updates.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria. The next input is `prompts/k8s/C05-DOCUMENT-OWNERSHIP.md`.

## 적용과 확인

### 적용 방법

Sessions, hooks and the analysis timer use the stores through the scripts.

### 확인 기준

EVD-005 is a native runtime observation of this Claude session; the rest is
repository-static on synthetic stores.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0256 Plan](../plan.md) |
| verifies | [SPEC-0256](../spec.md) |

### 외부 근거

The Spec lists the sources.
