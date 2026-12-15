---
title: "Argo Notifications with Slack"
version: "2.0.1"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
artifact_id: "PROD-ADR-0006"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0006: Argo Notifications with Slack

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

Argo Notifications is enabled as an ArgoCD controller, with Slack, authenticated by an app token, as the notification destination.
ArgoCD app events (sync failure, health degradation, deployment completion) are delivered to Slack. Rollouts events (completion, abort) are delivered by the Argo Rollouts controller's own notification engine, not by ArgoCD Notifications.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

A way to deliver GitOps events (app sync failure, health degradation) and, where enabled, Rollouts events to operators automatically is needed.
The ArgoCD Helm chart v2.x bundles the Notifications controller, so it can be enabled with `notifications.enabled=true` without a separate install.

##### Decision Scope

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under Chosen Option and Impacts.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

The feasible options are the rows of the Alternative table under Trade-offs.

##### Trade-offs

| Alternative | Trade-off |
| ------------------------------- | ------------------------------------------------------------------------------------- |
| Built-in ArgoCD Notifications | No extra component; same lifecycle as ArgoCD |
| Standalone Notifications deployment | Needless duplication; excessive at this scale |
| Prometheus Alertmanager → Slack | An external Prometheus already exists, but ArgoCD is the source of GitOps events, so Notifications fits |

#### 선택과 근거

##### Chosen Option

- `notifications.enabled: true` is added to the ArgoCD Helm values.
- Slack authenticates with an app token (`service.slack`, token `$slack-token`), not a webhook. The token is managed as OpenBao `secret/platform/notifications` → ESO ExternalSecret through the `vault-backend` ClusterSecretStore ([PROD-ADR-0012](./0012-openbao-secret-backend.md)) → the `argocd-notifications-secret` k8s Secret.
- The ConfigMap `argocd-notifications-cm` defines the application templates (app-deployed, app-health-degraded, app-sync-failed) and triggers. ArgoCD Notifications evaluates Applications only, so it holds no `rollout-*` templates or triggers.
- Default subscriptions send `on-health-degraded`, `on-sync-failed` and `on-deployed` to `slack:hy-home-alerts` ([REQ-0002-NFR-0001](../../01.requirements/0002-argo-notifications-slack.md)).
- Per-app opt-in: a per-app subscription may add another channel through the annotation `notifications.argoproj.io/subscribe.on-deployed.slack: <channel>`.
- Rollouts completion and abort events: the Rollouts controller's notification engine uses the same app token from the OpenBao `platform/notifications` entry through its own ExternalSecret in `argo-rollouts`. The `on-rollout-completed` and `on-rollout-aborted` triggers and their templates are defined in the Rollouts chart values after the upstream `manifests/notifications` catalog (the controller ships none), with a default subscription to the shared channel. The OpenBao entry must hold `slack_token` before that ExternalSecret can become ready.

##### Authority and Effect

**Decision status**

Accepted — 2026-03-30

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../01.descriptions/0002-argo-notifications-slack.md) | N/A — first decision; no whole-document supersession | N/A — no active Spec package |

#### 운영 영향 및 이관 대상

##### Impacts

- `argocd-notifications-cm` ConfigMap: templates + triggers (managed through GitOps)
- `argocd-notifications-secret` (ESO): Slack token (OpenBao `secret/platform/notifications.slack_token`)
- The `secret/platform/notifications` path must be added to OpenBao by hand (an external bootstrap task) and must hold `slack_token`
- An `argocd-notifications-controller` Pod is added to the argocd namespace

##### Follow-up

**Explicit Non-goals**

- Email/PagerDuty notifications (the Slack app-token integration only)
- Automatic per-app notification channel routing (a single shared channel is the default)
- Custom Rollouts notification templates beyond the two catalog trigger and template pairs
- Alertmanager integration

**Operational prerequisite**

Slack token bootstrap is performed only as a human-approved external OpenBao task. This ADR owns neither the secret value nor the execution procedure; the current operating procedure follows the [Rollouts/Notifications/Headlamp Runbook](../../05.operations/03.runbooks/0004-rollouts-notifications-headlamp-runbook.md) and the [ESO/OpenBao secret management decision](./0012-openbao-secret-backend.md).

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

- **Requirement**: [REQ-0002](../../01.requirements/0002-argo-notifications-slack.md) — REQ-0002-FR-0001, REQ-0002-FR-0002, REQ-0002-FR-0003, REQ-0002-NFR-0001, REQ-0002-IF-0001, REQ-0002-IF-0002
- [ARD](../01.descriptions/0002-argo-notifications-slack.md)
- **Spec**: N/A — no active Spec package

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
