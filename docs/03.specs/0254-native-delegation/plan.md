---
title: "Native Delegation Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0254-PLAN-0001"
parent_ids: ["SPEC-0254"]
---

# Native Delegation Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C03-PARALLEL work for [SPEC-0254](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the [Task](01.tasks/tsk-0001-native-delegation.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C03-PARALLEL, finding K26-01, design D03
and the checkout `e6db9857`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 removes the provider-unit route, states the native delegation
procedure and observes it. Two native subagents of this session wrote
disjoint files in parallel: child A the dispatcher code and tests, child B
the provider notes and documents; the parent wrote the procedure, this
package and the residue closure, and integrated the results.

##### Constraints

The change stays within SAFE-R018, SAFE-R019 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Command-unit behavior
stays unchanged.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A removed provider helper still served command units | Consumer proof per removal and the command-unit suites | platform |
| A legitimate CLI use is removed with the worker route | Only the P12 worker route is removed; review routes and observations stay | platform |
| Parallel children write the same file | Disjoint write sets per child; the parent integrates | platform |

###### Escalation

Stop if a command-unit suite fails or a child writes outside its set.

#### Dependencies

##### Prerequisites

PR #400 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Provider-unit removal, delegation procedure, documents, native observation | None | [Task](01.tasks/tsk-0001-native-delegation.md) | CHK-REG, CHK-SUITE, CHK-NATIVE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Native delegation only, with the dispatcher kept for command units | none | platform | `scripts/work_parallel.py`, `tests/test_work_parallel.py`, `scripts/request_brief.py`, `tests/test_request_brief.py`, `scripts/work_observe.py`, `scripts/README.md`, `scripts/validation/registry.json`, `scripts/validation/contract-suites/`, `.agents/workflows/delegated-development.md`, `.claude/provider.md`, `.codex/provider.md`, `docs/00.workspace/05.environment/0012-independent-review-environment.md`, `docs/03.specs/0223-work-residue-handoff/01.tasks/tsk-0001-work-residue-handoff.md`, `docs/03.specs/work-residue-ledger.json`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-REG, CHK-SUITE, CHK-NATIVE, CHK-DOCS |

###### Change and Rollback

Revert the commit; the removed code returns from Git history.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-SUITE | Selected suites and governance | Working tree | Repository static | Once | Task Results |
| CHK-NATIVE | Native parent and children | This session | Provider runtime | Once | Task Results |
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

`delegated-development.md`, the provider notes and `scripts/README.md` state native delegation.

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
| implements | [SPEC-0254](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
