---
title: "Precutover Hooks"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0297"
---

# Precutover Hooks Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A06-HOOKS of package
`workspace-governance-precutover` 6.1.0: the Antigravity hook events, their
native output and timeouts, a validator for `.agents/hooks.json` and one
inventory of every hook in this workspace. The platform owner and reviewers
use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-hooks.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Antigravity capture ran on `SessionStart` and `Stop` only and printed
nothing on stdout; the adapter inferred a tool call from the payload when no
event argument was given; a hook process started outside a checkout ran no
adapter and printed nothing; a question refused for lack of budget recorded
its affected paths, but no write to them was refused; no validator checked
`.agents/hooks.json`; no durable owner listed the hooks of all providers.

### 본문과 규칙

#### Overview

##### Goal

- Register only documented Antigravity events, with whole-second timeouts,
  and keep stdout for native JSON.
- Keep the blocking admission short and separate from capture; capture
  never blocks and `Stop` never ends a session or a drain.
- Refuse a change that waits on a question the task had no budget to ask.
- Keep the Claude and Codex registrations as they are.
- Give one inventory of the provider, Git and hosted CI hooks.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps state bounded and safe and
[REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky paths.

##### Consumers

Antigravity sessions, the governance validator and anyone who adds or
diagnoses a hook.

#### Scope

##### In Scope

- `.agents/hooks.json`, `scripts/antigravity_hook.py`,
  `scripts/session_capture.py`, `scripts/validate-agent-governance.py`,
  `scripts/request_brief.py`, `scripts/provider_write_guard.py` and their
  tests.
- `.agents/providers/antigravity/provider.md`.
- `docs/00.workspace/05.environment/0015-hook-inventory.md` and its README
  rows.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- Antigravity `PostToolUse`, which fires on every tool call while capture
  keeps nothing per call;
- a capture queue, flush or catch-up, since no capture bottleneck is
  observed;
- the P17 ref exception, which belongs to A12 and P17;
- an Antigravity session, which only the operator can start.

#### Behavior Contract

##### Inputs and Outputs

The adapter answers `allow` or `deny` on `PreToolUse` and `{}` on
`PreInvocation`; a capture handler prints `{}` and exits 0. Capture records
`SessionStart`, `PostInvocation` and `Stop` rows and ignores other
Antigravity events.

##### Failure Behavior

The adapter denies a call without a known event argument, an unreadable
payload or a guard that does not finish; a launcher outside a checkout
answers `deny` on `PreToolUse` and `{}` on `PreInvocation`. The guard refuses
a change under an affected path of a question the task could not ask
(`BRIEF-QUESTIONS-BLOCKED`), and an unreadable task ledger refuses the change. The validator refuses an
unexpected hook, event, matcher, script or timeout, and a capture handler
that prints no JSON.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | `.agents/hooks.json` registers only documented events with whole-second timeouts: the guard on `PreToolUse`, intake on `PreInvocation` and capture on `SessionStart`, `PostInvocation` and `Stop`; capture prints only `{}`; the adapter takes the event kind only from its argument and denies otherwise; a launcher outside a checkout still answers native JSON; `Stop` never ends a session; the validator refuses each deviation. |
| AC-0002 | The Claude and Codex registrations are unchanged, no hook runs whole QA or analysis, and one inventory lists every provider, Git and hosted CI hook in agreement with the registrations. |
| AC-0003 | A change whose target lies under an affected path of a question refused for lack of budget is refused for every provider guard, an unaffected path passes, and an unreadable task ledger refuses rather than admits. |
| AC-0004 | An operator-started Antigravity session shows `PreInvocation`, a real `deny` and `allow` on `PreToolUse` and one capture row; an exit status the client does not report stays `UNKNOWN`. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions and validators | Working tree | Repository static | Code change | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-NATIVE | Native hook delivery | Antigravity session | Operator workspace | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A06-HOOKS, its design D06 and the Antigravity research
define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Validator and document checks |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Native session observation |

## 적용과 확인

### 적용 방법

Merge, then observe the hooks in an operator-started Antigravity session.

### 확인 기준

The tests, the validator and later the native records are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Antigravity hooks](https://antigravity.google/docs/hooks) | Events, layout, timeout unit and decisions |
