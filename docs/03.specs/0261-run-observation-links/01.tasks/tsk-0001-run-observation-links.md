---
title: "Run Observation Links Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0261-TSK-0001"
parent_ids: ["SPEC-0261-PLAN-0001"]
---

# Task: Run Observation Links

## 문서 개요

### 목적과 독자

This Task records the C09-OBSERVABILITY work and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/k8s/C09-OBSERVABILITY.md`
of package `workspace_governance_precutover_3_2_0_20261201`, authorizing
bounded work, verification and commit, push, pull request and merge. Work
starts at `main@5d375fc6` on branch `claude/c09-observability`.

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
- **Forbidden Paths**: new stores, hooks and provider settings; systemd
  units; transcript files and captured content; other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: regressions, ruff, profiles, links, lifecycle,
  Markdown lint and staged QA.
- **Live Validation**: read-only runs of both commands on this host.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

Two native children of this session worked in parallel. Child A
(`a11c8f009fe80024f`) added `report --session` to `work_observe.py`, listing
native child units from the capture store, and normalized timing for
parallel runs. Child B (`a9a36ee91ce3c41fd`) extended
`session_analysis.py status` with the live timer, runs by trigger and the
backlog; the write guard stopped it before its tests, which the parent then
wrote. A native read-only reviewer (`a9c4111f9fc53f2ce`) found five warnings,
which the parent applied: native times are compared as parsed UTC instants;
a service that never ran is not reported as success; an unreadable workspace
identity leaves the timer unobserved instead of failing; summed parallel
worker time is labelled `worker_ms_total`; an expired child is tested. The
parent also wrote the README rows, the SDLC-R038 clarification and this
package.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The forecast tool and its P30, P50 and P80 scoring are unchanged.
- A native unit's queue and setup times stay null because the provider does
  not report them; a child the capture scan has not reached yet has null
  times and `scanned: false`.
- No observation input reads an old Spec or Git history; the key is only a
  task reference.
- No rule shrinks scope to a deadline; SDLC-R038 now says so and keeps
  runtime limits separate.
- The earlier "first natural firing is due" notes need no edit: SPEC-0233
  EVD-008 already records the firings, and the live status now reads the
  current one.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Regressions (EVD-002), live runs (EVD-003), review (EVD-004) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/k8s/C09-OBSERVABILITY.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0261","SPEC-0261-PLAN-0001","SPEC-0261-TSK-0001"],"reviewed_spec_sha256":"27f01cb72c1f220199b781903b69be6fe4f9c39ad745376aa29a8213e2e65b87","reviewed_plan_sha256":"7c4132ee1cb9a659e64f780b96e78ba04f145ec6351ee3915eb950d81b7e1cb7","request_revision":"74e66ca39cd34c83246a5dd34e51ee30e361013e30dc67f9bfdfbb4e6160b3ad","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | `tests/test_work_observe.py` and `tests/test_session_analysis.py` | Pinned validation venv, `unittest`; ruff | Before and after each change, against the earlier script | 0 | PASS | Observation: 5 errors before the join, then 3 failures before the review fixes, then 11 tests OK; status: 50 errors before (the test setup patches the new runner), then 2 errors before the review fixes, then 52 tests OK; ruff clean | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | This host on 2026-12-02 | Pinned validation venv; read-only stores and `systemctl --user show` | `work_observe.py report --key SPEC-0257 --session 7ee93fb0-68d8-4fad-ac9b-8c7ce7fcb9cc`; `session_analysis.py status` | 0 | PASS | 108 native units of the session, 27 scanned and 81 not yet scanned with null times; timer `hy-home-k8s-session-analysis-83ced050` active, last firing 2026-12-02 03:00:01 KST with result success and exit 0, next 2026-12-03 03:00 KST; last scheduled run completed, no failure since; 14 candidates await review, no promotion pending | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | The uncommitted change | Native read-only reviewer `a9c4111f9fc53f2ce`, 01:55:20Z to 01:57:24Z on 2026-12-02; children ran 01:51:38Z to 01:52:45Z and 01:51:51Z to 01:53:19Z | Read scope, expiry, systemd handling, test isolation and correctness probes | 0 | PASS | No blocking finding; the capture store is opened read-only and no transcript or content table is read; five warnings applied before the commit | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #418, head `0560dd99` | GitHub Actions CI run 46792572159; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label, greeting and GitGuardian passed | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-004, EVD-005 | User answer of 2026-12-02 in this session accepting the SPEC-0261 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-004, EVD-005 | User answer of 2026-12-02 in this session accepting the SPEC-0261 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-004, EVD-005 | User answer of 2026-12-02 in this session accepting the SPEC-0261 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- A native unit's queue and setup times are taken up by SPEC-0262.

#### Handoff

##### Promotion Receipt

`scripts/README.md` and SDLC-R038 carry the changed behavior.

##### Next Owner

The operator accepted the criteria on 2026-12-02. The next input is `prompts/k8s/C10-PRODUCT.md`.

## 적용과 확인

### 적용 방법

The operator runs both commands read-only when reading run facts.

### 확인 기준

EVD-003 is a local host observation and EVD-004 a native review; the rest is
repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0261 Plan](../plan.md) |
| verifies | [SPEC-0261](../spec.md) |

### 외부 근거

The Spec lists the sources.
