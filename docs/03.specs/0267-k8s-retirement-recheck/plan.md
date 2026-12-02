---
title: "K8s Retirement Recheck Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0267-PLAN-0001"
parent_ids: ["SPEC-0267"]
---

# K8s Retirement Recheck Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the P13-L01 work for [SPEC-0267](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-k8s-retirement-recheck.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt P13-L01, the SPEC-0241 disposition and the
checkout `82c2c019`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 rechecks each retirement row, reproduces the R62-18 gap with
failing policy tests, extends the rule and records the current disposition.

##### Constraints

The change stays within REQ-0004 and AD-0007.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No manifest, chart or
cluster changes.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The wider rule refuses a current manifest | The gate runs over every declared manifest before the commit | platform |
| An all-ports in-cluster rule is refused | Pod and service networks are exempt, with an allowing test | platform |

###### Escalation

Stop if a disposition would restore a retired asset or change a manifest.

#### Dependencies

##### Prerequisites

PR #425 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | Retired-port rule, disposition recheck | None | [Task](01.tasks/tsk-0001-k8s-retirement-recheck.md) | CHK-REG, CHK-GATE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Rule covers ranges and all-ports rules; current disposition | none | platform | `policy/conftest/kubernetes.rego`, `policy/conftest/kubernetes_test.rego`, the Stage 03 README and this package | AC-0001, AC-0002 | CHK-REG, CHK-GATE, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing policy tests | `policy/conftest` | Repository static | Once | Task Results |
| CHK-GATE | Policy over the declared manifests | `gitops`, `examples` | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The checks run on the working tree and the staged index before the commit
and again in the hosted pull request route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

The policy file carries the rule and its reason.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for both criteria and the operator's criterion
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0267](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
