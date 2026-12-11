---
title: "Precutover Memory Read"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0289"
---

# Precutover Memory Read Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A04-MEMORY-SESSIONS part 1 of
package `workspace-governance-precutover` 6.1.0: read-path safety of the
shared SQLite stores. The platform owner and reviewers use it before the
merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-memory-read.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

A hot journal made `_read_identity` reopen any store read-write before its
purpose and workspace were known, and the observation readers queried the
capture and analysis stores without proving they belong to this workspace.

### 본문과 규칙

#### Overview

##### Goal

- Never open an unknown or foreign store read-write; leave a hot journal
  untouched until an explicit recovery of an owned store.
- Prove a store's purpose, schema and workspace read-only before any read.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and safe and
[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky paths.

##### Consumers

Every reader of the memory, capture and analysis stores and the operator.

#### Scope

##### In Scope

- `scripts/workspace_memory.py` (`_read_identity`, `verify_store`,
  `recover_store`, the `recover` command), `scripts/work_observe.py`,
  `scripts/session_analysis.py` and their tests.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- the common state control, Antigravity transcripts and the envelope
  mapping, owned by A04 part 2;
- the shared three-store layout and generation, owned by A04A.

#### Behavior Contract

##### Inputs and Outputs

A hot journal yields `MEMORY_RECOVERY_REQUIRED`; `workspace_memory.py recover
--file <store> --purpose <purpose>` rolls an owned store back and verifies
it. Readers refuse a foreign store with `CAPTURE_UNAVAILABLE` or
`ANALYSIS_UNAVAILABLE`, the file unchanged.

##### Failure Behavior

A rollback is a revert of the commits.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | A hot journal leaves the store and journal byte-identical and refuses the read until an explicit recovery of the owned store, which then reads the kept record. |
| AC-0002 | `verify_store` refuses another purpose, schema or workspace without writing, and the capture and analysis readers refuse a foreign store unchanged before any query. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A03-NATIVE and its design D03 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests |

## 적용과 확인

### 적용 방법

Run `recover` only with no writer running, after reading the refusal.

### 확인 기준

Evidence is repository-static until that session runs.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [SQLite atomic commit](https://www.sqlite.org/atomiccommit.html) | Why a read-only open cannot roll back |
