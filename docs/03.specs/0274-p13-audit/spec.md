---
title: "P13 Audit"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0274"
---

# P13 Audit Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for the operator's request of
2026-12-02 to review the executed prompts P13-L01, P13-I01, P13-T01, P13-T02
and P13-T03 of package `llm-wiki-v6_5` without re-running them, and to fix
what is verified. The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-p13-audit.md) owns the finding dispositions and
evidence.

## 내용 계약

### 입력과 전제

The prompts were executed as SPEC-0267 to SPEC-0271 and accepted. Two
read-only reviewers audited them at `main@b429a06d`. Completed evidence rows
are not edited; corrections to them are recorded here.

### 본문과 규칙

#### Overview

##### Goal

- Refuse a NetworkPolicy egress port entry that names a protocol but no port
  when it reaches outside the cluster networks, because it opens every port
  of that protocol, the retired PostgreSQL ports included.
- Hand the Wiki only owners inside its read allowlist.
- Give every audit finding a disposition and map the logical output fields
  the earlier records left out.

###### Owning Requirements

[REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) owns fail-closed policy checks and
[REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) owns the Wiki read contract.

##### Consumers

The consumers are the policy gate, the Wiki work on server B and the P17
owner.

#### Scope

##### In Scope

- `policy/conftest/kubernetes.rego`, `policy/conftest/kubernetes_test.rego`,
  a note in the SPEC-0271 Task and this package.

##### Out of Scope

These are out of scope:

- re-running the executed prompts, GitOps manifest changes and cluster
  changes;
- rewriting the README routers that name temporary stages, which P17 owns.

#### Behavior Contract

##### Inputs and Outputs

The policy denies an egress port entry without `port` whose rule has no
peer or an `ipBlock` outside `10.42.0.0/16` and `10.43.0.0/16`.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | A protocol-only egress port entry to an external address or without a peer is refused by the policy and through the full gate path, the same entry inside the pod network is allowed, and every declared manifest still passes, proven by tests that failed before the change. |
| AC-0002 | The Wiki handoff names only owners inside the REQ-0004-IF-0002 allowlist. |
| AC-0003 | Every P13 audit finding has one disposition with its evidence, the logical output fields left out earlier are mapped or marked unknown or not applicable, and the routers into excluded stages are handed to P17. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing policy tests and the gate path | `policy/conftest`, a temporary worktree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompts P13-L01 to P13-T03 and source R62-18 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0010](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Regression and gate path |
| [REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Read review |
| [REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Read review |

## 적용과 확인

### 적용 방법

The policy gate applies the rule on every manifest change.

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
| [Kubernetes NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) | A port entry without a port matches every port of its protocol (R62-18) |
