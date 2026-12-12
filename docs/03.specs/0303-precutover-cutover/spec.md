---
title: "Precutover Cutover Preparation"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0303"
---

# Precutover Cutover Preparation Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A12-PREPARE-CUTOVER of package
`workspace-governance-precutover` 6.1.0: a non-executable plan for the P17
history reset and a rehearsal on disposable repositories. The operator and
the A13 reviewer use it before deciding P17.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-cutover.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

P17 replaces this repository's commits and tags with a new root under its
own approval; A09 recorded the protection procedure, A08 the QA base
refusals and A11 the product's lineage inventory.

### 본문과 규칙

#### Overview

##### Goal

- Hold every managed ref with its expected old object ID and disposition, the
  generation rotation, the protection exception and restore, the writers to
  freeze, the document dispositions, the recovery points and the clean-up in
  one request-owned plan that cannot execute.
- Rehearse the new root, the all-or-nothing ref transaction, the stale
  expected-ID refusal and the QA base on disposable repositories.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and recoverable.

##### Consumers

The A13 acceptance review and the operator who runs P17.

#### Scope

##### In Scope

- `.workspace/governance-v6-cutover/plan.json`, untracked and owned by this
  request.
- The rehearsal on disposable repositories in the session scratchpad.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- any write to the real remote, a ref, a ruleset, a live database or a
  document path or number;
- the push-level rehearsal, which force-push options make an operator step;
- the new root SHA and its pins, which exist only at P17.

#### Behavior Contract

##### Inputs and Outputs

The plan states `mutation_allowed: false` and `writer_fence_active: false`;
the rehearsal reports each guarantee it exercised.

##### Failure Behavior

A ref whose object ID differs from the plan, a refused lease or an
incomplete restore stops P17 at that step.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The plan names every managed ref with its expected old object ID and disposition, the unmanaged refs and their owners, the generation rotation, the protection exception and restore, the writers to freeze, the transaction and its fallback, the document dispositions, the recovery points, the P17 re-bind list and the clean-up, and it cannot execute. |
| AC-0002 | On disposable repositories a new root keeps the current tree with no parent, a stale expected ID refuses the whole ref transaction and leaves every ref unchanged, exact IDs move `main` and delete every tag at once, and QA refuses the old base until refetched and then resolves the new root. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-PLAN | Plan content and digest | The plan file | Local workspace | Once | Task Results |
| CHK-REHEARSAL | Ref transaction and QA base | Disposable repositories | Local scratch | Once | Task Results |
| CHK-REVIEW | Independent review | Plan and rehearsal | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A12-PREPARE-CUTOVER and its Git reset research define the
scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Plan review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Rehearsal |

## 적용과 확인

### 적용 방법

A13 reviews the plan; P17 executes it under its own approval.

### 확인 기준

The plan, the rehearsal and the review are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [git update-ref](https://git-scm.com/docs/git-update-ref) | Transaction with expected old values |
