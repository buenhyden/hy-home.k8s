---
title: "Bot Actor Policy Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0260-PLAN-0001"
parent_ids: ["SPEC-0260"]
---

# Bot Actor Policy Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the C08-RUNNERS-BOTS work for [SPEC-0260](spec.md). The
platform owner and reviewers use it to follow the work unit, its checks and
its rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the [Task](01.tasks/tsk-0001-bot-actor-policy.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are the package prompt C08-RUNNERS-BOTS, design D08, finding
K26-08, the live GitHub settings and the checkout `8a30d23f`.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 records the bot policy and adds the two checks. A native child of
this session wrote the two validators and their tests; the parent wrote
GIT-R017, its registry record, the bot table and this package; a native
read-only reviewer checked the claims against the live settings.

##### Constraints

The change stays within GIT-R009, the `.github` rules and
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No remote setting, bot
or token changes.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The table claims a setting that is only configured or unreadable | Each claim is read back from GitHub; an unreadable one is marked so | platform |
| The actor guard misses an expression form | The independent review probes bypass forms; residual forms are recorded | platform |
| The prefix check breaks on reworded prose | It names the drifting consumer, and the rule wording changes with the check | platform |

###### Escalation

Stop if a needed fix requires a remote setting or a new bot.

#### Dependencies

##### Prerequisites

PR #414 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | GIT-R017, bot table, actor guard, prefix check | None | [Task](01.tasks/tsk-0001-bot-actor-policy.md) | CHK-REG, CHK-LIVE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Bot policy matches the live settings and is checked | none | platform | `docs/00.workspace/03.process/git.md`, `docs/99.templates/registry.json`, `scripts/validation/registry.json`, `tests/test_validate_affected_surfaces.py`, `.github/repository-surface.md`, `scripts/validate-github-actions-security.py`, `scripts/validate-ci-python-contract.py`, their tests, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-REG, CHK-LIVE, CHK-DOCS |

###### Change and Rollback

Revert the commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-LIVE | Table matches live settings | GitHub API read-back | Hosted settings | Once | Task Results |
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

GIT-R017 and the GitHub surface carry the bot policy.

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
| implements | [SPEC-0260](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
