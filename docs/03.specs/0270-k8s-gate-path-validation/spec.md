---
title: "K8s Gate Path Validation"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0270"
---

# K8s Gate Path Validation Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt P13-T02 of package
`llm-wiki-v6_5`: the retired-port NetworkPolicy refusal is proven through
the full affected-lane selector and gate path with isolated fixtures, and
the GitOps consumers, required checks, review rule, document disposition and
readiness boundaries are re-verified for reuse. The platform owner and
reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-k8s-gate-path-validation.md) owns the record
and evidence.

## 내용 계약

### 입력과 전제

SPEC-0243 validated the GitOps consumers; SPEC-0267 extended the
retired-port rule after reproducing the gap at the policy level; SPEC-0269
bound the read contract. Work starts at `main@da9b6c50`. No cluster is
contacted.

### 본문과 규칙

#### Overview

##### Goal

- Run each risky NetworkPolicy shape through the full gate path and keep the
  policy unchanged when the gate already refuses it.
- Re-verify the remaining consumer, check, review and readiness boundaries
  for reuse.

###### Owning Requirements

[REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) owns fail-closed policy checks and
[REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) keeps validation depths apart.

##### Consumers

The consumers are the affected and staged lanes, the operator and the later
P13 inputs.

#### Scope

##### In Scope

- Fixture runs in a temporary worktree and the record in this package.

##### Out of Scope

These are out of scope:

- policy, validator, manifest or cluster changes when the gate already
  refuses;
- restoring the retired `independent-review` hosted check.

#### Behavior Contract

##### Inputs and Outputs

Each fixture is placed alone under `gitops/platform/network-policies/` and
passed to the affected lane as its path set; the expected result is a
`policy-gates` refusal for every risky shape and a pass for the control.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Through the full gate path, an `endPort` range over 15432 or 15433 for TCP and UDP, an external rule with omitted or empty `ports`, and a rule with no peer and no ports are each refused by `policy-gates`, an in-cluster all-ports rule passes it, and the policy stays unchanged. |
| AC-0002 | The GitOps consumers, required checks, risk-based review rule, document disposition and readiness boundaries are re-verified with their current evidence and reused; no retired route or hosted check is restored. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-GATE | Full gate path per fixture | Temporary worktree | Repository static | Once | Task Results |
| CHK-READ | Current boundary readings | Tree and remote protection | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompt P13-T02 and its sources R62-18, RS-K8S-STATE and
RS-K8S-DEPRECATION define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Gate path run |
| [REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Read review |

## 적용과 확인

### 적용 방법

The lanes apply the policy on every manifest change.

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
| [Kubernetes NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) | `endPort` ranges and rules without ports (R62-18) |
