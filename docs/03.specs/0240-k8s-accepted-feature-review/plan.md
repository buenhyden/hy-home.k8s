---
title: "K8s Accepted Feature Review Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0240-PLAN-0001"
parent_ids: ["SPEC-0240"]
---

# K8s Accepted Feature Review Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the P13-I01 change for [SPEC-0240](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-k8s-accepted-feature-review.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the P13-I01 request recorded in the Spec, the current
checkout, ADR-0049, AD-0007 and the accepted SPEC-0229 and SPEC-0237 Tasks.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 records one disposition per accepted feature. It closes the
reproduced retired-route gap in the existing checker with a regression.

##### Constraints

The change stays within [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
and ADR-0049.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. There is no manifest
change, no cluster and no version upgrade.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The guard refuses a legitimate future PostgreSQL route | The guard names ADR-0049, and a superseding ADR removes it | platform |
| A static PASS is read as reconciliation success | The review keeps desired and observed state apart and records sync and rollback as not run | platform |

###### Escalation

Stop if a current gate fails on the unchanged tree.

#### Dependencies

##### Prerequisites

The current checkout and the accepted SPEC-0229 and SPEC-0237 evidence.

##### Shared Resources

The checker and its test are written by this one unit only.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Feature review, gap reproduction and the checker guard | None | [Task](01.tasks/tsk-0001-k8s-accepted-feature-review.md) | CHK-STATIC, CHK-REPRO, CHK-REGRESSION, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Each accepted feature has a disposition, and the retired route cannot return unnoticed | none | platform | `.agents/skills/external-service-contract-audit/scripts/validate-service-endpoints.py`, `.agents/skills/external-service-contract-audit/references/external-service-contracts.md`, `tests/test_external_service_contracts.py`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-STATIC, CHK-REPRO, CHK-REGRESSION, CHK-DOCS |

###### Change and Rollback

Revert the commit. No runtime state changes.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Current gates | Current checkout | Repository static | Once | Task Results |
| CHK-REPRO | Gap before and after | Scratch copy | Local scratch | Once | Task Results |
| CHK-REGRESSION | Checker behavior | Contract test | Repository static | Checker change | Staged QA |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The selected checks run on the staged index before the commit and again in
the hosted pull request route. The reproduction is recorded in the Task.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| P13I01-RETIRED-ROUTE | [ADR-0049](../../02.architecture/02.decisions/0049-external-data-service-contract-alignment.md) | Decision 2 keeps the retired route out; the external-service checker now refuses its names and ports | Checker, test and skill reference in this change |

##### Consumer Updates

The skill reference `external-service-contracts.md` names the refused names and ports. ADR-0049 text is unchanged.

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
| implements | [SPEC-0240](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
