---
title: "Precutover Native Intake"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0287"
---

# Precutover Native Intake Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt A03-NATIVE of package
`workspace-governance-precutover` 6.1.0, part 1: the request handoff and the
task question ledger. Part 2 adds Antigravity. The platform owner and reviewers use it
before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-native-intake.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

`scripts/request_brief.py` refuses a recorded brief when the origin branch or
policy moves, so a normal move of the same request to a task worktree forces
a new user request. No machine value owns the per-task question budget, and
the receipt lock imports `fcntl` unconditionally.

### 본문과 규칙

#### Overview

##### Goal

- Hand the same request to an owned task branch or worktree without a new
  request, and refuse every move that could widen authority.
- Own the question budget in one machine value and spend it per task.
- Keep the receipt lock working where `fcntl` is missing.

###### Owning Requirements

[REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps the explicit approval boundary and
[REQ-0003-FR-0011](../../01.requirements/0003-workspace-agent-governance-platform.md) bounds repeated agent execution and resume.

##### Consumers

The provider write guard, the request-intake hooks, the model that records a
brief, and the operator.

#### Scope

##### In Scope

- `scripts/request_brief.py`, its tests, the interaction policy and its
  schema, the SDLC intake subsection, the ownership register row and the
  surface route.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope for part 2 of A03:

- Antigravity native files, the third provider in the registry enum and
  schema, its write-guard adapter, and its native observation and sandbox.

These are out of scope for other reasons:

- a write guard that maps an exhausted question to file paths, which needs
  the path set of each question;
- a separate `request-intake.md` file; the meaning lives in the existing SDLC
  policy, so no new physical file was added.

#### Behavior Contract

##### Inputs and Outputs

`request_brief.py handoff --request <id> --to <worktree>` and
`request_brief.py question reserve|emit|answer|release|status --request <id>` print a PASS line
or JSON, or `[FAIL] <code>: <detail>` with exit 1.

##### Failure Behavior

A rollback is a revert of the commits; the receipt store keeps working
because the new fields are additive.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | A handoff to an owned worktree keeps the request, needs the brief shown again and admits the first change after the origin moves; a foreign workspace, the trunk, a detached or elsewhere-checked-out branch, a superseded request and a wider scope are refused. |
| AC-0002 | Policy 2.0.0 sets five question items per task; the items of one emission are reserved all or none, an emit retry and a resend spend nothing, only a reservation confirmed never shown is released, an unconfirmed one stays counted, an answered item is refused, child and resumed questions count against the same task, and a malformed or permissive policy is an error. |
| AC-0003 | The lock falls back to `msvcrt` with a bounded wait when `fcntl` is missing, shown with a stand-in module and never claimed as native Windows support, and the existing intake, record, admission and write-guard regressions still pass. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review of the trust boundary | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A03-NATIVE and its design D03 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0011](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests |
| [REQ-0003-FR-0011](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests |

## 적용과 확인

### 적용 방법

The operator or the model runs `handoff` after creating a task worktree and
before recording the brief there.

### 확인 기준

Evidence is repository-static; native observation in a live session is
separate.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [git-worktree](https://git-scm.com/docs/git-worktree) | Linked worktrees and branch checkout uniqueness |
| [Python msvcrt](https://docs.python.org/3/library/msvcrt.html) | File locking where fcntl is missing |
