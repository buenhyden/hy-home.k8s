---
title: "Supported Component Versions Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0282-PLAN-0001"
parent_ids: ["SPEC-0282"]
---

# Supported Component Versions Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the upgrades for [SPEC-0282](spec.md). The platform owner,
the operator and reviewers use it.

### 책임과 적용 범위

This Plan owns the order, risks and rollback. The Spec owns the criteria, and
the [Task](01.tasks/tsk-0001-supported-component-versions.md) owns execution
and evidence.

## 내용 계약

### 입력과 전제

The inputs are the user's direction of 2026-12-03, the upstream support pages
and the checkout `097b352c`.

### 본문과 규칙

#### Overview

##### Outcome

Every component in the Spec's Goal table runs a supported version.

##### Constraints

The change stays within REQ-0004.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Secrets are never read,
and cluster access is read-only.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A merge changes the live cluster at once | One unit per merge; the next starts only after a healthy reading | platform |
| ESO 2.15 is tested upstream only on Kubernetes 1.37 | An intermediate step at 1.3.2 and a readiness check after each step | platform |
| cert-manager 1.18 and later rotate private keys at renewal | No workload pins a key; certificates are checked after each step | platform |

###### Escalation

Stop and report when a check fails, or when a unit needs a change outside its
write scope.

#### Dependencies

##### Prerequisites

PR #463 merged.

##### Shared Resources

The `k3d-hyhome` cluster.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | kube-state-metrics and Kiali | None | [Task](01.tasks/tsk-0001-supported-component-versions.md) | CHK-GATE, CHK-LIVE, CHK-DOCS |
| WORK-002 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | cert-manager, four steps | WORK-001 | [Task](01.tasks/tsk-0001-supported-component-versions.md) | CHK-GATE, CHK-LIVE |
| WORK-003 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | ESO, two steps | WORK-002 | [Task](01.tasks/tsk-0001-supported-component-versions.md) | CHK-GATE, CHK-LIVE |
| WORK-004 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria) | Adminer | WORK-003 | [Task](01.tasks/tsk-0001-supported-component-versions.md) | CHK-GATE, CHK-LIVE |
| WORK-005 | [AC-0003](spec.md#criteria) | The requirement and the final record | WORK-004 | [Task](01.tasks/tsk-0001-supported-component-versions.md) | CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Both run supported versions | none | platform | `gitops/platform/monitoring/kube-state-metrics.yaml`, `gitops/apps/root/platform-kiali-app.yaml`, `scripts/validate-infrastructure-contracts.sh`, version tables, this package | AC-0001, AC-0002 | CHK-GATE, CHK-LIVE, CHK-DOCS |
| WORK-002 | cert-manager 1.21.3 | WORK-001 | platform | `gitops/apps/root/platform-cert-manager-app.yaml`, version tables | AC-0001, AC-0002 | CHK-GATE, CHK-LIVE |
| WORK-003 | ESO 2.15.0 | WORK-002 | platform | `gitops/apps/root/platform-external-secrets-operator-app.yaml`, version tables, runbook 0003 | AC-0001, AC-0002 | CHK-GATE, CHK-LIVE |
| WORK-004 | Adminer 6.3.1 | WORK-003 | platform | `gitops/workloads/adminer/rollout.yaml` | AC-0001, AC-0002 | CHK-GATE, CHK-LIVE |
| WORK-005 | The rule is durable | WORK-004 | platform | REQ-0004, this package | AC-0003 | CHK-DOCS |

###### Change and Rollback

Revert the unit's commit. The Spec states the ESO finalizer limit.

##### Dependency Edges

Each unit depends on the one before it.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-GATE | Static gates | Working tree | Repository static | Every unit | Task Results |
| CHK-LIVE | Cluster health | `k3d-hyhome`, read-only | Live cluster | After every merge | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

Static checks run before each commit. Live readings run after each merge and
are recorded in the Task.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| Supported versions rule | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) | REQ-0004 requires pinned components to stay on supported versions. | Non-functional requirements, added by WORK-005 |

##### Consumer Updates

`gitops/README.md`, GDE-0013 and runbook 0003 name the new versions.

## 적용과 확인

### 적용 방법

Follow the units in order and record each check in the Task.

### 확인 기준

Completion needs the evidence for each criterion and the user's decision.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0282](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
