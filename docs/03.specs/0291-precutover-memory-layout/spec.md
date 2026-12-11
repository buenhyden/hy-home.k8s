---
title: "Precutover Memory Layout"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0291"
---

# Precutover Memory Layout Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A04A-MEMORY-LAYOUT part 1 of
package `workspace-governance-precutover` 6.1.0: the D16 workspace identity,
the store generation and the shared layout files. The platform owner and
reviewers use it before the merge and the live migration.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-memory-layout.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The three core stores already had the D16 file names and purposes, but no
`identity.json`, no generation and no layout files; the A04 state control was
not bound to any store, the forecast store sat beside the core stores and the
capture spool was `capture-spool/`.

### 본문과 규칙

#### Overview

##### Goal

- Bind every write of the three stores to one workspace identity, its
  current generation and the `active` state.
- Adopt the shared memory contract and record what this workspace
  implements and what is still pending.
- Move the live stores to the new layout once, without changing any row.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and safe and
[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky paths.

##### Consumers

The session capture hooks, session analysis, work observation, the forecast
tool, the operator and the later A04A parts.

#### Scope

##### In Scope

- `scripts/workspace_memory.py`, `scripts/session_capture.py`,
  `scripts/session_analysis.py`, `scripts/work_forecast.py`,
  `scripts/work_observe.py`, the two capture hook adapters, their tests and
  the governance tree check.
- `.agents/config/shared-memory-contract.json` and
  `.agents/config/workspace-runtime-profile.json`, CTX-R009, CTX-R022 and
  the scripts README.
- The one-time migration of the live `.workspace-memory/`, run by the
  operator's agent after the merge from a script that is not tracked.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- the `_workspace` to `.workspace` move and the request brief and question
  ledger location (A04A part 2);
- the common logical core 2.0.0 mapping and `contract_version` in store meta
  (A04A part 3);
- Git history, numbering and P17.

#### Behavior Contract

##### Inputs and Outputs

`identity.json` holds exactly `workspace_id`, `generation`,
`contract_version` `2.0.0`, `state` and `started_at`. A store binds only when
its meta matches purpose, schema, workspace and generation. `state --to`
moves one D16 edge; `identity` reads it.

##### Failure Behavior

A missing identity is `MIGRATION_REQUIRED`; a store of another generation is
`STALE_GENERATION`; a write outside `active` is `WRITE_FENCED`. Nothing
changes on a refusal. A rollback before cleanup restores the generation-0
backups with the identity removed; after new writes it is not automatic.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Every write to the three stores is admitted only in `active` with the identity's workspace and generation, checked after the transaction begins and again before commit; a missing or malformed identity, another generation and an old-generation backup are refused with the store unchanged, and readers prove workspace and generation read-only. |
| AC-0002 | The adopted contract and the runtime profile name the stores, purposes, revisions and pending items the code actually uses, and the forecast store and capture spool use `runtime/` and `spool/capture/`. |
| AC-0003 | The live store moves to generation 1 through maintenance, fenced, verify_only and active, with consistent backups and every non-meta table unchanged by row count and digest. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REHEARSAL | Migration on a disposable copy of the live store | Scratch copy | Local disposable data | Before the live migration | Task Results |
| CHK-REVIEW | Independent review | Diff and migration script | Separate reviewer | Once | Task Results |
| CHK-LIVE | Live migration report | Live store | Operator workspace | After the merge | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A04A-MEMORY-LAYOUT and its designs D04 and D16 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests, rehearsal and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Live migration report |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests |

## 적용과 확인

### 적용 방법

Merge, then run the migration once on the live store with no writer running.

### 확인 기준

The live report and the focused tests are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [SQLite online backup API](https://sqlite.org/backup.html) | Consistent backups of a live database |
