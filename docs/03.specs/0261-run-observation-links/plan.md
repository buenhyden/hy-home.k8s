---
title: "Run Observation Links Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0261-PLAN-0001"
parent_ids: ["SPEC-0261"]
---

# Run Observation Links Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C09-OBSERVABILITY work for [SPEC-0261](spec.md). The
platform owner and reviewers use it to follow the work unit, its checks and
its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-run-observation-links.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C09-OBSERVABILITY, design D09, finding
K26-03 and the checkout `5d375fc6`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 links native units to the run observation, makes the analysis
status read the live timer, and clarifies SDLC-R038. Two native children of
this session wrote the two scripts and their tests in parallel; the parent
wrote the README, SDLC-R038 and this package; a native read-only reviewer
checked the result.

##### Constraints

The change stays within the C04 store purposes and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No store, hook, provider
setting or systemd unit is added or changed.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The observation reads conversation content | It reads only session and record metadata, never transcripts or the content table | platform |
| A failed systemd read looks like success | The status marks it unobserved with its reason | platform |
| An unscanned child looks like a zero-length run | Its times stay null and it is marked not scanned | platform |

###### Escalation

Stop if a needed field requires a new hook or store.

#### Dependencies

##### Prerequisites

PR #417 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Native unit join, live timer status, SDLC-R038 | None | [Task](01.tasks/tsk-0001-run-observation-links.md) | CHK-REG, CHK-LIVE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Run facts readable live and linked | none | platform | `scripts/work_observe.py`, `scripts/session_analysis.py`, `tests/test_work_observe.py`, `tests/test_session_analysis.py`, `scripts/README.md`, `docs/00.workspace/03.process/sdlc.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-REG, CHK-LIVE, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-LIVE | Real read-only runs of both commands | Local stores and user systemd | Local host | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The selected checks run on the working tree and the staged index before the
commit and again in the hosted pull request route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

`scripts/README.md` and SDLC-R038 describe the changed behavior.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for all three criteria and the operator's
criterion decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0261](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
