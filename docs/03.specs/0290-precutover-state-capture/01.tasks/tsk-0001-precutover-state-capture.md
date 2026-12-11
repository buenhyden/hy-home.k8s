---
title: "Precutover State Capture Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0290-TSK-0001"
parent_ids: ["SPEC-0290-PLAN-0001"]
---

# Task: Precutover State Capture

## 문서 개요

### 목적과 독자

This Task records A04 part 2 for the [Plan](../plan.md) and
[Spec](../spec.md): the store state control and Antigravity capture. The
operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator accepted SPEC-0289 and asked to start A04 part 2
("start A04 part 2", then "이어서 계속 진행한다."). Work starts at
`main@e5b34799`.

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
- **Forbidden Paths**: the shared layout and store binding, Antigravity
  transcript content, the cluster and other repositories.
- **Approval Required**: none beyond the current request.
- **Static Validation**: focused tests, Ruff, routing and staged QA.
- **Live Validation**: none; native capture needs an operator session.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commits.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

- `admit` and `transition` in `scripts/workspace_memory.py` implement the
  five D16 states, their edges and the refusals `STATE_DISALLOWED`,
  `WRITE_FENCED`, `STALE_GENERATION` and `VERIFY_TOKEN_INVALID`; a
  verification token is checked by fingerprint, generation, operation,
  expiry and run ID and never returned. Binding to the store identity is
  left to A04A.
- `scripts/session_capture.py` accepts `antigravity`: `antigravity_envelope`
  maps the camelCase payload, chooses the one `workspacePaths` entry whose
  canonical root is this workspace, keeps the prompt as a digest and leaves
  parent and exit status unobserved; `hook` records `SessionStart` and
  `Stop`; a transcript must be a `.jsonl` under `ANTIGRAVITY_HOME` or
  `~/.gemini`, and rows keep kind and time only.
- `.agents/hooks.json` registers the capture on `SessionStart` and `Stop`,
  output discarded and exit 0. CTX-R009 (hot journal, reader check, states)
  and CTX-R022 (Antigravity capture) and the provider notes describe this.
- CTX-R009 now also states the part 1 read-path rules (reader check, hot
  journal and `recover`), which SPEC-0289 changed in code but not in policy.
- A separate code-reviewer agent found three ways `admit` admitted wrongly
  (a `True` or `1.0` generation, a string `operations` matched by substring,
  a missing workspace on both sides). All are fixed with strict types, a
  24-hour token limit, `transition` needing `owner=True` and dropping any
  old grant, the envelope returning the canonical root, and the policy
  stating that a failed Antigravity capture leaves no record and its
  sessions stay `partial` (EVD-003).
- The operator host keeps Antigravity conversations as `.db` files and has no
  JSONL transcript; only file shapes were listed, no content was read.

##### Blockers and Decisions

No blocker is open. Native Antigravity capture and the transcript row schema
are `NOT_RUN` until an operator-started session runs; A04A binds the states
to the store identity.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-002, EVD-003 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to start A04-MEMORY-SESSIONS part 2 of package workspace-governance-precutover 6.1.0","scope":["SPEC-0290","SPEC-0290-PLAN-0001","SPEC-0290-TSK-0001"],"reviewed_spec_sha256":"bbe431179fd3cc019cda970fad6d2fd9b7eb771588cc6ba9e9b538be0499abe6","reviewed_plan_sha256":"4a47c6e80dd8e8971762b3a80d6f9baafb4884e1a1e47203b3994c475a866fb2","request_revision":"6168653f14e16c2509e567fc96fe028bc17593ccb997e2ce80abab459df54e0e","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_session_capture tests.test_session_analysis tests.test_work_observe tests.test_workspace_memory`; `ruff check scripts tests` | 0 | PASS | 179 tests pass | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Uncommitted diff of the two scripts, their tests, the hook registration and the policy text | separate read-only code-reviewer agent | one review round, then the fixes and the EVD-002 command | 0 | PASS | Three blocking admission defects and six further gaps fixed; residuals kept: no grant-to-workspace binding or `active` revision check until A04A, the Antigravity transcript root is all of `~/.gemini`, a `/` in a conversation ID can look like a child key | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-11 in this session accepting the SPEC-0290 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-11 in this session accepting the SPEC-0290 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- An operator-started Antigravity session observes capture and a transcript.
- A04A binds the states to the store identity.

#### Handoff

##### Promotion Receipt

None; no durable contract was introduced.

##### Next Owner

The next input is A04A-MEMORY-LAYOUT.

## 적용과 확인

### 적용 방법

Start an Antigravity session in this workspace to observe capture.

### 확인 기준

Evidence is repository-static; no native session has run.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0290 Plan](../plan.md) |
| verifies | [SPEC-0290](../spec.md) |

### 외부 근거

The Spec lists the sources.
