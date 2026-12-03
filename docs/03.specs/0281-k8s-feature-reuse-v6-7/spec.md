---
title: "K8s Feature Reuse Review v6.7"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0281"
---

# K8s Feature Reuse Review v6.7 Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt P13-I01 of package
`llm-wiki-v6_7`: the accepted Kubernetes input, GitOps and selective
deployment features are re-evaluated against the changes since the
SPEC-0268 review, and each is
reused or improved only on a verified gap or a same-baseline gain. The
platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-k8s-feature-reuse-v6-7.md) owns the
evaluation table and evidence.

## 내용 계약

### 입력과 전제

SPEC-0268 evaluated these features at `2e115ed3` and was accepted.
SPEC-0270 and SPEC-0274 later accepted the selector and port-range
protections, and SPEC-0280 changed two consumers after the package's drift
head `5000db75`: the istiod metrics provider and the Argo CD EndpointSlice
exclusion. Work starts at `main@ff836ab9`. No cluster is contacted.

### 본문과 규칙

#### Overview

##### Goal

- Re-evaluate every SPEC-0268 row against the delta to the current head and
  record one disposition with its current evidence.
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
- P17 execution, cutover and the Wiki deployment, which stays
  NOT_SELECTED;
- reads of other repositories before P01-W00.

#### Behavior Contract

##### Inputs and Outputs

The inputs are the current tree, the delta since `5000db75` and the gate
readings; the output is the evaluation table.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each accepted feature has a current disposition with its original acceptance, current evidence, changed consumer, gap and reason; accepted work is reused, not reimplemented, and no improvement is claimed without a verified gap or a same-baseline measurement. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-GATE | Current gate readings | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompt P13-I01 and its acceptance cases AC-P13-I01-01 to
AC-P13-I01-06 and R65-P13-I01-01 define the scope.

###### Historical and Navigation

SPEC-0268 holds the previous evaluation.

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
