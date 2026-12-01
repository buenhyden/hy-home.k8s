---
title: "Argo Notifications with Slack"
version: "1.0.4"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-11-05"
layer: "architecture"
artifact_id: "ADR-0012"
retained_form: "adr-accepted-retained-form"
---

# ADR-0012: Argo Notifications with Slack

## Overview

Argo Notifications is enabled as an ArgoCD controller, with Slack, authenticated by an app token, as the notification destination.
ArgoCD app events (sync failure, health degradation, deployment completion) are delivered to Slack. Rollouts events (completion, abort) are delivered by the Argo Rollouts controller's own notification engine, not by ArgoCD Notifications.

## Context

A way to deliver GitOps events (app sync failure, health degradation) and, where enabled, Rollouts events to operators automatically is needed.
The ArgoCD Helm chart v2.x bundles the Notifications controller, so it can be enabled with `notifications.enabled=true` without a separate install.

## Decision

- `notifications.enabled: true` is added to the ArgoCD Helm values.
- Slack authenticates with an app token (`service.slack`, token `$slack-token`), not a webhook. The token is managed as OpenBao `secret/platform/notifications` → ESO ExternalSecret through the `vault-backend` ClusterSecretStore ([ADR-0041](./0041-openbao-secret-backend.md)) → the `argocd-notifications-secret` k8s Secret.
- The ConfigMap `argocd-notifications-cm` defines the application templates (app-deployed, app-health-degraded, app-sync-failed) and triggers. ArgoCD Notifications evaluates Applications only, so it holds no `rollout-*` templates or triggers.
- Default subscriptions send `on-health-degraded`, `on-sync-failed` and `on-deployed` to `slack:hy-home-alerts` ([REQ-0002-NFR-0001](../../01.requirements/0002-argo-notifications-slack.md)).
- Per-app opt-in: a per-app subscription may add another channel through the annotation `notifications.argoproj.io/subscribe.on-deployed.slack: <channel>`.
- Rollouts completion and abort events: the Rollouts controller's notification engine uses the same app token from the OpenBao `platform/notifications` entry through its own ExternalSecret in `argo-rollouts`. The `on-rollout-completed` and `on-rollout-aborted` triggers and their templates are defined in the Rollouts chart values after the upstream `manifests/notifications` catalog (the controller ships none), with a default subscription to the shared channel. The OpenBao entry must hold `slack_token` before that ExternalSecret can become ready.

### Decision status

Accepted — 2026-03-30

## Explicit Non-goals

- Email/PagerDuty notifications (the Slack app-token integration only)
- Automatic per-app notification channel routing (a single shared channel is the default)
- Custom Rollouts notification templates beyond the two catalog trigger and template pairs
- Alertmanager integration

## Consequences

- `argocd-notifications-cm` ConfigMap: templates + triggers (managed through GitOps)
- `argocd-notifications-secret` (ESO): Slack token (OpenBao `secret/platform/notifications.slack_token`)
- The `secret/platform/notifications` path must be added to OpenBao by hand (an external bootstrap task) and must hold `slack_token`
- An `argocd-notifications-controller` Pod is added to the argocd namespace

### Operational prerequisite

Slack token bootstrap is performed only as a human-approved external OpenBao task. This ADR owns neither the secret value nor the execution procedure; the current operating procedure follows the [Rollouts/Notifications/Headlamp Runbook](../../05.operations/03.runbooks/0004-rollouts-notifications-headlamp-runbook.md) and the [ESO/OpenBao secret management decision](./0041-openbao-secret-backend.md).

## Alternatives

| Option | Assessment |
| ------------------------------- | ------------------------------------------------------------------------------------- |
| Built-in ArgoCD Notifications | No extra component; same lifecycle as ArgoCD |
| Standalone Notifications deployment | Needless duplication; excessive at this scale |
| Prometheus Alertmanager → Slack | An external Prometheus already exists, but ArgoCD is the source of GitOps events, so Notifications fits |

## Traceability

- **Requirement**: [REQ-0002](../../01.requirements/0002-argo-notifications-slack.md) — REQ-0002-FR-0001, REQ-0002-FR-0002, REQ-0002-FR-0003, REQ-0002-NFR-0001, REQ-0002-IF-0001, REQ-0002-IF-0002
- [ARD](../01.descriptions/0005-argo-notifications-slack.md)
- **Spec**: N/A — no active Spec package

### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0005-argo-notifications-slack.md) | N/A — first decision; no whole-document supersession | N/A — no active Spec package |
