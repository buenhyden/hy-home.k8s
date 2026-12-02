---
title: "C01 to C12 Audit"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0273"
---

# C01 to C12 Audit Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for the operator's request of
2026-12-02 to review the executed prompts C01 to C12 of package
`workspace_governance_precutover_3_2_0_20261201` for omitted work,
decisions that differ from the requirements and stale statements, and to fix
what is verified. The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-c01-c12-audit.md) owns the finding dispositions
and evidence.

## 내용 계약

### 입력과 전제

The prompts were executed as SPEC-0239 notes and SPEC-0252 to SPEC-0266;
C01 to C10 are accepted and C11 and C12 await the operator. Three read-only
reviewers audited them at `main@7d09de5e`. Completed evidence rows and
hash-pinned pending sources are not edited; corrections to them are recorded
here.

### 본문과 규칙

#### Overview

##### Goal

- Fix the verified code gaps with failing-first tests.
- Correct current documents that contradict a later decision.
- Give every audit finding a disposition: fixed, superseded in this record,
  remaining with an owner, or unverifiable.

###### Owning Requirements

[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) owns deterministic refusals,
[REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps evidence kinds apart and
[REQ-0003-FR-0005](../../01.requirements/0003-workspace-agent-governance-platform.md) owns handoff evidence and limits.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) stays the architecture owner.

##### Consumers

The consumers are the capture and analysis commands, the Codex capture
adapter, the operator and the P17 owner.

#### Scope

##### In Scope

- `scripts/session_capture.py`, `scripts/session_analysis.py`,
  `.codex/hooks/session-capture.sh` and their tests.
- Runbook 0003, runbook 0011, AD-0007, `.github/repository-surface.md`
  and the SPEC-0265 Task note.
- This package.

##### Out of Scope

These are out of scope:

- re-running any executed prompt or starting P17;
- editing completed evidence rows, completed Specs and Plans, or
  hash-pinned pending sources;
- live cluster reads, which this request did not authorize.

#### Behavior Contract

##### Inputs and Outputs

Capture uses the capture time when a source time is in the future; review and
promotion refuse a candidate citing a forgotten session with
`ANALYSIS_SOURCE_FORGOTTEN`; the Codex adapter's read and capture bounds end
before the 3-second SessionEnd limit.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | A future source time never extends the 30-day content limit, review and promotion refuse a candidate citing a forgotten session before any analysis run, and the Codex capture bounds fit the SessionEnd timeout, each proven by a test that failed before the change. |
| AC-0002 | Runbook 0003, runbook 0011, AD-0007 and `.github/repository-surface.md` no longer contradict the live observation, ADR-0068, the retired VM route or the observed Dependabot token. |
| AC-0003 | Every audit finding has one disposition with its evidence, completed evidence rows and pinned sources are unchanged, and the missing isolated-renumber entry condition is added to the P17 verdict. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The package prompts C01 to C12 and designs D01 to D12 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0026](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |
| [REQ-0003-FR-0005](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read review |

## 적용과 확인

### 적용 방법

The fixed commands apply on every run; the operator reads the dispositions.

### 확인 기준

All evidence is repository-static; no cluster was read in this request.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
