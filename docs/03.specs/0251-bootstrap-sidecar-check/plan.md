---
title: "Bootstrap Sidecar Check Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0251-PLAN-0001"
parent_ids: ["SPEC-0251"]
---

# Bootstrap Sidecar Check Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the bootstrap sidecar check for [SPEC-0251](spec.md). The
platform owner and reviewers use it to follow the work unit, its checks and
its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-bootstrap-sidecar-check.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the operator's choice recorded in the Spec, the checkout
`853c313f`, the live cluster and the focused review.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 adds bootstrap step `[10.5/11]`, its contract check and the
RUN-0001 text.

##### Constraints

The change stays within ADR-0051, ADR-0066 and
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. The Argo CD
configuration and sync waves stay unchanged.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A restart runs before injection works | The step waits for istiod and the injector webhook | platform |
| The step hangs the bootstrap | Bounded waits; a failure only warns | platform |
| A Rollout without a sidecar is not fixed | It is reported, and RUN-0001 states it | operator |

###### Escalation

Stop if the review requests changes.

#### Dependencies

##### Prerequisites

PR #394 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Bootstrap step, contract check and RUN-0001 | None | [Task](01.tasks/tsk-0001-bootstrap-sidecar-check.md) | CHK-STATIC, CHK-LIVE, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Injected Deployments carry the sidecar after a bootstrap | none | platform | `infrastructure/bootstrap-local.sh`, `scripts/validate-infrastructure-contracts.sh`, `docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-STATIC, CHK-LIVE, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Contract check and syntax | Working tree | Repository static | Once | Task Results |
| CHK-LIVE | Detection on the live cluster | Cluster | Read-only kubectl | Once | Task Results |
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

RUN-0001 states the step and its troubleshooting row.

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
| implements | [SPEC-0251](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
