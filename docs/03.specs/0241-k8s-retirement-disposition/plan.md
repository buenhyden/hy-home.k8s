---
title: "K8s Retirement Disposition Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0241-PLAN-0001"
parent_ids: ["SPEC-0241"]
---

# K8s Retirement Disposition Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the P13-L01 change for [SPEC-0241](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-k8s-retirement-disposition.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the P13-L01 request recorded in the Spec, the checkout
`92da4970`, ADR-0049, the remote required checks and the operator's approval
of the one deletion.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 records one disposition per candidate and deletes the approved AAD
Pod Identity example after its recovery check, with the README text updated.

##### Constraints

The change stays within [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
and the example boundary of `examples/azure`.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. The local desired state,
charts and Applications are not touched, and nothing retired is restored.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A hidden consumer of the deleted example breaks | Static, registry, CI and validator searches before deletion; staged QA after it | platform |
| The deleted bytes cannot be recovered | The blob is compared byte for byte at `92da4970` before deletion | platform |

###### Escalation

Stop the deletion if any consumer or the recovery check fails.

#### Dependencies

##### Prerequisites

PR #370 merged, and the operator's approval of the deletion.

##### Shared Resources

The Azure READMEs and the deleted file are written by this one unit only.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Disposition table, recovery check, deletion and README fixes | None | [Task](01.tasks/tsk-0001-k8s-retirement-disposition.md) | CHK-CONSUMERS, CHK-RECOVERY, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Each candidate has a disposition, and the deprecated example is gone | none | platform | `examples/azure/gitops/platform/managed-identity.yaml` (delete), `examples/azure/README.md`, `examples/azure/gitops/README.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-CONSUMERS, CHK-RECOVERY, CHK-DOCS |

###### Change and Rollback

Revert the commit, or recover the one file with
`git show 92da4970:examples/azure/gitops/platform/managed-identity.yaml`.
No runtime state changes.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-CONSUMERS | Consumers per candidate | Checkout and GitHub read | Repository static | Once | Task Results |
| CHK-RECOVERY | Byte-identical recovery | `92da4970` | Local read-only | Before deletion | Task Results |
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

The Azure example READMEs name the Workload Identity replacement.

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
| implements | [SPEC-0241](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
