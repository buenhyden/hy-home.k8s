---
title: "Precutover Skills"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0298"
---

# Precutover Skills Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A07-SKILLS of package
`workspace-governance-precutover` 6.1.0: the shared skills point to the
current owners of parallel work, temporary documents, the providers, the
question budget and the external-contract scope. The platform owner and
reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-skills.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The seventeen skills predate the Antigravity surface, the per-task question
budget and the native-children rule; the planning skills did not say how to
run independent units, the routing skill did not say that Stage 02 and 03
documents are temporary, and the Antigravity note left skills and rules
open.

### 본문과 규칙

#### Overview

##### Goal

- Point each affected skill to its current owner instead of restating it.
- Keep the seventeen skills, their sidecars and links, explicit-only use and
  k8s-validate as they are.
- State how Antigravity reads the skills and what stays unobserved.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps procedures bounded and owned once.

##### Consumers

Every agent that invokes a planning, routing, audit or contract skill, and
Antigravity sessions.

#### Scope

##### In Scope

- `execution-plan`, `task-breakdown`, `docs-stage-routing`,
  `workspace-harness-audit` and `external-service-contract-audit`.
- `.agents/providers/antigravity/provider.md`.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- a new skill, a copy per provider, or a change to explicit-only use;
- a trigger-description optimization, since every skill is explicit-only;
- an Antigravity session, which only the operator can start.

#### Behavior Contract

##### Inputs and Outputs

Each edited skill names the owner of the rule it applies and the reason for
it; the Antigravity note names the native skill path and what is unobserved.

##### Failure Behavior

A skill that copied a policy value would be a finding of the harness audit;
the governance validator keeps the skill set, sidecars and links closed.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The planning skills send independent units to current-session native children with disjoint write sets and rule out worker pools and a worktree per child; the routing skill treats Stage 02 and 03 as temporary and links durable owners; the audit skills name the three surfaces, the question budget, the handoff rule and the contract scope by owner; the skill set, sidecars and links are unchanged. |
| AC-0002 | An operator-started Antigravity session shows which canonical skills it discovers and how it treats an explicit-only skill. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Governance validator and skill checks | Working tree | Repository static | Every change | Task Results |
| CHK-EVAL | Representative, near-miss and bad-input prompts | Edited skills | Native child agent | Once | Task Results |
| CHK-NATIVE | Antigravity skill discovery | Antigravity session | Operator workspace | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A07-SKILLS, the installed `skill-creator` procedure and
the Antigravity research define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Validator, skill evaluation and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Native session observation |

## 적용과 확인

### 적용 방법

Merge, then observe the skills in an operator-started Antigravity session.

### 확인 기준

The validator, the skill evaluation and later the native records are the
evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Antigravity skills](https://antigravity.google/docs/skills) | Workspace skill path and selection |
