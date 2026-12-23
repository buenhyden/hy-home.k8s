---
title: "Template Duplicate Headings"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-23"
artifact_id: "SPEC-0002"
---

# Template Duplicate Headings Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec lets the operator and reviewers judge one change to the Stage 99 forms
and the documents that use them: a form asks for each fact once, under one title.

### 책임과 적용 범위

It owns what changes and how each result is observed. Work order is in the
[Plan](plan.md); execution and evidence are in the
[Task](01.tasks/tsk-0001-remove-duplicate-headings.md).

## 내용 계약

### 입력과 전제

The input is a count of 2026-12-23 over the governed documents. All 42 decision
records repeated a Korean heading in English, 35 of them had an empty options
table, and most decision, role and policy documents carried the same pointer
sentences in their common sections.

### 본문과 규칙

#### Overview

##### Goal

A reader finds one heading per meaning, and an author is never asked to repeat
what another section of the same form holds.

###### Owning Requirements

The change serves [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md) FR-0001 and FR-0002. It follows [WS-ADR-0003](../../00.workspace/02.architecture/02.decisions/0003-common-document-contract-v9.md) and [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md), inside [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md).

##### Consumers

Authors, reviewers and agents that read governed documents; the registry,
Markdown profile and lifecycle validators.

#### Scope

##### In Scope

- Titles of the four sections and eight sub-sections of both decision forms.
- The local Alternatives table, merged into the core options table.
- Common sections that only point at the role body, in the decision,
  architecture, requirement, role, rule, provider, workflow and workspace forms.
- The Related Documents heading of the audit, research and data templates.
- The options tables of all decisions: three pilots (PROD-ADR-0002, 0006 and 0014)
  first, and the others in the style the operator accepts.

##### Out of Scope

- Core section IDs, the section tree and the core options table.
- The meaning of any accepted decision.
- Rule and Plan tables that repeat an identifier, because validators read them.

#### Behavior Contract

##### Inputs and Outputs

- **Common contract** 1.3.0 names, per role, the role section that holds each
  common section a document may leave out.
- **Decision forms** keep the core IDs. Each has four Korean sections with two
  sub-sections of a different meaning; the registry holds the titles.
- **Documents** lose a common section only when all its text is a pointer
  sentence. A section with its own content stays.

##### Failure Behavior

A document that leaves out a section no role section holds fails
`BODY-COMMON-ENVELOPE`. An option whose benefit, cost or reason the record does
not state reads `Not recorded`; no fact is invented.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Both decision forms have twelve distinct Korean titles, the core IDs and one options table. |
| AC-0002 | Each template leaves out what the contract says its role sections hold. |
| AC-0003 | No paragraph with its own content is lost from a changed document. |
| AC-0004 | Every decision has a filled options table with facts from its own record only, and `Not recorded` appears only where the record states no fact. |
| AC-0005 | An independent review on an observed write-denied surface leaves no unresolved `BLOCK` finding. |

##### Verification Strategy

The checks are static and prove repository text only.

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-FORMS | Forms, templates and documents agree | Registry, templates and corpus | Local candidate code | Each change | Form and document suites |
| CHK-LOSS | Removed paragraphs are pointer sentences | Diff against `main` | Compares text, not meaning | Before review | Comparison output |
| CHK-REVIEW | A reviewer who did not write the change tests it | Candidate diff packet | Reviewer cannot write the source | Before a pull request | Findings and denied write |

###### Normative and Evidence

[Document authoring](../../00.workspace/03.process/0002-document-authoring.md) and the
[quality policy](../../00.workspace/04.quality/0001-quality.md).

###### Historical and Navigation

None applies.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) | Form tests |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [WS-ADR-0003](../../00.workspace/02.architecture/02.decisions/0003-common-document-contract-v9.md) | Template and envelope tests |
| [REQ-0003-FR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Content-loss comparison |
| [REQ-0003-FR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) | Operator inspection of the pilots and the independent review |
| [REQ-0003-FR-0018](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0005 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Independent review record |

## 적용과 확인

### 적용 방법

Read the behavior contract with the diff, then the Task for what was observed.

### 확인 기준

Every criterion needs its own PASS evidence in the Task. The operator decides
acceptance; a passing check does not.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |

### 외부 근거

No external source is adopted; the evidence is repository text and code.
