---
title: "Argo Notifications with Slack"
version: "2.0.5"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0006"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0006: Argo Notifications with Slack

**Current owner:** [POL-0003](../../05.operations/02.policies/0003-rollouts-notifications-headlamp-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

Argo Notifications is enabled as an ArgoCD controller, with Slack, authenticated by an app token, as the notification destination.
ArgoCD app events (sync failure, health degradation, deployment completion) are delivered to Slack. Rollouts events (completion, abort) are delivered by the Argo Rollouts controller's own notification engine, not by ArgoCD Notifications.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

A way to deliver GitOps events (app sync failure, health degradation) and, where enabled, Rollouts events to operators automatically is needed.
The ArgoCD Helm chart v2.x bundles the Notifications controller, so it can be enabled with `notifications.enabled=true` without a separate install.

##### 결정 범위

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under 결정 내용 and 영향.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Built-in ArgoCD Notifications | No separate install; same lifecycle as ArgoCD | An `argocd-notifications-controller` Pod is added; the Slack token path is added to OpenBao by hand | **Chosen** |
| Standalone Notifications deployment | Not recorded | Needless duplication | Excessive at this scale |
| Prometheus Alertmanager to Slack | An external Prometheus already exists | Not recorded | ArgoCD is the source of GitOps events, so Notifications fits |

##### 대안 설명

The ArgoCD Helm chart bundles the Notifications controller, so the built-in
option needs only `notifications.enabled=true`. The standalone option installs
the same function separately.

##### 비교와 배제 근거

The GitOps events come from ArgoCD itself. The built-in controller reads them at their
source and needs no separate install, which neither other option offers.

#### 선택과 근거

##### 결정 내용

- `notifications.enabled: true` is added to the ArgoCD Helm values.
- Slack authenticates with an app token (`service.slack`, token `$slack-token`), not a webhook. The token is managed as OpenBao `secret/platform/notifications` → ESO ExternalSecret through the `vault-backend` ClusterSecretStore ([PROD-ADR-0012](./0012-openbao-secret-backend.md)) → the `argocd-notifications-secret` k8s Secret.
- The ConfigMap `argocd-notifications-cm` defines the application templates (app-deployed, app-health-degraded, app-sync-failed) and triggers. ArgoCD Notifications evaluates Applications only, so it holds no `rollout-*` templates or triggers.
- Default subscriptions send `on-health-degraded`, `on-sync-failed` and `on-deployed` to `slack:hy-home-alerts` ([REQ-0002-NFR-0001](../../01.requirements/0002-argo-notifications-slack.md)).
- Per-app opt-in: a per-app subscription may add another channel through the annotation `notifications.argoproj.io/subscribe.on-deployed.slack: <channel>`.
- Rollouts completion and abort events: the Rollouts controller's notification engine uses the same app token from the OpenBao `platform/notifications` entry through its own ExternalSecret in `argo-rollouts`. The `on-rollout-completed` and `on-rollout-aborted` triggers and their templates are defined in the Rollouts chart values after the upstream `manifests/notifications` catalog (the controller ships none), with a default subscription to the shared channel. The OpenBao entry must hold `slack_token` before that ExternalSecret can become ready.

##### 권한과 효력

**Decision status**

Accepted — 2026-03-30

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | N/A — first decision; no whole-document supersession | N/A — no active Spec package |

#### 결정의 결과

##### 영향

- `argocd-notifications-cm` ConfigMap: templates + triggers (managed through GitOps)
- `argocd-notifications-secret` (ESO): Slack token (OpenBao `secret/platform/notifications.slack_token`)
- The `secret/platform/notifications` path must be added to OpenBao by hand (an external bootstrap task) and must hold `slack_token`
- An `argocd-notifications-controller` Pod is added to the argocd namespace

##### 후속 조치

**Explicit Non-goals**

- Email/PagerDuty notifications (the Slack app-token integration only)
- Automatic per-app notification channel routing (a single shared channel is the default)
- Custom Rollouts notification templates beyond the two catalog trigger and template pairs
- Alertmanager integration

**Operational prerequisite**

Slack token bootstrap is performed only as a human-approved external OpenBao task. This ADR owns neither the secret value nor the execution procedure; the current operating procedure follows the [Rollouts/Notifications/Headlamp Runbook](../../05.operations/03.runbooks/0004-rollouts-notifications-headlamp-runbook.md) and the [ESO/OpenBao secret management decision](./0012-openbao-secret-backend.md).

## 관계와 출처

### 관련 문서

- **Requirement**: [REQ-0002](../../01.requirements/0002-argo-notifications-slack.md) — REQ-0002-FR-0001, REQ-0002-FR-0002, REQ-0002-FR-0003, REQ-0002-NFR-0001, REQ-0002-IF-0001, REQ-0002-IF-0002
- [ARD](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
