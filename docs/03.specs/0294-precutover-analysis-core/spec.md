---
title: "Precutover Analysis Core"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0294"
---

# Precutover Analysis Core Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A04A-MEMORY-LAYOUT part 3b of
package `workspace-governance-precutover` 6.1.0: the session analysis store
on the shared logical core 2.0.0. The platform owner and reviewers use it
before the merge and the live migration.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-analysis-core.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Storage revision 1 kept runs, analyzed days, candidates, review receipts and
promotions in K8s-only tables. The shared contract names the analysis core
tables and its retention rules.

### 본문과 규칙

#### Overview

##### Goal

- Store session analysis in the core `analysis_runs`, `analysis_cursors`,
  `candidates`, `candidate_reviews` and `promotion_outbox` tables.
- Keep review, promotion, recheck and expiry meaning; never extend or
  restart a deadline; move the live store once.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and safe and
[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky paths.

##### Consumers

The analysis timer and commands, work observation and the operator.

#### Scope

##### In Scope

- `scripts/session_analysis.py`, its tests and the work observation tests,
  the runtime profile and CTX-R023.
- The one-time migration of the live `analysis.sqlite3`, run after the merge
  from an untracked script.
- This package and its row in the Stage 03 README.

##### Out of Scope

The memory store on the core (part 3c).

#### Behavior Contract

##### Inputs and Outputs

A candidate expires at the earliest of 90 days after creation, 90 days after
its source day and 30 days after its decision. A decision that changes the
candidate's decision writes a review row at a new revision. A promotion is
an outbox entry bound to the store generation and the reviewed revision.

##### Failure Behavior

The migration refuses the live path, rolls back on any count, digest or
deadline difference and reports size and a write probe. A rollback before
cleanup restores the generation-2 backup.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Analysis reads and writes use only the core tables; the expiry rule holds and a re-analysis keeps the creation time; a changed decision adds a review row at a new revision; the promotion outbox is idempotent, records generation and reviewed revision, and a pending entry extends no deadline. |
| AC-0002 | The live store moves to revision 2 and generation 3 with every run, analyzed day, candidate, recheck and lease accounted for, no deadline extended, and a write that still fits its size limit. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REHEARSAL | Migration of a real-data copy with size and a write | Scratch copy | Local disposable data | Before the live migration | Task Results |
| CHK-REVIEW | Independent review | Diff and migration script | Separate reviewer | Once | Task Results |
| CHK-LIVE | Live migration report | Live store | Operator workspace | After the merge | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A04A-MEMORY-LAYOUT, design D16 sections 3 and 4 and the shared contract's analysis store and retention sections define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests, rehearsal and review |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Live migration report |

## 적용과 확인

### 적용 방법

Merge, then migrate the live store once with no writer running.

### 확인 기준

The focused tests, the rehearsal and the live report are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [SQLite indexes on expressions](https://sqlite.org/expridx.html) | Candidate uniqueness over extension fields |
