---
title: "Cutover Preparation"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0264"
---

# Cutover Preparation Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C11-PREPARE-CUTOVER of
package `workspace_governance_precutover_3_2_0_20261201`: the document
readers stop depending on Archived Lineage and permanent ID reservation,
normal development keeps its protections, a one-time cutover is admitted
only through an exact approved candidate, and an isolated rehearsal shows
what the final cutover still needs. The platform owner and reviewers use it
before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-cutover-preparation.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Design D11 and findings K26-04, K26-05, K26-09, K32-04 and K32-07 found that
package exit required an Archived Lineage entry and that lineage rows
reserved identifiers, so the final cutover could not remove every package
and start a new Spec at 0001. The actual renumbering and history rewrite
stay at the final cutover. Work starts at `main@77b4411a`.

### 본문과 규칙

#### Overview

##### Goal

- A finished Spec package leaves without an Archived Lineage entry; the
  other package-exit protections stay.
- A new identifier must exceed every identifier of its kind in the
  comparison base; lineage rows reserve nothing, and an empty namespace
  starts at 0001.
- `validate-document-lifecycle.py --cutover-candidate` admits a one-time
  cutover only for an exact approved record, with renumbered documents
  paired by identity and keeping their lifecycle state.
- ADR-0068 and the policy, requirement and rule text state these rules.
- An isolated rehearsal on the current tree reports what the final cutover
  still needs.

###### Owning Requirements

[REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns document disposition and
[REQ-0003-FR-0023](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns stable identity and the approved final-baseline allocation.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the lifecycle validator, the document generator, people
and agents exiting packages, and the final cutover.

#### Scope

##### In Scope

- `scripts/document_lifecycle.py`, `scripts/validate-document-lifecycle.py`,
  `scripts/document-generator.py`, their tests, ADR-0068, REQ-0003, AD-0006,
  the lifecycle and authoring policies and the folder rules, READMEs, roles,
  skills and registry text that described lineage.

##### Out of Scope

These are out of scope:

- renumbering, removing packages or lineage tables, and rewriting history,
  which the final cutover performs;
- deciding or closing the open residue entries.

#### Behavior Contract

##### Inputs and Outputs

Without a record the lifecycle validator applies the normal rules. With a
record it also refuses any mismatch of snapshot, deletion set, renames,
identities, continuity, leftover identifiers, active work or ledger, each
with its own code; a malformed record is refused.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Package exit needs no Archived Lineage entry while unfinished, partial and finished-Spec-edit exits stay refused, and lineage rows reserve no identifier while a new identifier must exceed its kind's base maximum. |
| AC-0002 | The cutover record admits only an exact approved candidate, pairs renumbered documents by identity with their lifecycle state, and refuses every mismatch with its own code. |
| AC-0003 | ADR-0068, REQ-0003, AD-0006 and the policy and rule text state the new rules, and an isolated rehearsal of the current tree reports the remaining cutover blockers. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-REHEARSE | Isolated cutover rehearsal | Temporary worktree of the change | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

D11 and D17 of the package define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0023](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0023](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review and rehearsal |

## 적용과 확인

### 적용 방법

The validator applies the rules on every change; the final cutover runs it
with its approved record.

### 확인 기준

All evidence is repository-static; the rehearsal ran in a temporary
worktree that was removed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
