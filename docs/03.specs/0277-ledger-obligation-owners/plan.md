---
title: "Ledger Obligation Owners Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0277-PLAN-0001"
parent_ids: ["SPEC-0277"]
---

# Ledger Obligation Owners Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the transfer work for [SPEC-0277](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-ledger-obligation-owners.md) owns
execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the operator's decision of 2026-12-02, the open ledger entries
and their source rows in the SPEC-0223 Task.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 checks each entry's surface in the current tree, states each
still-valid condition at its owner, reads the hosted runs for W06-H02 and
records the P17 closure obligation.

##### Constraints

The change stays within REQ-0003 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. The ledger and the
SPEC-0223 package are not edited, and no rule ID is created.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A statement copies a policy body or changes a rule | Each statement is one limit or next-action line beside the rule it qualifies; no rule cell changes | platform |
| A condition is stated for a surface that is gone | Each surface is checked in the current code and owners before a statement is placed | platform |
| A hosted run is read as a later one | Each run is matched to its pull request head SHA | platform |

###### Escalation

Stop if a step would edit the ledger or the SPEC-0223 package.

#### Dependencies

##### Prerequisites

The work residue ledger and the SPEC-0223 Task.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Owner statements, hosted-run reading and obligation record | None | [Task](01.tasks/tsk-0001-ledger-obligation-owners.md) | CHK-OWNER, CHK-HOSTED, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Conditions at their owners and the obligation record | none | platform | `docs/00.workspace/05.environment/0012-independent-review-environment.md`, `.agents/governance/context-and-memory.md`, `.agents/workflows/delegated-development.md`, the Stage 03 README and this package | AC-0001, AC-0002, AC-0003 | CHK-OWNER, CHK-HOSTED, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-OWNER | Condition stated at its owner, or retirement evidenced | Owner documents and code | Repository static | Once | Task Results |
| CHK-HOSTED | Selected steps ran in hosted runs | `gh run view` | Hosted CI | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The surface checks run on the working tree, the hosted runs are read with
`gh run view`, and the document checks run on the staged index and in the
hosted route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROMO-001 | [Independent review environment guide](../../00.workspace/05.environment/0012-independent-review-environment.md) | W07-H05: the original Desktop→SSH path stays failed and excluded, and its own write-denial probe reruns if it is selected again | EVD-002 |
| PROMO-002 | [Context and memory policy](../../../.agents/governance/context-and-memory.md) | W08-H01, W08-H02, W08-H04 and W08-H05 stated under Enforcement Limits; no rule ID changes | EVD-002 |
| PROMO-003 | [Delegated development](../../../.agents/workflows/delegated-development.md) | W10-H03 stated under Verification Limits | EVD-002 |

##### Consumer Updates

None; the statements add no consumer.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for all three criteria and the operator's
decision.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0277](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
