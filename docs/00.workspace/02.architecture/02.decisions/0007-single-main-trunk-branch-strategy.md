---
title: "Single Main Trunk Branch Strategy"
version: "2.0.4"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-30"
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

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

On 2026-10-27 the only long-lived branch on GitHub is `main`; the others
are open feature branches. Each Spec package is
developed on an owned feature branch, often in a linked worktree, and merged
when the required `ci-summary` and `style-pr` checks pass
([main protection record](../../../../.github/rulesets/main-protection.md) and
[Git policy](../../03.process/0004-git.md)). One operator works with
agents as additional concurrent writers.

Three facts bound the choice:

- **Deployment follows `main`.** Fourteen declarations in `gitops/` (root
  Application, eleven platform Applications, and the ApplicationSet's generator
  and template revisions) track `main` with automated sync, so a merge to `main`
  is the deployment (PROD-ADR-0010). A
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

##### 결정 범위

The decision applies to the branch strategy of this repository described under 문제와 동인; the consumers it affects are the Git policy, the release producer and the deployment model named there.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| `main` as the only long-lived branch | A merged change is the deployed and releasable state | No staging of several changes before deployment; a hotfix to an older release needs a just-in-time branch | **Chosen** |
| A long-lived `dev` integration branch | Not recorded | Every change would merge twice | No environment deploys it, and its source recommends it for parallel supported versions |
| Permanent release branches | Not recorded | Not recorded | Releases are tags on reviewed `main` commits, and no released version is maintained separately |
| Direct commits to `main` | Not recorded | Not recorded | Every change merges through a pull request after hosted checks and independent review |

##### 대안 설명

- **A long-lived `dev` integration branch (git-flow).** Rejected: no
  environment deploys it, every change would merge twice, and its source
  recommends it for parallel supported versions, which this repository does
  not have.
- **Permanent release branches.** Rejected: releases are tags on reviewed
  `main` commits, and no released version is maintained separately.
- **Direct commits to `main`.** Rejected: the Git policy merges every change
  through a pull request after hosted checks and independent review, and
  feature branches carry the Spec and Task evidence.

##### 비교와 배제 근거

There is one environment and one supported version, so a second long-lived branch has
nothing to hold. Direct commits would skip the review the Git policy requires.

#### 선택과 근거

##### 결정 내용

Keep `main` as the only long-lived branch. Develop on short-lived feature
branches, one per independently reviewable Spec package, merge them through
pull requests, and delete them after merge. Cut a release branch only when a
released version needs a fix that `main` cannot carry, and delete it after
that release. The short-lived `release/<tag>` preparation branch that
`scripts/release.py` opens for every release pull request is a feature
branch in this sense and is not affected.

##### 권한과 효력

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under 결정 내용.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — first branch-strategy decision; PROD-ADR-0010 and WS-ADR-0006 constrain it as stated in 맥락과 제약 | Supersedes no decision | N/A — no current Spec package |

#### 결정의 결과

##### 영향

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

##### 후속 조치

Reopen this decision when a second operator or environment is added, when
two released versions must be supported at once, or when PROD-ADR-0010 is
reopened.

## 관계와 출처

### 관련 문서

The decision traces to the delivery requirements
[REQ-0003-FR-0004 and REQ-0003-FR-0018](../../../01.requirements/0003-workspace-agent-governance-platform.md)
and the revision policy
[REQ-0004-FR-0013](../../../01.requirements/0004-current-local-gitops-platform.md).
