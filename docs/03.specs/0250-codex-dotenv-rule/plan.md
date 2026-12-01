---
title: "Codex Dotenv Rule Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0250-PLAN-0001"
parent_ids: ["SPEC-0250"]
---

# Codex Dotenv Rule Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the Codex dotenv rule for [SPEC-0250](spec.md). The
platform owner and reviewers use it to follow the work unit, its checks and
its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the [Task](01.tasks/tsk-0001-codex-dotenv-rule.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the operator's request recorded in the Spec, the checkout
`eceeb4c0`, the Codex rules file and the installed Codex CLI.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 adds one prefix rule, pins its digest and states its residual.

##### Constraints

The change stays within SAFE-R018 and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No earlier rule
changes.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The rule is read as full protection | The rules file and `.codex/provider.md` state the residual | platform |
| A rule syntax error disables the project rules | The installed Codex parses the file before the merge | platform |

###### Escalation

Stop if the installed Codex rejects the file.

#### Dependencies

##### Prerequisites

PR #389 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Rule, digest pin and provider notes | None | [Task](01.tasks/tsk-0001-codex-dotenv-rule.md) | CHK-STATIC, CHK-POLICY, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Codex refuses the common dotenv readers | none | platform | `.codex/rules/default.rules`, `.codex/provider.md`, `scripts/validate-agent-governance.py`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-STATIC, CHK-POLICY, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Digest pin and tests | Working tree | Repository static | Once | Task Results |
| CHK-POLICY | Rule decisions | Rules file | Installed Codex CLI | Once | Task Results |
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

`.codex/provider.md` states the rule and its residual.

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
| implements | [SPEC-0250](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
