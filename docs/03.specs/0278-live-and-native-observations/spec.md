---
title: "Live and Native Observations"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0278"
---

# Live and Native Observations Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for recording the live and native
observations that the operator made on 2026-12-02, and for the one skill repair
that a native run exposed. The platform owner and reviewers use it before the
merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-live-and-native-observations.md) owns the
execution record and evidence.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator ran the live steps of runbook 0003 on the
`k3d-hyhome` cluster, rendered the external platform charts, ran the
`k8s-validate` skill natively in Claude and Codex, and observed the Codex write
guard admit a change after a brief was recorded. The agent that wrote this
package ran none of those; it records them with their source. The Codex run
failed in `selected-nonstyle` because the skill told it to run
`python3 scripts/qa.py` and the system `python3` lacks `pre_commit`; guide 0011
requires the validation environment interpreter.

### 본문과 규칙

#### Overview

##### Goal

- Record each operator observation with its date, result and limit in runbook
  0003 and in the Claude and Codex provider notes, and keep it apart from
  repository-static evidence.
- Make the `k8s-validate` skill name the validation environment interpreter.

###### Owning Requirements

[REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) owns the depth distinction between static and live
evidence, and [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) owns the separation of repository-static,
provider-runtime and live evidence. [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) stays the architecture owner.

##### Consumers

The consumers are the runbook 0003 operator and the provider-note readers.

#### Scope

##### In Scope

- The observation and status lines of runbook 0003, the observation lines of
  `.claude/provider.md` and `.codex/provider.md`, the commands of
  `.agents/skills/k8s-validate/SKILL.md`, and this package.

##### Out of Scope

These are out of scope:

- running any cluster, kubectl, external model or provider command, the
  findings of the other repository (`hy-home.docker`) beyond naming that they
  were handed off there, a change to the independent-review route, and any
  criterion acceptance.

#### Behavior Contract

##### Inputs and Outputs

Every recorded observation names its source (operator, parent, or an agent's own
check run), its date and its result. A limit the operator stated stays with the
result. A live observation is not promoted to repository-static evidence or the
reverse. The skill's commands run `scripts/qa.py` through
`"$HOME/.venvs/hyhome-validation/bin/python"` and link guide 0011.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each live step of runbook 0003 and the external chart render show their observed date, source and result, with the stated limits and the out-of-repository residual named but not detailed. |
| AC-0002 | The native skill runs and the Codex guard admit path are recorded in the provider notes in their existing observed style, with client identity where known. |
| AC-0003 | The `k8s-validate` skill uses the validation environment interpreter and links guide 0011, and the affected skill and governance suites pass. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-OBS | Operator observations recorded with source | Operator report in this session | Operator live, provider runtime | Once | Task Results |
| CHK-SKILL | Skill and governance suites | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

Runbook 0003 defines the live steps; the operator's report of 2026-12-02 is the
source of the observations.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Operator live observation |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Operator observation |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |

## 적용과 확인

### 적용 방법

The runbook owner repeats the live steps after a chart change; the skill is run
again in each client to observe the corrected commands.

### 확인 기준

The live and native evidence is the operator's observation at one time; the
agent's own checks are repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
