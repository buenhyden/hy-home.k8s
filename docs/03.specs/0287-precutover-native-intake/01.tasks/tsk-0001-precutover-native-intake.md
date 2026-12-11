---
title: "Precutover Native Intake Task"
version: "0.2.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0287-TSK-0001"
parent_ids: ["SPEC-0287-PLAN-0001"]
---

# Task: Precutover Native Intake

## 문서 개요

### 목적과 독자

This Task records A03 part 1 of package 6.1.0 for the [Plan](../plan.md) and
[Spec](../spec.md): the same-request handoff, the task question budget and
the lock adapter, with the independent review. The operator reads it before
deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001 to AC-0003. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator asked for the sixteen K8s prompts of package
`workspace-governance-precutover` 6.0.0 to be run in order, and answered
then supplied package 6.1.0, which replaces Gemini with Antigravity; the
reviewed 6.0.0 candidate is reused here and Antigravity follows in part 2.
Work starts at `main@68e40180`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's messages are the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: Antigravity native files and the provider enum (part 2),
  manifests, the cluster, other repositories.
- **Approval Required**: none beyond the current request.
- **Static Validation**: request-brief and write-guard regressions, Ruff,
  routing and staged QA.
- **Live Validation**: none; native observation in a session is separate.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commits.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

- `scripts/request_brief.py handoff --request <id> --to <worktree>` moves a
  current, not yet admitted request from its own root to a `claude/` or
  `codex/` task branch at a worktree root of the same workspace. It binds the
  destination root, branch, HEAD and policy digest with a one-time nonce
  that the next `record` must present, and the re-recorded brief may not
  widen scope, change or keep. `admit` and `record` then accept only that
  root, on every change.
- `question issue|answer|status --request <id>` spends the task's questions
  in a ledger under the receipt store. The ceiling comes from
  `.agents/config/interaction-policy.json` (schema 2.0.0: five items per task,
  items counted one by one, atomic reservation, no plain-text bypass) and
  never rises for a task once used. `reserve` takes all items of one emission
  or none, `emit` marks them shown, `answer` closes one and `release` returns
  only an item never shown; an unconfirmed reservation stays counted. One
  session is one task, child tasks spend their parent's budget through
  write-once parent links, cycles are refused, keys are per task, and an
  unreadable receipt or ledger is refused instead of reset.
- The receipt lock uses `fcntl`, or `msvcrt` with a bounded wait where
  `fcntl` is missing.
- The SDLC policy states the intake order, the budget and the handoff; the
  ownership register adds QUESTION-BUDGET; the `agent-shared` route covers
  `.agents/config/`.
- A separate code-reviewer agent reviewed the 6.1.0 ledger once more (EVD-004).
- A separate code-reviewer agent reviewed the diff twice. The first round
  found ten defects, including a handoff that reopened an admitted request
  and an admission not tied to the handoff root; each was fixed with a
  regression. The second round found that the root binding held only for the
  first change; the check now runs on every admission.

##### Blockers and Decisions

No blocker is open. Decisions and limits:

- Antigravity native files, the third provider in the registry enum and
  schema, the write-guard adapter, native observation and sandbox are part 2
  of A03; `agy` 1.5.27 is installed and native observation needs a session
  the operator starts.
- The question meaning lives in the existing SDLC policy rather than a new
  `request-intake.md`, so no new physical policy file was added.
- Residual limits: the ledger is cooperative, so `release` and `answer` are
  attested by the agent and a plain-text question cannot be intercepted; an
  exhausted question blocks its dependent changes by policy, not in the write
  guard; an answer's source and the nonce are seen
  by the agent; the task prefix marks an agent branch, not one session's
  ownership, and two sessions in the same root can move each other's request
  by ID; native Windows is not run.
- After this merges, a session that works in a task worktree must run
  `handoff` before recording its brief there, because writes are admitted
  only at the request's root.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | EVD-002, EVD-003 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to run the sixteen K8s prompts of package workspace-governance-precutover 6.0.0 in order, and the operator's answer of the same day to continue A03-NATIVE with Gemini on hold","scope":["SPEC-0287","SPEC-0287-PLAN-0001","SPEC-0287-TSK-0001"],"reviewed_spec_sha256":"b13f26ac198541289501f46455c51b99c4677745efbf915fcdc8477bedaa36fa","reviewed_plan_sha256":"cafbc7b7fcaef7a914dcd71be9c7e59e1bbae0f52e061ead46798011563e2321","request_revision":"e0bbfe96f53625b402db7ba63b531aba98549dee88d723850a340f49b4c66ec7","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_request_brief tests.test_k8s_pre_edit_hook tests.test_registry_schema_version tests.test_semver_versions tests.test_validate_affected_surfaces tests.test_governance_ownership`; `ruff check`; `scripts/validate-affected-surfaces.py` | 0 | PASS | 225 tests pass; the new handoff and question tests failed first before the implementation | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | Uncommitted diff of `scripts/request_brief.py` and its tests | separate read-only code-reviewer agent | two review rounds over the diff | 0 | PASS | Round one: ten defects, all fixed with regressions; round two: one remaining gap, fixed; the limits above remain | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | Diff of the 6.1.0 question ledger against `main@68e40180` | separate read-only code-reviewer agent | third review round, then `python -m unittest tests.test_request_brief tests.test_k8s_pre_edit_hook tests.test_governance_ownership tests.test_validate_affected_surfaces` | 0 | PASS | One blocking defect (the ceiling came from any caller root) fixed by binding every question call to the request root and its policy digest; release capped at two per task; a refused reservation saves no parent link; 171 tests pass | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-11 in this session accepting the SPEC-0287 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-11 in this session accepting the SPEC-0287 criteria on their recorded evidence | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-002 | User message of 2026-12-11 in this session accepting the SPEC-0287 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- A03 part 2 adds Antigravity.
- A live session observation of a handoff and a question refusal is a
  separate native check.

#### Handoff

##### Promotion Receipt

PROM-001: the SDLC policy states the intake, budget and handoff meaning.

##### Next Owner

The operator decides the criteria; the next input is A04-MEMORY-SESSIONS.

## 적용과 확인

### 적용 방법

Run `handoff` after creating a task worktree and before recording the brief
there.

### 확인 기준

Evidence is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0287 Plan](../plan.md) |
| verifies | [SPEC-0287](../spec.md) |

### 외부 근거

The Spec lists the sources.
