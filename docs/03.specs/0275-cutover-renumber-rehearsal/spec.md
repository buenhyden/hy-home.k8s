---
title: "Cutover Renumber Rehearsal"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0275"
---

# Cutover Renumber Rehearsal Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for the operator's request of
2026-12-02 to build the P17 renumbering tool and run the full isolated
rehearsal that design D12 item 7 requires before P17. The platform owner and
reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-cutover-renumber-rehearsal.md) owns the
rehearsal record and evidence.

## 내용 계약

### 입력과 전제

ADR-0068 admits a one-time cutover only through an exact
`--cutover-candidate` record. Until now no tool produced that record and no
rehearsal renumbered this tree. Work starts at `main@8f300a84`. The real
tree is not renumbered; P17 performs the cutover.

### 본문과 규칙

#### Overview

##### Goal

- Build `scripts/cutover_renumber.py`, which builds the final-baseline
  candidate in a separate worktree and writes the exact cutover record.
- Rehearse the full cutover on an isolated copy of this tree and report what
  P17 still needs.

###### Owning Requirements

[REQ-0003-FR-0023](../../01.requirements/0003-workspace-agent-governance-platform.md) owns the approved final-baseline allocation and
[REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) owns document disposition.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) stays the architecture owner.

##### Consumers

The consumer is the P17 owner.

#### Scope

##### In Scope

- `scripts/cutover_renumber.py`, `tests/test_cutover_renumber.py`, its suite
  and surface routing, one `scripts/README.md` row and this package.

##### Out of Scope

These are out of scope:

- renumbering the real tree, history rewrite, closing the ledger and the
  obligations the rehearsal exposed.

#### Behavior Contract

##### Inputs and Outputs

The tool takes a clean worktree, a record path outside it and a non-empty
approval, refuses before writing on an open ledger (unless rehearsal
emptying is requested), an ambiguous or lowercase mapping, a collision or a
document without an identity, and otherwise writes the candidate and the
record.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The tool renumbers each kind continuously (AD and ADR as one sequence), rewrites identifiers and links exactly as the validator maps them, writes a record the validator accepts, and refuses before writing on every listed unsafe input, proven by tests that failed before the tool existed. |
| AC-0002 | An isolated rehearsal of this tree removes the packages, renumbers every kind, runs the readers with the record, commits the candidate and admits a new SPEC-0001 in the following commit, and every exposed obligation is recorded without being worked around. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-REHEARSE | Isolated full rehearsal | Temporary worktree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

Designs D11, D12 and D17 of package
`workspace_governance_precutover_3_2_0_20261201` define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0023](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Rehearsal |

## 적용과 확인

### 적용 방법

The P17 owner runs the tool on the cutover worktree with the operator's
approval.

### 확인 기준

All evidence is repository-static; the rehearsal ran in a removed temporary
worktree.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
