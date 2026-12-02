---
title: "Bot Actor Policy"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0260"
---

# Bot Actor Policy Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C08-RUNNERS-BOTS of package
`workspace_governance_precutover_3_2_0_20261201`: the three bot actors have
a recorded policy that matches the live configuration, no actor name grants
an exemption, and the admitted branch prefixes stay consistent across their
consumers. The platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-bot-actor-policy.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

Finding K26-08 reports that `dependabot[bot]`, `github-actions[bot]` and
Renovate have no actor, event, permission, check and merge policy. The live
configuration on 2026-12-02: Dependabot version updates for GitHub Actions
and security updates enabled; the default workflow token read-only and
unable to approve; `ci-summary` and `style-pr` required on `main`; merge
commits only and auto-merge off; Renovate configuration removed. Work starts
at `main@8a30d23f`.

### 본문과 규칙

#### Overview

##### Goal

- GIT-R017 states the bot rule and the GitHub surface records the actor
  table against the live configuration.
- A workflow that depends on the actor's identity fails the GitHub Actions
  security check.
- The admitted branch prefixes in `ci.yml`, its failure message, the pull
  request template and GIT-R009 must agree.
- GitHub-hosted runners stay; no bot, token or check bypass is added.

###### Owning Requirements

[REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns least privilege and approval boundaries, and
[REQ-0003-FR-0017](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns hosted metadata checks.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the hosted workflows, the CI contract and GitHub security
checks, and the owner who merges bot pull requests.

#### Scope

##### In Scope

- GIT-R017, the bot table, the two checks and their tests.

##### Out of Scope

These are out of scope:

- installing, removing or reconfiguring a bot or a GitHub App;
- changing remote settings, which the owner controls;
- runner placement, which stays GitHub-hosted.

#### Behavior Contract

##### Inputs and Outputs

A workflow line that references the actor, the triggering actor, the sender
or pull request author login, or a `[bot]` name fails. A prefix list that
differs between `ci.yml`, its message, the template and GIT-R009 fails with
`CI-BRANCH-PREFIX`.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | GIT-R017 and the bot table state each actor's state, scope, event and token, allowed actions, checks and merge, and every claim matches the live configuration read on 2026-12-02 or is marked unreadable. |
| AC-0002 | A workflow depending on the actor's identity fails the GitHub Actions security check, and the current workflows pass. |
| AC-0003 | A branch prefix list that differs between `ci.yml`, its failure message, the pull request template and GIT-R009 fails the CI contract check, and the current lists pass. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-LIVE | Table matches live settings | GitHub API read-back | Hosted settings | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

D08 of the package and finding K26-08 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Live read-back and review |
| [REQ-0003-FR-0007](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0017](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |

## 적용과 확인

### 적용 방법

The two checks run in staged QA and the hosted pull request route.

### 확인 기준

The live read-back is a hosted settings observation; the rest is
repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
