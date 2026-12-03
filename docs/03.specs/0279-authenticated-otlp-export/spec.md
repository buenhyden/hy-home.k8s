---
title: "Authenticated OTLP Export"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0279"
---

# Authenticated OTLP Export Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for moving k8s traces and logs from the
anonymous HOME paths to the authenticated HOME OTLP receiver, while metrics stay
on Prometheus remote write. The platform owner, reviewers and the
hy-home.docker operator use it before the merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the work order, and
the [Task](01.tasks/tsk-0001-authenticated-otlp-export.md) owns the
execution record and evidence. ADR-0069 owns the decision.

## 내용 계약

### 입력과 전제

On 2026-12-03 hy-home.docker replied (`_workspace/hy-home-k8s-reply-20261203c.md`)
with the receiver contract: `http://192.168.0.13:4322`, OTLP/HTTP only, paths
`/v1/traces` and `/v1/logs`, no TLS, `Authorization: Bearer <token>` with 401
on a missing token, no metrics. The token is in OpenBao KV v2
`secret/platform/k8s-otlp`, property `token`, written by the operator. The
receiver maps the resource attributes `k8s.namespace.name`, `k8s.pod.name`,
`k8s.container.name`, `k8s.node.name`, `service.name` and
`deployment.environment` to Loki labels, maps
`service.name=kubernetes-events` to `job="kubernetes-events"`, and forces
`cluster="hy-k8s"`. The operator asked this repository to process the reply.
The merge waits for the HOME prerequisites in the Task's Remaining Conditions.

### 본문과 규칙

#### Overview

##### Goal

- Sidecar traces reach the in-cluster Alloy, and Alloy exports traces and logs
  with a bearer token to `alloy-external:4322`.
- Logs carry the resource attributes HOME maps to its labels.
- No k8s client sends to `192.168.0.13:4317/4318` or Loki `3100`.
- Metrics keep remote write with Basic Auth and `cluster="k3d-hyhome"`.

###### Owning Requirements

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) owns the external interfaces, and
[REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) owns telemetry visibility.

##### Consumers

The consumers are the HOME receiver, the Istio mesh, runbook 0009 operators and
the observability owner.

#### Scope

##### In Scope

- `gitops/platform/monitoring/` (Alloy configuration and Deployment, the
  `alloy-k8s-otlp` Service, the `k8s-otlp-token` ExternalSecret and the
  kustomization).
- `gitops/platform/external-services/` (`alloy-external` 4322 only;
  `loki-external` removed).
- The istiod tracing provider in `gitops/apps/root/platform-istiod-app.yaml`.
- The `apps` and `monitoring` egress NetworkPolicies.
- `infrastructure/vault/policies/eso-read.hcl` and
  `scripts/validate-vault-eso-contracts.py` (read access to
  `secret/{data,metadata}/platform/k8s-otlp`).
- `scripts/validate-infrastructure-contracts.sh`,
  `infrastructure/verify/verify-external-services.sh`,
  `infrastructure/bootstrap-local.sh` and their tests, and the
  external-service skill reference.
- ADR-0069, AD-0007, policies 0005 and 0007, runbooks 0001, 0003 and 0009, and
  this package.

##### Out of Scope

These are out of scope:

- the HOME receiver, OpenBao value and LAN guard (hy-home.docker and the
  operator), any live cluster or OpenBao action, the metric pipeline, TLS on
  4322, `.env.example` (operator decision pending), the accepted ADR-0045 and
  ADR-0046 text, and any criterion acceptance.

#### Behavior Contract

##### Inputs and Outputs

- **Traces**: the mesh-wide provider `otel-tracing` names
  `alloy-k8s-otlp.monitoring.svc.cluster.local:4317`; Alloy receives OTLP gRPC
  on `0.0.0.0:4317`, batches and exports over OTLP/HTTP.
- **Logs**: pod logs carry `k8s.namespace.name`, `k8s.pod.name`,
  `k8s.container.name`, `k8s.node.name`, `service.name` (the
  `app.kubernetes.io/name` label, else the container name) and
  `deployment.environment="dev"` as resource attributes; events carry
  `service.name="kubernetes-events"` and `deployment.environment="dev"`. No
  record attribute and no `cluster` is sent.
