---
title: "Istio 1.31 Upgrade Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0247-PLAN-0001"
parent_ids: ["SPEC-0247"]
---

# Istio 1.31 Upgrade Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the Istio 1.31 upgrade for [SPEC-0247](spec.md). The
platform owner and reviewers use it to follow the work unit, its checks and
its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-istio-1-31-upgrade.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are:

- the operator's request recorded in the Spec;
- the checkout `0637d45a`;
- ADR-0051;
- the Istio chart indexes;
- the charts 1.25.2 and 1.31.4.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 pins the three Istio Applications to 1.31.4 from the new chart host.
It allows that host in AppProject `platform` and updates the documents that
state the current version.

##### Constraints

The change stays within ADR-0051 and
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Values stay unchanged,
and the cluster is not touched.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| Argo CD reconciles 1.31.4 onto a running 1.25.2 mesh | ADR-0051 chose a rebuild; the Spec and RUN-0003 state it | operator |
| Kiali 2.10.0 is untested with Istio 1.31 | Recorded as residual risk; the post-rebuild Kiali check shows whether it works | platform |
| The values behave differently under 1.31.4 | The render comparison with the unchanged values (EVD-002) | platform |

###### Escalation

Stop if a value no longer renders, or if the review requests changes.

#### Dependencies

##### Prerequisites

PR #381 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Chart host and version, AppProject source, documents | None | [Task](01.tasks/tsk-0001-istio-1-31-upgrade.md) | CHK-RENDER, CHK-STATIC, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Istio 1.31.4 is pinned and documented | none | platform | `gitops/apps/root/platform-istio-base-app.yaml`, `gitops/apps/root/platform-istio-cni-app.yaml`, `gitops/apps/root/platform-istiod-app.yaml`, `gitops/clusters/local/appproject-platform.yaml`, `gitops/README.md`, `docs/00.workspace/05.environment/0013-selective-execution-environment.md`, `docs/05.operations/03.runbooks/0003-platform-expansion-bootstrap-runbook.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-RENDER, CHK-STATIC, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Before a rebuild, revert the commit. After a rebuild, rebuild again at the
reverted commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-RENDER | Same settings | Charts and values | Local scratch | Once | Task Results |
| CHK-STATIC | Gates | Working tree | Repository static | Once | Task Results |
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

`gitops/README.md`, GDE-0013 and RUN-0003 state 1.31.4 and the pending
rebuild.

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
| implements | [SPEC-0247](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
