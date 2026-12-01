---
title: "Hook Boundaries"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0253"
---

# Hook Boundaries Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C02A-HOOKS of package
`workspace_governance_precutover_3_2_0_20261201`: bound the write guard's
input and its document-route cost, and make lost session captures visible
without storing content. The platform owner and reviewers use it before the
merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-hook-boundaries.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

The package findings K32-01, K32-02 and K32-08 report that the capture
adapters discard every failure, that the write guard reads stdin without a
bound and parses the 986 KB document registry for every structured path, and
that the capture adapters still say no prompt or response text is stored.
Claude registers 8 hooks and Codex 7; all stay synchronous. Work starts at
`main@ddffe5e5`.

### 본문과 규칙

#### Overview

##### Goal

- `scripts/provider_write_guard.py` reads its payload with a byte cap and
  refuses an oversized payload with `HOOK-PAYLOAD-LIMIT`; a path that cannot
  be a governed document skips the document registry, and a document path
  keeps the current route and fail-closed checks.
- The capture adapters record a failed or timed-out run as one content-free
  record under `.workspace-memory/capture-spool/`; `session_capture.py
  status` reports the spool and `expire` drains it in bounded batches.
- The adapters, the capture docstring, `scripts/README.md` and CTX-R022
  describe the selected, redacted, capped content and the spool.

###### Owning Requirements

[REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns the approval boundary, and
[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns bounded, secret-free temporary state.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the Claude and Codex hook registrations, the pre-edit and
capture adapters, `session_capture.py` and `session_analysis.py`, and the
operators who read capture status.

#### Scope

##### In Scope

- The write guard, the capture adapters, `session_capture.py`, their tests,
  `scripts/README.md` and CTX-R022.

##### Out of Scope

These are out of scope:

- the hook registrations and their allowed fields; `async` is not adopted;
- the 25 s guard deadline, the 30 s native bound, exit-2 refusals, the
  `Bash|apply_patch` matcher and the first-write brief;
- native delegation (C03) and the SQLite purpose boundary (C04).

#### Behavior Contract

##### Inputs and Outputs

An oversized guard payload exits 2 with `HOOK-PAYLOAD-LIMIT` and no payload
text. A failed capture run leaves one record of provider, event, exit status
and minute; `status` shows the spool, `expire` drains it.

##### Failure Behavior

A spool write that fails is ignored; the session never stops. A full spool
counts the drop. A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The write guard refuses an oversized payload with `HOOK-PAYLOAD-LIMIT`, skips the document registry for non-document paths, and keeps every existing refusal and the document route. |
| AC-0002 | A failed or timed-out capture run leaves one content-free spool record, the spool is bounded, `status` reports it and `expire` drains it. |
| AC-0003 | No current text says capture keeps no prompt or response text, the registrations are unchanged, and a review finds no blocking defect. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-SUITE | Selected suites and governance | Working tree | Repository static | Once | Task Results |
| CHK-TIME | Guard timings | Synthetic payloads | Local | Once | Task Results |
| CHK-REVIEW | Independent review | The diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

CTX-R022 owns the capture policy, and the provider notes own the native
registrations.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and timings |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Review |

## 적용과 확인

### 적용 방법

The next session's hooks use the bounded guard and the spool.

### 확인 기준

All evidence is repository-static or a local synthetic run; native delivery
of the changed adapters is not newly observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
