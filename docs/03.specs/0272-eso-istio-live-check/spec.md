---
title: "ESO and Istio Live Check"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0272"
---

# ESO and Istio Live Check Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for the operator's request of
2026-12-02 to run the live ESO 0.17.0 and Istio 1.31.4 checks of runbook
0003 on the local cluster and record them. The platform owner and reviewers
use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-eso-istio-live-check.md) owns the observations.

## 내용 계약

### 입력과 전제

Runbook 0003 in `docs/05.operations/03.runbooks` lists the checks; SPEC-0257
and SPEC-0263 left them unobserved. The cluster is `k3d-hyhome` and the
desired state is `main@87d52aaf`.

### 본문과 규칙

#### Overview

##### Goal

- Observe the runbook checks with read-only reads and record each result
  apart from the desired state.

###### Owning Requirements

[REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) keeps the live-observation depth apart from static
results.

##### Consumers

The consumers are the operator and the runbook owner.

#### Scope

##### In Scope

- Read-only `kubectl get` on `k3d-hyhome` and the record in this package.

##### Out of Scope

These are out of scope:

- any apply, delete, restart or sync;
- reading or recording secret values, and the runbook backup step.

#### Behavior Contract

##### Inputs and Outputs

The inputs are the cluster's CRDs, deployments, ExternalSecrets, stores,
PeerAuthentication and Argo CD Applications; the output is the observation
table.

##### Failure Behavior

A failed check is recorded as FAIL and the runbook escalation applies.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The ESO checks of runbook 0003 are observed: core CRDs store only `v1`, no object is left in `v1beta1`, the 0.17.0 controller runs, and every ExternalSecret and store is Ready. |
| AC-0002 | The Istio checks are observed: at least 10 Istio CRDs, `istiod`, `istio-cni` and Kiali available at their pinned versions, and the Argo CD Applications synced and healthy; each unobservable step is named. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-LIVE | Read-only cluster readings | `k3d-hyhome` | Local cluster, read-only | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

Runbook 0003 defines the checks.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Live observation |
| [REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Live observation |

## 적용과 확인

### 적용 방법

The runbook owner repeats the checks after a chart change.

### 확인 기준

The evidence is a read-only observation of the local cluster at one time.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |

### 외부 근거

No external source is adopted.
