---
title: "Pre-Cutover Reference Repair"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0276"
---

# Pre-Cutover Reference Repair Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for repairing, before P17, the
obligations that the SPEC-0275
rehearsal exposed. The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-pre-cutover-reference-repair.md) owns the
execution record and evidence.

## 내용 계약

### 입력과 전제

The SPEC-0275 rehearsal found references that name no document, fixtures that
use real identifiers, an unconfirmed tie order and a requirement cited only by
Specs that leave at P17. The operator decided on 2026-12-02 to repair the
orphan references in the real tree; to use synthetic fixture identifiers
outside the real ranges; to confirm AD before ADR on a tie; to keep the
REQ-0003 and REQ-0004 member-ID transfer tables unchanged under Archived
Lineage; and to write references to the other repository as
`hy-home.docker AD-0026`, which the tool and the shared mapping skip. The real
tree is still not renumbered; P17 performs the cutover.

### 본문과 규칙

#### Overview

##### Goal

- Repair the orphan references in the real tree and make the renumbering tool
  refuse a new orphan outside the exempt places.
- Make fixtures and exemptions hold after renumbering, and record what P17
  still has to do.

###### Owning Requirements

[REQ-0003-FR-0023](../../01.requirements/0003-workspace-agent-governance-platform.md) owns the approved final-baseline allocation and
[REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) owns document disposition.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) stays the architecture owner and now cites REQ-0003-FR-0032.

##### Consumers

The consumer is the P17 owner.

#### Scope

##### In Scope

- The orphan-reference repairs in the real tree, the guard and exemptions in
  `scripts/cutover_renumber.py` and the shared mapping, the cutover tests and
  their `ident(kind, number)` fixture helper in `tests/git_fixture.py`, and
  this package.

##### Out of Scope

These are out of scope:

- renumbering the real tree, history rewrite, closing the ledger, rewriting
  `CHANGELOG.md` or published `docs/90.references` members, and the P17
  obligations recorded in the Task.

#### Behavior Contract

##### Inputs and Outputs

The tool refuses an orphan reference in a new range outside the exempt places
(Archived Lineage, `docs/03.specs`, `CHANGELOG.md` and published
`docs/90.references` members). It never rewrites `CHANGELOG.md` or published
members, because the release history check compares released sections with
tags. A token written `hy-home.docker AD-0026` is neither mapped nor refused.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Orphan references are repaired in the real tree and the tool refuses a new one outside the exempt places, proven by tests that failed before the guard. |
| AC-0002 | Fixtures with synthetic identifiers and the exemptions hold after renumbering, shown by a rehearsal on an isolated copy (r6). |
| AC-0003 | The P17 obligations that remain are recorded with an owner and a resume point. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-REHEARSE | Isolated rehearsal r6 | Temporary worktree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

SPEC-0275 and its Task define
the obligations this Spec repairs.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0023](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Rehearsal |
| [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Review |

## 적용과 확인

### 적용 방법

The P17 owner reads the recorded obligations before running the tool.

### 확인 기준

All evidence is repository-static; rehearsal r6 ran in a removed temporary
worktree.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
