---
title: "ESO Chart Upgrade Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0245-PLAN-0001"
parent_ids: ["SPEC-0245"]
---

# ESO Chart Upgrade Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the ESO chart upgrade for [SPEC-0245](spec.md). The
platform owner and reviewers use it to follow the work unit, its checks and
its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-eso-chart-upgrade.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the operator's request and version choice recorded in the
Spec, the checkout `a4b71b1e`, the SPEC-0241 compatibility window and the
chart 0.14.4 and 0.16.2 sources.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 pins chart 0.16.2 and moves the ESO documents and the assurance
kind list to `v1` in one commit, so that the chart and the manifests move
together. It also adds a `retry` block to the two config Applications.

##### Constraints

The change stays within [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
and the existing ESO configuration.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No secret path, key,
refresh interval or chart value changes, and no cluster sync is run.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The manifests use a field that `v1` changed | Each document is checked against the 0.16.2 CRD `v1` schema (EVD-004) | platform |
| Argo CD applies a `v1` manifest before the new CRDs exist | The chart Application is sync wave 1, ahead of the ESO configuration | platform |
| A config Application syncs `v1` objects before the 0.16.2 CRDs exist | `platform-argocd-config` and `platform-eso-config` gain a `retry` block; `kiali-config` and `monitoring` already have one | platform |
| A revert cannot downgrade once `v1` is stored | Forward recovery on 0.16.2; a downgrade follows the break-glass procedure in the Spec | platform |
| A live CRD still lists `v1alpha1` in `storedVersions` | The operator checks `storedVersions` and backs up the ESO objects before reconciliation | operator |
| A secret stops refreshing after the upgrade | A separate observation checks ExternalSecret readiness after reconciliation; until then the state is unobserved | platform |

###### Escalation

Stop if a document fails the `v1` schema for a reason other than the known
placeholder, or if the review requests changes.

#### Dependencies

##### Prerequisites

PR #376 merged.

##### Shared Resources

The ESO manifests and the assurance kind list are written by this one unit
only.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Chart pin, `v1` migration, assurance kind list and version tables | None | [Task](01.tasks/tsk-0001-eso-chart-upgrade.md) | CHK-SCHEMA, CHK-ASSURANCE, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Chart 0.16.2 with `v1` manifests | none | platform | `gitops/apps/root/platform-external-secrets-operator-app.yaml`, `gitops/apps/root/platform-argocd-config-app.yaml`, `gitops/apps/root/platform-eso-config-app.yaml`, the 8 ESO files under `gitops/platform`, the 3 ESO files under `examples`, `scripts/validation/platform/assurance.py`, `gitops/README.md`, `docs/00.workspace/05.environment/0013-selective-execution-environment.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-SCHEMA, CHK-ASSURANCE, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Before reconciliation, revert the whole commit. After reconciliation, recover
forward on 0.16.2, or follow the break-glass downgrade in the
[Spec](spec.md#behavior-contract).

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-SCHEMA | Target schema fit | CRDs and documents | Local scratch | Once | Task Results |
| CHK-ASSURANCE | Assurance before and after | Working tree | Repository static | Once | Task Results |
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

`gitops/README.md` and GDE-0013 name chart 0.16.2.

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
| implements | [SPEC-0245](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
