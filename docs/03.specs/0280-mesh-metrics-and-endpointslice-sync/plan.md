---
title: "Mesh Metrics and EndpointSlice Sync Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0280-PLAN-0001"
parent_ids: ["SPEC-0280"]
---

# Mesh Metrics and EndpointSlice Sync Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0280](spec.md). The platform owner,
reviewers and the operator use it to follow the work unit, its checks, the
operator's Argo CD upgrade and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-mesh-metrics-and-endpointslice-sync.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The input is the operator's request of 2026-12-03 and the findings recorded in
the Spec. The istiod part takes effect through Argo CD after the merge; the
Argo CD part takes effect only after the operator's values upgrade.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 restates the mesh metrics provider, removes EndpointSlice from the
Argo CD exclusions, adds the static guards failing first, and updates the
operating documents and this package.

##### Constraints

The change stays within REQ-0004-NFR-0001 and REQ-0004-FR-0003.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No agent runs a live
cluster action or the Argo CD upgrade.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| More watched events and UI objects in Argo CD once EndpointSlices are no longer excluded | Known cost on a small cluster; controller-generated slices stay untracked; revert and upgrade restore the default | operator |
| Bootstrap-applied EndpointSlices differ from Git and show OutOfSync after the upgrade | `platform-external-services` auto-sync reconciles them to Git; Git is already the reviewed desired state | operator |
| Metric cardinality and sidecar memory rise with the stats filter | These are the standard Istio metrics that the chart enables by default | platform |
| The Argo CD values drift from a later chart default | The values comment names the chart version; a chart bump re-copies the list | platform |

###### Escalation

Stop if a step needs a live action or a widened scope.

#### Dependencies

##### Prerequisites

None for the Git change. The Argo CD effect needs the operator's
values upgrade.

##### Shared Resources

The istiod mesh configuration, the Argo CD `argocd-cm` ConfigMap and the
`platform` external EndpointSlices.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | istiod metrics provider, Argo CD exclusions, contract guards, documents and package | Operator values upgrade for the live Argo CD part only | [Task](01.tasks/tsk-0001-mesh-metrics-and-endpointslice-sync.md) | CHK-RENDER, CHK-CONTRACT, CHK-LIVE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Istio request metrics restored; Argo CD manages the Git EndpointSlices after the upgrade | none | platform | the Spec In Scope paths and this package | AC-0001 to AC-0003 | CHK-RENDER, CHK-CONTRACT, CHK-LIVE, CHK-DOCS |

###### Change and Rollback

Revert the change. For the Argo CD part, the operator then runs the same
values upgrade so the chart default exclusions return.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-RENDER | The two values render as specified | `helm template` of istiod 1.31.4 and argo-cd 10.4.0 with the repository values | Local Helm, chart download | Every change of either value | Task Results |
| CHK-CONTRACT | Infrastructure, GitOps, policy and manifest contracts, failing first | Working tree | Repository static | Every change | Task Results |
| CHK-LIVE | Metrics and EndpointSlice tracking in the cluster | Cluster after merge and the Argo CD upgrade | Operator live | Once after each | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The agent records the render and repository checks; the operator records the
live checks after the merge and the upgrade.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROMO-001 | [Runbook 0001](../../05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md) | External Endpoint Recovery step 5 keeps the upgrade, its check and the fallback | EVD-003 and the live rows |
| PROMO-002 | [Runbook 0009](../../05.operations/03.runbooks/0009-k8s-observability-runbook.md) | The missing-metrics signature and Procedure 4 stay current | EVD-003 and the live rows |

##### Consumer Updates

None beyond the In Scope documents.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the live evidence for AC-0001 and AC-0002 and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0280](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
