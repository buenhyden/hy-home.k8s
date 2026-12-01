---
title: "Document Ownership"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0257"
---

# Document Ownership Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C05-DOCUMENT-OWNERSHIP of
package `workspace_governance_precutover_3_2_0_20261201`: durable documents
explain their current rules themselves, and the obligations held in
temporary documents move to durable owners. The platform owner and reviewers
use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order, the P17 transition set and rollback, and the
[Task](01.tasks/tsk-0001-document-ownership.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

Finding K26-05 reports durable documents that send readers to Git history
and temporary Specs. Finding K32-07 reports that the Wiki read contract and
the open ESO and Istio operator obligations live only in temporary
architecture and Spec documents. Finding K26-09 reports workspace file names
and roles that the 74-file map reorganizes. The user chose to change content
now and to move, split, rename and renumber files only at P17. Work starts at
`main@f4faa3cd`.

### 본문과 규칙

#### Overview

##### Goal

- Durable documents (`docs/00.workspace`, `docs/01.requirements`,
  `docs/05.operations`, `.agents`, `.claude`, `.codex` and
  `scripts/README.md`) state their current rules without reading
  dependencies on Git history, history narratives or temporary Spec citations.
- The Wiki read contract is owned by a durable requirement, and its read
  allowlist excludes the temporary `docs/02.architecture` and
  `docs/03.specs`.
- The open ESO and Istio operator checks are current checks of the platform
  runbook.
- The clauses of amendment ADRs 0054, 0055 and 0066 read in their owners.
- Both glossaries carry the Repository Vocabulary classification.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) owns bounded, self-describing current state, and
[REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md)
owns the product interfaces. [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) stays the architecture owner.

##### Consumers

The consumers are people and agents reading the durable documents, the
external Wiki collector, and the operator running the platform runbook.

#### Scope

##### In Scope

- The content of the durable documents, the product ADRs named in the map,
  and the workspace ADRs, glossaries and provider notes.

##### Out of Scope

These are out of scope:

- creating, moving, splitting, renaming, deleting or renumbering files,
  which the P17 transition set holds;
- the Archived Lineage tables and the package-exit rule, which the lifecycle
  contract (C06) owns;
- other repositories, including the Wiki collector.

#### Behavior Contract

##### Inputs and Outputs

A durable document read alone gives its current rule; a link to a temporary
document is navigation, never the rule's only statement.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Durable documents state their current rules without Git-history reading dependencies, history narratives or temporary Spec citations as authority; each remaining mention has a recorded reason. |
| AC-0002 | REQ-0004 owns the Wiki read contract with the fixed commit, desired and observed labels, secret and path exclusions, the loopback and retired-route ban and an allowlist without `docs/02.architecture` and `docs/03.specs`; AD-0007 points to it and the collector handoff is recorded. |
| AC-0003 | Runbook 0003 holds the open ESO and Istio operator checks, the ADR-0054 and ADR-0055 clauses read in their owner ADRs, and ADR-0033 records the current document core. |
| AC-0004 | Both glossaries carry the Repository Vocabulary classification without copied definitions, no file is created, moved, split, renamed or renumbered, and the map's file changes are recorded as the P17 transition set. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-READ | Rules read alone; remaining mentions classified | Changed documents | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links, lifecycle and governance | Working tree and staged index | Repository static | Every document change | Task Results and staged QA |

###### Normative and Evidence

D05 of the package and the user's staging choice define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review and searches |
| [REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |
| [REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review and file comparison |

## 적용과 확인

### 적용 방법

Readers use the durable documents directly; P17 applies the transition set.

### 확인 기준

All evidence is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
