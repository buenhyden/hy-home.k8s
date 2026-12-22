---
title: "Agent Instruction Conflict Cleanup"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "platform"
updated: "2026-12-22"
artifact_id: "SPEC-0001"
---

# Agent Instruction Conflict Cleanup Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec lets the operator and reviewers judge one bounded change to agent
instructions: contradictory rules get one meaning, and statements the
repository no longer supports are removed.

### 책임과 적용 범위

It owns what the change does, what it leaves out and how each result is
observed. Work order and rollback are in the [Plan](plan.md); execution and
evidence are in the [Task](01.tasks/tsk-0001-resolve-instruction-conflicts.md).

## 내용 계약

### 입력과 전제

The input is a repository prompt audit of 2026-12-22 and the operator's
decision on its three rule conflicts in the same session. This package was
written after commit `46b8478` already held the change, so it records that
change and did not precede it.

### 본문과 규칙

#### Overview

##### Goal

An agent that reads any current instruction finds one rule for each subject,
and each named path, command and surface exists.

###### Owning Requirements

The change serves [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md)
FR-0001, FR-0002, FR-0007, FR-0015 and FR-0018. It stays inside
[WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md)
and [WS-ADR-0019](../../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md);
no departure from an accepted decision is needed.

##### Consumers

Claude, Codex and Antigravity sessions, the operator, reviewers, and the
document and governance validators that read these files.

#### Scope

##### In Scope

- SAFE-R014, GIT-R009 with QUAL-R048, and the architect role with AUTHOR-R013.
- Statements about removed lineage tables, the removed greetings workflow, a
  past request's authority, bare rule numbers and an Antigravity surface
  described as absent.
- Retirement of DOCLIFE-R025, which only described the post-cutover state.
- The interpreter named for repository checks in the instruction files this
  change edits, and superseded provider run
  records.
- Three severity cells of the security audit dimensions, which now defer to
  `vulnerability-patterns` as that file already states; the assigned levels do
  not change.
- The recovery proof DOCLIFE-R015 requires, named in the workspace harness audit
  skill, which had said no recovery was needed.
- The `pre-push` row of the hook inventory and the technique count of the RCA
  reference, corrected to what the repository contains.

No open question changes a criterion.

##### Out of Scope

- Permission settings, hooks, role permission classes, bindings, scripts and CI.
- Accepted ADR bodies, requirement bodies and `docs/98.archive/`.
- The bare `python3` commands in other READMEs for human readers.
- The template sentences that fill a required heading with no local content.

#### Behavior Contract

##### Inputs and Outputs

Only Markdown instructions change. The rules after the change are:

- **SAFE-R014**: transcripts may be read only by the CTX-R022 capture route,
  which keeps pointers, structure and redacted, bounded, expiring content, and
  never an unredacted copy.
- **GIT-R009**: the review QUAL-R015 requires for a risk class stays required;
  only a review beyond it is optional.
- **Architect role**: a clause of an accepted ADR is edited in place only when it
  conflicts with the current requirement,
  the operator accepts that revision and the owning Task records it; otherwise a
  successor is written.

##### Failure Behavior

A rule whose conflict cannot be settled from a current owner goes to the
operator and is not rewritten. A failed required check or an unresolved `BLOCK`
finding stops the merge. Reverting the change's commits restores the prior text.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each of the three decided conflicts has one meaning at its owner and in the files that cite it. |
| AC-0002 | No current instruction in scope requires a removed table, names the removed workflow or describes the tracked Antigravity surface as absent. |
| AC-0003 | The selected repository checks pass, and no permission, hook, binding, script or workflow file changes. |
| AC-0004 | An independent review on an observed write-denied surface leaves no unresolved `BLOCK` finding. |

##### Verification Strategy

The checks are static. They do not show how a provider session behaves after
reading the changed text.

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STAGED | The exact index passes style, link, profile, lifecycle and governance gates | Staged snapshot | Local candidate code; proves no hosted or native result | Each commit | Commit hook result |
| CHK-SCOPE | Only Markdown inside scope changes | Diff against the base | Reads names and text, not effect | Before review | Diff inspection |
| CHK-REVIEW | A reviewer who did not write the change tests its meaning | Candidate diff packet | Reviewer cannot write the source; its verdict is no approval | High-risk change | Review output and denied write |

###### Normative and Evidence

[Quality policy](../../00.workspace/04.quality/0001-quality.md),
[document lifecycle](../../00.workspace/03.process/0003-document-lifecycle.md) and the
[independent review environment](../../00.workspace/05.environment/0002-independent-review-environment.md).

###### Historical and Navigation

None applies.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Diff inspection and independent review |
| [REQ-0003-FR-0002](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Repository search and governance check |
| [REQ-0003-FR-0015](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [WS-ADR-0019](../../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md) | Repository search |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Changed-path list and staged checks |
| [REQ-0003-FR-0018](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Independent review record |

## 적용과 확인

### 적용 방법

Read the behavior contract with the diff of the change, then the Task for what
was actually observed.

### 확인 기준

Every criterion needs its own PASS evidence in the Task. The operator decides
acceptance; a passing check or a merge does not.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |

### 외부 근거

No external source is adopted; the evidence is repository text and code.
