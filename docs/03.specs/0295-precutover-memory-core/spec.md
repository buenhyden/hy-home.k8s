---
title: "Precutover Memory Core"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0295"
---

# Precutover Memory Core Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A04A-MEMORY-LAYOUT part 3c of
package `workspace-governance-precutover` 6.1.0: the workspace memory store
on the shared logical core 2.0.0. The platform owner and reviewers use it
before the merge and the live migration.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-memory-core.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Storage revision 2 kept memories, revisions and conflicts in K8s-only
tables, with source refs inside each revision. The shared contract names
the memory core tables.

### 본문과 규칙

#### Overview

##### Goal

- Store workspace memory in the core `memory_records`, `memory_revisions`,
  `memory_conflicts` and `memory_sources` tables and the `memory_usage` view.
- Keep every memory behaviour and move the live store once.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and safe and
[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky paths.

##### Consumers

Every memory command, session analysis promotion and the operator.

#### Scope

##### In Scope

- `scripts/workspace_memory.py`, its tests and the analysis test helpers,
  the runtime profile and CTX-R009.
- The one-time migration of the live `memory.sqlite3`, run after the merge
  from an untracked script.
- This package and its row in the Stage 03 README.

##### Out of Scope

The other two stores, already on the core.

#### Behavior Contract

##### Inputs and Outputs

A revision stores a canonical envelope of body, owner and source refs with
the idempotency key that wrote it; each source ref is a `memory_sources` row
written in the same transaction; `memory_usage` equals `usage`.

##### Failure Behavior

The migration refuses the live path and rolls back on any count, body digest
or usage difference. A rollback before cleanup restores the fresh
generation-3 backup taken by the live run.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Memory reads and writes use only the core tables; write, CAS, conflicts, eligibility review, erase (including its sources), backup, restore and usage keep their meaning, and the usage view equals `usage`. |
| AC-0002 | The live store moves to revision 3 and generation 4 with every memory, revision and source accounted for, usage unchanged, and a write that still fits its size limit. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REHEARSAL | Migration of a real-data copy with size and a write | Scratch copy | Local disposable data | Before the live migration | Task Results |
| CHK-REVIEW | Independent review | Diff and migration script | Separate reviewer | Once | Task Results |
| CHK-LIVE | Live migration report | Live store | Operator workspace | After the merge | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A04A-MEMORY-LAYOUT, design D16 section 3 and the shared contract's memory store section define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests, rehearsal and review |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Live migration report |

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
| [SQLite views](https://sqlite.org/lang_createview.html) | The read-only usage view |
