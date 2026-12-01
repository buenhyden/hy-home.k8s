---
title: "K8s Deployment Disposition"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0244"
---

# K8s Deployment Disposition Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the P13-T03 change contract. Kubernetes deployment of the LLM
Wiki is recorded as not selected for the current scope, and what this
repository hands to the Wiki work is stated: the read-only knowledge input,
the current external dependency contracts and their documents. The platform
owner, reviewers and the Wiki owner use it.

### 책임과 적용 범위

This Spec owns the P13-T03 behavior and acceptance criteria. The
[Plan](plan.md) owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-k8s-deployment-disposition.md) owns the disposition
record, execution and evidence.

## 내용 계약

### 입력과 전제

The operator entered `prompts/kubernetes/P13-T03.md` from package
`llm-wiki-task-prompts-v6_1-2026-12-01` (`version: 6.1.0`) on 2026-12-01 at
`main@862b32e2`. The package records the user's confirmation that the Wiki
runs on server B (Linux 192.168.0.13) under Docker and calls the existing
Ollama on server A (Windows 192.168.0.22). Kubernetes deployment is therefore
not selected. The predecessor `P13-T02-gitops-consumer-validation.json` is
realized as the SPEC-0243 Task.

### 본문과 규칙

#### Overview

##### Goal

The Wiki workload on Kubernetes is disposed as
`NOT_SELECTED_FOR_CURRENT_SCOPE`, separately from the required knowledge
input, which SPEC-0242 completed in AD-0007. Deployment-only fields stay
conditionally inapplicable, and the operational checks stay not run until a
later request selects a deployment.

###### Owning Requirements

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
owns the external interface.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
already states the knowledge source and the not-selected deployment.

##### Consumers

The Wiki repository's work and any later request that selects a Kubernetes
deployment.

#### Scope

##### In Scope

- The deployment disposition and the handoff of the read input, the external
  dependency contracts and their documents.

##### Out of Scope

Out of scope are any workload, namespace, image, Secret, database move,
manifest, Service, EndpointSlice, sync, rollback or cluster run.

#### Behavior Contract

##### Inputs and Outputs

The disposition names the decision, the Wiki host, the current desired-state
commit and the observation state. Each deployment-only field is marked
inapplicable, with the condition that would make it apply.

##### Failure Behavior

A merged manifest is never recorded as reconciliation or operational
acceptance. A deployment that is selected later needs its own exact cluster,
namespace, image, Secret, sync and rollback evidence.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The not-selected decision is recorded with its basis, separately from the completed knowledge input, and the Wiki host stays server B. |
| AC-0002 | No Pod, database, PVC, Ingress, Service, EndpointSlice or manifest is created. Retired routes and host-loopback ports stay out of every endpoint. |
| AC-0003 | Merge success is not taken as reconciliation. The operational checks for sync, readiness and rollback stay `NOT_RUN`, each with its activation condition. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-SCOPE | No deployment object is added | Diff against `862b32e2` | Repository static | Once | Task Results |
| CHK-STATE | Desired and observed state stay apart | SPEC-0242 and SPEC-0243 evidence | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

AD-0007 owns the knowledge source and the deployment statement.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Document review |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Diff scope |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Document review |

## 적용과 확인

### 적용 방법

A later request that selects a Kubernetes deployment reopens this scope
with its own resources and approvals.

### 확인 기준

The evidence is repository-static. No live cluster is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

The package's source card RS-K8S-STATE (read 2026-11-11, not re-read) gives
the separation of desired state from observed state.
