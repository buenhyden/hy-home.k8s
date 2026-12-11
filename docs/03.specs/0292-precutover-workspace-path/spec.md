---
title: "Precutover Workspace Path"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0292"
---

# Precutover Workspace Path Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A04A-MEMORY-LAYOUT part 2 of
package `workspace-governance-precutover` 6.1.0: the move of the temporary
work area from `_workspace/` to `.workspace/` (D16 section 8, decision Q12).
The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-workspace-path.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

`_workspace/` tracked seven READMEs through `.gitignore` exceptions, a Stage
99 profile and form described them, and the boundary validator required them.
D16 moves temporary work to `.workspace/<request-id>/` with no tracked file.

### 본문과 규칙

#### Overview

##### Goal

- Make `.workspace/` the only temporary work area, ignored whole and never
  tracked, with its rule in the quality policy.
- Move the existing untracked material without deleting any of it.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and safe and
[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky paths.

##### Consumers

Every agent and operator creating temporary work, the boundary and reference
validators, the affected-surface router and the document registry.

#### Scope

##### In Scope

- `.gitignore`, `.graphifyignore`, `scripts/validate-workspace-boundary.py`,
  the validation registry surfaces, `scripts/document_contracts.py`,
  `scripts/validate-links-and-owners.py`, the reference contract and its
  registry binding, and their tests and fixtures.
- Retiring the Workspace README profile, its template profile, the
  `workspace-readme` form and its template, and the seven READMEs.
- The quality policy, document authoring, runbook 0011, the root README, the
  project map and the template catalog.
- Moving the untracked `_workspace/` content of the main checkout to
  `.workspace/`, after the merge.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- deleting any request package (P17 removes them);
- the request brief and question ledger location;
- the common logical core 2.0.0 mapping (A04A part 3);
- historical text in completed Specs and ADR-0069.

#### Behavior Contract

##### Inputs and Outputs

The boundary check passes only when nothing under `.workspace/` or
`_workspace/` is tracked and the committed `.gitignore` ignores every probe
under `.workspace/`, a README included. REF-003 denies a durable reference to
`.workspace/**`.

##### Failure Behavior

A tracked entry reports `WORKSPACE-TRACKED-EXTRA`; an unignored probe reports
`WORKSPACE-SCRATCH-NOT-IGNORED`. A rollback reverts the commits and moves the
folders back.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | `.workspace/` is ignored whole with no exception, nothing under it or `_workspace/` may be tracked, the boundary validator refuses any tracked entry or unignored probe, and the router refuses a staged path under `.workspace/`. |
| AC-0002 | The Workspace README profiles, form, template and READMEs are gone from the registry, schema, code and tests, and the quality policy owns the temporary-work rule. |
| AC-0003 | The untracked `_workspace/` content of the main checkout is under `.workspace/` with the same names and bytes, and `_workspace/` is gone. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-MOVE | Moved content equal by file list and digest | Main checkout | Operator workspace | After the merge | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A04A-MEMORY-LAYOUT, design D16 section 8 and decision Q12 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Move report |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests |

## 적용과 확인

### 적용 방법

Merge, then move the untracked folders once.

### 확인 기준

The focused tests and the move report are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [gitignore](https://git-scm.com/docs/gitignore) | Directory patterns and negation |
