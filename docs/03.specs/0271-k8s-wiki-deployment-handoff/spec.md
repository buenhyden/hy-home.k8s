---
title: "K8s Wiki Deployment Handoff"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0271"
---

# K8s Wiki Deployment Handoff Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt P13-T03 of package
`llm-wiki-v6_5`: the Wiki's Kubernetes deployment stays not selected for
the current scope, and the Wiki side receives the current read contract and
external dependency owners as durable documents rather than temporary
architecture or Spec records. The platform owner and reviewers use it
before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-k8s-wiki-deployment-handoff.md) owns the
disposition record and evidence.

## 내용 계약

### 입력과 전제

SPEC-0244 recorded the non-selection and was accepted; its handoff pointed
to AD-0007, SPEC-0242 and SPEC-0241, which leave at P17. SPEC-0269 bound
[REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) to its policy digest and SPEC-0270 proved the gate
path. Work starts at `main@da9b6c50` with SPEC-0270 merging. No cluster is
contacted.

### 본문과 규칙

#### Overview

##### Goal

- Keep the Kubernetes deployment of the Wiki not selected, with every
  deployment field recorded as not applicable.
- Hand the current read contract and external dependencies to the Wiki side
  through durable owners only.

###### Owning Requirements

[REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) owns the read contract and the non-selection, and
[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) owns the external service interfaces.

##### Consumers

The consumer is the Wiki work on server B, owned by its own repository.

#### Scope

##### In Scope

- The disposition and handoff record in this package.

##### Out of Scope

These are out of scope:

- any workload, database move, manifest, Service, EndpointSlice, ingress,
  sync or rollback;
- the ESO and Istio live observations, which stay with the runbook owner.

#### Behavior Contract

##### Inputs and Outputs

The input is the current tree; the output is the field record and the
durable handoff list.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The deployment stays NOT_SELECTED_FOR_CURRENT_SCOPE with server B as the fixed Wiki host; every deployment field is not applicable with its condition, and no workload, database move or cluster change is made. |
| AC-0002 | The handoff names only durable owners for the read contract and the external dependencies, at the current contract revision, and no temporary document is a runtime input. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-READ | Current readings | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompt P13-T03 and its source RS-K8S-STATE define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Read review |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Source read |

## 적용과 확인

### 적용 방법

The Wiki work reads the durable owners at each new source revision.

### 확인 기준

All evidence is repository-static; no cluster was contacted.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/) | Desired spec and observed status are separate (RS-K8S-STATE) |
