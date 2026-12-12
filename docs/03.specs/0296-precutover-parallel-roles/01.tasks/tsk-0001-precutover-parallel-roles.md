---
title: "Precutover Parallel Roles Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0296-TSK-0001"
parent_ids: ["SPEC-0296-PLAN-0001"]
---

# Task: Precutover Parallel Roles

## 문서 개요

### 목적과 독자

This Task records A05-PARALLEL-ROLES for the [Plan](../plan.md) and
[Spec](../spec.md). The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 to WORK-004 serve AC-0001 to AC-0004. This Task owns the work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-12 the operator asked to continue ("이어서 계속 진행한다.")
after A04A, approved all 17 Antigravity projections including
governance-steward's, and work starts at `main@73ba6279`.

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
- **Forbidden Paths**: `.workspace-memory/` contents (read only for the
  native record), the cluster and other repositories.
- **Approval Required**: the operator's approval of the governance-steward
  projection, given on 2026-12-12.
- **Static Validation**: focused tests, the governance and document
  validators and suites, Ruff and staged QA.
- **Live Validation**: native child records in the capture store.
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

- WORK-001 and WORK-002 ran as two native Claude children of this session
  with disjoint write sets in one worktree. Child A bound
  `scripts/work_parallel.py` to the workspace identity: a run starts only
  under `active` and records its ID and generation; the identity is re-read
  before a worker launches, immediately before a unit's patch is written,
  immediately before the candidate is written and after the integration
  check, so a fence or a rotated generation ends the unit refused or the
  integration in error, never completed. Child B wrote 17 projections in
  `.agents/agents/` (name, description, `mainAgent: false`,
  `subagent: true`, a body that reads the common role), a binding with only
  documented fields, and `validate_antigravity_projections`.
- Child B's first write was refused by the request guard because a new
  request had been bound before the parent handed it back; it stopped
  rather than work around the guard, and the parent collected that result
  as blocked. Its later writes needed a route for `.agents/agents/` and a
  Stage 99 home: the `agent-shared` route gained `agents`, the
  `common/provider-native-metadata` profile now also covers
  `.agents/agents/*.md` with `mainAgent` and `subagent` as boolean
  constants, two key entries were added, and the schema's key pattern now
  allows camelCase after a lowercase first letter.
- The parent updated `.agents/workflows/delegated-development.md` (what a
  child inherits, the generation fence, the explicit handover to a fresh
  Antigravity child) and the key contract test's expected keys.
- An independent review (EVD-004) found no blocking defect; three timing
  gaps in the runner and a loose boolean comparison in the validator were
  fixed in a second parallel round, and the provider note now says the
  read class of `run_command` is advisory.
- Antigravity does not enforce a permission ceiling from these files: their
  tool, command-policy and skill values are undocumented and left out, and
  a child takes its parent's tools. After an automated security review
  (EVD-008) the projections fail closed: `subagent` follows the permission
  class, so the eight roles whose class cannot mutate are `false` until
  their scope binds explicit tools, and the validator refuses `true` for
  them. Stage 99 now accepts a bare boolean for a key whose key-table type
  is boolean, so `subagent` is no longer a profile constant.

##### Blockers and Decisions

