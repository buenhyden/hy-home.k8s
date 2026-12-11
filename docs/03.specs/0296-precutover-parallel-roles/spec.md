---
title: "Precutover Parallel Roles"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0296"
---

# Precutover Parallel Roles Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A05-PARALLEL-ROLES of package
`workspace-governance-precutover` 6.1.0: parallel work bound to the
workspace generation, Antigravity role projections, and an observed native
parallel run. The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-parallel-roles.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

`scripts/work_parallel.py` fenced its own leases but ignored the workspace
identity; no Antigravity role projection existed; the delegation workflow
did not state what a child inherits.

### 본문과 규칙

#### Overview

##### Goal

- Admit, settle and integrate parallel units only under an `active`
  workspace at the generation they started with.
- Project every registry role for Antigravity without widening a
  permission ceiling or inventing native values.
- Observe two native children of one parent overlapping on independent work
  and the parent integrating their results.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and safe and
[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky paths.

##### Consumers

The parallel runner, Antigravity sessions, the governance validator and
every delegating parent.

#### Scope

##### In Scope

- `scripts/work_parallel.py` and its tests.
- `.agents/agents/` (17 projections), `.agents/providers/antigravity/`,
  `scripts/validate-agent-governance.py` and its tests, `.agents/README.md`.
- The `common/provider-native-metadata` profile, its two new frontmatter
  keys, the profile schema's key pattern and the `agent-shared` route.
- `.agents/workflows/delegated-development.md`.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- native tool, command-policy and skill values for Antigravity, which are
  not documented or observed;
- an Antigravity session, which only the operator can start.

#### Behavior Contract

##### Inputs and Outputs

A run records the workspace ID and generation; a unit or integration under a
fenced store or a changed generation ends refused or in error, never
completed. Each registry role has exactly one projection whose fields come
from the registry and the binding.

##### Failure Behavior

The runner refuses with the workspace code; the validator refuses a missing,
extra or widened projection or a `model` field.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | A parallel run starts only under an `active` workspace and records its ID and generation; a fence or generation change refuses a unit before it starts, before its result is promoted and before integration, and nothing refused is reported completed. |
| AC-0002 | Every registry role has one Antigravity projection with documented fields only, no model and no widened permission, checked by the governance validator and admitted by the document registry. |
| AC-0003 | Two native Claude children of one parent overlap on independent work with disjoint write sets, and the parent integrates their results, including a blocked one. |
| AC-0004 | Two native Antigravity children of one parent are observed the same way. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions and validators | Working tree | Repository static | Code change | Task Results |
| CHK-NATIVE | Native parent and child records | Capture store | Operator workspace | Once per provider | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A05-PARALLEL-ROLES, its designs and the Antigravity research define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Validator tests and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Native capture records |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Native capture records |

## 적용과 확인

### 적용 방법

Merge, then observe an Antigravity run in an operator-started session.

### 확인 기준

The tests, the Claude native records and later the Antigravity records are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) | Native child agents of a parent session |
