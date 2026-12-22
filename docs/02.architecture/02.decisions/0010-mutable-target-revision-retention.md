---
title: "Mutable Target Revision Retention"
version: "2.0.2"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0010"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0010: Mutable Target Revision Retention

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

[PROD-ADR-0008](0008-argo-cd-source-integrity-non-adoption.md) declined Argo CD Source
Integrity and recorded commit-SHA pinning of `targetRevision` as the preferred
control for the same gap, explicitly without authorizing it. This decision takes
that recommendation up and declines it, for a reason PROD-ADR-0008 did not examine:
pinning is not a hardening measure in this repository, it is a different
deployment model.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

Three facts decide this.

**Pinning changes when a change deploys, not only what.** Every one of these
Applications runs `automated` sync with `selfHeal`. Under a mutable `main`, a
merged commit reconciles on its own. Under a pinned SHA, it reconciles when a
second commit updates the pin. That is manual promotion, and it is a deployment
model rather than a control.

**The pin cannot reference the commit that sets it.** A commit updating twelve
`targetRevision` values necessarily names its own parent, so the deployed
revision always trails the authored one by at least one commit. Closing that gap
requires either a follow-up commit per change or automation that writes commits
back to the repository.

**Half of the identity gap is already observable.** Argo CD records the revision
it synced and reports drift against it. What a pin adds is immutability of the
reference, which matters when a branch can be rewritten under a running
controller. This repository has a single operator, no force-push workflow, and
Git-revert-first recovery.

##### Decision Scope

Twelve declarations track `targetRevision: main`. All twelve point at **this
repository**, not at an upstream chart:

- ten `gitops/apps/root/*-app.yaml` Applications whose source is a path in this
  repository
- `gitops/clusters/local/root-application.yaml`, the app-of-apps root
- `gitops/clusters/local/applicationset-apps.yaml`

Every Application that consumes an external Helm chart already pins an exact
chart version. The mutable reference is confined to self-reference.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Commit-SHA pinning — recommended by PROD-ADR-0008, declined here.** Gives exact
reproducibility and immunity to branch rewrites. Rejected because it converts
automated reconciliation into manual promotion across twelve declarations, and
because the pin can never reference its own commit, so a trailing gap remains by
construction. The threat it addresses — a rewritten branch under a running
controller — has no vector in a single-operator repository with no force-push
workflow.

**A `release` branch that `main` is fast-forwarded into.** Separates authored
from deployed at one merge instead of twelve pin updates, and is the cheapest way
to get a promotion gate. Rejected on the same ground as pinning: it buys a
promotion gate this lab has no use for, and `release` is itself mutable, so it
does not deliver the immutability that motivated the recommendation.

**Automated pin-bumping.** A job that rewrites `targetRevision` after each merge
would keep both reproducibility and immediacy. Rejected as machinery that writes
commits back to the repository, in a lab where the human-visible benefit is a
reference already available in Argo CD's synced-revision field.

**Pin the root Application only.** Superficially cheap. Rejected because it does
not work: each child Application re-resolves its own `targetRevision`
independently, so pinning the root changes nothing about what the children
deploy.

##### Trade-offs

No separate cost-and-risk analysis exists apart from the options; each option's cost, risk and exclusion reason is stated with that option under Considered Options.

#### 선택과 근거

##### Chosen Option

Keep `targetRevision: main` on all twelve self-referencing declarations. Do not
adopt commit-SHA pinning, a promotion branch, or automated pin-bumping.

Record that continuous reconciliation from `main` is the **intended** deployment
model for this lab, not an unclosed gap. The repository is authored and deployed
by one operator against one cluster, and the delay a promotion step would
introduce buys nothing that operator does not already have by reading the commit
they just merged.

##### Authority and Effect

Record equally that this is a property of the current operating model, not a
judgement that pinning is wrong. It becomes the right answer the moment the
model changes, and the reversal conditions below name when.

##### Lifecycle Traceability

| Decision lineage                                                          | Replacement relation                                                                                          | Affected Spec                                            |
| ------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| [PROD-ADR-0008](0008-argo-cd-source-integrity-non-adoption.md) preferred control | Resolves PROD-ADR-0008's unexecuted recommendation by declining it; supersedes no decision and reverses no adoption | N/A — standalone decision record with no execution scope |

#### 운영 영향 및 이관 대상

##### Impacts

The identity gap stays open, unchanged, and now has a recorded reason for staying
open rather than an unexecuted recommendation pointing at it. That is the
substantive difference from PROD-ADR-0008's position: a reader no longer finds a
preferred control that nobody adopted and cannot tell why.

A force-push to `main` would be reconciled. Nothing prevents that, and the
mitigation remains the same as for any accidental merge — revert and let
reconciliation converge. For a single-operator lab this is the same recovery path
already used for every other mistake.

Reconciliation stays immediate, which is what makes the lab useful for iterating
on manifests. Twelve promotion steps per change would have been the main cost of
the alternative, and it is not incurred.

##### Follow-up

**Explicit Non-goals**

- This decision does not claim commit-SHA pinning is unnecessary in general; for
  multi-environment or multi-operator repositories it is standard practice.
- It does not reopen PROD-ADR-0008's Source Integrity decision, which remains declined
  on independent grounds.
- It does not close the Git, chart, and image identity gap recorded in the
  research pack. That gap stays open and stays recorded.
- It does not change any Application's sync policy, and asserts no live
  reconciliation behavior.

Reversal stays cheap. Pinning is a value change in twelve files with no
structural work, so adopting it later costs no more than adopting it now.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

**Current-state clarification (2026-11-05).** Thirteen declarations now track
`targetRevision: main` (eleven `gitops/apps/root/*.yaml` Applications plus
`root-application.yaml` and `applicationset-apps.yaml`), not twelve. The decision
covers every self-referencing declaration, so the "twelve" counts above are
history. The operator reviewed this decision on 2026-11-05: it replaces only PROD-ADR-0008's preferred-control clause, so it carries no `supersedes`; [PROD-ADR-0020](./0020-platform-decision-current-state-amendment.md) (clause 4) records that replacement.

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-FR-0012, REQ-0004-FR-0013)
- **AD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)

Reversal condition: reopen this decision when a second operator or a second
environment is added, when any workflow that can rewrite `main` is introduced,
when an incident is traced to a reconciliation the operator did not intend, or
when Argo CD's synced-revision reporting stops being sufficient to answer what is
deployed.

**Related Documents**

- [PROD-ADR-0008 — Argo CD source integrity non-adoption](0008-argo-cd-source-integrity-non-adoption.md)
- [Current local GitOps platform](../01.descriptions/0003-current-local-gitops-platform.md)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
