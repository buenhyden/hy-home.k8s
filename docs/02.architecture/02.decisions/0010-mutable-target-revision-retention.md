---
title: "Mutable Target Revision Retention"
version: "2.0.5"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0010"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0010: Mutable Target Revision Retention

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

[PROD-ADR-0008](0008-argo-cd-source-integrity-non-adoption.md) declined Argo CD Source
Integrity and recorded commit-SHA pinning of `targetRevision` as the preferred
control for the same gap, explicitly without authorizing it. This decision takes
that recommendation up and declines it, for a reason PROD-ADR-0008 did not examine:
pinning is not a hardening measure in this repository, it is a different
deployment model.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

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

##### 결정 범위

Twelve declarations track `targetRevision: main`. All twelve point at **this
repository**, not at an upstream chart:

- ten `gitops/apps/root/*-app.yaml` Applications whose source is a path in this
  repository
- `gitops/clusters/local/root-application.yaml`, the app-of-apps root
- `gitops/clusters/local/applicationset-apps.yaml`

Every Application that consumes an external Helm chart already pins an exact
chart version. The mutable reference is confined to self-reference.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Keep `targetRevision: main` | Reconciliation stays immediate | The identity gap stays open; a force-push to `main` would be reconciled | **Chosen** |
| Commit-SHA pinning | Exact reproducibility and immunity to branch rewrites | Manual promotion across twelve declarations; a trailing gap remains by construction | The threat has no vector in a single-operator repository with no force-push workflow |
| A `release` branch fast-forwarded from `main` | The cheapest way to get a promotion gate | `release` is itself mutable | The lab has no use for the gate |
| Automated pin-bumping | Keeps reproducibility and immediacy | Machinery that writes commits back to the repository | The synced-revision field already gives the reference |
| Pin the root Application only | Superficially cheap | Not recorded | Children re-resolve their own `targetRevision`, so nothing changes |

##### 대안 설명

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

##### 비교와 배제 근거

One operator authors and deploys against one cluster, so a promotion step buys nothing
that operator needs. Three alternatives add a step or machinery this lab has no use
for, and pinning the root alone changes nothing.

#### 선택과 근거

##### 결정 내용

Keep `targetRevision: main` on all twelve self-referencing declarations. Do not
adopt commit-SHA pinning, a promotion branch, or automated pin-bumping.

Record that continuous reconciliation from `main` is the **intended** deployment
model for this lab, not an unclosed gap. The repository is authored and deployed
by one operator against one cluster, and the delay a promotion step would
introduce buys nothing that operator does not already have by reading the commit
they just merged.

##### 권한과 효력

Record equally that this is a property of the current operating model, not a
judgement that pinning is wrong. It becomes the right answer the moment the
model changes, and the reversal conditions below name when.

##### Lifecycle Traceability

| Decision lineage                                                          | Replacement relation                                                                                          | Affected Spec                                            |
| ------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| [PROD-ADR-0008](0008-argo-cd-source-integrity-non-adoption.md) preferred control | Resolves PROD-ADR-0008's unexecuted recommendation by declining it; supersedes no decision and reverses no adoption | N/A — standalone decision record with no execution scope |

#### 결정의 결과

##### 영향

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

##### 후속 조치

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

## 관계와 출처

### 관련 문서

**Current-state clarification (2026-11-05).** Thirteen declarations now track
`targetRevision: main` (eleven `gitops/apps/root/*.yaml` Applications plus
`root-application.yaml` and `applicationset-apps.yaml`), not twelve. The decision
covers every self-referencing declaration, so the "twelve" counts above are
history. The operator reviewed this decision on 2026-11-05: it replaces only PROD-ADR-0008's preferred-control clause, so it carries no `supersedes`; [PROD-ADR-0020](./0020-platform-decision-current-state-amendment.md) (clause 4) records that replacement.

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-FR-0012, REQ-0004-FR-0013)
- **AD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)

Reversal condition: reopen this decision when a second operator or a second
environment is added, when any workflow that can rewrite `main` is introduced,
when an incident is traced to a reconciliation the operator did not intend, or
when Argo CD's synced-revision reporting stops being sufficient to answer what is
deployed.

**Related Documents**

- [PROD-ADR-0008 — Argo CD source integrity non-adoption](0008-argo-cd-source-integrity-non-adoption.md)
- [Current local GitOps platform](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
