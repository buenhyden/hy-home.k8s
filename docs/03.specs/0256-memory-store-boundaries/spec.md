---
title: "Memory Store Boundaries"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0256"
---

# Memory Store Boundaries Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C04-MEMORY-SESSIONS of package
`workspace_governance_precutover_3_2_0_20261201`: the workspace memory,
session capture and session analysis stores enforce their limits at every
read and bind each file to its purpose and workspace before any write. The
platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-memory-store-boundaries.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Finding K26-02 reports that expired capture content and expired analysis
candidates stay readable, reviewable and promotable until the scheduled
sweep runs. Finding K32-06 reports that the capture and analysis stores run
DDL, inserts and journal settings on an existing file before checking its
purpose or workspace, and that the restore procedure deletes a journal and
copies a file over the store. Finding K32-08 reports adapter and README
wording that denied the selected-content capture; C02A already corrected it.
Work starts at `main@2961d606`.

### 본문과 규칙

#### Overview

##### Goal

- Capture reads and analysis listings apply the 30-day, 90-day and
  candidate limits at the time of the call, whether or not a sweep ran.
- Review and promotion refuse an expired candidate, a promotion again inside
  its write transaction; a pending promotion no longer holds a candidate.
- `memory.sqlite3`, `sessions.sqlite3` and `analysis.sqlite3` keep their
  paths and are each bound read-only to their purpose, schema and workspace
  before any write; foreign files are refused unchanged; the capture and
  analysis files are created only when absent.
- `restore` returns the memory store only from a same-purpose,
  same-workspace backup that does not predate an erase.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) owns bounded runtime state and the rule that memory is never Task
evidence, and [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) owns secret non-disclosure and the approval boundary.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) stays the architecture owner.

##### Consumers

The consumers are the session hooks, the analysis timer, both providers'
sessions that read and write memory, and the operator who restores a backup.

#### Scope

##### In Scope

- `scripts/workspace_memory.py`, `scripts/session_capture.py`,
  `scripts/session_analysis.py` and their tests, `scripts/README.md` and
  CTX-R009, CTX-R022 and CTX-R023.

##### Out of Scope

These are out of scope:

- a Wiki knowledge store, a mount, an environment override or a merged store;
- the 30/90-day values, CAS, leases and the outbox, which stay;
- the operator's runtime stores, which no test touches.

#### Behavior Contract

##### Inputs and Outputs

An expired item reads as absent and is refused for review and promotion
(`ANALYSIS_CANDIDATE_EXPIRED`). A file that does not bind reports
`MEMORY_UNAVAILABLE` or `ANALYSIS_UNAVAILABLE` with the file unchanged. A
refused restore reports `MEMORY_RESTORE_REFUSED`.

##### Failure Behavior

A hot journal from an interrupted write is rolled back by SQLite before the
read-only check is repeated. A rollback is a revert of the commit; the purpose
records stay readable by the earlier code, which ignores extra meta rows.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Capture content and sessions and analysis candidates past their limits are not returned while no sweep has run. |
| AC-0002 | Review and promotion refuse an expired candidate, including a 2025 candidate on a 2026 date; an expired pending intent is cancelled; a valid review and an idempotent promotion still succeed. |
| AC-0003 | Each store is written only after its purpose, schema and workspace are read back read-only; foreign, other-purpose and other-workspace files are refused with bytes and tables unchanged; a pre-purpose layout gains its purpose once. |
| AC-0004 | `restore` accepts only a same-purpose, same-workspace backup that does not predate an erase, never deletes a journal or copies over the live store, and the README and context policy state it. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Synthetic stores | Repository static | Once | Task Results |
| CHK-SUITE | Memory, capture and analysis suites, Ruff and governance | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

CTX-R009, CTX-R022 and CTX-R023 own the store rules.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and document checks |

## 적용과 확인

### 적용 방법

Sessions, hooks and the analysis timer use the stores through the scripts.

### 확인 기준

All evidence is repository-static on synthetic stores; the operator's
runtime stores are unobserved.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

[SQLite URI read-only mode](https://www.sqlite.org/uri.html) and
[hot journal recovery](https://www.sqlite.org/atomiccommit.html#hot_rollback_journals)
describe the read-only open and the rollback used here.
