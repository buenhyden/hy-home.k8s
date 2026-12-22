---
title: "Argo Notifications Slack Architecture Description"
version: "4.0.1"
type: "product/architecture-description"
status: "active"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-AD-0002"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# Argo Notifications Slack Architecture Description

## 문서 개요

### 목적과 독자

This architecture description lets architects, GitOps implementers, and reviewers inspect the structural boundary for Argo Notifications Slack. The actual components and flow are under [Structure](#structure) and [Runtime Behavior](#runtime-behavior).

### 책임과 적용 범위

platform maintains the current architecture description. The owned and excluded system boundary is stated in [System Boundary](#system-boundary); constraints remain in [Constraints](#constraints).

## 내용 계약

### 입력과 전제

Inputs and assumptions remain in the cited upstream requirements, boundaries, and payload sections.

### 본문과 규칙

#### 설계 대상과 제품 경계

<a id="system-boundary"></a>

**System Boundary**

- **Owns**:
  - The `notifications.enabled: true` contract in the ArgoCD Helm values
  - The `argocd-notifications-cm` template/trigger/subscription contract
  - The `argocd-notifications-secret` ExternalSecret and OpenBao path contract
  - The security boundary and operational validation path of Slack notifications
- **Does Not Own**:
  - Creating the Slack workspace or channels
  - PagerDuty, Email, Alertmanager integration
  - The Rollouts chart's own notification settings
- **Non-goals**:
  - Automatic per-app notification channel routing (one shared channel is the default)
  - Plaintext credential bootstrap
  - Integrating an external incident management platform

**Purpose and Readers**

This document defines the reference architecture and quality attributes of Slack notifications based on ArgoCD Notifications.
The ArgoCD values, Notifications ConfigMap, and ExternalSecret already exist in the repository, so this AD is a backfill that turns the repo-backed execution contract into traceable architecture input.

<a id="current-architecture-summary"></a>

**Current architecture summary**

The Helm values enable the built-in ArgoCD Notifications controller in the `argocd` namespace. The ExternalSecret declares the OpenBao and ESO sync path into `argocd-notifications-secret`.
The GitOps ConfigMap owns the notification templates, triggers, `service.slack` (token `$slack-token`), `defaultTriggers`, and the `subscriptions` block. The subscription declares delivery of on-health-degraded, on-sync-failed and on-deployed for all apps to `slack:hy-home-alerts`. The current application manifests declare no additional channel through the optional opt-in annotation. The design's delivery verification is covered under [Normal Flow](#normal-flow).

**Context**

- **Consumes**:
  - The External Secrets Operator and OpenBao (KV v2 `secret`, key `platform/notifications`, property `slack_token`) through the `vault-backend` Vault-API ClusterSecretStore ([PROD-ADR-0012](../02.decisions/0012-openbao-secret-backend.md))
  - ArgoCD application status events
  - Rollouts events, sent by the Argo Rollouts controller's own notification engine with the `on-rollout-completed` and `on-rollout-aborted` triggers and templates defined in the Rollouts chart values, the same OpenBao credential through `argo-rollouts-notification-secret`, and the shared channel ([PROD-ADR-0020](../02.decisions/0020-platform-decision-current-state-amendment.md) clause 2)
  - Slack workspace token/channel permission

<a id="constraints"></a>

**Constraints**

**Agent architecture requirements**

- **Model/Provider Strategy**: Agents may update templates and docs, but must not invent or expose Slack credentials.
- **Tooling Boundary**: Agents must not run OpenBao writes or Slack bootstrap commands unless explicitly approved by a human.
- **Memory & Context Strategy**: Security-sensitive findings are summarized without credential material.
- **Guardrail Boundary**: Rollouts chart notifications and ArgoCD Notifications must remain distinct in docs and specs.
- **Latency / Cost Budget**: Not applicable.

#### 컴포넌트 및 데이터 흐름

<a id="structure"></a>

**Building Blocks**

- ArgoCD Helm values are stored in `infrastructure/argocd/values-local.yaml`.
- Notification templates and triggers are stored in `gitops/platform/argocd/argocd-notifications-cm.yaml`.
- Slack token material is represented by `gitops/platform/argocd/argocd-notifications-secret.yaml`.
- The ConfigMap and ExternalSecret are included through `gitops/platform/argocd/kustomization.yaml`.
The current sources are the [Notifications ConfigMap](../../../gitops/platform/argocd/argocd-notifications-cm.yaml) and
the [ExternalSecret reference](../../../gitops/platform/argocd/argocd-notifications-secret.yaml).
ArgoCD Notifications evaluates Applications only, so Rollouts events are configured in the Rollouts chart's `notifications` values and the [Rollouts notification ExternalSecret](../../../gitops/platform/eso/rollouts-notification-secret.yaml), not in this ConfigMap.

**Interfaces**

- **Key Entities / Flows**:
  - OpenBao KV v2 `secret/platform/notifications`, property `slack_token`.
  - ExternalSecret `argocd-notifications-secret`.
  - Kubernetes Secret key `slack-token`.
  - ConfigMap entries `service.slack`, `template.*`, `trigger.*`, `defaultTriggers` and `subscriptions`.
  - Optional Application annotation `notifications.argoproj.io/subscribe.<trigger>.slack` for an additional channel.
- **Storage Strategy**:
  - Credential source of truth is OpenBao.
  - Git stores only non-secret templates, triggers, ExternalSecret references, and Helm values.
- **Data Boundaries**:
  - Slack token values must never appear in docs, manifests, logs, commit messages, or PR descriptions.
  - Human-approved external bootstrap is required before live notification validation.

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| OpenBao `secret/platform/notifications` property `slack_token` | OpenBao KV v2 | External Secrets Operator through `vault-backend` | [PROD-ADR-0012](../02.decisions/0012-openbao-secret-backend.md) | An unavailable path, denied authentication or TLS failure prevents credential refresh; the operator checks store and ExternalSecret conditions and restores the approved path without a plaintext fallback. |
| ExternalSecret `argocd-notifications-secret` | External Secrets Operator | ArgoCD Notifications controller through Secret key `slack-token` | [ExternalSecret reference](../../../gitops/platform/argocd/argocd-notifications-secret.yaml) | A missing target key or failed refresh leaves credential readiness unproven; restore ESO synchronization and inspect readiness and key names without exposing the value. |
| ConfigMap `argocd-notifications-cm` entries | GitOps declaration | ArgoCD Notifications controller | [Notifications ConfigMap](../../../gitops/platform/argocd/argocd-notifications-cm.yaml) | Invalid templates or triggers prevent the affected event from being delivered; correct the Git declaration and inspect controller errors before claiming delivery. |
| Application annotation `notifications.argoproj.io/subscribe.<trigger>.slack` | Application owner | ArgoCD Notifications controller | [Notifications ConfigMap](../../../gitops/platform/argocd/argocd-notifications-cm.yaml) | An invalid trigger, channel or channel permission leaves optional delivery unverified; correct that subscription and verify receipt separately from the declared shared default. |
| Rollouts events `on-rollout-completed` and `on-rollout-aborted` | Argo Rollouts controller notification engine | Shared Slack channel | [Rollouts notification values](../../../gitops/apps/root/platform-rollouts-app.yaml), [PROD-ADR-0020](../02.decisions/0020-platform-decision-current-state-amendment.md) | Missing trigger/template, credential or Slack permission prevents confirmed receipt; inspect the Rollouts engine and its ExternalSecret, not only ArgoCD Notifications. Delivery failure never grants permission to bypass rollout safety. |

#### 배포·운영 토폴로지

<a id="runtime-behavior"></a>

<a id="normal-flow"></a>

**Normal Flow**

- **Declared Runtime / Platform**:
  - The ArgoCD release in `argocd` owns the Notifications controller deployment.
  - ExternalSecret sync depends on ESO and OpenBao availability.
- **Deployment Model**:
  - `notifications.enabled: true` is set in ArgoCD Helm values.
  - `argocd-notifications-cm` and `argocd-notifications-secret` are GitOps-managed through `platform-argocd-config`.
  - The ConfigMap declares the `subscriptions` block (shared channel `slack:hy-home-alerts` for health-degraded, sync-failed and deployed). Actual delivery requires separate approved runtime evidence; the static declaration is not that evidence.
  - The Rollouts chart separately declares completion and abort templates, triggers and subscriptions to that shared channel. This is the mechanism for REQ-0002-FR-0003 and acceptance criterion 05; observing a completion message does not establish abort delivery.
- **Verification Scope**:
  - Static contract checks cover notification and secret wiring.
  - Controller and ExternalSecret readiness and Slack delivery remain unobserved in this description. The [operations runbook](../../05.operations/03.runbooks/0004-rollouts-notifications-headlamp-runbook.md) owns runtime verification of these states and the controller send or error logs.

**Failure and Recovery**

The interface table states the failure handling of this design, not an observed
recovery result. The
[notification runbook](../../05.operations/03.runbooks/0004-rollouts-notifications-headlamp-runbook.md)
owns the operator checks of OpenBao/ESO readiness, the responsible controller
and actual Slack receipt. Preserve the failing event and redacted error result;
configuration repair alone does not close the delivery acceptance condition.

**Scenarios**

| Quality attribute | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| Performance | The Notifications controller processes app events | ArgoCD release in `argocd` | Controller state stays observable | In-cluster Alloy scrapes the controller metrics port (9001) |
| Security | The Slack token is synced | OpenBao, ESO, `argocd-notifications-secret` | The token travels only along that path | No token value in docs, manifests, logs or commits |
| Reliability | The ConfigMap or ExternalSecret is lost | Cluster rebuild from GitOps | Both are recovered from desired state | The ExternalSecret reaches Ready after sync |
| Scalability | A new app is added | Shared-channel `subscriptions` | Common failure signals reach the shared channel with no per-app change | The `subscriptions` block covers all apps; annotations add optional channels |
| Observability | Slack delivery succeeds or fails | Controller logs and metrics | Operators see delivery and error state | Controller log shows send or error per event |
| Operability | A Slack notification fails | Operator troubleshooting | Check OpenBao secret, then ExternalSecret, then controller log | The runbook lists the three checks in that order |

**Trade-offs**

The shared-channel `subscriptions` block sends the common failure signals of every app with no per-app change, and app annotations only add optional channels. The Slack token travels only along the OpenBao, ESO and `argocd-notifications-secret` path, so delivery depends on that path, and the runbook checks it in that order.

#### 지속 운영 문서 승격 계획

**Decisions**

- **ADR**: [`../02.decisions/0006-argo-notifications-slack.md`](../02.decisions/0006-argo-notifications-slack.md)
- **ADR**: [`../02.decisions/0020-platform-decision-current-state-amendment.md`](../02.decisions/0020-platform-decision-current-state-amendment.md) — current token, backend and subscription clauses

**Requirement Mapping**

- **Requirement**: [`../../01.requirements/0002-argo-notifications-slack.md`](../../01.requirements/0002-argo-notifications-slack.md)

**Adoption Boundaries**

- **Spec**: N/A — no active Spec package

##### Lifecycle Traceability

| Upstream requirement | Quality attribute or boundary | ADR / Spec |
| --- | --- | --- |
| [REQ-0002-FR-0001](../../01.requirements/0002-argo-notifications-slack.md) | The ownership boundary of the Notifications controller inside the ArgoCD release | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |
| [REQ-0002-FR-0002](../../01.requirements/0002-argo-notifications-slack.md) | The one-way OpenBao → ESO → Kubernetes Secret credential boundary | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |
| [REQ-0002-FR-0003](../../01.requirements/0002-argo-notifications-slack.md) | ArgoCD application triggers in the Notifications ConfigMap and Rollouts completion and abort triggers in the Rollouts chart values | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md), [PROD-ADR-0020](../02.decisions/0020-platform-decision-current-state-amendment.md) |
| [REQ-0002-NFR-0001](../../01.requirements/0002-argo-notifications-slack.md) | The shared-channel default subscription boundary for common health/sync failures and deployments | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |
| [REQ-0002-IF-0001](../../01.requirements/0002-argo-notifications-slack.md) | The optional annotation-based per-app opt-in boundary (the implemented default is the shared `subscriptions` block) | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |
| [REQ-0002-IF-0002](../../01.requirements/0002-argo-notifications-slack.md) | The approval boundary that separates Slack/OpenBao bootstrap from repository changes | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |
| N/A — [Acceptance criterion 01](../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | Notifications controller Pod readiness evidence | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |
| N/A — [Acceptance criterion 02](../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | Credential sync evidence from the ExternalSecret Ready state | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |
| N/A — [Acceptance criterion 03](../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | Human-approved live receipt evidence for sync failure notifications | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |
| N/A — [Acceptance criterion 04](../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | Human-approved live receipt evidence for health degraded notifications | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |
| N/A — [Acceptance criterion 05](../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | Human-approved live receipt evidence for Rollouts abort notifications sent by the Rollouts notification engine ([REQ-0002](../../01.requirements/0002-argo-notifications-slack.md)) | [PROD-ADR-0006](../02.decisions/0006-argo-notifications-slack.md) |

## 적용과 확인

### 적용 방법

Apply the decisions and procedures in the role payload under its stated conditions.

### 확인 기준

Check the role payload acceptance or verification conditions and report observed limits.

## 관계와 출처

### 관련 문서

Follow the current upstream and downstream links in the role payload.

### 외부 근거

External evidence, when used, remains attributed and bounded in the role payload.