- **Export**: `http://alloy-external.platform.svc.cluster.local:4322` with a
  bearer token read as a secret from `/etc/k8s-otlp/token`, the Secret
  `monitoring/k8s-otlp-token` that ESO builds from `platform/k8s-otlp`
  (`token`). The stored value carries no trailing newline.
- **Egress**: `apps` reaches the monitoring Alloy pod on 4317 and no host
  address; `monitoring` reaches `192.168.0.13` on 4322 and 443, not 3100.

##### Failure Behavior

A wrong token stops traces and logs with 401 at HOME while metrics continue. A
missing `k8s-otlp-token` Secret is wider: the Secret volume is required, so a
restarted Alloy pod cannot start and metric remote write stops as well.
Runbook 0009 Procedure 4 recovers either case. A rollback is a revert of the
change, which restores the anonymous paths while HOME still serves them.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Trace path: istiod names `alloy-k8s-otlp.monitoring:4317`, Alloy receives OTLP gRPC there and exports to `alloy-external:4322`; live, a Tempo search `{ resource.service.name = "adminer.apps" }` returns a trace sent after the switch. |
| AC-0002 | Log path: pod logs and events leave as OTLP with the resource attributes above and no `cluster`; live, Loki `{cluster="hy-k8s"}` returns streams with `pod` and `container` labels and events by `job="kubernetes-events"`. |
| AC-0003 | Egress and authentication: the token comes only from the ESO Secret, the exporter sends `Authorization: Bearer`, ESO may read `platform/k8s-otlp`, and the egress policies allow only the new paths; live, a pod request to 4322 without a token gets 401 after the LAN guard. |
| AC-0004 | Retirement: no k8s manifest, script or current document names `loki-external`, `alloy-external` 4317/4318 or Loki push on 3100 as a current path, and the contract checks refuse their return. |
| AC-0005 | Metrics unchanged: the remote write endpoint, Basic Auth, CA and `cluster="k3d-hyhome"` are byte-identical in the Alloy configuration. |
| AC-0006 | Documents: ADR-0069 (proposed, supersedes ADR-0045), AD-0007, policies 0005 and 0007 and runbooks 0001, 0003 and 0009 describe the new path, and runbook 0009 queries logs with `cluster="hy-k8s"`. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-ALLOY | Configuration parses, components evaluate, log attributes and header are as specified | Extracted `config.alloy` | Local container, offline | Every Alloy change | Task Results |
| CHK-CONTRACT | Infrastructure, external-service, Vault/ESO, GitOps and policy contracts | Working tree | Repository static | Every manifest change | Task Results |
| CHK-LIVE | Receipt at HOME | Cluster after merge and HOME prerequisites | Operator live | Once after the switch | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

hy-home.docker's reply of 2026-12-03 is the receiver contract; ADR-0069 is the
decision.

###### Historical and Navigation

ADR-0045 is the predecessor until the operator accepts ADR-0069.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 and ADR-0069 are temporary architecture content that a Spec may not link | Offline check and operator live observation |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — AD-0007 and ADR-0069 are temporary architecture content that a Spec may not link | Offline check and operator live observation |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | N/A — AD-0007 and ADR-0069 are temporary architecture content that a Spec may not link | Contract checks and operator live observation |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0004 | N/A — AD-0007 and ADR-0069 are temporary architecture content that a Spec may not link | Contract checks and regressions |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0005 | N/A — AD-0007 and ADR-0069 are temporary architecture content that a Spec may not link | Diff review |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0006 | N/A — AD-0007 and ADR-0069 are temporary architecture content that a Spec may not link | Document checks |

## 적용과 확인

### 적용 방법

The operator merges after the HOME prerequisites, lets Argo CD reconcile, and
runs the live checks of the Task.

### 확인 기준

The agent's checks are repository-static or local-container evidence; receipt
at HOME is the operator's live observation.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |

### 외부 근거

The receiver contract is hy-home.docker's reply of 2026-12-03, a
cross-repository source. Alloy component behavior follows the Grafana Alloy
v1.18 documentation.
