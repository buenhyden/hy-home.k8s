---
title: "Hook Boundaries Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0253-TSK-0001"
parent_ids: ["SPEC-0253-PLAN-0001"]
---

# Task: Hook Boundaries

## 문서 개요

### 목적과 독자

This Task records the C02A-HOOKS work, its review and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator entered prompt `prompts/k8s/C02A-HOOKS.md` of
package `workspace_governance_precutover_3_2_0_20261201`, authorizing
bounded work, verification and commit, push, pull request and merge. Work
starts at `main@ddffe5e5` on branch `claude/c02a-hooks`.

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
- **Forbidden Paths**: the hook registrations, other repositories and the
  user's provider configuration.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: the selected suites, Ruff, shellcheck, the
  governance validator and staged QA.
- **Live Validation**: synthetic guard runs through the adapter; no native
  delivery of the changed adapters is newly observed.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The work ran as a breakdown with one writer per file. One native subagent
changed the write guard and its tests, another the capture spool, adapters
and tests; the parent wrote CTX-R022, fixed two stale test expectations and
one test input, applied the review findings and wrote this package. The
changes:

- The write guard reads at most 4 MiB, eight times the largest tracked text
  file, and refuses more with `HOOK-PAYLOAD-LIMIT` (exit 2) without echoing
  the payload. `needs_document_route`, extracted from the existing route
  test, decides whether the document registry is loaded; other paths skip
  it, and a missing registry now refuses only writes to governed documents.
- A failed or timed-out capture run (status 124) leaves one record of
  provider, event, status and minute, one file per record, repeats in a
  minute counted once, at most 4,096 files, then a drop counter that never
  follows a link and saturates at 4,096. The payload read is bounded too.
  `status` reports the spool; `expire` drains at most 100 records and removes
  expired or invalid ones. `hook` exits 1 on an internal failure so the
  adapter records it.
- The adapters, the capture docstring, `scripts/README.md` and CTX-R022
  describe the selected, redacted, capped content and the spool.
- Two document-suite tests failed on `main` before this change: one copied
  the live incident README, which lists a record since PR #386, and one
  pinned three interface rows in AD-0007, which has four since PR #372. Both
  now build or expect the current state.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- `async` is not adopted; the registrations and their fields are unchanged.
- The guard's end-to-end time stays near 0.3 s, dominated by process start;
  the skipped registry parse saved 19 to 40 ms.
- From the review: the payload read is bounded and the drop counter is
  guarded. A concurrent burst can exceed 4,096 files by the number of
  writers, and a sustained failure keeps the spool full and counts drops;
  both stay bounded and visible.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Regressions (EVD-002 to EVD-005), suites (EVD-006, EVD-008), timings (EVD-007), review (EVD-009) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation entering prompts/k8s/C02A-HOOKS.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0253","SPEC-0253-PLAN-0001","SPEC-0253-TSK-0001"],"reviewed_spec_sha256":"5078507b0ca25065cb22b9846e4b460d1a7e237f5ff9c9cd5345b0343158d355","reviewed_plan_sha256":"5cb0c752969cf2c9a3f62d3d1262d867feeca07336dfd845850fec580c6c8455","request_revision":"6eb2b93004ad9db5d93f10d335bdef4511199451fa37afa052a48186e8d5ffab","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | New payload-limit and route cases before the change | Pinned validation venv, `unittest` | `python -m unittest tests.test_k8s_pre_edit_hook.PreEditPayloadAndRouteBoundTest` | 1 | FAIL | The payload-limit case errored and six non-document-path subtests loaded the registry | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree after the change | Pinned validation venv, `unittest` | `python -m unittest tests.test_k8s_pre_edit_hook.PreEditPayloadAndRouteBoundTest` | 0 | PASS | Four tests pass; a 600 KB payload is still admitted and a governed document still fails closed without the registry | true | EVD-002 |
| EVD-004 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Original adapters with the new spool cases | Pinned validation venv, `unittest` | `python -m unittest tests.test_session_capture.SpoolTest` | 1 | FAIL | No record after a failed run; the timeout case returned `[] != [124]` | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree after the change | Pinned validation venv, `unittest` | `python -m unittest tests.test_session_capture.SpoolTest` | 0 | PASS | Eleven spool tests pass: content-free records, status 124, dedup, cap and drop count, 24 h expiry, 100-record drain, invalid records, exit 0 with empty stdout | true | EVD-004 |
| EVD-006 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree | Pinned validation venv; Ruff; shellcheck | `run-contract-tests.py --suite document`; `--suite tooling`; `tests/test_session_capture.py` with an open stdin; `unittest tests.test_k8s_pre_edit_hook tests.test_session_analysis`; `validate-agent-governance.py`; Ruff and shellcheck on the changed files | 0 | PASS | 1236 and 195 tests pass; 39 capture, 83 guard and 31 analysis tests pass; governance passes; Ruff and shellcheck clean | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | Synthetic payloads through `.claude/hooks/k8s-pre-edit.sh` on this host, one cold and five warm runs each | bash; Python 3.12.3 | A non-document Write of 2,894 bytes and a document Edit of 126 bytes, before and after | 0 | PASS | Non-document: 0.354 s cold, 0.32 to 0.38 s warm before; 0.310 s cold, 0.29 to 0.40 s warm after. Document: unchanged near 0.33 s. The registry parse alone was 39.5 ms cold and 19 ms warm in process | true | none |
| EVD-008 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | `tests.test_document_scope_selection` and `tests.test_common_form_tree` on a clean `main@ddffe5e5` worktree, then on this branch | Pinned validation venv, `unittest` | `python -m unittest tests.test_document_scope_selection tests.test_common_form_tree` | 0 | PASS | On `main` two tests failed (the live incident README since PR #386, the AD-0007 interface row count since PR #372); on this branch both pass with the current state | true | none |
| EVD-009 | [AC-0003](../spec.md#criteria) | WORK-001 | review | The guard, capture and adapter diff, without the author's conclusions | A separate `security-auditor` agent in a fresh context; read-only by instruction only (advisory, not enforced) | Focused security review | 0 | PASS | Approve with findings: the route skip cannot let a governed document through, the refusal order is kept, no new exit-0 path, no content in the spool. Applied: the bounded payload read and the drop-counter guard. Recorded without change: a concurrent burst over the file cap, a check-then-read gap for the same user. Enforcement: `unobserved`; source write: `unobserved` | true | none |
| EVD-010 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #400, head `047fdca4` | GitHub Actions CI run 46646449481; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label, greeting and GitGuardian passed | true | none |

##### Resolution Links

EVD-003 closes EVD-002, and EVD-005 closes EVD-004.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-003, EVD-006, EVD-007, EVD-010 | User message of 2026-12-01 in this session accepting the SPEC-0253 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-005, EVD-006, EVD-010 | User message of 2026-12-01 in this session accepting the SPEC-0253 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-008, EVD-009, EVD-010 | User message of 2026-12-01 in this session accepting the SPEC-0253 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- This change is pull request buenhyden/hy-home.k8s#400, merged as
  `e6db9857`.
- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is
  completed.
- Native delivery of the changed adapters is not newly observed; the next
  sessions' capture status shows it.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria. The next input is `prompts/k8s/C03-PARALLEL.md`.

## 적용과 확인

### 적용 방법

The next session's hooks use the bounded guard and the spool.

### 확인 기준

All evidence is repository-static or a local synthetic run, and the review
is advisory.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0253 Plan](../plan.md) |
| verifies | [SPEC-0253](../spec.md) |

### 외부 근거

The Spec lists the sources.
