---
title: "cert-manager with mkcert CA as ClusterIssuer"
version: "2.0.6"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0002"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0002: cert-manager with mkcert CA as ClusterIssuer

**Current owner:** [POL-0002](../../05.operations/02.policies/0002-service-mesh-cert-manager-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR records the decision to introduce cert-manager as the platform's TLS certificate management component and to register the mkcert-generated rootCA as a cert-manager `ClusterIssuer` (CA type).

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

Platform growth (Headlamp, Istio/Kiali, Argo Rollouts Dashboard) increases the number of ingresses that need TLS.
Previously `bootstrap-local.sh` injected mkcert certificates into K8s Secrets by hand, and that burden grows with every new service.
The mkcert rootCA is already in the local trust store, so if cert-manager issues certificates from the same rootCA, every new service's TLS is trusted without extra browser setup.

##### 결정 범위

This record does not state a separate scope for its drivers; the decision applies to the component named in the title, and its consumers are named under 결정 내용 and 영향.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| cert-manager with the mkcert CA | Every new service is trusted without extra browser setup; issuance is declarative through GitOps | Bootstrap injects the rootCA Secret; ArgoCD TLS stays mixed for a time; the CRDs need an AppProject entry | **Chosen** |
| Keep manual mkcert injection | Simple bootstrap; no cert-manager needed | Manual work grows linearly with services; GitOps declarativeness suffers | The burden grows with every new service |
| Vault PKI integration | Enterprise-grade PKI management | Extra Vault PKI setup | Excessive complexity for a local development environment |
| Self-signed Issuer | No rootCA injection needed | The local trust store must be re-registered | Browsers do not trust it |

##### 대안 설명

The self-signed option means an Issuer whose certificate cert-manager generates
itself. The chosen option and the manual one use the same mkcert rootCA; they
differ in who issues the service certificates.

##### 비교와 배제 근거

The mkcert rootCA is already in the local trust store. cert-manager reuses that trust
without manual work per service, a self-signed issuer does not, and Vault PKI is too
complex for a local environment.

#### 선택과 근거

##### 결정 내용

- cert-manager v1.17.x is installed through GitOps as a platform component.
- The mkcert rootCA (`secrets/certs/rootCA.pem`) is injected at bootstrap as a K8s Secret in the `cert-manager` namespace.
- A cert-manager `ClusterIssuer` of CA type is created and references that Secret.
- **New services** (Headlamp, Kiali, Argo Rollouts Dashboard) get TLS certificates through a cert-manager `Certificate` CR.
- **The existing ArgoCD** keeps the manual `argocd-local-tls` injection (to preserve behavior; it can move in a later Phase).
- ACME/Let's Encrypt is not used (unsuitable for the local hy-k8s.home.arpa domain).

**Current-state clarification (2026-12-22).** [PROD-ADR-0024](./0024-component-version-clause-amendment.md)
replaces the version named above; `gitops/apps/root/platform-cert-manager-app.yaml`
pins it.

##### 권한과 효력

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under 결정 내용.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [Architecture owner](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | N/A — no whole-document supersession; scoped current-state clarifications above remain preserved | N/A — no affected Spec |

#### 결정의 결과

##### 영향

- **Positive**:
  - TLS issuance for new services is automated declaratively through GitOps.
  - Trust in the mkcert rootCA extends to every certificate cert-manager issues.
  - Headlamp, Kiali, and Rollouts are reachable over HTTPS without extra browser setup.
- **Trade-offs**:
  - Bootstrap gains a step that injects the rootCA Secret.
  - ArgoCD TLS temporarily stays mixed between cert-manager and manual injection.
  - The cert-manager CRDs must be added to the AppProject clusterResourceWhitelist.

##### 후속 조치

**Explicit Non-goals**

- ACME/Let's Encrypt integration
- Moving ArgoCD's existing TLS to cert-manager right away (a later Phase)
- Operating multiple ClusterIssuers
- Wiring Vault PKI in as a cert-manager issuer

## 관계와 출처

### 관련 문서

**Current-state clarification (2026-09-14).** The "`Certificate` CR" wording in
결정 내용 no longer describes the implementation: no `kind: Certificate` manifest
exists under `gitops/` or `infrastructure/`. Headlamp, Kiali, Argo Rollouts and
adminer obtain TLS through the cert-manager ingress-shim annotation
`cert-manager.io/cluster-issuer: mkcert-ca-issuer` on each Ingress, which keeps
the mkcert `ClusterIssuer` boundary this decision chose.

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0001, REQ-0004-NFR-0001
- **ARD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)
- **Related ADR**: [`./0003-istio-install-and-ingress-coexist.md`](./0003-istio-install-and-ingress-coexist.md)
