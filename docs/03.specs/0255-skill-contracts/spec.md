---
title: "Skill Contracts"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0255"
---

# Skill Contracts Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C03A-SKILLS of package
`workspace_governance_precutover_3_2_0_20261201`: the shared skill procedures
and their references follow the current templates, durable owners and
conditional technical facts. The platform owner and reviewers use it before
the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-skill-contracts.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

Findings K32-03, K32-04 and K32-05 report that three skills name stale
template sections, that several skills depend on Archived Lineage, permanent
ID reservation, Git recovery or `_workspace` files, and that four references
state conditional facts as universal ones. Work starts at `main@f52bb551`.

### 본문과 규칙

#### Overview

##### Goal

- ops-runbook, incident-postmortem and risk-report name the sections the
  current runbook, postmortem, incident and Plan templates actually carry.
- requirements-to-design, task-breakdown, workspace-harness-audit,
  docs-stage-conformance, incident-postmortem and the
  external-service-contract-audit reference cite current durable owners
  instead of Archived Lineage, permanent ID reservation, Git recovery as a
  deletion precondition, `_workspace` files or an ADR number.
- The vulnerability-patterns, k8s-security-audit, deployment-strategies and
  rca-methodology references separate conditions from universal rules:
  Secret `list`/`watch` exposes values, `immutable: false` and a fixed
  rotation period depend on the operating owner, traffic mirroring still
  executes mirrored requests, and probability products need independence.

###### Owning Requirements

[REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns the role and skill semantics, and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the sessions and roles that load these skills through
`.claude/skills/<id>` and the Codex sidecars.

#### Scope

##### In Scope

- The text of the twelve named skills and references.

##### Out of Scope

These are out of scope:

- skill names, paths, frontmatter, sidecars, symlinks and explicit-only
  invocation, which stay as they are;
- the template envelopes and payloads, and renumbering, which stays for P17;
- the five skills the design keeps unchanged.

#### Behavior Contract

##### Inputs and Outputs

A reader of each changed skill reaches the current template heading or
durable owner it names, and reads conditional facts with their conditions.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The three template-consuming skills name only headings the current templates carry. |
| AC-0002 | No changed skill depends on Archived Lineage, permanent ID reservation, Git recovery as a deletion precondition, a `_workspace` file or an ADR number for a current rule. |
| AC-0003 | The four references state the Secret value exposure, the conditional immutability and rotation, the mirrored-request side effects and the independence condition, without a new universal gate. |
| AC-0004 | The 17 skills keep their names, paths, sidecars, symlinks and invocation settings, and the existing skill and document checks pass. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-READ | Headings, owners and conditions read against their targets | Changed skills | Repository static | Once | Task Results |
| CHK-GOV | Registry, projection and symlink checks | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The skill references are conceptual guidance; this Spec adds no gate.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |
| [REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |
| [REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |
| [REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Existing checks |

## 적용과 확인

### 적용 방법

Sessions load the changed skills through their existing projections.

### 확인 기준

All evidence is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

The references cite their official sources inline.
