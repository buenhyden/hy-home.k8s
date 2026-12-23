---
title: "Form Prompt Cleanup"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-23"
artifact_id: "SPEC-0004"
---

# Form Prompt Cleanup Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec lets the operator and reviewers judge what SPEC-0002 left undone in the Stage
99 forms: broken author prompts and an audit form that asks for the same facts twice.

### 책임과 적용 범위

It owns what changes and how each result is observed. Work order is in the
[Plan](plan.md); execution and evidence are in the
[Task](01.tasks/tsk-0001-clean-form-prompts.md).

## 내용 계약

### 입력과 전제

On 2026-12-23, 66 author prompts in the templates and the registry ended in the unresolved
particle pair of a Korean object. The registry prompt of one section differed from its
template. The audit form held the core findings table and a local table that shared five
of its columns. No current document uses the audit form.

### 본문과 규칙

#### Overview

##### Goal

An author reads one correct prompt per section and states each fact of an audit finding
once.

###### Owning Requirements

The change serves [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md) FR-0001 and FR-0018. It follows [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) inside [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md).

##### Consumers

Authors and agents that write from the forms; the registry and Markdown profile
validators.

#### Scope

##### In Scope

- Author prompts of the workspace and product forms, in the templates and the registry.
- The local findings table of the audit form.

##### Out of Scope

- Sections, IDs and core tables of the common contract, and every authored document.
- The two Plan tables keyed by Work Unit, because the relationship checks read both.

#### Behavior Contract

##### Inputs and Outputs

- **Prompt**: the template and the registry name the same content with the right particle.
- **Audit findings**: the core table keeps all its columns. The local table `Finding Detail`
  adds `Finding or gap`, `Fact or hypothesis` and `Severity` for a `Finding ID`.

##### Failure Behavior

A section prompt that names another content than its form, or takes the wrong particle,
fails `tests/test_a02b_forms.py`. A table headed `Finding ID` that fits neither audit table
fails `BODY-TABLE-COLUMNS`. The validator does not recognize a table with another first
column, so review has to catch the former `ID` table.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each section prompt is grammatical and names the same content in the form and its template. |
| AC-0002 | The audit form asks for each fact of a finding once and keeps the core table. |
| AC-0003 | An independent review on an observed write-denied surface leaves no unresolved `BLOCK` finding. |

##### Verification Strategy

The checks are static and prove repository text only.

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-FORMS | Forms, templates and registry agree | Registry and templates | Local candidate code | Each change | Form and document suites |
| CHK-REVIEW | A reviewer who did not write the change tests it | Copy outside the checkout | Reviewer cannot write the source | Before a pull request | Findings and denied write |

###### Normative and Evidence

[Document authoring](../../00.workspace/03.process/0002-document-authoring.md) and the
[quality policy](../../00.workspace/04.quality/0001-quality.md).

###### Historical and Navigation

None applies.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) | Form tests |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) | Form and profile tests |
| [REQ-0003-FR-0018](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Independent review record |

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
