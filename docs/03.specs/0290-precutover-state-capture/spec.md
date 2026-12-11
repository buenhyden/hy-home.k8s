---
title: "Precutover State Capture"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0290"
---

# Precutover State Capture Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A04-MEMORY-SESSIONS part 2 of
package `workspace-governance-precutover` 6.1.0: the store state control and
Antigravity session capture. The platform owner and reviewers use it before
the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-state-capture.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The stores had no state control for the D16 transition, and session capture
accepted only Claude and Codex. No Antigravity JSONL transcript exists on the
operator host, so its row schema is unobserved.

### 본문과 규칙

#### Overview

##### Goal

- Admit work only in the state, workspace and generation that allow it.
- Capture Antigravity lifecycle rows in the shared store without guessing
  unobserved fields or keeping prompt text.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and safe and
[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky paths.

##### Consumers

The A04A layout move, the session capture hooks and the operator.

#### Scope

##### In Scope

- `scripts/workspace_memory.py` (`admit`, `transition`),
  `scripts/session_capture.py`, their tests, `.agents/hooks.json`,
  CTX-R009 and CTX-R022 and the Antigravity provider notes.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- binding the states to the real store identity and the three-store layout,
  owned by A04A;
- Antigravity transcript content, until an installed row schema is observed.

#### Behavior Contract

##### Inputs and Outputs

`admit` returns an empty binding or a verification binding without the token
and refuses with `STATE_DISALLOWED`, `WRITE_FENCED`, `STALE_GENERATION` or
`VERIFY_TOKEN_INVALID`. An Antigravity `SessionStart` or `Stop` records one
row; other events and unmatched workspaces are ignored.

##### Failure Behavior

A rollback is a revert of the commits.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Only an `active` store admits a normal writer; the other states, an old or missing generation, another workspace, owner work without the owner and an invalid, expired or out-of-scope verification token are refused, and only D16 edges move the state. |
| AC-0002 | An Antigravity hook payload maps to the common envelope with the workspace chosen by canonical root, the prompt kept only as a digest and parent and exit status unobserved; capture records `SessionStart` and `Stop` only and keeps no transcript content. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A04-MEMORY-SESSIONS and its designs D04 and D16 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests |

## 적용과 확인

### 적용 방법

Start an Antigravity session in this workspace to observe capture.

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
| [Antigravity hooks](https://antigravity.google/docs/hooks) | Hook events and payload fields |
