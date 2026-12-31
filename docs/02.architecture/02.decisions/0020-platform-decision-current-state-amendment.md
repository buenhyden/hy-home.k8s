---
title: "Platform Decision Current-State Amendment"
version: "2.0.3"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0020"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0020: Platform Decision Current-State Amendment

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons), [POL-0003](../../05.operations/02.policies/0003-rollouts-notifications-headlamp-policy.md#decision-reasons) and [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#decisions-in-force). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

The operator approved on 2026-11-05 a scoped amendment that brings the
accepted clauses of six platform and delivery ADRs in line with the
implemented repository. It replaces only the clauses named below.
[PROD-ADR-0005](./0005-argo-rollouts-progressive-delivery.md),
[PROD-ADR-0006](./0006-argo-notifications-slack.md),
[PROD-ADR-0007](./0007-current-local-gitops-platform-contract.md),
[PROD-ADR-0008](./0008-argo-cd-source-integrity-non-adoption.md),
[PROD-ADR-0012](./0012-openbao-secret-backend.md) and
[PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md) stay accepted for
every other clause, and their bodies carry the current clauses. This decision
changes no manifest, and it claims no observed cluster state.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The accepted Decision and Non-goal clauses of six platform ADRs no longer
described the repository. Earlier scoped
amendments ([WS-ADR-0005](../../00.workspace/02.architecture/02.decisions/0005-agent-contract-and-resource-ownership.md),
[PROD-ADR-0017](./0017-external-data-service-contract-alignment.md)) set the
pattern of one accepted record that replaces named clauses. The current
sources are:

- [`gitops/workloads/adminer/rollout.yaml`](../../../gitops/workloads/adminer/rollout.yaml):
  the reference Rollout advances by an AnalysisTemplate step and timed pauses,
  with no manual pause gate.
- [`gitops/platform/argocd/argocd-notifications-cm.yaml`](../../../gitops/platform/argocd/argocd-notifications-cm.yaml):
  `service.slack` uses an app token, and the default `subscriptions` send
  `on-health-degraded`, `on-sync-failed` and `on-deployed` to
  `slack:hy-home-alerts`.
- [`gitops/apps/root/platform-rollouts-app.yaml`](../../../gitops/apps/root/platform-rollouts-app.yaml):
  the Rollouts chart defines the Slack service, the two triggers and their templates in its own notification values.
- [`gitops/platform/eso/vault-secret-store.yaml`](../../../gitops/platform/eso/vault-secret-store.yaml):
  the `vault-backend` store reaches OpenBao over HTTPS with the `openbao-ca` CA
  and requests the `vault` and API-server audiences, without a reviewer JWT.
- [`gitops/apps/root/platform-traefik-app.yaml`](../../../gitops/apps/root/platform-traefik-app.yaml):
  besides `kubernetesIngressNGINX`, a static `file` provider holds one `hsts`
  middleware attached to the `websecure` entry point, which keeps the HSTS
  header that ingress-nginx sent on every TLS response.

##### 결정 범위

This document states no separate scope for the context; the clauses it replaces are listed by ADR in 결정 내용 below and in the Lifecycle Traceability table.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| One amendment record for the replaced clauses | Every accepted platform decision reads true against the repository | A reader must combine each amended ADR with this record | **Chosen** |
| Successor ADRs that supersede each document | Not recorded | Churns every inbound link | Deletes six records whose other clauses stay current |
| Revert the manifests to the old clauses | Not recorded | Not recorded | The current behaviour is the reviewed and wanted state |
| Edit the accepted clauses in place | Not recorded | Not recorded | Rejected by Stage 02 rule 3 |

##### 대안 설명

- **Successor ADRs that supersede each document**: rejected; it would delete
  six records whose other clauses stay current and churn every inbound link.
- **Reverting the manifests to the old clauses**: rejected; the current
  behaviour (check-gated promotion, app token, HTTPS to OpenBao, HSTS parity)
  is the reviewed and wanted state.
- **Editing the accepted clauses in place**: rejected by Stage 02 rule 3.

##### 비교와 배제 근거

The manifests are right and only some clauses are stale, so the record changes and not
the platform. One amendment replaces those clauses and leaves the rest readable.

#### 선택과 근거

##### 결정 내용

1. **PROD-ADR-0005 Non-goal.** "Forcing automatic promotion (manual promotion is
   the default)" is replaced by: the platform imposes no promotion mode; each
   application chooses manual promotion or timed steps gated by an approved
   safety check in its own Rollout, and a failing check aborts the rollout.
