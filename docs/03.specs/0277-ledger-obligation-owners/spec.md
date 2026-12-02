---
title: "Ledger Obligation Owners"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0277"
---

# Ledger Obligation Owners Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for moving, before P17, the still-valid
conditions of the open conditional entries of the work residue ledger to
their current owners. The platform owner and reviewers use it before the
merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-ledger-obligation-owners.md) owns the
execution record and evidence.

## 내용 계약

### 입력과 전제

Seven of the open handoff entries in the work residue ledger have the
SPEC-0223 Task as source and a condition met outside P17: W06-H02, W07-H05,
W08-H01, W08-H02, W08-H04, W08-H05 and W10-H03. The other open entries are not
covered: AGENT-04, whose closure SPEC-0265 already handed to P17; Q07-H01,
T99-H03 and DOC-H01, which resume in P17 itself; and the conflict entry
DOC-12. The operator decided on 2026-12-02 to move the obligations of the
conditional entries to durable owners now. The ledger rows stay until P17,
because their source Task is hash-pinned; neither is edited here.

### 본문과 규칙

#### Overview

##### Goal

- State each open conditional entry's still-valid condition once at its
  current owner, or show that its surface is gone.
- Show that W06-H02's resume condition has been met in hosted runs.
- Record the closure of the ledger rows as a P17 obligation.

###### Owning Requirements

[REQ-0003-FR-0015](../../01.requirements/0003-workspace-agent-governance-platform.md) owns the transfer of current meaning before disposal,
[REQ-0003-FR-0017](../../01.requirements/0003-workspace-agent-governance-platform.md) the hosted pull-request checks and
[REQ-0003-FR-0019](../../01.requirements/0003-workspace-agent-governance-platform.md) the residue record.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) stays the architecture owner.

##### Consumers

The consumers are the readers of the three owners and the P17 owner.

#### Scope

##### In Scope

- One limit or next-action statement in each of the independent review
  environment guide (GDE-0012), the context and memory policy and the
  delegated development procedure, with their PATCH versions, the Stage 03
  README row and this package.

##### Out of Scope

These are out of scope:

- the work residue ledger, the SPEC-0223 package, new rule IDs, code or check
  changes, and repairing any limit that the statements name.

#### Behavior Contract

##### Inputs and Outputs

Each owner states the condition in its own limit or next-action text. No
rule, check or code behavior changes; a statement names when a later change
starts, and repairs nothing.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each open conditional entry (W07-H05, W08-H01, W08-H02, W08-H04, W08-H05, W10-H03) has its still-valid condition stated once at a current owner, or evidence that its surface is gone. |
| AC-0002 | W06-H02's resume condition is shown met: pull requests that changed GitOps manifests ran the selected Kustomize and Conftest steps in hosted `style-pr`. |
| AC-0003 | The ledger rows and the hash-pinned SPEC-0223 Task stay unchanged, and their closure is recorded as a P17 obligation with an owner. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-OWNER | Condition stated at its owner, or retirement evidenced | Owner documents and code | Repository static | Once | Task Results |
| CHK-HOSTED | Selected steps ran in hosted runs | `gh run view` | Hosted CI | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The SPEC-0223 Task and the work residue ledger define the entries this Spec
transfers.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0015](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Review |
| [REQ-0003-FR-0017](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Hosted observation |
| [REQ-0003-FR-0019](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Review |

## 적용과 확인

### 적용 방법

The P17 owner reads the recorded obligation before closing the ledger rows.

### 확인 기준

The owner statements are repository-static; the W06-H02 evidence is hosted
step state read through `gh run view`.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
