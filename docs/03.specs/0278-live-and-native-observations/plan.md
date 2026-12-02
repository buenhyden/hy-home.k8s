---
title: "Live and Native Observations Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0278-PLAN-0001"
parent_ids: ["SPEC-0278"]
---

# Live and Native Observations Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the recording work for [SPEC-0278](spec.md). The platform owner
and reviewers use it to follow the work unit, its checks and its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-live-and-native-observations.md) owns
execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the operator's report of the live and native observations of
2026-12-02 and the failed Codex `selected-nonstyle` lane.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 records the observations in runbook 0003 and the provider notes and
repairs the skill's interpreter, test first where a test pins the old text.

##### Constraints

The change stays within REQ-0003, REQ-0004 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No agent runs a cluster,
kubectl or external model command.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| An operator observation is read as an agent run | Each line and evidence row names its source | platform |
| A live result is read as covering more than it did | The stated limits stay beside the result | platform |
| The skill change breaks a pinned contract | The affected suites selected for the skill run | platform |

###### Escalation

Stop if a step would need a cluster or external model command.

#### Dependencies

##### Prerequisites

The operator's report in this session and guide 0011.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Runbook and provider-note observation lines, skill interpreter repair and package | None | [Task](01.tasks/tsk-0001-live-and-native-observations.md) | CHK-OBS, CHK-SKILL, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Recorded observations and the repaired skill | none | platform | runbook 0003, `.claude/provider.md`, `.codex/provider.md`, `.agents/skills/k8s-validate/SKILL.md` and this package | AC-0001, AC-0002, AC-0003 | CHK-OBS, CHK-SKILL, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-OBS | Operator observations recorded with source | Operator report in this session | Operator live, provider runtime | Once | Task Results |
| CHK-SKILL | Skill and governance suites | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The observation rows record the operator as source; the suites and document
checks run on the working tree and the staged index.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROMO-001 | [Runbook 0003](../../05.operations/03.runbooks/0003-platform-expansion-bootstrap-runbook.md) | The observed steps and limits stay in the runbook; the provider notes keep the native observations; the skill keeps the interpreter | EVD-002, EVD-004, EVD-007 |

##### Consumer Updates

None.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for all three criteria and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0278](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
