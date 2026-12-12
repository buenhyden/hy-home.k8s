---
title: "Component Version Clause Amendment"
version: "1.0.0"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-03"
artifact_id: "ADR-0047"
---

# ADR-0047: Component Version Clause Amendment

## 문서 개요

### 목적과 독자

This record states one durable decision: the component versions written in
ADR-0005 and ADR-0019 no longer decide which version runs. Readers of those two
decisions use it.

### 책임과 적용 범위

This ADR owns only the version clauses named in Chosen Option. ADR-0005 and
ADR-0019 keep every other clause.

## 내용 계약

### 입력과 전제

A change of 2026-12-03 moved cert-manager from 1.17.2 to 1.21.3 and Kiali from 2.10.0 to
2.35.0. On 2026-12-03 the user approved writing this amendment. Stage 02 rule 3
forbids rewriting an accepted decision in place.

### 본문과 규칙

#### Context

##### Problem and Drivers

ADR-0005 says that cert-manager v1.17.x is installed. ADR-0019 names Kiali chart
`2.10.0` as current. Both versions are gone, and upstream no longer supports
cert-manager 1.17.

##### Decision Scope

The scope is those two version clauses. Excluded are every other clause and any
manifest change.

#### Options

##### Considered Options

- Say that the executable source owns the version.
- Replace the old numbers with the new ones.
- Leave the clauses as history.

##### Trade-offs

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| The executable source owns the version | The decisions stay true after the next upgrade | A reader opens the Application for the number | Chosen |
| Write the new numbers | The number is in the decision | Out of date again at the next upgrade | Not selected |
| Leave as history | No new record | An accepted decision keeps naming an unsupported version | Not selected |

#### Decision

##### Chosen Option

1. **ADR-0005:** "cert-manager v1.17.x is installed" reads "cert-manager is
   installed at the version that
   `gitops/apps/root/platform-cert-manager-app.yaml` pins".
2. **ADR-0019:** "(currently `2.10.0`)" no longer applies. The Application owns
   the chart version, as that decision already says.

Everything else in both decisions stays accepted.

##### Authority and Effect

The operator accepted this record on 2026-12-03 in this session.
Compliance is confirmed by comparing each clause with the two Applications.

###### Sources

[REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md) and [REQ-0004-NFR-0004](../../01.requirements/0004-current-local-gitops-platform.md).

###### Supersession

This record supersedes no decision as a whole. It replaces the named clauses of
[ADR-0005](./0005-cert-manager-mkcert-ca-issuer.md) and
[ADR-0019](./0019-kiali-operator-installation.md).

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [ADR-0005](./0005-cert-manager-mkcert-ca-issuer.md) | Replaces only the cert-manager version clause | N/A — documentation amendment |
| [ADR-0019](./0019-kiali-operator-installation.md) | Replaces only the Kiali version clause | N/A — documentation amendment |

#### Consequences

##### Impacts

- **Positive**: an upgrade no longer makes these decisions wrong.
- **Negative**: a reader combines each amended ADR with this record.

##### Follow-up

None. Recovery is a revert of this record.

## 적용과 확인

### 적용 방법

Read ADR-0005 and ADR-0019 together with this record.

### 확인 기준

The strict document checks and a comparison with the two Applications; no
cluster state is claimed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0006](../01.descriptions/0006-current-local-gitops-platform.md) |

### 외부 근거

No external source is adopted.
