---
title: "Precutover Quality and Git Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0299-TSK-0001"
parent_ids: ["SPEC-0299-PLAN-0001"]
---

# Task: Precutover Quality and Git

## 문서 개요

### 목적과 독자

This Task records A08-QUALITY-GIT for the [Plan](../plan.md) and
[Spec](../spec.md). The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 and WORK-002 serve AC-0001 and AC-0002. This Task owns the work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-12 the operator asked to finish A08 and continue the next
prompts in order ("이어서 계속 진행한다. 완료하고, 순서에 따라 다음 프롬프트를
이어서 계속 진행한다."); work starts at `main@35a56d04`.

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
- **Forbidden Paths**: `.workspace-memory/` contents, the operator's Git
  configuration, the cluster and other repositories.
- **Approval Required**: none beyond the operator's request.
- **Static Validation**: focused QA tests and staged QA.
- **Live Validation**: read-only GitHub Actions job and step timestamps.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | in-progress | none |
| WORK-002 | WORK-002 | platform | in-progress | none |

- `qa.py` refuses an explicit base that is not a commit here with
  `QA-BASE-MISSING` and a HEAD with no merge base against `origin/main` with
  `QA-BASE-UNRELATED`, each saying how to proceed; an empty repository or an
  all-zero base still selects against the empty tree. Only a non-zero Git
  exit counts as absent, so a timeout or an incomplete cleanup still raises
  the generic failure. Both callers already turn the refusal into a failed
  run, and CI passes `--base-ref` over a full-history checkout, so nothing
  that worked before is refused now.
- The pre-push stage runs no check: every pre-commit hook is on the commit,
  commit-message or manual stage. CI builds the pull-request range from the
  reviewed base and its merge commit.
- CI time of PR 515, 517, 518 and 519: queue 1 to 3 s and setup 7 to 19 s per
  job; nearly all time is the `style-pr` step "Validate affected purpose
  contracts" (50 s for PR 519, 495 of 514 s for PR 515, which changed the
  Stage 99 registry). The checks that step selects are the bottleneck, not
  runners, queueing or installation; no runner was unassigned. These are
  different workloads and are not read as a speed-up or slow-down.
- The hook inventory states that an absolute `core.hooksPath` makes every
  worktree run the main checkout's hook code, and that a relative path runs
  each worktree's own; the operator's configuration is left as it is.
- The delegation workflow now says a command unit never does a child's work,
  with the reason, and runs a non-model command.
- Residual: two windows of one conversation share one request receipt, and a
  harness notification opens a new request; telling a notification from a
  user prompt needs the client's prompt payload, which the receipt does not
  keep. A non-zero Git exit from a corrupt repository is reported as a
  missing or unrelated base; it is still a refusal.

##### Blockers and Decisions

None.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002, EVD-004 |
| WORK-002 | [AC-0002](../spec.md#criteria) | PASS | EVD-003 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-12 in this conversation to finish A08-QUALITY-GIT of package workspace-governance-precutover 6.1.0 and continue the next prompts in order","scope":["SPEC-0299","SPEC-0299-PLAN-0001","SPEC-0299-TSK-0001"],"reviewed_spec_sha256":"aa5c81e38d6de83c86d95f147eb4f7d51fe6bba0f24e70cb1b9fb56ce684481b","reviewed_plan_sha256":"81187a69b62035fd4a4efe00d1b83379fcd590c0497b7594a95082280df16679","request_revision":"747e1ad6b6abe62e42a761b79aae5021a03b073605011fb9ea73ebe0ab6f47cb","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_qa_runner`; `ruff check scripts tests` | 0 | PASS | 52 tests in 1018 s, including an absent base refused as `QA-BASE-MISSING`, an unrelated history refused as `QA-BASE-UNRELATED` and an all-zero base selecting the empty tree | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-002 | observation | The CI, Labeler and Greeting runs of PR 515, 517, 518 and 519 | GitHub Actions jobs API | job `created_at`, `started_at`, `completed_at` and step timings | 0 | PASS | queue 1-3 s, setup 7-19 s, `style-pr` purpose-contract step 50-495 s; no unassigned runner or failed job | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The diff | separate code-reviewer agent | one review round | 0 | PASS | No blocking finding; a timeout cannot be read as an absent base, a non-commit object is refused, CI and shallow clones keep working; one wording point recorded as residual; the reviewer had a shell, so this is an ordinary review | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004 | User answer of 2026-12-12 in this session accepting the SPEC-0299 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003 | User answer of 2026-12-12 in this session accepting the SPEC-0299 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

None remain beyond the operator's decisions.

#### Handoff

##### Promotion Receipt

PRM-001: the [Delegated Development](../../../../.agents/workflows/delegated-development.md)
workflow carries the command-unit rule.

##### Next Owner

The next input is A09-RUNNERS-BOTS.

## 적용과 확인

### 적용 방법

The next pull requests and the P17 push use the named refusals.

### 확인 기준

Evidence is repository-static and read-only hosted CI timing.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0299 Plan](../plan.md) |
| verifies | [SPEC-0299](../spec.md) |

### 외부 근거

The Spec lists the sources.
