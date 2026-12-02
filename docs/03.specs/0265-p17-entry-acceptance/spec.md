---
title: "P17 Entry Acceptance"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0265"
---

# P17 Entry Acceptance Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C12-ACCEPT of package
`workspace_governance_precutover_3_2_0_20261201`: the readiness records of
the package inputs C01 to C11 are judged against current evidence, stale
summaries are corrected, and the P17 entry verdict is recorded with every
unmet obligation, its owner and its resume condition. The operator and
reviewers use it before the final cutover.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-p17-entry-acceptance.md) owns execution, the
readiness table and evidence.

## 내용 계약

### 입력과 전제

Design D12 and finding K26-03 found that the readiness record still listed
old blockers and that completed Task state was read as cutover readiness.
Work starts at `main@6316e4ad`. P17 itself, the renumbering and the history
rewrite are not part of this change.

### 본문과 규칙

#### Overview

##### Goal

- Correct stale readiness summaries from current evidence without
  rewriting completed evidence.
- Record each package input with separate implementation, synthetic check,
  recorded observation, current observation and user acceptance fields.
- Keep completed Task state apart from P17 readiness, and record
  `P17_READY` with each unmet required item, its owner and resume condition.
- Fix the D04A breaks that the missing review of the merged C04 change
  found: a backup never replaces a file whose purpose is not proven, and the
  run report binds the analysis store read-only before reading it.

###### Owning Requirements

[REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md)
keeps repository, runtime, hosted and live evidence apart, and
[REQ-0003-FR-0005](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns handoff evidence and limits.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the operator deciding P17 entry and the P17 final cutover.

#### Scope

##### In Scope

- The SPEC-0239 remaining conditions, the observation lines of
  `.claude/provider.md` and `.codex/provider.md`, the Stage 03 README and
  this package.
- `scripts/workspace_memory.py` backup, `scripts/work_observe.py` analysis
  read, their tests, and the dispatcher sentence of
  `.agents/workflows/delegated-development.md`.

##### Out of Scope

These are out of scope:

- P17, renumbering, history rewrite and package removal;
- deleting remote branches;
- new native runs the operator must start;
- edits to hash-pinned pending reference sources such as the SPEC-0223 Task,
  so AGENT-04's ledger closure moves to P17.

#### Behavior Contract

##### Inputs and Outputs

The inputs are the merged packages, the residue ledger, the session capture
and memory stores read read-only, the user timer and the hosted checks. The
output is the readiness table and verdict in the Task.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Stale readiness statements are corrected from current evidence: AGENT-04's resume condition is shown met with its closure handed to P17, the provider notes state the observed hook delivery and SPEC-0239 points to the current verdict, with no completed evidence or pinned source rewritten. |
| AC-0002 | Each package input C01 to C11 is recorded with separate implementation, synthetic check, recorded observation, current observation, independent review, owner and cleanup, and user acceptance fields; every hook and skill inventory row has a disposition; and completed Task state is kept apart from P17 readiness. |
| AC-0003 | `P17_READY` is recorded with every unmet required item, its owner and its resume condition, and P17 is not started. |
| AC-0004 | A memory backup refuses to replace a target whose purpose or workspace is not proven, and the run report refuses a foreign analysis file before any connection changes it, each leaving the file unchanged. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-OBS | Current readings of capture, stores, timer, skills, ledger and remote state | Local stores and Git | Local runtime, read-only | Once | Task Results |
| CHK-REVIEW | Independent read-only check of the verdict and closure | The uncommitted change | Native reviewer | Once | Task Results |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-DOCS | Ledger, profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

D12 of the package defines the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read-only observation |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |
| [REQ-0003-FR-0005](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |

## 적용과 확인

### 적용 방법

The operator reads the Task's readiness table before entering P17.

### 확인 기준

Current observations are read-only reads of local stores; no cluster was
contacted and no provider run was started.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
