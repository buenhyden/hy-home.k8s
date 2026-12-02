---
title: "K8s Read Contract Binding"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0269"
---

# K8s Read Contract Binding Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt P13-T01 of package
`llm-wiki-v6_5`: the durable Kubernetes knowledge-source contract for the
Wiki collector is reused, its missing source-policy digest is added, and the
declared, retired and observed state is recorded apart. The platform owner
and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-k8s-read-contract-binding.md) owns the
source-boundary record and evidence.

## 내용 계약

### 입력과 전제

[REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) already names the fixed `main` commit, the read
allowlist and exclusions, desired-state labelling and the observation rule;
SPEC-0242 was its earlier audit. Work starts at `main@529b313e`. No cluster
is contacted.

### 본문과 규칙

#### Overview

##### Goal

- Bind the source policy by the Git blob ID of the requirement file at the
  fixed commit, so a changed policy is a new revision.
- Record the source boundary: desired resources, retired resources, active
  consumers, external dependencies and unobserved cluster state.

###### Owning Requirements

[REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) owns the read contract.

##### Consumers

The consumer is the Wiki collector on server B, owned by its own repository.

#### Scope

##### In Scope

- REQ-0004-IF-0002, its criterion 06 and trace row, and this package.

##### Out of Scope

These are out of scope:

- the collector's own implementation;
- any Kubernetes object, deployment or cluster observation;
- removing the plain-text AD-0007, Archived Lineage and member-transfer
  mentions, which P17 owns.

#### Behavior Contract

##### Inputs and Outputs

The collector reads the allowlisted paths at one fixed commit and records
that commit and the requirement file's blob ID; either changing makes a new
revision.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | REQ-0004-IF-0002 binds the fixed commit and the source-policy blob ID while keeping its allowlist, exclusions, desired-state labelling and no-object rule. |
| AC-0002 | The record keeps desired, retired and observed state apart, restores no retired route or loopback endpoint, keeps the Valkey owner, and leaves the cluster unobserved. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-READ | Source and contract readings | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompt P13-T01 and its sources RS-K8S-STATE and R62-18 define the
scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Read review |
| [REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Source read |

## 적용과 확인

### 적용 방법

The collector applies the contract at each new source revision.

### 확인 기준

All evidence is repository-static; the collector's adherence and the cluster
are not observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/) | Desired spec and observed status are separate (RS-K8S-STATE) |
