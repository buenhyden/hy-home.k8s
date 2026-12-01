---
title: "Governance Prose Selection"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0259"
---

# Governance Prose Selection Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C07-QUALITY of package
`workspace_governance_precutover_3_2_0_20261201`: a governance prose edit
selects its document and governance checks without the whole document
contract regression, while contract, form, reader and named-read changes keep
it. The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-governance-prose-selection.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Finding K26-06 reports that a one-file governance prose change (PR363, one
policy file) selected the document contract regressions, which took 233.418
seconds in the hosted job. The broad `governance-documents` route of the
validation registry caused it. Work starts at `main@45420d9b`.

### 본문과 규칙

#### Overview

##### Goal

- A prose or rule-wording edit to a governance document selects the
  governance and document validators but not the document contract
  regressions.
- The workspace architecture and the guides and policies that the document
  regressions open by name keep those regressions.
- Changes to the Stage 99 contracts, document readers and the validation
  registry keep their focused regressions.
- Cumulative staged, push and pull request scopes and aggregate failure
  propagation stay as they are.

###### Owning Requirements

[REQ-0003-FR-0016](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns the single routing owner and
[REQ-0003-NFR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns targeted selection.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the local QA lanes, the hosted pull request aggregate and
the people who change governance documents.

#### Scope

##### In Scope

- The governance surfaces of `scripts/validation/registry.json`, their
  routing regressions and QUAL-R026.

##### Out of Scope

These are out of scope:

- the content of the document contract regressions;
- other surfaces and hosted workflow structure;
- other repositories.

#### Behavior Contract

##### Inputs and Outputs

The selector classifies each changed path by its surface. A governance prose
path selects agent governance, the document registry, lifecycle, knowledge,
links, profiles and repository quality. A path that the document regressions
open by name, or a contract or reader path, also selects them.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The PR363 input and other governance prose paths select the document validators without the document contract regressions, and a regression fails on the earlier route. |
| AC-0002 | The workspace architecture, the guides and policies the regressions open by name, the Stage 99 registry and the document readers still select the regressions, every path is covered once, and QUAL-R026 states the rule. |
| AC-0003 | The selection and local latency of the PR363 input are measured before and after on the same host, and failed, cancelled or missing checks still fail the aggregate. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing routing regressions | Tests | Repository static | Once | Task Results |
| CHK-TIME | Before and after selection and latency | PR363 input on this host | Local runtime | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

D07 of the package and finding K26-06 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0016](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0016](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and coverage check |
| [REQ-0003-NFR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Local measurement and regression |

## 적용과 확인

### 적용 방법

The selector applies the routes on every local and hosted run.

### 확인 기준

The timing is a local runtime observation; the rest is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
