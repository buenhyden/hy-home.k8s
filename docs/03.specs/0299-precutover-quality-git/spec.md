---
title: "Precutover Quality and Git"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0299"
---

# Precutover Quality and Git Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A08-QUALITY-GIT of package
`workspace-governance-precutover` 6.1.0: named QA refusals for a missing or
unrelated base, where CI time goes, and two wording gaps carried from A05 to
A07. The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-quality-git.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

`qa.py` resolved an absent base or a history unrelated to `origin/main` into
the same generic Git failure; no record split CI time into queue, setup and
check; the hook inventory did not say which checkout's hooks a worktree runs;
the delegation workflow did not forbid a command unit from doing a child's
work.

### 본문과 규칙

#### Overview

##### Goal

- Tell a normal start (an empty repository or an all-zero base) from a real
  error (an absent base, an unrelated history) with named refusals.
- Measure CI time by phase and name the bottleneck without adding checks.
- Close the two carried wording gaps at their owners.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps the delivery bounded and [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for
risky paths.

##### Consumers

Every local QA run, the P17 cutover push and anyone diagnosing CI time.

#### Scope

##### In Scope

- `scripts/qa.py` base resolution and `tests/test_qa_runner.py`.
- `.agents/workflows/delegated-development.md` and the hook inventory guide.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- a new full suite, a per-push unit run or an absolute speed target;
- the operator's local Git configuration;
- the request receipt shared by two windows of one conversation and the new
  request a notification opens, which need the client's prompt payload to be
  told apart and stay residual;
- the final new-SHA remote checks, which belong to P17.

#### Behavior Contract

##### Inputs and Outputs

An empty repository or an all-zero base selects against the empty tree; an
absent base answers `QA-BASE-MISSING` and an unrelated history
`QA-BASE-UNRELATED`, each with how to proceed.

##### Failure Behavior

A Git timeout or an incomplete cleanup still raises the generic Git failure;
neither is turned into an absent base.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | An absent base and an unrelated history are refused with their own named diagnostics, an all-zero base still selects against the empty tree, and no new full or per-push suite is added. |
| AC-0002 | The CI time of recent pull requests is split into queue, setup and check with its bottleneck named, and the hook inventory and delegation workflow close the two carried wording gaps. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused QA regressions | Working tree | Repository static | Code change | Task Results |
| CHK-CI | Job and step timings | GitHub Actions API | Hosted CI | Once | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A08-QUALITY-GIT defines the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Focused tests and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | CI observation and document checks |

## 적용과 확인

### 적용 방법

Merge; the next pull requests and P17 use the named refusals.

### 확인 기준

The tests, the CI observation and the document checks are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [GitHub Actions jobs API](https://docs.github.com/en/rest/actions/workflow-jobs) | Job and step timestamps |