2. **PROD-ADR-0006 Decision and Non-goal.** The Slack integration authenticates
   with a Slack app token, not a webhook; the credential lives in the OpenBao
   backend through the `vault-backend` ClusterSecretStore
   ([PROD-ADR-0012](./0012-openbao-secret-backend.md)). The default subscription
   sends health degradation, sync failure and deployment completion to the
   shared channel; a per-app subscription may add another channel. Rollouts
   completion and abort events are delivered by the Argo Rollouts
   controller's own notification engine, not by ArgoCD Notifications, which
   evaluates Applications only. That engine uses the same app token from the
   OpenBao `platform/notifications` entry through its own ExternalSecret in
   `argo-rollouts`, the `on-rollout-completed` and
   `on-rollout-aborted` triggers and their templates, which the Rollouts chart
   values define after the upstream `manifests/notifications` catalog because
   the controller ships none, and a default subscription to the shared
   channel. `argocd-notifications-cm` holds no `rollout-*` templates or
   triggers.
3. **PROD-ADR-0007 Decision.** The 2026-11-03 wording of the Decision (Traefik in
   active scope, replaced decisions kept out of active input, no
   deleted or archived document as design input) is accepted as the current
   text. "ESO/Vault integration" and the Non-goal's "Vault runtime state"
   read "ESO/OpenBao integration" and "OpenBao runtime state", and "the
   active PRD/ARD/Spec chain" reads "the active Requirement, Architecture
   Description and Spec chain".
4. **PROD-ADR-0008 preferred control.** The clause recording commit-SHA pinning as
   the preferred future control is replaced by
   [PROD-ADR-0010](./0010-mutable-target-revision-retention.md), which retains the
   mutable `main` revision. PROD-ADR-0008's non-adoption of source integrity
   stands; the identity gap stays recorded and open.
5. **PROD-ADR-0012 Decision and Non-goal.** ESO authenticates to OpenBao over HTTPS
   (`https://openbao.hy.home.arpa`, `openbao-ca`), so the HTTP local-only
   transport and the Non-goal deferring TLS no longer apply. The ServiceAccount
   token requests the `vault` and API-server audiences, not `vault` alone.
6. **PROD-ADR-0018 provider clause.** "Enable only the `kubernetesIngressNGINX`
   provider" is replaced by: `kubernetesIngressNGINX` is the only provider
   that discovers routes; a static `file` provider may hold middleware
   definitions only, currently the one `hsts` middleware applied to
   `websecure`. The plain `kubernetesIngress` and `kubernetesCRD` providers
   stay disabled.

##### 권한과 효력

The operator, as request owner, approved these replacements on 2026-11-05.
Compliance is confirmed by the strict document checks and by comparing each
clause with the source named in 맥락과 제약.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0005](./0005-argo-rollouts-progressive-delivery.md) | Replaces only the promotion-default Non-goal | N/A — no Spec package; documentation amendment |
| [PROD-ADR-0006](./0006-argo-notifications-slack.md) | Replaces the webhook, Vault and default-subscription clauses and assigns Rollouts delivery to the Rollouts notification engine | N/A — no active Spec package |
| [PROD-ADR-0007](./0007-current-local-gitops-platform-contract.md) | Accepts the 2026-11-03 Decision wording and replaces the Vault and PRD/ARD names in its Decision and Non-goals | N/A — no Spec package; documentation amendment |
| [PROD-ADR-0008](./0008-argo-cd-source-integrity-non-adoption.md) | Replaces only the preferred-control clause, by PROD-ADR-0010 | N/A — no Spec package; documentation amendment |
| [PROD-ADR-0012](./0012-openbao-secret-backend.md) | Replaces the HTTP transport, TLS Non-goal and audience clauses | N/A — no Spec package; documentation amendment |
| [PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md) | Replaces only the single-provider clause | N/A — no Spec package; documentation amendment |

#### 결정의 결과

##### 영향

- **Positive**: every accepted platform decision now reads true against the
  repository, and the dated clarifications in the amended ADRs point to one
  approving record.
- **Negative**: a reader must combine each amended ADR with this record.
- **Operational**: live Slack receipt, OpenBao authentication and Traefik
  responses remain operator observations; this record proves none of them.
  The OpenBao entry must hold `slack_token` before the Rollouts ExternalSecret
  can become ready.

##### 후속 조치

**Explicit Non-goals**

- Changing any manifest, chart value or validator.
- Custom Rollouts notification templates beyond the two catalog trigger and template pairs, or per-Rollout routing.
- Adopting commit-SHA pinning or Argo CD source integrity.
- Replacing any of the amended ADRs as a whole.

## 관계와 출처

### 관련 문서

The amendment applies only to the clauses named in 결정 내용, which the amended ADRs now state themselves.

- **Requirement**: [REQ-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md)
  IF-0002; [REQ-0002](../../01.requirements/0002-argo-notifications-slack.md)
  FR-0002, FR-0003, NFR-0001 and IF-0001;
  [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md)
  FR-0003, FR-0010, FR-0013 and NFR-0002.
- **Architecture**: [PROD-AD-0001](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md),
  [PROD-AD-0002](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md),
  [PROD-AD-0003](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md).
- **Specification**: N/A — no active Spec package; the implementation already exists.
