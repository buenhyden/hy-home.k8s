---
title: "GitOps Consumer Validation Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0243-PLAN-0001"
parent_ids: ["SPEC-0243"]
---

# GitOps Consumer Validation Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the P13-T02 change for [SPEC-0243](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-gitops-consumer-validation.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the P13-T02 request recorded in the Spec, the checkout
`fe9471c6`, ADR-0049, the SPEC-0240 to SPEC-0242 Tasks, the remote branch
protection and the operator's choice of a deny rule.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 records the validation table and adds one conftest deny rule with
its tests, test first.

##### Constraints

The change stays within [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
and the existing `policy/conftest` rule set.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No manifest, cluster or
required-check setting changes.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The rule rejects a current manifest | The current `gitops` and `examples` trees pass before the commit (952 tests) | platform |
| The rule is read as live network enforcement | It is a static gate; observed traffic stays unobserved | platform |

###### Escalation

Stop if the current tree fails the new rule.

#### Dependencies

##### Prerequisites

PR #372 merged.

##### Shared Resources

`policy/conftest` is written by this one unit only.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Validation table, reproduction and the deny rule | None | [Task](01.tasks/tsk-0001-gitops-consumer-validation.md) | CHK-REPRO, CHK-POLICY, CHK-CHECKS, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Consumers are verified, and no NetworkPolicy can reopen the retired PG ports | none | platform | `policy/conftest/kubernetes.rego`, `policy/conftest/kubernetes_test.rego`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-REPRO, CHK-POLICY, CHK-CHECKS, CHK-DOCS |

###### Change and Rollback

Revert the commit. No runtime state changes.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REPRO | Gap before and after | Scratch copy | Local scratch | Once | Task Results |
| CHK-POLICY | Rule tests and current tree | `policy/conftest` | Repository static | Rule change | Task Results |
| CHK-CHECKS | Required checks | Branch protection | GitHub read | Once | Task Results |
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

`policy-gates` runs the new rule; no document consumer changes.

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
| implements | [SPEC-0243](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
