---
title: "ESO Chart 0.17 Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0246-PLAN-0001"
parent_ids: ["SPEC-0246"]
---

# ESO Chart 0.17 Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the ESO 0.17 upgrade for [SPEC-0246](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the [Task](01.tasks/tsk-0001-eso-chart-0-17.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the operator's request recorded in the Spec, the checkout
`878a3612`, SPEC-0245 and the chart 0.16.2 and 0.17.0 sources.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 pins chart 0.17.0 and updates the two version tables.

##### Constraints

The change stays within [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
and the SPEC-0245 upgrade limits.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No manifest field, chart
value, secret path or key changes, and no cluster sync is run.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A client outside the repository still reads `v1beta1` | The Spec states that 0.17.0 stops serving it; no repository consumer remains (EVD-002) | platform |
| The live cluster jumps from 0.14.4 straight to 0.17.0 | The SPEC-0245 pre-flight check and backup apply before reconciliation | operator |

###### Escalation

Stop if a document fails the 0.17.0 `v1` schema for a reason other than the
known placeholder, or if the review requests changes.

#### Dependencies

##### Prerequisites

PR #377 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Chart pin and version tables | None | [Task](01.tasks/tsk-0001-eso-chart-0-17.md) | CHK-CHART, CHK-SCHEMA, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Chart 0.17.0 is pinned and documented | none | platform | `gitops/apps/root/platform-external-secrets-operator-app.yaml`, `gitops/README.md`, `docs/00.workspace/05.environment/0013-selective-execution-environment.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-CHART, CHK-SCHEMA, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Revert the commit to return to 0.16.2, which still serves `v1`. If the
cluster jumped from 0.14.4, recover forward as SPEC-0245 states.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-CHART | Chart and CRD differences | Charts | Local scratch | Once | Task Results |
| CHK-SCHEMA | Schema fit | Documents | Local scratch | Once | Task Results |
| CHK-REVIEW | Focused review | Diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The selected checks run on the staged index before the commit and again in
the hosted pull request route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

`gitops/README.md` and GDE-0013 name chart 0.17.0.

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
| implements | [SPEC-0246](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
