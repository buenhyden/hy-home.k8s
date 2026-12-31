---
title: "Argo CD Source Integrity Non-adoption"
version: "2.0.5"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0008"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0008: Argo CD Source Integrity Non-adoption

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

Argo CD `3.5.0`, released 2026-08-04, shipped a Source Integrity subsystem that
generalizes and replaces the legacy GPG-only signature verification mechanism.
`3.5.1`, released 2026-08-12, is a patch with no change to the feature. Its
arrival satisfied a refresh trigger the research pack had recorded against
`REQ-WERPC-008` and `REQ-WERPC-025`, which described the facility as
forward-looking and labeled version 3.5.

This decision declines to adopt it now, and records the stronger control that
would address the same gap.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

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

##### 결정 범위

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under 결정 내용 and 영향.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Do not adopt Source Integrity | Reconciliation keeps its current failure surface | The identity gap stays open and recorded | **Chosen** |
| Commit-SHA pinning of `targetRevision` | Verifiability and reproducibility; addresses the cause of the gap | A deliberate update step per change across thirteen declarations | Not adopted under [PROD-ADR-0010](./0010-mutable-target-revision-retention.md) |
| Source Integrity with `mode: strict` | Free to configure; answers GitHub account or token compromise | Signing discipline the repository lacks; a fail-closed gate with no confirmed soft rollout | Does not address the mutable-reference cause and covers one of three concerns |
| Source Integrity in a non-strict mode first | Not recorded | Rests a fail-closed control on an unverified premise | No warn-only or audit mode could be confirmed |
| Legacy `signatureKeys` | Not recorded | Removal targeted for 4.0 | Deprecated in `3.5.0` |
| Defer without recording | Not recorded | The trigger would fire again every cycle | A recorded reversal condition stops re-litigation |

##### 대안 설명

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

##### 비교와 배제 근거

The gap comes from a mutable reference. Source Integrity authenticates the symptom,
and its strict mode could stop reconciliation with no confirmed audit mode, so its
cost falls on a single-operator lab that recovers by reverting in Git.

#### 선택과 근거

##### 결정 내용

Do not adopt Argo CD Source Integrity.

Keep `AppProject.spec.sourceIntegrity` unset in
`gitops/clusters/local/appproject-apps.yaml` and
`appproject-platform.yaml`. Do not establish a GPG signing workflow, a key store,
or a trust policy for this purpose.

Commit-SHA pinning of `targetRevision` is not adopted either: [PROD-ADR-0010](./0010-mutable-target-revision-retention.md) retains the mutable `main` revision, so no preferred control is pending. Pinning would address the gap's actual cause without key management, signing discipline or a fail-closed gate, but this decision does not schedule it.

##### 권한과 효력

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under 결정 내용.

##### Lifecycle Traceability

| Decision lineage                                | Replacement relation                                                                             | Affected Spec                                                           |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| N/A — direct human approval recorded in the Spec body; Git history keeps it | N/A — first non-adoption decision over a fired research refresh trigger; supersedes no prior ADR | N/A — no active Spec package |

#### 결정의 결과

##### 영향

The identity gap stays open and stays recorded. `REQ-WERPC-008` and
`REQ-WERPC-025` keep `Partial`; declining a capability changes no status.

Reconciliation keeps its current failure surface. Adopting the facility with
`mode: strict` would have added a fail-closed gate on every synced commit, and no
warn-only or audit mode could be confirmed in the current documentation. For a
single-operator lab whose recovery model is Git-revert-first, an unsigned
fix-up commit or a merge produced by the Git host's default merge button would
have stopped reconciliation for real workloads until the signing problem was
resolved. That failure mode is not introduced.

##### 후속 조치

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

## 관계와 출처

### 관련 문서

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-NFR-0003, REQ-0004-FR-0013)
- **AD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)

Reversal condition: reopen this decision when Source Integrity covers Helm chart
provenance or OCI image signatures, when a warn-only or audit mode is documented,
or when this repository adopts commit signing for an independent reason. Adopting
`targetRevision` SHA pinning does not reopen it, because the two controls are
orthogonal.

**Related Documents**
