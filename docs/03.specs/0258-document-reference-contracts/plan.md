---
title: "Document Reference Contracts Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0258-PLAN-0001"
parent_ids: ["SPEC-0258"]
---

# Document Reference Contracts Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C06-CONTRACTS work for [SPEC-0258](spec.md). The
platform owner and reviewers use it to follow the work unit, its checks and
its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the
[Task](01.tasks/tsk-0001-document-reference-contracts.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C06-CONTRACTS, design D06 with its
reference contract, and the checkout `9148d481`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 separates the core state, adopts and enforces the reference
contract, and removes durable links into temporary documents. Four native
subagents of this session wrote disjoint sets in parallel: child A the
reference checker, its registry binding, schema and tests; child B the core
file, its binding reader and tests; child C the durable documents under
`docs/`; child D the other durable documents. The parent wrote this package,
the binding digest and the integration.

##### Constraints

The change stays within the document core 1.1.0 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. Completed Task evidence
is not rewritten.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A pending entry hides a new forbidden reference | Entries match one unchanged line, only in Spec packages and only before the cutover | platform |
| Removing a link removes a fact a durable reader needs | The writers restate the fact or keep the plain identifier and list any loss | platform |
| Two writers change the registry | Child A owns the registry; the parent changes only the core digest after child A ends | platform |

###### Escalation

Stop if the earlier core digest does not verify or the core differs in more
than `state`.

#### Dependencies

##### Prerequisites

PR #408 merged.

##### Shared Resources

`docs/99.templates/registry.json`, owned by child A.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria) | Core state separation, reference contract adoption and checker, durable link removal | None | [Task](01.tasks/tsk-0001-document-reference-contracts.md) | CHK-REG, CHK-TREE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Local adoption in the binding and an enforced reference contract | none | platform | `docs/99.templates/01.contracts/`, `docs/99.templates/registry.json`, `scripts/document_contracts.py`, `scripts/validate-links-and-owners.py`, `scripts/validation/contract-suites/`, `tests/`, the durable documents that linked temporary content, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003, AC-0004 | CHK-REG, CHK-TREE, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-TREE | Full link, registry and lifecycle checks | Working tree | Repository static | Once | Task Results |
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

The registry binding and the link parser carry the adopted reference
contract.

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
| implements | [SPEC-0258](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
