---
title: "K8s Retirement Recheck"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0267"
---

# K8s Retirement Recheck Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt P13-L01 of package
`llm-wiki-v6_5`: the Kubernetes legacy, deprecated and retired assets are
rechecked against their current consumers, the earlier dispositions are
reused where they still hold, and a gap in the retired-port policy that the
package names (R62-18) is closed. The platform owner and reviewers use it
before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-k8s-retirement-recheck.md) owns execution, the
disposition table and evidence.

## 내용 계약

### 입력과 전제

SPEC-0240 to SPEC-0244 ran the earlier P13 inputs and were accepted; the
retirement disposition of SPEC-0241 was taken at `92da4970`. Since then
ESO and Istio moved to 0.17.0 and 1.31.4 (SPEC-0245 to SPEC-0247). Work
starts at `main@82c2c019`. No cluster is contacted.

### 본문과 규칙

#### Overview

##### Goal

- Recheck every SPEC-0241 row against the current tree and record a current
  disposition with its evidence.
- Refuse a NetworkPolicy that reaches the retired PostgreSQL ports through
  an `endPort` range or an all-ports rule to an address outside the
  cluster's pod and service networks.

###### Owning Requirements

[REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) owns fail-closed policy checks,
[REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md) owns versions read from the executable source, and
[REQ-0004-IF-0001](../../01.requirements/0004-current-local-gitops-platform.md) keeps history apart from current authority.
AD-0007 stays the architecture owner.

##### Consumers

The consumers are the policy gate over `gitops` and `examples`, the
platform assurance and the operator.

#### Scope

##### In Scope

- `policy/conftest/kubernetes.rego` and `policy/conftest/kubernetes_test.rego`.
- The disposition record in this package.

##### Out of Scope

These are out of scope:

- restoring any retired route, check or example;
- changing GitOps manifests, chart versions or the live cluster;
- the K8s Wiki deployment, which stays not selected.

#### Behavior Contract

##### Inputs and Outputs

The policy reads one NetworkPolicy and denies an egress port, or a port
range, that contains 15432 or 15433, and an egress rule without ports that
has no peer or an `ipBlock` outside `10.42.0.0/16` and `10.43.0.0/16`.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The policy refuses the retired PostgreSQL ports through an exact port, an `endPort` range or an all-ports rule outside the cluster networks, allows in-cluster all-ports rules and clear ranges, and every declared manifest still passes. |
| AC-0002 | Every earlier retirement row has a current disposition with its consumers, retention, replacement and evidence; no retired route, check or example is restored, and current API versions are read from the pinned sources. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing policy tests | `policy/conftest` | Repository static | Once | Task Results |
| CHK-GATE | Policy over the declared manifests | `gitops`, `examples` | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompt P13-L01 and its sources R62-18, RS-K8S-DEPRECATION and
RS-GIT-RESTORE define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Regression |
| [REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Source read |
| [REQ-0004-IF-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Read review |

## 적용과 확인

### 적용 방법

The policy gate applies the rule on every manifest change.

### 확인 기준

All evidence is repository-static or a read of a pinned public chart; no
cluster was contacted.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Kubernetes NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) | `endPort` ranges and rules without ports (R62-18) |
| [Kubernetes deprecation policy](https://kubernetes.io/docs/reference/deprecation-policy/) | A served, non-deprecated version may be retained (RS-K8S-DEPRECATION) |
