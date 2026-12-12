---
title: "Precutover Forecast"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0301"
---

# Precutover Forecast Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A10-FORECAST-OBSERVABILITY of
package `workspace-governance-precutover` 6.1.0: the forecast store is bound
to the workspace identity and generation, reports never write, and a cold
start is stated. The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-forecast.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

A04A bound the memory, session and analysis stores to the workspace
generation but left the forecast store unbound; its reports applied the
schema to an existing store, and its CLI resolved the store from the working
directory rather than the canonical root.

### 본문과 규칙

#### Overview

##### Goal

- Admit a forecast write only while the identity is active at the store's
  generation.
- Let `list`, `score` and the observer read without creating, migrating or
  binding a store.
- State a cold start instead of implying a calibration.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky
paths.

##### Consumers

The forecaster CLI, `work_observe.py` and the P17 reset.

#### Scope

##### In Scope

- `scripts/work_forecast.py`, `scripts/work_observe.py` and their tests.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- moving, copying or deleting the live store, which P17 replaces;
- a new predictor, a paid analysis call or a hot-hook analysis;
- the Antigravity native session, which only the operator can start.

#### Behavior Contract

##### Inputs and Outputs

A write path admits through the workspace identity at the store's binding; a
report opens the store read-only; `score` carries `generation` and
`cold_start`.

##### Failure Behavior

A fenced, missing or rotated identity refuses a write with
`FORECAST_IDENTITY`; a missing store is reported empty and is not created.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Every forecast write is admitted only while the identity is active at the generation the store is bound to, checked after the transaction begins and again before commit; a fenced or rotated identity and a missing identity refuse. |
| AC-0002 | `list`, `score` and the observer never create, migrate or bind a store and open it read-only, the store resolves from the canonical root, and `score` states the generation and a cold start; quantile order and the descriptive-only score are unchanged. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A10-FORECAST-OBSERVABILITY and design D16 define the
scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |

## 적용과 확인

### 적용 방법

Merge; the next forecast write uses the binding.

### 확인 기준

The tests and the review are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
