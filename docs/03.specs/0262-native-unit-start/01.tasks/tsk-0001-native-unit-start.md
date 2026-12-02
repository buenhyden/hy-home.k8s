---
title: "Native Unit Start Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0262-TSK-0001"
parent_ids: ["SPEC-0262-PLAN-0001"]
---

# Task: Native Unit Start

## 문서 개요

### 목적과 독자

This Task records the native unit start work and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator accepted SPEC-0261 and asked to resolve the native
units' unmeasured times, authorizing bounded work, verification and commit,
push, pull request and merge. Work starts at `main@3072a4ea` on branch
`claude/subagent-start-capture`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: Codex hooks; prompt or content capture; new stores;
  other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: regressions, agent governance, ruff, shellcheck,
  profiles, links, lifecycle, Markdown lint and staged QA.
- **Live Validation**: one sub-agent launch in this Claude session and a
  read-only read of the capture store.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

Two native children of this session worked in parallel. Child A
(`ab71a277e8fbe711c`) registered `SubagentStart` for Claude capture in the
settings and adapter, recorded it as one parent row in `session_capture.py`,
admitted it for Claude only in the governance check, and updated the
provider note and CTX-R022. Child B (`aa15e0b4c827a74c0`) made the run
observation read those rows as each unit's launch and setup time and
classify queue time as not applicable. The parent made forget remove a
forgotten child's start row, launched one probe sub-agent
(`aa6a63ef43440969a`) to observe delivery, recorded the observation in the
provider note, and wrote this package. A native read-only security reviewer
(`a0a29243b7b4c2f02`) found four warnings, which the parent applied: the
start time keeps milliseconds, an agent ID holds no slash, starts are read
in time order with a test for a first record before its start, and a child
that started without stopping is still listed.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- Queue time is not applicable to native delegation, because a child starts
  directly in the parent session; it is listed apart from unmeasured fields.
- Codex has no such event, so its setup time stays unmeasured with a reason.
- A start without a valid agent ID records nothing, and no prompt or content
  is stored.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Regressions (EVD-002), live observation (EVD-003), review (EVD-004) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation accepting SPEC-0261 and asking to resolve the native units' unmeasured times; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0262","SPEC-0262-PLAN-0001","SPEC-0262-TSK-0001"],"reviewed_spec_sha256":"ea176a2a2562c7babd42f99053394e9ee983b897c0b3420ccbd8c79d5a1f9f84","reviewed_plan_sha256":"f43ed4f16b9f9c38b1e94c46f65040671e05e1213343cae3de74580184473be6","request_revision":"fc95ee09d6563f032cfaadea7d6ce81e135d9e4088970f7ea03b7a2f5778c6e2","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | `tests/test_session_capture.py`, `tests/test_agent_governance.py`, `tests/test_work_observe.py` | Pinned validation venv, `unittest`; ruff; shellcheck | Before and after each change; `validate-agent-governance.py` | 0 | PASS | Capture and governance: 2 failures before, then OK; observation: 5 failures or errors before, then OK; forget cleanup: 1 failure before; review fixes: 2 failures and 1 error before; finally the three modules ran 134 tests, OK, and governance passed | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Claude Code 2.1.334 session `7ee93fb0-68d8-4fad-ac9b-8c7ce7fcb9cc` on 2026-12-02 | Read-only query of `.workspace-memory/sessions.sqlite3`; `work_observe.py report --session` | One probe sub-agent launch after the settings change | 0 | PASS | The capture store recorded `SubagentStart` with the probe's agent ID at 02:58:09Z, and the reviewer's launch at 02:58:37Z; the report showed 115 native units, 27 scanned, 2 with a launch time and setup still null until their records are scanned | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | The uncommitted change | Native read-only security reviewer `a0a29243b7b4c2f02`, 02:58:41Z to 03:00:23Z on 2026-12-02; children ran 02:52:24Z to 02:57:00Z and 02:52:34Z to about 02:53:40Z | Content, ID validation, settings shape, governance, forget, read-only observation and the live claim | 0 | PASS | No blocking finding; no content stored, bound SQL, bounded fail-safe adapter, Codex unchanged; four warnings applied before the commit | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #420, head `78afc869` | GitHub Actions CI run 46800985979; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label, greeting and GitGuardian passed | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004, EVD-005 | User answer of 2026-12-02 in this session accepting the SPEC-0262 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-005 | User answer of 2026-12-02 in this session accepting the SPEC-0262 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003, EVD-005 | User answer of 2026-12-02 in this session accepting the SPEC-0262 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- Codex setup time stays unmeasured until Codex offers a start event.

#### Handoff

##### Promotion Receipt

The Claude provider note and CTX-R022 describe the new event.

##### Next Owner

The operator accepted the criteria on 2026-12-02. The next input is `prompts/k8s/C10-PRODUCT.md`.

## 적용과 확인

### 적용 방법

The capture records starts on every Claude sub-agent; the operator reads
them through the run observation.

### 확인 기준

EVD-003 is a provider runtime observation and EVD-004 a native review; the
rest is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0262 Plan](../plan.md) |
| verifies | [SPEC-0262](../spec.md) |

### 외부 근거

The Spec lists the sources.
