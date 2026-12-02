---
title: "Run Observation Links"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0261"
---

# Run Observation Links Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C09-OBSERVABILITY of package
`workspace_governance_precutover_3_2_0_20261201`: the run observation joins
native delegated units with their measured and unmeasured times, the
session analysis status reads the live timer instead of dated notes, and the
forecast stays a probability, never a deadline that cuts scope. The platform
owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-run-observation-links.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Finding K26-03 and design D09 ask that the existing P30, P50 and P80
forecasts and the run observation stay, that native units and queue, setup
and execution fields be linked, that the scheduled analysis show its actual
success, failure and backlog instead of a passed due date, that old Specs
and Git history not be required inputs, and that probability forecasts stay
separate from runtime limits. Work starts at `main@5d375fc6`.

### 본문과 규칙

#### Overview

##### Goal

- `work_observe.py report --session` lists the native child units of a
  parent session from the session capture store with start, end and
  execution time, and leaves queue and setup null as unmeasured.
- Parallel runs carry the same normalized timing fields.
- `session_analysis.py status` reads this clone's timer from systemd and
  separates scheduled from manual runs and reports the backlog; an
  unreadable timer is unobserved, never success.
- SDLC-R038 states that a forecast never cuts scope and that runtime
  timeouts, retries, queue and capacity limits and loop bounds are separate.

###### Owning Requirements

[REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md)
keeps evidence classes apart, and
[REQ-0003-FR-0021](../../01.requirements/0003-workspace-agent-governance-platform.md)
requires basis and observation time.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the operator reading run facts and the Tasks that cite
forecast and observation records.

#### Scope

##### In Scope

- `scripts/work_observe.py`, `scripts/session_analysis.py` status, their
  tests, `scripts/README.md` and SDLC-R038.

##### Out of Scope

These are out of scope:

- new stores, hooks or provider settings;
- changing the forecast model or its scoring;
- installing, starting or changing systemd units.

#### Behavior Contract

##### Inputs and Outputs

The observation reads the capture store read-only and never opens a
transcript. A child not yet scanned has null times, not zero. The status
reads systemd with bounded calls and reports a failed read as unobserved.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The observation report lists native child units with start, end and execution time, null queue and setup with reasons, null times for an unscanned child, and normalized timing for parallel runs, without reading a transcript; the existing report is unchanged without `--session`. |
| AC-0002 | The analysis status reports the live timer's last and next firing and result, the last scheduled and manual runs, failures since the last success and the backlog, and an unreadable timer is unobserved. |
| AC-0003 | SDLC-R038 keeps the forecast a probability that never cuts scope and separates runtime limits; no forecast or observation input requires an old Spec or Git history. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-LIVE | Real read-only runs of both commands | Local stores and user systemd | Local host | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

D09 of the package and finding K26-03 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and live run |
| [REQ-0003-FR-0021](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and live run |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Review and search |

## 적용과 확인

### 적용 방법

The operator runs both commands read-only when reading run facts.

### 확인 기준

The live runs are local host observations; the rest is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
