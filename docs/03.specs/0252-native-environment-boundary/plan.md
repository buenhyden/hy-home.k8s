---
title: "Native Environment Boundary Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0252-PLAN-0001"
parent_ids: ["SPEC-0252"]
---

# Native Environment Boundary Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C02-NATIVE work for [SPEC-0252](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-native-environment-boundary.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C02-NATIVE, finding K26-07, the C01
reconciliation, the checkout `f73ae0fb` and the 2026-12-01 observations.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 separates the environment responsibilities, removes the retired VM
route, corrects the brief admission message and closes two residue entries.
Native subagents wrote disjoint files: one the VM code and tests, one
GDE-0013; the parent wrote the rest.

##### Constraints

The change stays within SAFE-R018, SAFE-R019 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No cluster, VM or
container starts.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A removed VM helper still served the host route | Consumer proof per deletion, host suites and an independent review | platform |
| A stale VM lease confuses cleanup | It is left for the operator; the host route never creates one | operator |
| Codex cannot record a brief in `workspace-write` | The message names the store failure; the provider note gives the `--add-dir` workaround | platform |

###### Escalation

Stop if a host-route suite fails or the review requests changes.

#### Dependencies

##### Prerequisites

PR #398 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Environment boundary, VM route removal, brief message, residue closure | None | [Task](01.tasks/tsk-0001-native-environment-boundary.md) | CHK-REG, CHK-SUITE, CHK-OBS, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | One agent environment boundary, a host-only selective route and a precise brief message | none | platform | `docs/00.workspace/05.environment/0013-selective-execution-environment.md`, `scripts/test_cluster.py`, `scripts/test_cluster_environment.py`, `scripts/environment_admission.py`, `scripts/test_cluster_vm.py`, `scripts/test_cluster_vm_lifecycle.py`, `scripts/test_cluster_vm_transport.py`, `scripts/README.md`, `scripts/validation/registry.json`, `scripts/validation/contract-suites/test-cluster.json`, `scripts/request_brief.py`, `tests/test_test_cluster.py`, `tests/test_test_cluster_durability.py`, `tests/test_test_cluster_lifecycle.py`, `tests/test_test_cluster_vm.py`, `tests/test_test_cluster_vm_boundaries.py`, `tests/test_request_brief.py`, `tests/test_repository_quality_rules.py`, `.codex/provider.md`, `docs/03.specs/0223-work-residue-handoff/01.tasks/tsk-0001-work-residue-handoff.md`, `docs/03.specs/work-residue-ledger.json`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003, AC-0004 | CHK-REG, CHK-SUITE, CHK-OBS, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Revert the commit; the deleted modules return from Git history.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-SUITE | Selected contract suites | Working tree | Repository static | Once | Task Results |
| CHK-OBS | Residue observations | Local stores | Read-only local | Once | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer context | Once | Task Results |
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

GDE-0013, `scripts/README.md` and `.codex/provider.md` state the current
boundary.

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
| implements | [SPEC-0252](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
