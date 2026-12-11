---
title: "Precutover Sessions Core"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0293"
---

# Precutover Sessions Core Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A04A-MEMORY-LAYOUT part 3a of
package `workspace-governance-precutover` 6.1.0: the session capture store on
the shared logical core 2.0.0. The platform owner and reviewers use it before
the merge and the live migration.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-sessions-core.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Storage revision 2 kept hook rows, transcript line structure, selected
content, cursors and sessions in K8s-only tables. The shared contract names
core tables and fields, requires a per-field observation record, and forbids
values the source did not give. The operator chose one core event per
transcript line.

### 본문과 규칙

#### Overview

##### Goal

- Store session capture in the core `sessions`, `events`, `capture_cursors`
  and `session_relations` tables with a `field_observations` map per row.
- Keep the meaning of every existing row and move the live store once.
- Admit writes into `.workspace/`, which part 2 had made unroutable.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and safe and
[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky paths.

##### Consumers

The capture hooks, scan, expire, forget and status commands, session
analysis, work observation and the operator.

#### Scope

##### In Scope

- `scripts/session_capture.py`, `scripts/session_analysis.py`,
  `scripts/work_observe.py`, their tests, the runtime profile and CTX-R022.
- The `workspace-boundary` surface route for `.workspace/` and
  `_workspace/` paths, with its router fixtures.
- The one-time migration of the live `sessions.sqlite3`, run after the merge
  from an untracked script.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- the analysis and memory stores on the core (parts 3b and 3c);
- binding scanned transcript lines to a task: hooks carry no admission yet,
  so those fields stay unobserved.

#### Behavior Contract

##### Inputs and Outputs

A hook delivery or a transcript line is one `events` row with a stable ID; a
re-delivery or re-scan stays one row. An edge exists only for a real native
agent ID in a hook payload. Every row's `field_observations` holds exactly
the required keys, `observed` only with a value and evidence, otherwise null
with a reason.

##### Failure Behavior

A malformed observation map is refused. The migration refuses the live path
and rolls back on any count or content mismatch. A rollback before cleanup
restores the generation-1 backup.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Capture writes and reads use only the core tables; separate task bindings in one session stay separate, edges come only from a native agent ID, outcomes and exit codes are never fabricated, metadata outlives expired content, and a malformed observation map is refused. |
| AC-0002 | Structured writes under `.workspace/` are admitted again while a tracked file there still fails the boundary check. |
| AC-0003 | The live store moves to revision 3 and generation 2 with every hook row, transcript line, content part, session and cursor accounted for and every observation map valid. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REHEARSAL | Migration of a real-data copy | Scratch copy | Local disposable data | Before the live migration | Task Results |
| CHK-REVIEW | Independent review | Diff and migration script | Separate reviewer | Once | Task Results |
| CHK-LIVE | Live migration report | Live store | Operator workspace | After the merge | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A04A-MEMORY-LAYOUT, design D16 sections 3 and 3A and the shared contract's capture metadata section define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests, rehearsal and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Live migration report |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Router tests and a write probe |

## 적용과 확인

### 적용 방법

Merge, then migrate the live store once with no writer running.

### 확인 기준

The focused tests, the rehearsal and the live report are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [SQLite JSON functions](https://sqlite.org/json1.html) | JSON columns for observations, cursors and extensions |
