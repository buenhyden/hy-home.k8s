---
title: "Precutover SSOT Contract"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0286"
---

# Precutover SSOT Contract Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt A02A-SSOT-CONTRACT of package
`workspace-governance-precutover` 6.0.0. The platform owner and reviewers use
it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-ssot-contract.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The common document core is the adopted 1.1.0 edition, whose `authority` and
`profile_payload_owner` still cite a temporary package design. No register
maps a machine-consumed rule to its single owner. The selector already keeps
a Task-only change to document checks, without a regression that holds it.

### 본문과 규칙

#### Overview

##### Goal

- Adopt core 1.1.1, which changes only `version`, `authority` and
  `profile_payload_owner`, with the local binding consuming it.
- Add the thin governance ownership register and a fail-closed check of the
  references it names.
- Hold the acceptance-record-only selection by a regression, and state the
  operator-accepted in-place ADR revision and the Git owner split once.

###### Owning Requirements

[REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps one current owner per meaning,
[REQ-0003-FR-0012](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps one machine owner of document contracts and
[REQ-0003-FR-0016](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps check selection to the affected scope.

##### Consumers

The document contract validator, the affected-surface selector, the
document authors and A03 to A09, which add consumers to the register.

#### Scope

##### In Scope

- The common core and its registry binding, the ownership register and
  schema, their check and tests, the selection regression, AUTHOR-R013,
  Stage 02 rule 3 and the agent Git policy.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- the 4 H2 and 8 H3 envelope, the 32 payloads, metadata, enums and patterns
  of the core, and the core `state`;
- linking the register from the registry, which needs a registry schema
  change;
- projections and generator drift, which A06 and A07 own when generated
  surfaces exist.

#### Behavior Contract

##### Inputs and Outputs

The validator prints `FAIL OWNERSHIP-*` with the rule, the expected and the
actual value, and exits 1.

##### Failure Behavior

A rollback is a revert of the commits.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Core 1.1.1 differs from 1.1.0 only in `version`, `authority` and `profile_payload_owner`, its sorted compact JSON hashes to `06557d66f41b`, and the binding adopts it with the matching content digest. |
| AC-0002 | Each register row names one normative owner and real consumers; a duplicate rule, a missing active path, an unknown anchor, an unresolved pointer, an active row without a consumer and a schema violation each fail the document contract check. |
| AC-0003 | A Task-only change selects document checks only while a product path selects product gates again, and the in-place ADR revision and the Git owner split each have one owner. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code or contract change | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A02A-SSOT-CONTRACT and its design D15 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0012](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests |
| [REQ-0003-FR-0016](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |

## 적용과 확인

### 적용 방법

A03 to A09 add consumers and projections to the register as they change
the code that reads each owner.

### 확인 기준

Evidence is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901) | JSON Pointer syntax of the register |
| [SemVer 2.0.0](https://semver.org/spec/v2.0.0.html) | Patch edition of the core |
