---
title: "K8s Source Boundary"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0242"
---

# K8s Source Boundary Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the P13-T01 change contract: a read-only knowledge source
contract that lets the LLM Wiki read this repository. It keeps the desired
state, bound to a Git commit, apart from observed cluster state, which needs
an approved observation with its time. The platform owner, reviewers and the
Wiki's collector owner use it.

### 책임과 적용 범위

This Spec owns the P13-T01 behavior and acceptance criteria. The
[Plan](plan.md) owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-k8s-source-boundary.md) owns the field-level
contract, execution and evidence.

## 내용 계약

### 입력과 전제

The operator entered `prompts/kubernetes/P13-T01.md` from package
`llm-wiki-task-prompts-v6_1-2026-12-01` (`version: 6.1.0`) on 2026-12-01. Work
started after PR #371 merged at `main@17dd75e3`. The package confirms the
following:

- The Wiki runs on server B (Linux 192.168.0.13) under Docker.
- Kubernetes deployment of the Wiki is `NOT_SELECTED`.
- This repository is a read-only knowledge input.

The predecessor outputs `P07-A01-source-inventory.json` and
`P07-A01-survey-denominators.json` have not been produced and are not read.

### 본문과 규칙

#### Overview

##### Goal

[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
gains one interface: the read-only knowledge source. It names the read and
excluded paths and the labeling of desired state, and it states that observed
state needs a separately approved observation. The Task records the
field-level contract at `17dd75e3`.

###### Owning Requirements

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
owns the external interface.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
stays the architecture owner, and ADR-0049 keeps the retired route.

##### Consumers

The LLM Wiki collector (`buenhyden/hy-home.llm-wiki`) and the package's later
P13 prompts.

#### Scope

##### In Scope

- The AD-0007 knowledge source interface.
- The field-level contract: source commit, paths, desired resources, retired
  resources, consumers, external dependencies, the observation state and the
  deployment selection.

##### Out of Scope

These are out of scope:

- any manifest, workload, Service or EndpointSlice;
- a cluster observation;
- a Wiki deployment;
- the Wiki collector itself, which belongs to the Wiki repository's tasks.

#### Behavior Contract

##### Inputs and Outputs

The input is the repository at one fixed `main` commit. The output is a set
of facts, each labeled with:

- the commit it was read from;
- its desired or observed status;
- when the status is observed, the cluster identity and observation time.

##### Failure Behavior

The contract refuses three things:

- reporting a resource as running without an approved observation;
- turning a host-loopback database or a retired route into a Kubernetes
  endpoint;
- reading an excluded path.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Desired state is reported with its commit, and observed state is `NOT_OBSERVED` unless an approved observation with cluster identity and time exists. No resource is called running from Git alone. |
| AC-0002 | Retired routes stay retired, and the retained Valkey contract keeps its owner and consumer. Host-loopback databases are recorded as outside Kubernetes and never become endpoints. |
| AC-0003 | The read source contract is complete without a deployment selection. It names allowed and excluded paths, external dependencies with their runtime owner, and the deployment state `NOT_SELECTED`. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-INVENTORY | Desired resources and consumers at the commit | `17dd75e3` | Repository static | Once | Task Results |
| CHK-OBSERVE | Whether a cluster observation exists | Local kubectl contexts and containers | Local read-only | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

AD-0007 owns the interface, and ADR-0049 owns the retirement.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Inventory and observation check |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Consumer search |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Document review |

## 적용과 확인

### 적용 방법

The Wiki collector reads the paths that AD-0007 names, at one commit, and
labels every fact with that commit.

### 확인 기준

The evidence is repository-static and a local read-only check. No live
cluster is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

[Kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/)
(package source card RS-K8S-STATE, read 2026-11-11 and not re-read)
separates an object's `spec`, the desired state, from its `status`, the
observed state.
