---
title: "Precutover Documents"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0285"
---

# Precutover Documents Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt A02-DOCUMENTS of package
`workspace-governance-precutover` 6.0.0. The platform owner and reviewers use
it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-documents.md) owns the disposition
ledger and evidence.

## 내용 계약

### 입력과 전제

The package audited the 77 documents of `docs/00.workspace` and
`docs/02.architecture` at `main@864d04ea` and classified 19 as KEEP, 28 as
MODIFY, 3 as MERGE and 27 as PROMOTE_THEN_RETIRE. Every audited blob is
unchanged at the start, `main@6ecf3ed0`. The common core 1.1.0, the dual
glossary and the C05 ownership split are complete and preserved.

### 본문과 규칙

#### Overview

##### Goal

- Align the current text of the existing documents with the 6.0.0
  requirements: three supported providers, the durable-to-temporary
  reference direction and no Git-history dependence in current documents.
- Promote the still-current meaning of the product AD and ADR documents
  into the durable operations owners before P17 removes them.
- Prepare a final disposition ledger that keeps every current obligation,
  without moving, renaming, deleting or renumbering any document.

###### Owning Requirements

[REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps one current owner per meaning,
[REQ-0003-FR-0014](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps each document kind to its purpose and
[REQ-0003-FR-0015](../../01.requirements/0003-workspace-agent-governance-platform.md) hands a document's unique current meaning over
before its disposition.

##### Consumers

The consumers are A02A-SSOT-CONTRACT, A12-PREPARE-CUTOVER and
P17-FINAL-CUTOVER, which read the ledger, and the readers of the changed
owners.

#### Scope

##### In Scope

- Body text of the 58 non-KEEP documents of the ledger and of the durable
  operations owners that receive promoted meaning.
- A new operations guide for the current platform structure.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- moving, splitting, merging, renaming or deleting a document, and any
  renumbering, all of which P17 performs;
- the common core 1.1.1 patch and the canonical register, owned by A02A;
- code, configuration, manifests and the cluster.

#### Behavior Contract

##### Inputs and Outputs

The changed documents and the Task ledger are the output.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each of the 77 documents has an owner, the content it keeps, its A02 result, its actual or planned target, its consumers and its P17 disposition in the ledger. |
| AC-0002 | The changed documents state three supported providers without claiming an unimplemented surface, do not depend on a temporary Stage 02 or 03 document or on Git history for current meaning, and no document is moved, renamed, deleted or renumbered. |
| AC-0003 | The still-current meaning of each product AD and ADR has a durable owner under `docs/05.operations` or REQ-0004, and outdated values are not carried forward. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every document change | Staged QA |
| CHK-REVIEW | Each ledger row matches the changed text | Diff and ledger | Author review | Once | Task Results |

###### Normative and Evidence

The package prompt A02-DOCUMENTS, its designs D02, D13, D14 and D15 and the
package's K8s disposition evidence define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0015](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Author review |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Staged QA and review |
| [REQ-0003-FR-0014](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Staged QA and review |

## 적용과 확인

### 적용 방법

A02A, A12 and P17 start from the Task ledger.

### 확인 기준

Evidence is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Diátaxis](https://diataxis.fr/start-here/) | Separating documents by reader and purpose |
| [C4 model](https://c4model.com/) | Context, container and deployment views of the new guide |
