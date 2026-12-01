---
title: "Native Environment Boundary"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0252"
---

# Native Environment Boundary Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C02-NATIVE of package
`workspace_governance_precutover_3_2_0_20261201`: separate the agent
environment from the product's selective validation environment, remove the
retired VM route, and correct the request-brief admission defect. The
platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-native-environment-boundary.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

On 2026-11-24 the operator retired the P07 VM route and chose the host route
(option C); the code and GDE-0013 still carried the VM route (finding
K26-07). The C01 reconciliation (SPEC-0239 EVD-011) handed two items to this
prompt: the residue observed in Codex sessions on 2026-12-01, and
`scripts/request_brief.py`, which reports a receipt-store `OSError` as
invalid JSON. Work starts at `main@f73ae0fb`.

### 본문과 규칙

#### Overview

##### Goal

- GDE-0013 covers the host route only and states that the agent environment
  is the native session's permission, read/write, review and cancel
  boundary, so a document-only change never needs a cluster.
- The VM route's modules, branches, tests, registry and suite entries are
  removed; the host route, its dedicated kubeconfig, production-LAN refusal,
  shared admission, disk watchdog and run ownership stay.
- `request_brief.py record` reports a store write failure as `BRIEF-STORE`
  with its reason; the Codex provider note states the `workspace-write`
  limit and its `--add-dir` workaround.
- Residue W10-H01 and W08-H03 close on the 2026-12-01 observations;
  AGENT-04 stays open for Codex compaction.

###### Owning Requirements

[REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns least privilege and the approval boundary, and
[REQ-0003-FR-0030](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns tracing validation code to current consumers.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are agents and operators who read GDE-0013, the selective test
cluster CLI and its suites, the request-brief hook and record command, and
the work residue ledger.

#### Scope

##### In Scope

- GDE-0013, the VM route code and tests, `request_brief.py`, the Codex
  provider note, the residue ledger rows for W10-H01 and W08-H03, and a
  stale fixture in `tests/test_repository_quality_rules.py`.

##### Out of Scope

These are out of scope:

- hook registration and timing (C02A), native delegation (C03);
- starting any cluster, VM or container;
- the host route's values and the shared admission budgets.

#### Behavior Contract

##### Inputs and Outputs

`test_cluster.py up` builds only the host profile; there is no `--vm`.
`request_brief.py record` exits 1 with `BRIEF-SHAPE` for invalid JSON and
with `BRIEF-STORE` for a store write failure.

##### Failure Behavior

A stale VM lease is no longer recovered by this code and stays for an
operator to inspect. A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | GDE-0013 describes only the host route and the agent environment boundary, with no VM procedure and no cluster requirement for document-only changes. |
| AC-0002 | The VM route code and tests are gone with no remaining consumer, and the host-route suites pass. |
| AC-0003 | A receipt-store write failure is reported as `BRIEF-STORE` with its reason, and invalid JSON still as `BRIEF-SHAPE`. |
| AC-0004 | W10-H01 and W08-H03 close on observed PASS evidence and the ledger validates; AGENT-04 stays open. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-SUITE | Selected contract suites | Working tree | Repository static | Once | Task Results |
| CHK-OBS | Residue observations | Session capture and forecast store | Read-only local | Once | Task Results |
| CHK-REVIEW | Independent review of the removal | The diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

SAFE-R018 and SAFE-R019 own the execution controls; SPEC-0229 holds the
retirement decision.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Document checks |
| [REQ-0003-FR-0030](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Suites and review |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Observation |

## 적용과 확인

### 적용 방법

The next selective validation uses the host route only.

### 확인 기준

All evidence is repository-static or a read-only local observation; no
cluster is started.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
