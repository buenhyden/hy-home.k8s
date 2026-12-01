---
title: "Env Example Agent Access"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0249"
---

# Env Example Agent Access Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for opening the committed
`.env.example` to the agent file tools while `.env` and its secret variants
stay denied. The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-env-example-agent-access.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator asked that AI agents be able to handle
`.env.example`, and chose to narrow the deny rules over renaming the file or
keeping it operator-only. The Claude `Read` denies `./.env.*` and
`./**/.env.*` also matched `.env.example`, so stale addresses and unused
token settings in it could not be corrected by an agent. Work starts at
`main@f24b5c0d`.

### 본문과 규칙

#### Overview

##### Goal

The `Read` denies name `.env` and its secret variants instead of a
`.env.*` wildcard: `local`, `*.local`, `prod`, `prd`, `preprod`, `dev`,
`test`, `stage`, `staging`, `ci`, `qa`, `uat`, `live`, `remote`, `docker`,
`vault`, `keys`, `secret`, `bak`, `backup`, `old`, `orig` and `save`, each
at the root and under `./**/`. The shell denies `Bash(* .env*)` and
`Bash(*/.env*)` stay unchanged, and Git ignores every `.env.*` file except
the example. The governance validator's exact list and `.claude/provider.md`
follow. `.env.example` is brought in line with the current contract: no
token or verification-skip setting, host addresses for external services,
and the pinned k3d network.

###### Owning Requirements

[REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns least privilege and secret non-disclosure, and
[REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns the permission registry.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the Claude permission settings, the governance validator
and its tests, and operators who copy `.env.example`.

#### Scope

##### In Scope

- The `Read` deny list, the validator list, a regression test,
  `.claude/provider.md`, `.gitignore` and `.env.example`.

##### Out of Scope

These are out of scope:

- the shell denies and every other secret deny;
- the Codex rules, which carry no `.env` path rule;
- the operator's own `.env`.

#### Behavior Contract

##### Inputs and Outputs

An agent reads and edits `.env.example` with the file tools. A `Read` of
`.env` or a named variant is denied, and any shell command naming a `.env`
path is denied.

##### Failure Behavior

A variant name the list does not carry is readable through the file tools;
that is residual. A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The `Read` denies open `.env.example` and still deny `.env` and every named variant, the shell denies are unchanged, and the validator requires exactly this list. |
| AC-0002 | `.env.example` holds no token or verification-skip setting and states the current addresses and network. |
| AC-0003 | A separate security review finds no plausible secret path opened beyond the stated residual. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TEST | Failing then passing regression | Settings | Repository static | Once | Task Results |
| CHK-STATIC | Governance validator and tests | Working tree | Repository static | Once | Task Results |
| CHK-REVIEW | Security review | The diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

SAFE-R018 and SAFE-R019 own the execution controls. This change narrows one
`Read` rule family and keeps the shell rule.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and validator |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Review |
| [REQ-0003-FR-0010](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Security review |

## 적용과 확인

### 적용 방법

A new Claude session loads the narrowed list; a running session observed
the change on 2026-12-01.

### 확인 기준

All evidence is repository-static or an in-session observation; no other
client is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
