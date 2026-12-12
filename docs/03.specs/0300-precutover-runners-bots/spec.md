---
title: "Precutover Runners and Bots"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0300"
---

# Precutover Runners and Bots Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for A09-RUNNERS-BOTS of package
`workspace-governance-precutover` 6.1.0: the binary-only lock survives a bot
regeneration, one dependency waiting policy with its checker, and the P17
freeze and restore procedure. The platform owner and reviewers use it before
the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-precutover-runners-bots.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Dependabot PR 486 regenerated the CI lock without the `--only-binary :all:`
directive, so the lock contract refused it; no single owner held the
dependency waiting periods; the protection record had no procedure for the
P17 history reset.

### 본문과 규칙

#### Overview

##### Goal

- Keep the binary-only directive through any lock regeneration.
- Hold patch and minor 7, major at least 14, security 0 and trusted 1 to 3
  days (default 2) in one policy with a checker.
- Prepare, not apply, the P17 freeze, exception, restore and resume.

###### Owning Requirements

[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) keeps delivery bounded and [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) requires direct negative tests for risky
paths.

##### Consumers

Dependabot pull requests, their reviewers, the CI Python contract and the
operator who runs P17.

#### Scope

##### In Scope

- `.github/requirements/ci-validation.in`, `scripts/validate-ci-python-contract.py`
  and its tests.
- `.github/dependency-policy.json`, `scripts/validation/dependency_release_age.py`
  and its tests, the `ci-metadata` surface and suite.
- `.github/rulesets/main-protection.md`.
- This package and its row in the Stage 03 README.

##### Out of Scope

These are out of scope:

- changing any remote setting, ruleset, bypass list or bot configuration;
- an automatic age gate that fetches release times inside CI;
- merging or closing PR 486 or another open dependency pull request;
- Renovate, another bot or a self-hosted runner.

#### Behavior Contract

##### Inputs and Outputs

The `.in` starts with one `--only-binary :all:`; the checker answers ready,
wait or unknown for an update's ecosystem, name, bump, release time and
security status.

##### Failure Behavior

A `.in` without the directive first, or with it twice, is refused
`CI-PYTHON-PIN`; an unknown or future release time is `UNKNOWN`, never old; a
policy weaker than the agreed waits is refused.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | A lock regenerated with the bot's arguments keeps the binary-only directive, the contract refuses a `.in` without it, and the hash and binary-only lock rules are unchanged. |
| AC-0002 | One policy holds the agreed waits and the checker applies them, refusing a weaker policy, never shortening a major wait, never treating an unknown or future time as old; Dependabot keeps its native 7-day cooldown and no unsupported key is added. |
| AC-0003 | The protection record states the P17 freeze, read-back, narrow exception, ref-set confirmation, restore and new-lineage resume, and today's read-back is recorded; nothing is applied. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-TESTS | Focused regressions | Working tree | Repository static | Code change | Task Results |
| CHK-REGEN | Lock regeneration keeps the directive | Scratch pip-tools run | Local scratch | Once | Task Results |
| CHK-READBACK | Current rulesets and protection | GitHub API | Hosted settings | Once | Task Results |
| CHK-REVIEW | Independent review | Diff | Separate reviewer | Once | Task Results |
| CHK-DOCS | Profile, links, owners and lifecycle | Staged index | Repository static | Every change | Staged QA |

###### Normative and Evidence

The package prompt A09-RUNNERS-BOTS defines the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Tests and regeneration |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Tests and review |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Read-back and review |

## 적용과 확인

### 적용 방법

Merge; Dependabot's next regeneration of the lock keeps the directive, and
P17 follows the recorded procedure under its own approval.

### 확인 기준

The tests, the regeneration, the read-back and the review are the evidence.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance platform requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [Dependabot options](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference) | Native cooldown keys |
