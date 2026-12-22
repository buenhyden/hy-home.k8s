---
title: "Argo CD Source Integrity Non-adoption"
version: "2.0.3"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0008"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0008: Argo CD Source Integrity Non-adoption

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

Argo CD `3.5.0`, released 2026-08-04, shipped a Source Integrity subsystem that
generalizes and replaces the legacy GPG-only signature verification mechanism.
`3.5.1`, released 2026-08-12, is a patch with no change to the feature. Its
arrival satisfied a refresh trigger the research pack had recorded against
`REQ-WERPC-008` and `REQ-WERPC-025`, which described the facility as
forward-looking and labeled version 3.5.

This decision declines to adopt it now, and records the stronger control that
would address the same gap.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

The research pack records a Git, chart, and image identity gap for this
repository. Three facts frame the decision.

First, the gap's root cause is a mutable reference. Eleven `gitops/apps/root/*.yaml`
declarations plus `gitops/clusters/local/root-application.yaml` and
`applicationset-apps.yaml` track `targetRevision: main`. Argo CD re-resolves that
branch to its current tip on every reconciliation.

Second, Source Integrity verifies a commit, not a reference. As implemented in
`3.5.0` and `3.5.1` it performs GPG-based Git commit signature verification,
configured through `AppProject.spec.sourceIntegrity.git.policies[].gpg` with
`mode` and `keys`. It authenticates whichever commit is currently at tip. It does
not pin a revision, does not prevent a force-push from being accepted provided
the new tip is also signed by a trusted key, and does not make a run reproducible.
A mutable branch under signature verification is an authenticated moving target,
not a pinned one.

Third, the facility's current scope is narrower than the recorded gap. Helm chart
provenance and OCI image digest or signature verification are not covered.
Extension to Sigstore, cosign, Helm, and OCI is named as a future direction on
the implementing pull request but is not built.

Two operational facts also bear on it. The repository installs Argo CD through an
operator-approved bootstrap step that runs
`helm upgrade --install argo/argo-cd`, which this cycle has now pinned to chart
`10.4.0`, application version `v3.5.1` — so the capability is present in the
pinned control plane. That install is operator-approved bootstrap execution, not
an agent action, and this decision triggers none of it.

And no commit in this repository is GPG-signed; the pack independently records
that no Git signature enforcement was observed.

##### Decision Scope

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under Chosen Option and Impacts.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Commit-SHA pinning of `targetRevision` — not adopted ([PROD-ADR-0010](./0010-mutable-target-revision-retention.md)).** Replaces
the mutable branch with an immutable content identity, giving both verifiability
and reproducibility. Costs a deliberate update step per change and affects thirteen
declarations. This addresses the gap's cause rather than authenticating its
symptom.

**Adopt Source Integrity with `mode: strict`.** The strongest case for adoption is
real and worth stating: it is free to configure, needs no new infrastructure or
controller, is already present in the pinned control plane, and directly answers
"was this commit authored by someone I trust" — a genuine answer to GitHub account
or token compromise, which is the one threat a solo operator cannot rule out.
Rejected because it does not address the mutable-reference cause, covers only one
of the gap's three concerns, requires signing discipline the repository does not
have, adds a fail-closed gate with no confirmed soft-rollout mode, and was GA for
fourteen days at decision time with the hydrator-integrated form documented as
Alpha.

**Adopt Source Integrity in a non-strict mode first.** Rejected because no
warn-only or audit mode could be confirmed against primary documentation. Adopting
on the assumption that one exists would be resting a fail-closed control on an
unverified premise.

**Adopt the legacy `signatureKeys` mechanism.** Rejected outright: deprecated in
`3.5.0` with removal targeted for 4.0.

**Defer without recording anything.** Rejected. The trigger fired and would fire
again every cycle. Recording the decision and its reversal condition is what stops
the question from being re-litigated, in the same way the blocking-class closure
of the prior cycle stops structurally unreachable rows from being re-tested.

##### Trade-offs

Each option's cost and the reason it was rejected are stated with that option under Considered Options, so no separate cost list is kept here.

#### 선택과 근거

##### Chosen Option

Do not adopt Argo CD Source Integrity.

Keep `AppProject.spec.sourceIntegrity` unset in
`gitops/clusters/local/appproject-apps.yaml` and
`appproject-platform.yaml`. Do not establish a GPG signing workflow, a key store,
or a trust policy for this purpose.

Commit-SHA pinning of `targetRevision` is not adopted either: [PROD-ADR-0010](./0010-mutable-target-revision-retention.md) retains the mutable `main` revision, so no preferred control is pending. Pinning would address the gap's actual cause without key management, signing discipline or a fail-closed gate, but this decision does not schedule it.

##### Authority and Effect

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under Chosen Option.

##### Lifecycle Traceability

| Decision lineage                                | Replacement relation                                                                             | Affected Spec                                                           |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| N/A — direct human approval recorded in the Spec body; Git history keeps it | N/A — first non-adoption decision over a fired research refresh trigger; supersedes no prior ADR | N/A — no active Spec package |

#### 운영 영향 및 이관 대상

##### Impacts

The identity gap stays open and stays recorded. `REQ-WERPC-008` and
`REQ-WERPC-025` keep `Partial`; declining a capability changes no status.

Reconciliation keeps its current failure surface. Adopting the facility with
`mode: strict` would have added a fail-closed gate on every synced commit, and no
warn-only or audit mode could be confirmed in the current documentation. For a
single-operator lab whose recovery model is Git-revert-first, an unsigned
fix-up commit or a merge produced by the Git host's default merge button would
have stopped reconciliation for real workloads until the signing problem was
resolved. That failure mode is not introduced.

##### Follow-up

**Explicit Non-goals**

- This decision does not reject signature verification in principle, and does not
  claim the facility is defective.
- It does not close the Git, chart, and image identity gap. The gap remains open
  and is unchanged by this decision.
- It does not authorize or schedule `targetRevision` SHA pinning; that is a
  separate design change over the thirteen declarations.
- It does not evaluate Argo CD's own release-artifact signing, which is about
  Argo CD's binaries rather than this repository's sources.
- It does not assess whether Source Integrity is enforced anywhere at runtime. No
  cluster was contacted.

The legacy GPG surface is on a removal path. `AppProject.spec.signatureKeys`,
`argocd proj add-signature-key`, `remove-signature-key`, and the `verifyResult`
API field are deprecated in favor of Source Integrity, with removal targeted for
Argo CD 4.0. This repository uses none of them, so the deprecation costs nothing
here, but a future adoption decision must target Source Integrity rather than the
legacy mechanism.

Reversal is cheap. The facility is opt-in per `AppProject`, so adopting it later
is additive and breaks nothing until configured.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-NFR-0003, REQ-0004-FR-0013)
- **AD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)

Reversal condition: reopen this decision when Source Integrity covers Helm chart
provenance or OCI image signatures, when a warn-only or audit mode is documented,
or when this repository adopts commit signing for an independent reason. Adopting
`targetRevision` SHA pinning does not reopen it, because the two controls are
orthogonal.

**Related Documents**


### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
