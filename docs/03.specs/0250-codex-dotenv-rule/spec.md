---
title: "Codex Dotenv Rule"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0250"
---

# Codex Dotenv Rule Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for a Codex execpolicy rule that
forbids the common readers of the dotenv secret file. The platform owner and
reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-codex-dotenv-rule.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

The SPEC-0249 security review found that the Codex configuration has no
dotenv path rule, so Codex can read the real dotenv file inside its
workspace sandbox. On 2026-12-01 the operator asked to handle it. Codex
offers prefix rules on command argv and no file-read deny. Work starts at
`main@eceeb4c0`.

### 본문과 규칙

#### Overview

##### Goal

`.codex/rules/default.rules` forbids `cat`, `less`, `more`, `head`, `tail`,
`bat`, `nl`, `strings`, `xxd`, `od`, `source` and `.` when their first
argument is the dotenv file or its `local` variant, with or without `./`.
The governance validator pins the new digest, and `.codex/provider.md`
states the rule and its residual.

###### Owning Requirements

[REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns least privilege and secret non-disclosure.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are Codex sessions in this workspace and the governance
validator.

#### Scope

##### In Scope

- The rule, the validator digest and `.codex/provider.md`.

##### Out of Scope

These are out of scope:

- the Codex sandbox and approval settings;
- the Claude permission settings, which SPEC-0249 owns.

#### Behavior Contract

##### Inputs and Outputs

A Codex command whose argv starts with a listed reader and the dotenv file
is forbidden. Every other command is decided as before.

##### Failure Behavior

Another argument position, another path to the file or a program that
opens the file itself is not matched; that is residual. A rollback is a
revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The rules file parses in the installed Codex, keeps the earlier rules, and the validator pins its new digest. |
| AC-0002 | `codex execpolicy check` forbids a listed reader on the dotenv file and allows a reader on an ordinary file. |
| AC-0003 | `.codex/provider.md` states the rule and its residual. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Digest pin and tests | Working tree | Repository static | Once | Task Results |
| CHK-POLICY | Rule decisions | Rules file | Installed Codex CLI | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

SAFE-R018 owns the provider execution controls.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Validator |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Policy check |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Review |

## 적용과 확인

### 적용 방법

A Codex session loads the project rules when it trusts the project.

### 확인 기준

The policy check is a CLI evaluation, not an observed Codex session.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted; the rule syntax is the installed Codex CLI's.