WORK-004 ran in an agent-started Antigravity session on 2026-12-12 (EVD-009).

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002, EVD-004 |
| WORK-002 | [AC-0002](../spec.md#criteria) | PASS | EVD-006, EVD-007, EVD-008 |
| WORK-003 | [AC-0003](../spec.md#criteria) | PASS | EVD-003 |
| WORK-004 | [AC-0004](../spec.md#criteria) | PASS | EVD-009 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-12 in this conversation to continue with A05-PARALLEL-ROLES of package workspace-governance-precutover 6.1.0, and the approval of all 17 Antigravity projections","scope":["SPEC-0296","SPEC-0296-PLAN-0001","SPEC-0296-TSK-0001"],"reviewed_spec_sha256":"a80e7417012c048f6ec89b2e0dc376b8a32d2a494e369e5fe154a2fd5a5ba889","reviewed_plan_sha256":"23a137915dd8f48ac9fd53fd25dfa7642a996ff1b6f60bbe88b04b16506c9f83","request_revision":"2941db33c7a9f07d759dd133bd49e7e3e9f0f872d16bc3a23d6d389832ef9aec","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_work_parallel`; `ruff check scripts tests` | 0 | PASS | 54 runner tests, including a fence at claim, before a worker launches, before a patch write, before the candidate write and after the integration check | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria) | WORK-003 | observation | The capture store's `SubagentStart` and `SubagentStop` rows and `session_relations` for this session | Claude Code native subagents and the capture hooks | read-only query of `events` and `session_relations` | 0 | PASS | Round 1: child A 22:40:53.126 to 22:43:42 and child B 22:40:53.260 to 22:44:41 UTC under one parent session, overlapping about 2 min 49 s, with one native relation each; child A completed, child B was blocked by the request guard and later resumed. Round 2 (review fixes): child A 23:16:39.185 to 23:17:43 and child B 23:16:39.619 to 23:17:05, overlapping about 25 s. The parent integrated both rounds and ran the checks itself | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The diff, the projections and the binding | separate code-reviewer agent | one review round, the fixes in round 2 and the EVD-002 commands | 0 | PASS | No blocking finding; three runner timing gaps, a loose boolean check and an unstated advisory classification fixed. The reviewer had a shell, so this is an ordinary review, not a verified read-only boundary | true | none |
| EVD-005 | [AC-0004](../spec.md#criteria) | WORK-004 | observation | An operator-started Antigravity session in this workspace | Antigravity native subagents and the capture hooks | two independent children of one parent, then the same read-only query | none | NOT_RUN | Needs an Antigravity session that only the operator can start | true | none |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-002 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_frontmatter_key_contract`; `run-contract-tests.py --suite agent-governance`; `validate-agent-governance.py`, `validate-document-contract-registry.py --mode strict`, strict markdown profiles on the projections | 0 | PASS | 52 key-contract tests, agent-governance 114, 17 roles, 539 registry paths, 0 profile violations | true | none |
| EVD-007 | [AC-0002](../spec.md#criteria) | WORK-002 | review | The diff, the projections and the binding | separate code-reviewer agent | one review round, the fixes in round 2 and the EVD-002 commands | 0 | PASS | No blocking finding; three runner timing gaps, a loose boolean check and an unstated advisory classification fixed. The reviewer had a shell, so this is an ordinary review, not a verified read-only boundary | true | none |
| EVD-008 | [AC-0002](../spec.md#criteria) | WORK-002 | review | The pushed commit of PR 515 | automated security review (security-guidance plugin) and the EVD-006 commands | commit security review; `validate-agent-governance.py`, agent-governance and key-contract tests, `validate-document-contract-registry.py --mode strict`, strict markdown profiles | 0 | PASS | One finding: read-only and orchestration projections were invocable with the parent's tools. Fixed: `subagent` follows the class, the validator refuses `true` for a non-mutating role without bound tools; 124 tests, 17 roles, 559 registry paths and 0 profile violations pass | true | none |
| EVD-009 | [AC-0004](../spec.md#criteria) | WORK-004 | observation | One parent conversation `43a44d74` | Antigravity CLI `agy` 1.5.29, print mode, started by the agent with the operator's approval of 2026-12-12 in the throwaway worktree `.worktrees/native-obs` at `main@faa31175` | two independent children of one parent, then the same read-only query | 0 | PASS | One `invoke_subagent` turn launched child A (`a07b0c9d`, 10:44:06Z to 10:44:14Z) and child B (`51343391`, 10:44:06Z to 10:44:13Z) by their own transcript timestamps; both returned and the parent integrated both answers; neither child wrote a file. The custom projections it can invoke are exactly the nine with `subagent: true`. Run: `agy -p` asking for two `self` children in parallel, each answering without tools; child transcripts under `~/.gemini/antigravity-cli/brain/` | true | EVD-005 |

##### Resolution Links

EVD-009 resolves the `NOT_RUN` row EVD-005: the same native observation, now run.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004 | User message of 2026-12-12 in this session approving the SPEC-0296 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-006, EVD-007, EVD-008 | User message of 2026-12-12 in this session approving the SPEC-0296 criteria on their recorded evidence | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003 | User message of 2026-12-12 in this session approving the SPEC-0296 criteria on their recorded evidence | user | platform | none |
| [AC-0004](../spec.md#criteria) | accept | pending | EVD-009 | Awaiting the operator's decision | none | platform | none |

##### Remaining Conditions

None remain beyond the operator's decision.

#### Handoff

##### Promotion Receipt

PRM-001: the [Delegated Development](../../../../.agents/workflows/delegated-development.md)
workflow carries the inheritance and generation rules.

##### Next Owner

The next input is A06-HOOKS.

## 적용과 확인

### 적용 방법

Rerun the native observation after an Antigravity client update.

### 확인 기준

Evidence is repository-static plus the native Claude and Antigravity records.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0296 Plan](../plan.md) |
| verifies | [SPEC-0296](../spec.md) |

### 외부 근거

The Spec lists the sources.
