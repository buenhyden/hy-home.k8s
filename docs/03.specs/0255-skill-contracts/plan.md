---
title: "Skill Contracts Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0255-PLAN-0001"
parent_ids: ["SPEC-0255"]
---

# Skill Contracts Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C03A-SKILLS work for [SPEC-0255](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the [Task](01.tasks/tsk-0001-skill-contracts.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C03A-SKILLS, findings K32-03 to K32-05,
design D03A and the checkout `f52bb551`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 corrects the skill text. Three native subagents of this session
wrote disjoint skill sets in parallel: child 1 the template-consuming skills,
child 2 the lifecycle and ID skills, child 3 the security references. The
parent wrote the RCA reference and this package, and integrated and reviewed
the results.

##### Constraints

The change stays within SAFE-R018, SAFE-R019 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Names, sidecars,
symlinks and invocation settings stay unchanged.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A redirected owner does not say what the skill claims | Each target is read before it is cited | platform |
| A conditional reference becomes a new gate | References stay guidance; no validator changes | platform |
| Parallel children write the same file | Disjoint write sets per child; the parent integrates | platform |

###### Escalation

Stop if a skill check fails or a child writes outside its set.

#### Dependencies

##### Prerequisites

PR #403 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Skill and reference text | None | [Task](01.tasks/tsk-0001-skill-contracts.md) | CHK-READ, CHK-GOV, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Skills follow current templates, owners and conditions | none | platform | `.agents/skills/` (the twelve named skills and references), `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003, AC-0004 | CHK-READ, CHK-GOV, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-READ | Headings, owners and conditions | Changed skills | Repository static | Once | Task Results |
| CHK-GOV | Registry, projection and symlinks | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The selected checks run on the staged index before the commit and again in
the hosted pull request route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

None beyond the skills.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for all four criteria and the operator's
criterion decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0255](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
