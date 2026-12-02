---
title: "K8s Feature Reuse Recheck"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0268"
---

# K8s Feature Reuse Recheck Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt P13-I01 of package
`llm-wiki-v6_5`: the accepted Kubernetes input, GitOps and selective
deployment features are re-evaluated against current evidence, and each is
reused or improved only on a verified gap or a same-baseline gain. The
platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-k8s-feature-reuse-recheck.md) owns the
evaluation table and evidence.

## 내용 계약

### 입력과 전제

SPEC-0240 evaluated these features at `cbde9cd1` and was accepted; since
then ESO and Istio moved to 0.17.0 and 1.31.4 (SPEC-0245 to SPEC-0247) and
SPEC-0267 closed the retired-port range gap. Work starts at
`main@2e115ed3`. No cluster is contacted.

### 본문과 규칙

#### Overview

##### Goal

- Re-evaluate every SPEC-0240 row and record one disposition with its
  current evidence.
- Claim no improvement without a verified gap or a same-baseline
  measurement.

###### Owning Requirements

[REQ-0004-FR-0011](../../01.requirements/0004-current-local-gitops-platform.md) owns ordered review units and
[REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md) owns versions read from the executable source.

##### Consumers

The consumers are the operator and the later P13 inputs.

#### Scope

##### In Scope

- The evaluation record in this package.

##### Out of Scope

These are out of scope:

- code, manifest, chart or cluster changes;
- the full selector validation of P13-T02.

#### Behavior Contract

##### Inputs and Outputs

The inputs are the current tree and the gate readings; the output is the
evaluation table.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each accepted feature has a current disposition with its original acceptance, current evidence, gap and reason; accepted work is reused, not reimplemented, and no improvement is claimed without a verified gap or a same-baseline measurement. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-GATE | Current gate readings | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompt P13-I01 and its sources RS-K8S-DEPRECATION and R62-18
define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0011](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Read review |
| [REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Source read |

## 적용과 확인

### 적용 방법

The operator reads the evaluation table before the later P13 inputs.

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
| [Kubernetes deprecation policy](https://kubernetes.io/docs/reference/deprecation-policy/) | A served, non-deprecated version needs no change (RS-K8S-DEPRECATION) |
