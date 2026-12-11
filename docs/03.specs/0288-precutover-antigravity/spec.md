---
title: "Precutover Antigravity"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0288"
---

# Precutover Antigravity Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A03-NATIVE part 2 of package
`workspace-governance-precutover` 6.1.0: the Antigravity surface. The platform
owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-antigravity.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Antigravity reads the root `AGENTS.md`, `.agents/rules/*.md` and
`.agents/hooks.json`, and sends one JSON event per hook on stdin. The write
guard and the request store know only Claude and Codex.

### 본문과 규칙

#### Overview

##### Goal

- Run Antigravity tool calls that write or execute through the same write
  guard, answering `deny` on any refusal or adapter failure.
- Take a request from Antigravity without treating every model call as one.
- Register only implemented handlers and route Antigravity to the folder
  rules it does not discover.

###### Owning Requirements

[REQ-0003-FR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps provider adapters to native syntax and
[REQ-0003-FR-0008](../../01.requirements/0003-workspace-agent-governance-platform.md) admits only current provider surfaces.

##### Consumers

Antigravity sessions in this workspace, the write guard and the operator.

#### Scope

##### In Scope

- `scripts/antigravity_hook.py`, the `antigravity` provider in the write guard
  and the request store, `.agents/hooks.json`, the Antigravity block of the
  root `AGENTS.md`, `.agents/providers/antigravity/provider.md` and its
  provider profile route, the governance owner check, the surface routes and
  their tests.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- role projections under `.agents/agents/` and the registry provider enum,
  owned by A05;
- native rules under `.agents/rules/`, owned by A07;
- capture of Antigravity transcripts, owned by A04;
- native observation, which needs an operator-started session.

#### Behavior Contract

##### Inputs and Outputs

`PreToolUse` for `write_file`, `edit_file` and `run_command` answers
`{"decision": "allow"}` or `{"decision": "deny", "reason": ...}`;
`intake` answers `{}` and, like `pre-tool`, takes a new request only when
the user input differs from the current one.

##### Failure Behavior

A rollback is a revert of the commits; removing `.agents/hooks.json` stops
Antigravity from calling the adapter.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | A guarded Antigravity call reaches the write guard as provider `antigravity` and is allowed only when the guard admits it; a refusal, a timeout, an unguarded or malformed call, an unreadable event and a missing or ambiguous workspace each answer `deny`. |
| AC-0002 | A changed user input takes a new request that must be briefed before a write, the event comes from the registered command rather than the payload, and the native files register only the implemented handlers, admitted by the governance owner check. |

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
| [REQ-0003-FR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0008](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests |

## 적용과 확인

### 적용 방법

An operator-started Antigravity session supplies the native observation.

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
| [Antigravity hooks](https://antigravity.google/docs/hooks) | Hook layout, matcher, events and decisions |
