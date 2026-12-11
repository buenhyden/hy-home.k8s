---
title: "Precutover Antigravity Task"
version: "0.2.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0288-TSK-0001"
parent_ids: ["SPEC-0288-PLAN-0001"]
---

# Task: Precutover Antigravity

## 문서 개요

### 목적과 독자

This Task records A03 part 2 for the [Plan](../plan.md) and
[Spec](../spec.md): the Antigravity adapter and native files. The operator
reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator asked to continue A03 of package 6.1.0
("계속"). Work starts at `main@2947d6b4`.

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
- **Forbidden Paths**: role projections, the registry enum, capture, the
  cluster and other repositories.
- **Approval Required**: none beyond the current request.
- **Static Validation**: focused tests, Ruff, routing and staged QA.
- **Live Validation**: none; native observation needs an operator session.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commits.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

- `scripts/antigravity_hook.py` maps `write_file` and `edit_file` (`Path`)
  and `run_command` (`CommandLine`) onto
  `scripts/provider_write_guard.py --provider antigravity` and answers
  `allow` only on the guard's admission; any refusal, timeout, unguarded or
  malformed call, unreadable event or missing or ambiguous workspace answers
  `deny`. The event kind comes from the registered
  command (`pre-tool`, `intake`); a changed user input takes a new request;
  a relative `Path` is joined to `cwd`; extra path-like arguments are denied;
  the guard message is the `allow` reason.
- `.agents/hooks.json` registers the adapter on `PreToolUse` with the matcher
  `write_file|edit_file|run_command` and on `PreInvocation`. The root
  `AGENTS.md` routes Antigravity to every folder `AGENTS.md` down to a file,
  since it loads none below the root, and to
  `.agents/providers/antigravity/provider.md` (profile `governance/provider`),
  which records the surface and its observation state. A native
  `.agents/rules/` file needs its own native-asset profile and follows with
  A07. The governance owner check and the surface
  routes admit these paths.
- The handoff now also accepts a task branch whose upstream is the trunk,
  which `git worktree add -b` sets by default; the first real handoff of this
  session needed the upstream unset before that change.
- The same-request handoff merged in PR 497 moved this request to its task
  worktree on first use, with the nonce, before any change here.
- Using that handoff exposed a defect from PR 497: the write guard judged a
  shell write against the project directory, so after a handoff every shell
  write into the task worktree was refused. The guard now takes the worktree
  of the shell targets when they all sit in one worktree of this repository;
  a regression with a nested `.worktrees/` worktree holds it.
- A separate code-reviewer agent found two blocking fail-open paths (the event
  read from the payload, and a hook that cannot start from a relative path)
  and five further gaps; each was fixed or stated in the provider notes, then
  reviewed again (EVD-003).

##### Blockers and Decisions

No blocker is open. Observation limits: Antigravity CLI `agy` 1.5.27 is
installed, but no native session has run here, so loading, a real `deny` and
`allow`, the shown brief and the `PreInvocation` event are `NOT_RUN`;
the hook process working directory, shell and Antigravity's own handling of
a crashed, timed-out or malformed hook are undocumented and `UNKNOWN`.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-002, EVD-003 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to continue A03-NATIVE of package workspace-governance-precutover 6.1.0","scope":["SPEC-0288","SPEC-0288-PLAN-0001","SPEC-0288-TSK-0001"],"reviewed_spec_sha256":"ac3b7352616562cbac013760a71baca449e51c97dadf681722b3657164ed5e02","reviewed_plan_sha256":"ad78adf40ff00a59bb6d7fba6bbe54b11c76f8434e41e6eb1b30383ba7755dd9","request_revision":"e414769df3331fbcfcaa9ada5a68c6885fc180bdafbe77a51ce468bfa082f3e7","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_antigravity_hook tests.test_request_brief tests.test_k8s_pre_edit_hook tests.test_agent_governance tests.test_validate_agent_registry tests.test_governance_ownership`; `ruff check scripts tests`; `scripts/validate-affected-surfaces.py` | 0 | PASS | All focused tests pass | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Uncommitted diff of the adapter, the native files and the guard root fix | separate read-only code-reviewer agent | two review rounds, then `python -m unittest tests.test_antigravity_hook tests.test_request_brief tests.test_k8s_pre_edit_hook` | 0 | PASS | Round one: two blocking fail-open paths and five gaps; round two: none block; three cheap residuals then fixed and the rest stated in the provider notes; 135 tests pass | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-11 in this session accepting the SPEC-0288 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-11 in this session accepting the SPEC-0288 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- An operator-started Antigravity session observes loading, a deny, an
  allow and the brief before the first change.
- A05 adds role projections and the registry provider; A04 adds capture.

#### Handoff

##### Promotion Receipt

None; no durable contract was introduced.

##### Next Owner

The operator decides the criteria and starts the Antigravity session; the
next input is A04-MEMORY-SESSIONS.

## 적용과 확인

### 적용 방법

Start an Antigravity session in this workspace to observe the adapter.

### 확인 기준

Evidence is repository-static until that session runs.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0288 Plan](../plan.md) |
| verifies | [SPEC-0288](../spec.md) |

### 외부 근거

The Spec lists the sources.
