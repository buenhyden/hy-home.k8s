---
title: "Single Main Trunk Branch Strategy"
version: "2.0.2"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
artifact_id: "WS-ADR-0007"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0007: Single Main Trunk Branch Strategy

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This repository keeps one long-lived branch, `main`, and develops each change
on a short-lived feature branch that merges back through a reviewed pull
request. It adds no `dev` integration branch and no long-lived release
branch. The decision records an evaluation the repository did not have: the
existing rules said how to use `main`, not why `main` alone is enough.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 현재 맥락과 결정 동인

##### Problem and Drivers

On 2026-10-27 the only long-lived branch on GitHub is `main`; the others
are open feature branches. Each Spec package is
developed on an owned feature branch, often in a linked worktree, and merged
when the required `ci-summary` and `style-pr` checks pass
([main protection record](../../../../.github/rulesets/main-protection.md) and
[Git policy](../../03.process/0004-git.md)). One operator works with
agents as additional concurrent writers.

Three facts bound the choice:

- **Deployment follows `main`.** Thirteen declarations, including the ApplicationSet's generator
  revision, track `main` with automated sync, so a merge to `main` is the
  deployment (PROD-ADR-0010). A
  separate integration branch would either deploy nothing or need its own
  cluster.
- **Releases are tags on reviewed `main` commits.** `scripts/release.py` is
  the only producer of SemVer tags and GitHub Releases, bound to an exact
  reviewed `main` commit ([WS-ADR-0006](0006-local-qa-and-semver-release-ownership.md)).
  No version is supported in parallel with another.
- **Review already happens per branch.** Each feature branch carries its own
  Spec, Task evidence, hosted checks and independent review before merge.

The sources read on 2026-10-27 agree on when a long-lived integration branch
pays off. [Trunk-Based Development](https://trunkbaseddevelopment.com/)
recommends one trunk and short-lived branches, with release branches cut
just in time only when needed. [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
is branch, pull request, review, merge and delete. Driessen's
[git-flow](https://nvie.com/posts/a-successful-git-branching-model/) uses a
long-lived `develop` and release branches, and its 2020 note recommends a
simpler workflow for continuous delivery and keeps git-flow for explicitly
versioned software with several supported versions.

##### Decision Scope

The decision applies to the branch strategy of this repository described under Problem and Drivers; the consumers it affects are the Git policy, the release producer and the deployment model named there.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

- **A long-lived `dev` integration branch (git-flow).** Rejected: no
  environment deploys it, every change would merge twice, and its source
  recommends it for parallel supported versions, which this repository does
  not have.
- **Permanent release branches.** Rejected: releases are tags on reviewed
  `main` commits, and no released version is maintained separately.
- **Direct commits to `main`.** Rejected: the Git policy merges every change
  through a pull request after hosted checks and independent review, and
  feature branches carry the Spec and Task evidence.

##### Trade-offs

The costs and the reason each option was excluded are stated with that option under Considered Options.

#### 선택된 결정과 이유

##### Chosen Option

Keep `main` as the only long-lived branch. Develop on short-lived feature
branches, one per independently reviewable Spec package, merge them through
pull requests, and delete them after merge. Cut a release branch only when a
released version needs a fix that `main` cannot carry, and delete it after
that release. The short-lived `release/<tag>` preparation branch that
`scripts/release.py` opens for every release pull request is a feature
branch in this sense and is not affected.

##### Authority and Effect

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under Chosen Option.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — first branch-strategy decision; PROD-ADR-0010 and WS-ADR-0006 constrain it as stated in Context | Supersedes no decision | N/A — no current Spec package |

#### 긍정적·부정적 영향 및 후속 조치

##### Impacts

**Explicit Non-goals**

- Changing branch protection, rulesets or required checks.
- Changing the deployment model decided in PROD-ADR-0010 or the release producer
  decided in WS-ADR-0006.
- Prescribing branch name prefixes.

- One integration point: a merged change is the deployed and releasable
  state, so there is no second branch to keep in sync or to merge twice.
- Review cost stays per change. A long-lived `dev` branch would add a second
  review and merge for every change with one operator, and its conflicts
  would surface later.
- No staging of several changes before deployment. A change that must not
  deploy yet stays on its feature branch or is disabled in its manifest.
- A hotfix to an older release has no standing branch; it needs a
  just-in-time release branch, which has not been needed.

##### Follow-up

Reopen this decision when a second operator or environment is added, when
two released versions must be supported at once, or when PROD-ADR-0010 is
reopened.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

The decision traces to the delivery requirements
[REQ-0003-FR-0004 and REQ-0003-FR-0018](../../../01.requirements/0003-workspace-agent-governance-platform.md)
and the revision policy
[REQ-0004-FR-0013](../../../01.requirements/0004-current-local-gitops-platform.md).

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
