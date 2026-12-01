---
title: "Native Delegation"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0254"
---

# Native Delegation Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C03-PARALLEL of package
`workspace_governance_precutover_3_2_0_20261201`: model work is delegated to
the current session's native subagents instead of headless CLI workers. The
platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-native-delegation.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

Finding K26-01 reports that `scripts/work_parallel.py` provider units start
`claude -p` and `codex exec` as separate processes, which the current
requirement replaces with native delegation in the subscribed session. The
earlier Claude CLI overlap of 12.34 s (SPEC-0235) stays as evidence of that
route, not of native delegation. Work starts at `main@e6db9857`.

### 본문과 규칙

#### Overview

##### Goal

- `scripts/work_parallel.py` runs command units only; a plan that names a
  provider is refused. The provider argv, the CLI result parsing, the
  provider containment and the cost fields are removed with their tests.
- `.agents/workflows/delegated-development.md` states the native delegation
  procedure: units with owners, dependencies, disjoint write sets, outputs
  and checks; provider-issued child IDs, start and end, results and changed
  paths collected by the parent; no script stand-in and no dollar control.
- The provider notes and other current documents point to that procedure;
  legitimate non-worker CLI uses and dated observations stay.
- One parent runs two independent units as native children whose run times
  overlap, and integrates their results.

###### Owning Requirements

[REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns delegation and handoff semantics, and
[REQ-0003-FR-0030](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns tracing tooling to current consumers.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the parent sessions that delegate work, the role
projections, `scripts/work_parallel.py` and `scripts/work_observe.py`, and
their suites.

#### Scope

##### In Scope

- The provider-unit code and tests, the delegation procedure, the provider
  notes and current documents, residue W10-H02, and the native observation.

##### Out of Scope

These are out of scope:

- the skill consumers (C03A);
- command-unit behavior, admission, leases, fencing, cancellation and
  integration;
- a Codex-side observation, which needs a Codex session.

#### Behavior Contract

##### Inputs and Outputs

A plan with command units runs as before. A plan that names `provider` stops
with `PARALLEL_PLAN`. Native children are started and joined by the parent.

##### Failure Behavior

A surface without native delegation runs its units in sequence. A rollback
is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The provider-unit route is removed with no remaining consumer, a provider plan is refused, and the command-unit suites pass. |
| AC-0002 | The delegation procedure and the current documents describe native delegation without a dollar control, keeping non-worker CLI uses and dated observations. |
| AC-0003 | Under one Claude parent, two native children with provider-issued IDs ran with overlapping times, and the parent integrated their results; the Codex side stays unobserved. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regression | Tests | Repository static | Once | Task Results |
| CHK-SUITE | Selected suites and searches | Working tree | Repository static | Once | Task Results |
| CHK-NATIVE | Native parent and children | This session | Provider runtime | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

SAFE-R018 and SAFE-R019 own the execution controls.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0030](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and suites |
| [REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Document checks |
| [REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Native observation |

## 적용과 확인

### 적용 방법

Delegating sessions follow the procedure; command plans still use the
dispatcher.

### 확인 기준

The native evidence comes from this Claude session; the rest is
repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
