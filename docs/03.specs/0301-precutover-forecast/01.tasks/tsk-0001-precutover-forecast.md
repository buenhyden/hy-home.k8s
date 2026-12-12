---
title: "Precutover Forecast Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0301-TSK-0001"
parent_ids: ["SPEC-0301-PLAN-0001"]
---

# Task: Precutover Forecast

## 문서 개요

### 목적과 독자

This Task records A10-FORECAST-OBSERVABILITY for the [Plan](../plan.md) and
[Spec](../spec.md). The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 and WORK-002 serve AC-0001 and AC-0002. This Task owns the work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-12 the operator asked to continue the prompts in order ("이어서
계속 진행한다. 완료하고, 순서에 따라 다음 프롬프트를 이어서 계속 진행한다."); work
starts at `main@2ebe2742`.

### 본문과 규칙

#### Scope

##### Objective and Parent

The work units execute the [Plan work units](../plan.md#work-units) for the
two [Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Spec in-scope paths.
- **Forbidden Paths**: moving or deleting the live forecast store, other
  `.workspace-memory/` contents and other repositories.
- **Approval Required**: none beyond the operator's request.
- **Static Validation**: focused tests and staged QA.
- **Live Validation**: one read of the live score.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commit; older code ignores the `meta` table.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | in-progress | none |
| WORK-002 | WORK-002 | platform | in-progress | none |

- The forecast store gains a `meta` table naming its workspace and
  generation. An absent or unbound store is admitted against the active
  identity before its first byte is written and is bound in one immediate
  transaction that checks the identity again before commit; every forecast,
  start and finish then checks the identity at the store's binding after
  `begin immediate` and again before commit. A fenced, missing or rotated
  identity refuses with `FORECAST_IDENTITY`, and an unreadable binding with
  `FORECAST_STORE`.
- `list`, `score` and `work_observe.py` open the store read-only and never
  create, migrate or bind it; the observer refuses a store bound to another
  workspace or generation and still reads an unbound one. The CLI resolves
  the store from the canonical root, so linked worktrees share it; a
  directory outside Git now refuses (`MEMORY_UNAVAILABLE`), because the
  identity needs a canonical root. `score` reports the generation and
  `cold_start` when no group has a completed run.
- During development, a `score` run of an earlier version of this change
  bound the live store to generation 4 by adding its `meta` table; its 21
  forecast rows were not changed, and that binding was the expected result
  of the first write. The report path is read-only since.
- Quantiles keep P30 <= P50 <= P80, nothing sums them, and the score stays
  descriptive only. After P17 the new generation starts from an empty store.

##### Blockers and Decisions

None.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002, EVD-004 |
| WORK-002 | [AC-0002](../spec.md#criteria) | PASS | EVD-003, EVD-005 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-12 in this conversation to continue with A10-FORECAST-OBSERVABILITY of package workspace-governance-precutover 6.1.0 in order","scope":["SPEC-0301","SPEC-0301-PLAN-0001","SPEC-0301-TSK-0001"],"reviewed_spec_sha256":"a281ad95a91e6028a28962381d049dbc8862e12c523ba54128cab672136f2bea","reviewed_plan_sha256":"e39c316341348341ac50246abb206a2ebab9d29e2ca0cc2ab243320a3658218c","request_revision":"61e8327cf46c8d476fd05c339ae4018c2d2ea727ece918d690f70fefe38dcbe4","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_work_forecast tests.test_work_observe`; `ruff check scripts tests` | 0 | PASS | 40 tests, including a fenced, missing and rotated identity, no byte written to an absent or unbound store under a fence, and an unreadable binding | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-002 | automated | Working tree of this change and the live store | pinned `hyhome-validation` venv | the EVD-002 tests; `work_forecast.py score` from the worktree | 0 | PASS | A report creates nothing and leaves an existing store byte-identical, the observer refuses a store bound elsewhere; the live score reads generation 4, `cold_start` false and 4 groups | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The diff | separate code-reviewer agent | one review round | 0 | PASS | No blocking finding; a schema write before admission, a bind without a commit-time check, an unreadable binding and the observer's unchecked binding were fixed; a non-git root refusal and the global `cold_start` are recorded; the reviewer had a shell | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-002 | review | The diff | separate code-reviewer agent | one review round | 0 | PASS | Same review as EVD-004 for the report and observer paths | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004 | User answer of 2026-12-12 in this session accepting the SPEC-0301 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-005 | User answer of 2026-12-12 in this session accepting the SPEC-0301 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

None remain beyond the operator's decisions.

#### Handoff

##### Promotion Receipt

None: the forecaster's description is its own owner.

##### Next Owner

The next input is A11-PRODUCT.

## 적용과 확인

### 적용 방법

The next forecast write uses the binding.

### 확인 기준

Evidence is repository-static plus one live read.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0301 Plan](../plan.md) |
| verifies | [SPEC-0301](../spec.md) |

### 외부 근거

The Spec lists the sources.
