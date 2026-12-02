---
title: "Native Unit Start"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0262"
---

# Native Unit Start Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the follow-up to SPEC-0261 that the operator asked for on
2026-12-02: a native delegated unit's start is captured from the provider,
so its setup time is measured, and its queue time is classified as not
applicable instead of unmeasured. The platform owner and reviewers use it
before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-native-unit-start.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

SPEC-0261 left a native unit's queue and setup times null because the
provider reported neither. Claude Code 2.1.334 offers a `SubagentStart` hook
event with the parent session and the child's agent ID; Codex has no such
event. A native child starts directly in the parent session, so no queue
exists. Work starts at `main@3072a4ea`.

### 본문과 규칙

#### Overview

##### Goal

- Claude's `SubagentStart` runs the session capture adapter, which records
  one parent pointer row with the child's agent ID and no content.
- The run observation reports each native unit's launch time and its setup
  time from launch to first activity, and classifies queue time as not
  applicable.
- Forgetting a child also removes its start row; Codex stays unchanged and
  its setup stays unmeasured with a reason.

###### Owning Requirements

[REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md)
keeps evidence classes apart, and
[REQ-0003-FR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md)
keeps provider adapters to native differences.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the operator reading run facts, the session capture
store and the agent governance check.

#### Scope

##### In Scope

- The Claude hook registration and adapter, the capture hook, its forget,
  the governance check, the run observation, their tests, the Claude
  provider note and CTX-R022.

##### Out of Scope

These are out of scope:

- Codex hooks, which have no such event;
- capturing any prompt or content on start;
- new stores.

#### Behavior Contract

##### Inputs and Outputs

A `SubagentStart` with a valid agent ID records one row on the parent; an
invalid or missing ID or a forgotten child records nothing. The observation
reads that row read-only; a missing start leaves setup null with its reason.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Claude's `SubagentStart` runs only the capture adapter, which records one parent row with the child's agent ID and no content, ignores an invalid ID or forgotten child, and is removed when the child is forgotten; the governance check admits it for Claude only. |
| AC-0002 | The run observation reports each native unit's launch and setup time where the start is recorded, null with a reason otherwise, and classifies queue time as not applicable. |
| AC-0003 | The running Claude session delivered `SubagentStart` to the capture adapter, and the provider note records that observation. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-LIVE | Live delivery of the new event | This Claude session and the capture store | Provider runtime | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

Design D09 of the package and the operator's request define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and live run |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Live observation |

## 적용과 확인

### 적용 방법

The capture records starts on every Claude sub-agent; the operator reads
them through the run observation.

### 확인 기준

The live delivery is a provider runtime observation; the rest is
repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
