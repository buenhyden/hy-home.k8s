---
title: "Restore Copy and Forecast Check"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0266"
---

# Restore Copy and Forecast Check Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for two limits that the C12 review
found and the user asked to handle on 2026-12-02: a memory restore replaced
the live store without keeping a copy, and the run report opened the
forecast store in a way that applies its schema to whatever file is there.
The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-restore-copy-and-forecast-check.md) owns execution
and evidence.

## 내용 계약

### 입력과 전제

Design D04A requires every store command to prove the file's purpose before
changing it and keeps a restore from losing data silently. Work starts at
`main@6eb5ce13`.

### 본문과 규칙

#### Overview

##### Goal

- A restore over an existing store first copies it to the single file
  `memory.pre-restore.sqlite3`; an existing file there is replaced only when
  it is proven to be this store's own copy.
- The run report opens the forecast store only after a read-only check that
  the file holds exactly the forecast tables.

###### Owning Requirements

[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns deterministic refusal of malformed input and risky paths.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the operator running a restore and the run report.

#### Scope

##### In Scope

- `scripts/workspace_memory.py` restore, `scripts/work_observe.py` forecast
  read, their tests and the restore steps in `scripts/README.md`.

##### Out of Scope

These are out of scope:

- the forecast tool's own store creation and a purpose record for forecast
  stores;
- the Codex limits the user accepted.

#### Behavior Contract

##### Inputs and Outputs

`restore` returns `pre_restore` with the copy's path, or none when no live
store existed. A refused copy stops the restore with
`MEMORY_RESTORE_REFUSED` and both files unchanged. The run report raises
`FORECAST_UNAVAILABLE` for a linked path or a file that is not a forecast
store, with the file unchanged.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | A restore over an existing store leaves a readable copy of the live store at `memory.pre-restore.sqlite3` and refuses, unchanged, when another file holds that path. |
| AC-0002 | The run report refuses a foreign file at the forecast path with `FORECAST_UNAVAILABLE` and leaves it byte-identical, while real forecast stores still pass. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

D04A of the package defines the purpose boundary.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |

## 적용과 확인

### 적용 방법

The store commands apply the checks on every restore and report.

### 확인 기준

All evidence is repository-static; the real stores were read read-only.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
