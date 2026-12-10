---
title: "Precutover Documents Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0285-PLAN-0001"
parent_ids: ["SPEC-0285"]
---

# Precutover Documents Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the document alignment work for [SPEC-0285](spec.md). The
platform owner and reviewers use it to follow the work units, their checks
and their rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-precutover-documents.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt A02-DOCUMENTS, the package's decisions,
designs and K8s disposition evidence, and the checkout `6ecf3ed0`.

### 본문과 규칙

#### Overview

##### Outcome

Three independent units align the workspace architecture documents, the
workspace process, quality, environment and maintenance documents, and the
product documents with their durable operations owners. A fourth unit
writes the disposition ledger.

##### Constraints

The change stays within REQ-0003, keeps every KEEP row and keeps every file
at its current path.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Completed evidence rows,
completed Specs and Plans and the common core are not edited.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| An unimplemented provider surface is described as current | Gemini is stated as supported in decision only, with no path or observation claimed | platform |
| An accepted decision is changed without authority | The operator chose in-place revision of the named accepted ADRs on 2026-12-11; the Task records it | platform |
| Promotion copies an outdated value | Each promoted value is read from the current manifest source | platform |

###### Escalation

Stop if a step would move, rename or delete a document.

#### Dependencies

##### Prerequisites

SPEC-0284 merged (PR #490).

##### Shared Resources

None; the units write disjoint files.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0002](spec.md#criteria) | Workspace architecture description, decisions and router | None | [Task](01.tasks/tsk-0001-precutover-documents.md) | CHK-DOCS |
| WORK-002 | [AC-0002](spec.md#criteria) | Workspace process, quality, environment and maintenance documents | None | [Task](01.tasks/tsk-0001-precutover-documents.md) | CHK-DOCS |
| WORK-003 | [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Product routers and promotion into operations owners and the new guide | None | [Task](01.tasks/tsk-0001-precutover-documents.md) | CHK-DOCS |
| WORK-004 | [AC-0001](spec.md#criteria) | Final disposition ledger | WORK-001 to WORK-003 | [Task](01.tasks/tsk-0001-precutover-documents.md) | CHK-REVIEW |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Current workspace architecture text | none | platform | `docs/00.workspace/02.architecture/` | AC-0002 | CHK-DOCS |
| WORK-002 | Current workspace policy and procedure text | none | platform | `docs/00.workspace/` outside `02.architecture/` | AC-0002 | CHK-DOCS |
| WORK-003 | Durable product owners | none | platform | `docs/02.architecture/` routers, `docs/05.operations/` | AC-0002, AC-0003 | CHK-DOCS |
| WORK-004 | Ledger | WORK-001, WORK-002, WORK-003 | platform | This package and the Stage 03 README | AC-0001 | CHK-REVIEW |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

WORK-004 follows the three independent units.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Document changes | Staged QA |
| CHK-REVIEW | Ledger matches the diff | Diff and ledger | Author review | Once | Task Results |

##### Evidence Plan

The document checks run on the staged index and in the hosted pull request
route; the review is recorded in the Task.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROM-001 | [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) | AC-0003 | Task Results |
| PROM-002 | [POL-0005](../../05.operations/02.policies/0005-observability-platform-operations-policy.md) | AC-0003 | Task Results |

##### Consumer Updates

The operations collection README lists the new guide.

## 적용과 확인

### 적용 방법

Follow the work units in the Task and record each check there.

### 확인 기준

Completion needs the evidence for the three criteria and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0285](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
