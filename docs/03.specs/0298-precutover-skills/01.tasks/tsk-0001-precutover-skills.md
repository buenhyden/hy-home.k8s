---
title: "Precutover Skills Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0298-TSK-0001"
parent_ids: ["SPEC-0298-PLAN-0001"]
---

# Task: Precutover Skills

## 문서 개요

### 목적과 독자

This Task records A07-SKILLS for the [Plan](../plan.md) and [Spec](../spec.md).
The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 and WORK-002 serve AC-0001 and AC-0002. This Task owns the work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-12 the operator asked to continue with the next input,
A07-SKILLS ("이어서 계속 진행한다."); work starts at `main@eafd28ce`.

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
- **Forbidden Paths**: `.workspace-memory/` contents, the cluster and other
  repositories.
- **Approval Required**: none beyond the operator's request.
- **Static Validation**: the governance validator and staged QA.
- **Live Validation**: native Antigravity skill discovery in an operator
  session.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | completed | none |
| WORK-002 | WORK-002 | platform | in-progress | Reason: the native evidence awaits the operator's acceptance; next owner: platform |

- The installed `skill-creator` procedure was read and applied: each edit
  points to its owner and gives the reason, and the edited skills were
  tested with representative, near-miss and bad-input prompts. Its trigger
  optimization was not run, because every skill is explicit-only and is
  never chosen by relevance; `ecc:skill-create` is not installed here.
- `execution-plan` and `task-breakdown` send independent units to
  current-session native children with disjoint write sets in the task's
  branch or worktree, give a unit its own worktree only when it needs its own
  branch, and rule out API, SDK or CLI worker pools with the reason; asked
  for a pool, the plan says so and uses native children or runs the units in
  sequence. `execution-plan` separates per-unit risk, which the Plan keeps,
  from scored cluster risk, which `risk-report` owns.
- `docs-stage-routing` treats Stage 02 product design and Stage 03 packages as
  temporary, sends a settled fact to its durable owner, links that owner
  rather than a package, and leaves the reserved renumbering to P17.
- `workspace-harness-audit` names the Claude, Codex and Antigravity surfaces,
  the per-task question budget and the same-request handoff by owner, and
  `external-service-contract-audit` rules out starting the whole stack, plain
  secret values and pointing a consumer at another production database or
  the Wiki.
- The Antigravity note states the native skill path, that explicit-only use
  is this repository's policy and not an Antigravity switch, and that no
  rule file is added because the root `AGENTS.md` carries the instructions.
- The seventeen skills, their Codex sidecars and Claude links, explicit-only
  use and k8s-validate stay as they were.
- The evaluation noted that a `work_parallel.py` command unit may run a
  provider CLI as an ordinary command next to the rule that a dispatcher never
  stands one in for a native child; that wording belongs to delegated
  development and is left for A08.

##### Blockers and Decisions

WORK-002 ran in an agent-started Antigravity session on 2026-12-12 (EVD-005).

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002, EVD-003 |
| WORK-002 | [AC-0002](../spec.md#criteria) | PASS | EVD-005 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-12 in this conversation to continue with A07-SKILLS of package workspace-governance-precutover 6.1.0","scope":["SPEC-0298","SPEC-0298-PLAN-0001","SPEC-0298-TSK-0001"],"reviewed_spec_sha256":"99be328ab624d0a419d23cc01107618f0561b7d07adb478b168772aee96a0a2c","reviewed_plan_sha256":"6873eb53c7e6e383962441efcd6d1a6da4a92aca6274bb33647da036635a7c36","request_revision":"b4ec6ffb0b4be7ec9e29f5e5e057525cb785ea7f113246d5fc427f6407179f6f","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `validate-agent-governance.py --root .`; staged QA | 0 | PASS | 17 roles and 17 skills with their sidecars and links unchanged; the edited skills keep their profile | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The edited `execution-plan` and `task-breakdown` and their owner | native child agent of this session, read-only | three prompts: a parallel plan, a risk-scoring near-miss and a request for SDK workers with a worktree each | 0 | PASS | Representative and near-miss passed; the bad input was ruled out but gave no redirect, and four wording gaps (a missing worktree exception and reason in `task-breakdown`, the redirect, the per-unit versus scored risk line) were fixed; one owner wording point was left for A08 | true | none |
| EVD-004 | [AC-0002](../spec.md#criteria) | WORK-002 | observation | An operator-started Antigravity session in this workspace | Antigravity native skill discovery | list the discovered skills and invoke one explicitly | none | NOT_RUN | Needs an Antigravity session that only the operator can start | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-002 | observation | Three print sessions | Antigravity CLI `agy` 1.5.29, print mode, started by the agent with the operator's approval of 2026-12-12 in the throwaway worktree `.worktrees/native-obs` at `main@faa31175` | list the discovered skills and invoke one explicitly | 0 | PASS | The model-visible skill list holds built-in, user and plugin skills but none of the 17 repository skills, all of which are `disable-model-invocation: true`; an explicit `/docs-stage-routing` delivered that SKILL.md body, quoted verbatim ("Read `docs/00.workspace/04.quality/approval-and-safety.md` and the selected role before using this procedure."), so explicit-only skills stay out of automatic selection and load on explicit invocation. Run: `agy -p` listing the skills from loaded context, then `/docs-stage-routing` asking for the first sentence of the injected instructions | true | EVD-004 |

##### Resolution Links

EVD-005 resolves the `NOT_RUN` row EVD-004: the same native observation, now run.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User message of 2026-12-12 in this session approving SPEC-0298 AC-0001 on its recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | pending | EVD-005 | Awaiting the operator's decision | none | platform | none |

##### Remaining Conditions

None remain beyond the operator's decision.

#### Handoff

##### Promotion Receipt

PRM-001: the [Delegated Development](../../../../.agents/workflows/delegated-development.md)
workflow remains the owner the planning skills link.

##### Next Owner

The next input is A08-QUALITY-GIT.

## 적용과 확인

### 적용 방법

Rerun the native observation after an Antigravity client update.

### 확인 기준

Evidence is repository-static, one native child evaluation and the native
Antigravity records.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0298 Plan](../plan.md) |
| verifies | [SPEC-0298](../spec.md) |

### 외부 근거

The Spec lists the sources.
