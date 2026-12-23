---
title: "Rule Level Ranges"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-23"
artifact_id: "SPEC-0003"
---

# Rule Level Ranges Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec lets the operator and reviewers judge two changes: shorter rule level
tables that still state each rule's level, and decision summaries that say only what
their record says.

### 책임과 적용 범위

It owns what changes and how each result is observed. Work order is in the
[Plan](plan.md); execution and evidence are in the
[Task](01.tasks/tsk-0001-shorten-rule-levels.md).

## 내용 계약

### 입력과 전제

On 2026-12-23, 354 of the 366 rows in the rule level tables of 17 policies read
`required | active`. The common Policy form asks for the level of each rule, so a table
of exceptions only would not satisfy it. The options tables and comparisons of the 42
decisions were summarized under SPEC-0002, and its last wording was not reviewed again.

### 본문과 규칙

#### Overview

##### Goal

A reader sees the level of any rule at a glance, and a decision summary never goes
beyond its record.

###### Owning Requirements

The change serves [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md) FR-0001, FR-0002 and FR-0018. It follows [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) inside [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md).

##### Consumers

Authors, reviewers and agents that read policies and decisions; the Markdown profile
and lifecycle validators.

#### Scope

##### In Scope

- The first cell of the rule level table, which may hold a range of rules.
- The rule level tables of the 17 policies and the two forms that describe them.
- Options table cells and comparisons written under SPEC-0002 that depart from the record.

##### Out of Scope

- Rule IDs, conditions, levels, statuses and rule text.
- The core Rules table, and the columns of the level table.
- Option text that stood in a decision before SPEC-0002, and the meaning of any decision.

#### Behavior Contract

##### Inputs and Outputs

- **Range**: `X-R001 to X-R003` states one level for each consecutive `active` rule it
  spans. A single ID stays valid.
- **Retired rule**: keeps a row of its own.
- **Readers**: the profile check and the policy history check open each range to one row
  per ID before any other rule applies.

##### Failure Behavior

A range that descends, holds one rule, mixes two codes, spans retired rules, or leaves a
gap or an overlap fails `POLICY-RULE-ID`, and so does a range that spans the other half
of a split code. A range that names a rule without a Rules row fails
`POLICY-RULE-TABLE`. A range over a rule that was retired fails `POLICY-RULE-REISSUE`.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The validators accept a range, read it as its single rows, and refuse each wrong range. |
| AC-0002 | Every rule keeps its level and status, and each is still stated in its policy. |
| AC-0003 | Each departure of a decision summary from its record is corrected or named as earlier text. |
| AC-0004 | An independent review on an observed write-denied surface leaves no unresolved `BLOCK` finding. |

##### Verification Strategy

The checks are static and prove repository text only.

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-RULES | Ranges are read and wrong ranges refused | Synthetic policies and the corpus | Local candidate code | Each change | Rule table and history tests |
| CHK-EQUAL | Level and status are unchanged | Tables of `main` and the candidate | Compares text | Before commit | Comparison output |
| CHK-REVIEW | A reviewer who did not write the text tests it | Copy outside the checkout | Reviewer cannot write the source | Before a pull request | Findings and denied write |

###### Normative and Evidence

[Document authoring](../../00.workspace/03.process/0002-document-authoring.md), whose
AUTHOR-R013 bounds the edit of an accepted decision, and the
[quality policy](../../00.workspace/04.quality/0001-quality.md).

###### Historical and Navigation

None applies.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) | Rule table and history tests |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [WS-ADR-0013](../../00.workspace/02.architecture/02.decisions/0013-registry-common-form-model.md) | Comparison with `main` |
| [REQ-0003-FR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Independent comparison with each record |
| [REQ-0003-FR-0018](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Independent review record |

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
