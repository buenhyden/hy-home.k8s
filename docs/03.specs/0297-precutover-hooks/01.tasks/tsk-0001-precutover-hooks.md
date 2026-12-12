---
title: "Precutover Hooks Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0297-TSK-0001"
parent_ids: ["SPEC-0297-PLAN-0001"]
---

# Task: Precutover Hooks

## 문서 개요

### 목적과 독자

This Task records A06-HOOKS for the [Plan](../plan.md) and [Spec](../spec.md).
The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 to WORK-004 serve AC-0001 to AC-0004. This Task owns the work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-12 the operator asked to continue with A06-HOOKS ("이어서 계속
진행한다.") and then to bring the second window's work into this one
("0b4aa2을 여기로 가져와서 계속 진행한다."); work starts at `main@00486126`.

### 본문과 규칙

#### Scope

##### Objective and Parent

The work units execute the [Plan work units](../plan.md#work-units) for the
four [Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's messages are the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the Spec in-scope paths.
- **Forbidden Paths**: `.workspace-memory/` contents, the cluster and other
  repositories.
- **Approval Required**: none beyond the operator's request.
- **Static Validation**: focused tests, the governance validator, Ruff and
  staged QA.
- **Live Validation**: native Antigravity hook delivery in an operator
  session.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commits.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | completed | none |
| WORK-002 | WORK-002 | platform | completed | none |
| WORK-003 | WORK-003 | platform | completed | none |
| WORK-004 | WORK-004 | platform | in-progress | Reason: the native evidence awaits the operator's acceptance; next owner: platform |

- Two windows of the same conversation worked on this change: window
  0b4aa2 wrote the Antigravity registration, capture, adapter dispatch,
  validator and inventory changes, window 54f275 the out-of-checkout
  launchers and the question-blocked paths. On the operator's instruction
  0b4aa2 stopped and handed over, and 54f275 finished the change.
- `.agents/hooks.json` registers the guard on `PreToolUse`, intake on
  `PreInvocation` and capture on `SessionStart`, `PostInvocation` and
  `Stop`, with whole-second timeouts. Every launcher resolves the checkout
  with `git rev-parse` and stops if that fails: outside a checkout, or when
  the adapter cannot start, the guard prints a native `deny` and intake and
  capture print `{}`. The adapter takes the event only from its argument.
  `PostInvocation` is accepted for Antigravity only. The validator compares
  each launcher exactly, with one handler per event and an integer timeout.
- The guard passes a change's paths to the request admission, which refuses
  a target under an affected path of a question refused for lack of budget
  (`BRIEF-QUESTIONS-BLOCKED`); paths are normalized, `.` and `/` block the
  workspace, and the block lifts once the question is asked within the
  budget: only a shown question of the same task lifts it, a repeated block
  is kept once, and a full block list blocks the whole workspace. An
  affected path outside the workspace is refused at reservation, and an
  unreadable task ledger refuses the change.
- The hook inventory guide (GDE-0015) lists the Claude, Codex and
  Antigravity registrations, the Git hooks reached through `core.hooksPath`
  and the hosted workflows; no `gitdml` tool is installed. No hook runs whole
  QA, analysis or a network call, and the Claude and Codex registrations are
  unchanged.
- An independent review (EVD-004) found one blocking defect, a capture
  launcher that ran a script from the hook's own directory outside a
  checkout, and six smaller ones; all were fixed and re-reviewed (EVD-005).
- Found for A08: a subagent run or a cross-session message opens a new
  request generation for the parent session, and two windows of one
  conversation write the same receipt.

##### Blockers and Decisions

WORK-004 ran in an agent-started Antigravity session on 2026-12-12 (EVD-012).

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002, EVD-004, EVD-005 |
| WORK-002 | [AC-0002](../spec.md#criteria) | PASS | EVD-003, EVD-006 |
| WORK-003 | [AC-0003](../spec.md#criteria) | PASS | EVD-007, EVD-008, EVD-010, EVD-011 |
| WORK-004 | [AC-0004](../spec.md#criteria) | PASS | EVD-012 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-12 in this conversation to continue with A06-HOOKS of package workspace-governance-precutover 6.1.0 and to bring the second window's work into this one","scope":["SPEC-0297","SPEC-0297-PLAN-0001","SPEC-0297-TSK-0001"],"reviewed_spec_sha256":"9025298a4e30a9c9855f5782a1b053a05cea0188377a894bbf10288283774a77","reviewed_plan_sha256":"24538ebfaee950dc74f1fd450ee588a01f65799f74f3141a511dd83df4ef2d06","request_revision":"f61a197cca900a6bd1c0219feb03f275c6551b642b756c39a4574cfe777158f5","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_antigravity_hook tests.test_session_capture tests.test_agent_governance`; `validate-agent-governance.py`; `ruff check scripts tests` | 0 | PASS | 291 tests across the five hook, brief, capture and governance modules, including all five launchers outside a checkout and without `python3`, and 15 `hooks.json` mutations; 17 roles | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-002 | automated | Working tree of this change | pinned `hyhome-validation` venv | `git config --get core.hooksPath`; `command -v gitdml`; reading `.claude/settings.json`, `.codex/hooks.json`, `.agents/hooks.json` and `.github/workflows/` | 0 | PASS | The guide's rows match 9 Claude, 7 Codex and 5 Antigravity registrations, `core.hooksPath` naming `scripts/githooks`, three workflows, and no `gitdml` | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The diff of this change | separate code-reviewer agent | independent review round | 0 | FAIL | One blocking finding: the capture launchers ran a script from the hook's directory outside a checkout; six non-blocking findings on the launch fallback, path normalization and lifting of the question block, the validator, the shared event set and the inventory | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The diff of this change | separate code-reviewer agent | independent review round | 0 | PASS | Every first-round finding closed and no blocking finding; of five further points, four on the question block (a reservation alone or the same key in another task lifted it, a full list dropped new blocks, an absolute affected path never matched) were fixed and tested, and the misleading wording of the fallback deny was kept; the reviewer had a shell, so this is an ordinary review, not a verified read-only boundary | true | EVD-004 |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-002 | review | The guide | separate code-reviewer agent | both review rounds | 0 | PASS | The inventory's factual claims match the repository after the two missing workflow rows and the Claude capture matcher were added | true | none |
| EVD-007 | [AC-0003](../spec.md#criteria) | WORK-003 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_request_brief tests.test_k8s_pre_edit_hook` | 0 | PASS | A blocked path, its absolute and dotted forms and globs are refused, an unaffected path and a prefix that is not a whole path part pass, the block lifts only once its own questions are shown, an affected path outside the workspace is refused at reservation, a repeated block is kept once, a full block list blocks the whole workspace, and a corrupt ledger refuses | true | none |
| EVD-008 | [AC-0003](../spec.md#criteria) | WORK-003 | review | The diff | separate code-reviewer agent | both review rounds | 0 | PASS | Normalization, the lift rule and the store-failure refusal checked after the fixes | true | none |
| EVD-009 | [AC-0004](../spec.md#criteria) | WORK-004 | observation | An operator-started Antigravity session in this workspace | Antigravity native hooks and the capture store | one `PreInvocation`, a denied and an allowed `PreToolUse`, then a read-only capture query | none | NOT_RUN | Needs an Antigravity session that only the operator can start; an exit status the client does not report stays `UNKNOWN` | true | none |
| EVD-010 | [AC-0003](../spec.md#criteria) | WORK-003 | review | The pushed commits of PR 517 | automated security review (security-guidance plugin) and `python -m unittest tests.test_request_brief tests.test_k8s_pre_edit_hook tests.test_antigravity_hook tests.test_session_capture tests.test_agent_governance` | commit security review | 0 | PASS | Four findings. Fixed: a refused question naming no path now blocks the whole workspace; a child task's first refused question keeps its parent link so its own gate finds the block; a task holding blocks cannot be re-parented. Acknowledged without change: structured paths are already root-relative, a write into another worktree is refused by `BRIEF-WORKSPACE` first, and shell targets stay advisory; an absolute path outside the root is not a workspace file. 292 tests pass | true | none |
| EVD-011 | [AC-0003](../spec.md#criteria) | WORK-003 | review | The merge commit `6407892a` of PR 517 | automated security review (security-guidance plugin) and `python -m unittest tests.test_request_brief tests.test_k8s_pre_edit_hook tests.test_antigravity_hook` | background security review | 0 | PASS | One finding: a relative target was matched by its text, so a symlinked directory inside the workspace could alias a blocked path. Every target is now resolved against the root before matching, and a target that lands outside stays a non-workspace file; a symlinked alias of a blocked directory is refused. 144 tests pass | true | none |
| EVD-012 | [AC-0004](../spec.md#criteria) | WORK-004 | observation | Five print sessions | Antigravity CLI `agy` 1.5.29, print mode, started by the agent with the operator's approval of 2026-12-12 in the throwaway worktree `.worktrees/native-obs` at `main@faa31175` | one `PreInvocation`, a denied and an allowed `PreToolUse`, then a read-only capture query | 0 | PASS | `PreInvocation` intake made an `antigravity` receipt for branch `claude/native-obs`; a write without a brief was denied natively ("tool call denied by pre-tool hook: [FAIL] BRIEF-NOT-SHOWN") and left no file; after the session recorded its brief an `edit_file` was allowed and applied; a write to an unregistered path was denied (`HOOK-SURFACE-SELECTION`); capture recorded `SessionStart`, one `PostInvocation` per invocation and `Stop` under each `conversationId`; a session whose only command was denied by headless permissions recorded `SessionStart` only. The hook exit status is not reported and stays `UNKNOWN`. Run: `agy -p` with `write_file`, `edit_file` and command allowed natively so the hook decides; read-only query of `sessions.sqlite3` and the request store | true | EVD-009 |

##### Resolution Links

EVD-012 resolves the `NOT_RUN` row EVD-009: the same native observation, now run.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-005 | User message of 2026-12-12 in this session accepting AC-0001 to AC-0003 on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-006 | User message of 2026-12-12 in this session accepting AC-0001 to AC-0003 on their recorded evidence | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-007, EVD-008, EVD-010, EVD-011 | User message of 2026-12-12 in this session accepting AC-0001 to AC-0003 on their recorded evidence | user | platform | none |
| [AC-0004](../spec.md#criteria) | accept | pending | EVD-012 | Awaiting the operator's decision | none | platform | none |

##### Remaining Conditions

None remain beyond the operator's decision.

#### Handoff

##### Promotion Receipt

PRM-001: the [Hook Inventory Guide](../../../00.workspace/05.environment/0015-hook-inventory.md),
activated on the operator's decision of 2026-12-12, lists every hook.

##### Next Owner

The next input is A07-SKILLS.

## 적용과 확인

### 적용 방법

Rerun the native observation after an Antigravity client update.

### 확인 기준

Evidence is repository-static plus the native Antigravity records.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0297 Plan](../plan.md) |
| verifies | [SPEC-0297](../spec.md) |

### 외부 근거

The Spec lists the sources.
