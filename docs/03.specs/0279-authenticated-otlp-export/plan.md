---
title: "Authenticated OTLP Export Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0279-PLAN-0001"
parent_ids: ["SPEC-0279"]
---

# Authenticated OTLP Export Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the work for [SPEC-0279](spec.md). The platform owner,
reviewers and the operator use it to follow the work unit, its checks, the
merge hold and the rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the criteria, and the [Task](01.tasks/tsk-0001-authenticated-otlp-export.md) owns
execution and evidence.

## 내용 계약

### 입력과 전제

The input is hy-home.docker's receiver contract of 2026-12-03 and the
operator's request to process it. The change is merged only after the HOME
prerequisites in the Task's Remaining Conditions.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 moves traces and logs to the authenticated receiver, retires the
anonymous consumers, keeps metrics unchanged, updates the validators test
first, and records the decision and operating documents.

##### Constraints

The change stays within REQ-0004-FR-0003 and REQ-0004-NFR-0001 and the
decision in ADR-0069.

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. No agent runs a live
cluster, OpenBao or HOME action, reads a secret value or edits hy-home.docker.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| The merge lands before HOME serves 4322 or holds the token, so traces and logs stop | Merge waits on the HOME prerequisites; metrics are unaffected | operator |
| A token with a trailing newline breaks the header | The runbook, ExternalSecret comment and Task state that the value carries no newline | operator |
| The OpenBao policy applied lacks `platform/k8s-otlp`, so ESO cannot sync the Secret and Alloy cannot start | This repository's `eso-read.hcl` carries the path; the operator confirms which policy is applied | operator |
| Log label mapping differs from HOME's expectation | Offline mapping check with the debug exporter; live Loki check after the switch | platform |
| The Istio gRPC export to a non-meshed Service fails | Live Tempo check; rollback by revert | operator |

###### Escalation

Stop if a step needs a live action, a secret value or a change in
hy-home.docker.

#### Dependencies

##### Prerequisites

HOME Alloy 4322 applied, the OpenBao value written, the ESO read policy
applied and the LAN guard applied, all by the operator.

##### Shared Resources

The `monitoring` Alloy Deployment, the istiod mesh configuration and the
`platform` external Services.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria), [AC-0005](spec.md#criteria), [AC-0006](spec.md#criteria) | Alloy pipeline, ExternalSecret, external Services, istiod provider, egress, ESO read policy, validators and tests, documents and package | HOME prerequisites for the merge only | [Task](01.tasks/tsk-0001-authenticated-otlp-export.md) | CHK-ALLOY, CHK-CONTRACT, CHK-LIVE, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Traces and logs on the authenticated receiver; anonymous consumers retired; metrics unchanged | none | platform | the Spec In Scope paths and this package | AC-0001 to AC-0006 | CHK-ALLOY, CHK-CONTRACT, CHK-LIVE, CHK-DOCS |

###### Change and Rollback

Revert the change. While HOME still serves the anonymous receiver and Loki
push, the revert restores the old paths.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-ALLOY | Configuration parses, components evaluate, log attributes and header are as specified | Extracted `config.alloy` | Local container, offline | Every Alloy change | Task Results |
| CHK-CONTRACT | Infrastructure, external-service, Vault/ESO, GitOps and policy contracts | Working tree | Repository static | Every manifest change | Task Results |
| CHK-LIVE | Receipt at HOME | Cluster after merge and HOME prerequisites | Operator live | Once after the switch | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The agent records the offline and repository checks; the operator records the
live checks after the switch.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROMO-001 | [Runbook 0009](../../05.operations/03.runbooks/0009-k8s-observability-runbook.md) | The trace and log path, the `hy-k8s` log queries and the token recovery stay in the runbook | EVD-005 and the live rows |
| PROMO-002 | [Observability policy 0005](../../05.operations/02.policies/0005-observability-platform-operations-policy.md) | OBSERV-R003 keeps the authenticated export contract | EVD-005 |

##### Consumer Updates

None beyond the In Scope documents.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the live evidence for AC-0001 to AC-0003 and the operator's
decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0279](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
