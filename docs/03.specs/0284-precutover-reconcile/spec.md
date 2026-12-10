---
title: "Precutover Reconcile"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0284"
---

# Precutover Reconcile Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt A01-RECONCILE of package
`workspace-governance-precutover` 6.0.0. The platform owner and reviewers use
it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-reconcile.md) owns the
reconciliation tables and evidence.

## 내용 계약

### 입력과 전제

The fourteen earlier inputs C01 to C12, C02A and C03A were entered and
accepted; P17 has not run. The package audited `main@864d04ea`; work starts
at `main@615c8ab6`.

### 본문과 규칙

#### Overview

##### Goal

- Record which earlier results are preserved and which new differences the
  later prompts A02 to A13 and P17 must close, without re-running completed
  work.
- Inventory the Git refs, open pull requests, stashes, worktrees and
  temporary-path consumers that A04A and A12 need.
- Record the question state and the order of the next inputs.

###### Owning Requirements

[REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps evidence kinds apart and
[REQ-0003-FR-0005](../../01.requirements/0003-workspace-agent-governance-platform.md) owns handoff evidence and limits.

##### Consumers

The consumers are the prompts A02 to A13 and P17 of the package, and the
operator.

#### Scope

##### In Scope

- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- code, configuration, manifest or cluster changes;
- renumbering, Git history reset, the `_workspace` move and any P17 step.

#### Behavior Contract

##### Inputs and Outputs

The Task tables are the output; later prompts read them as their starting
state.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each of the fourteen earlier inputs has a preserved scope, its evidence and the difference left for a named later prompt, with file presence, implementation, test, native observation and acceptance kept apart. |
| AC-0002 | The refs, open pull requests, stashes, worktrees, temporary-path consumers and question state are listed from observation, and no step of P17 runs. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-OBS | Read-only Git and GitHub observation | Local checkout, `origin` | Repository and hosted read | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompt A01-RECONCILE, its decisions Q01, Q11 and Q12 and the
package's K8s audit define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |
| [REQ-0003-FR-0005](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read-only observation |

## 적용과 확인

### 적용 방법

Each later prompt starts from the Task tables and updates its own package.

### 확인 기준

Evidence is repository-static and read-only Git and GitHub observation.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Git worktree](https://git-scm.com/docs/git-worktree) | Linked worktrees share one common directory |
