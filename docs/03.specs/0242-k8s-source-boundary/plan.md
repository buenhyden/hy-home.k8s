---
title: "K8s Source Boundary Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0242-PLAN-0001"
parent_ids: ["SPEC-0242"]
---

# K8s Source Boundary Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the P13-T01 change for [SPEC-0242](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-k8s-source-boundary.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the P13-T01 request recorded in the Spec, the checkout
`17dd75e3`, AD-0007, ADR-0049 and the SPEC-0241 dispositions.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 adds the knowledge source interface to AD-0007 and records the
field-level contract and its inventory in the Task.

##### Constraints

The change stays within [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
and creates no runtime object.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Nothing is deployed or
observed, and no retired route is restored.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A Wiki reader treats desired state as running | Every fact carries its commit and its desired or observed status | platform |
| The contract goes stale when the repository changes | The reader binds one commit and re-reads a new commit as a new revision | platform |

###### Escalation

Stop if any fact would need a cluster observation that no approval covers.

#### Dependencies

##### Prerequisites

PR #371 merged.

##### Shared Resources

AD-0007 is written by this one unit only.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | AD-0007 interface and the field-level contract | None | [Task](01.tasks/tsk-0001-k8s-source-boundary.md) | CHK-INVENTORY, CHK-OBSERVE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | The Wiki has a read-only source contract that keeps desired and observed state apart | none | platform | `docs/02.architecture/01.descriptions/0007-current-local-gitops-platform.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-INVENTORY, CHK-OBSERVE, CHK-DOCS |

###### Change and Rollback

Revert the commit. No runtime state changes.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-INVENTORY | Desired resources and consumers | `17dd75e3` | Repository static | Once | Task Results |
| CHK-OBSERVE | Observation availability | Local contexts | Local read-only | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The selected checks run on the staged index before the commit and again in
the hosted pull request route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| P13T01-SOURCE-BOUNDARY | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | The Interfaces table names the read-only knowledge source, its paths, its desired-state labeling and its observation rule | Text in this change |

##### Consumer Updates

The Wiki collector reads the AD-0007 interface row.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for all three criteria and the operator's
criterion decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0242](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
