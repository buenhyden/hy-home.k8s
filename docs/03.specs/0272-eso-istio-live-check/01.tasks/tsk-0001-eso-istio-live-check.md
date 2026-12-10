---
title: "ESO and Istio Live Check Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0272-TSK-0001"
parent_ids: ["SPEC-0272-PLAN-0001"]
---

# Task: ESO and Istio Live Check

## 문서 개요

### 목적과 독자

This Task records the live runbook 0003 observations for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and the runbook
owner read it.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator asked the agent to run and handle the live ESO
and Istio checks of runbook 0003. The cluster is `k3d-hyhome` (four nodes
Ready, k3s v1.35.0); the desired state is `main@87d52aaf`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the two
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope; read-only `kubectl get`.
- **Forbidden Paths**: any cluster change; secret values; other
  repositories.
- **Approval Required**: none beyond the current request for read-only
  observation and ordinary Git delivery.
- **Static Validation**: profiles, links, lifecycle, Markdown lint and
  staged QA.
- **Live Validation**: the read-only readings in EVD-002.
- **Secret / Vault Handling**: only object names, states and versions are
  read; no Secret data.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

Observed on 2026-12-02 around 08:51Z with read-only `kubectl get`:

| Runbook check | Observed | Result |
| --- | --- | --- |
| ESO 1: no `v1alpha1` in core CRD `storedVersions` | ExternalSecret, SecretStore, ClusterSecretStore and ClusterExternalSecret serve, store and hold only `v1`; the generator and PushSecret CRDs hold `v1alpha1` because it is their only served version | PASS |
| ESO 2: objects still stored as `v1beta1` | None: no core CRD holds `v1beta1` | PASS |
| ESO 3: callers of `v1beta1` outside the repository | The cluster no longer serves `v1beta1`; clients outside the cluster cannot be seen from here | UNKNOWN for outside clients |
| ESO 4: backup before the upgrade | Not run: 0.17.0 already runs, and the output may contain secret values | NOT_RUN |
| ESO controller | `external-secrets`, `-cert-controller` and `-webhook` run image `v0.17.0`, 1 of 1 each | PASS |
| ESO after sync: ExternalSecrets and store Ready | 7 ExternalSecrets Ready (`SecretSynced`); ClusterSecretStore `vault-backend` Ready | PASS |
| Istio 3: CRDs | 15 `istio.io` CRDs (10 or more required) | PASS |
| Istio 3: `istiod` | Image `pilot:1.31.4`, 1 of 1 ready | PASS |
| Istio CNI | `istio-cni-node` `install-cni:1.31.4`, 4 of 4 ready | PASS |
| Kiali | `kiali` and its operator `v2.10.0`, 1 of 1 each | PASS |
| Argo CD | `platform-external-secrets-operator` (0.17.0), `platform-eso-config`, `platform-istio-base`, `platform-istio-cni` and `platform-istiod` (1.31.4) Synced and Healthy | PASS |
| mTLS policy | PeerAuthentication `apps/default` STRICT; the adminer pod runs `istio-proxy` as a native sidecar with `istio-validation`; namespace injection enabled | Policy and sidecar present; no handshake test |

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The backup step was not run, because the upgrade is already applied and
  its output may contain secret values.
- No handshake test was made; mTLS is recorded as policy and sidecar
  presence only.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | Live readings (EVD-002) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation asking the agent to run and handle the live ESO and Istio checks of runbook 0003; read-only observation and commit/push/PR/merge","scope":["SPEC-0272","SPEC-0272-PLAN-0001","SPEC-0272-TSK-0001"],"reviewed_spec_sha256":"074e8c1147dfdc7721c9116c1e2e0ec5faef11691bf5b8732fa98d4d57d9e4ed","reviewed_plan_sha256":"21604b8c02b2b4dd7bb3c77c08228a2394a0b3871b6c1daed62b4981e3cb5347","request_revision":"23d6621631b775af6668058ac3019fa95fd1febbed1d72711801597d60135618","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | Cluster `k3d-hyhome` on 2026-12-02 around 08:51Z | kubectl, context `k3d-hyhome`; read-only | `kubectl get nodes`; `kubectl get crd` with served, storage and stored versions; `kubectl get deploy -A`; `kubectl get externalsecrets -A`; `kubectl get clustersecretstores,secretstores -A`; `kubectl -n istio-system get deploy,ds`; `kubectl get peerauthentication -A`; `kubectl -n apps get pods`; `kubectl -n argocd get applications` | 0 | PASS | As tabled under Work Performed: ESO 0.17.0 and Istio 1.31.4 run, every ExternalSecret and the store are Ready, the Applications are Synced and Healthy; one step is UNKNOWN and one NOT_RUN | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | Cluster `k3d-hyhome` (four nodes Ready, k3s v1.36.6) on 2026-12-10 around 15:24-15:30Z; desired state `main@afcb6b7d` | kubectl, context `k3d-hyhome`; read-only; `curl` to the adminer Ingress and the Tempo API on `192.168.0.13:3200` | `kubectl get crd` with served and stored versions; `kubectl get deploy,ds`; `kubectl get` of the ESO objects; `kubectl get peerauthentication -A`; `kubectl -n argocd get applications`; the istiod mesh config; 40 `GET` requests to `adminer.hy-k8s.home.arpa`; Tempo search and trace fetch | 0 | PASS | Recheck after the chart moved to 2.15.0. ESO: the three controllers run `v2.15.0`, 1 of 1 each; ExternalSecret, SecretStore, ClusterSecretStore and ClusterExternalSecret store only `v1` (2.15.0 serves `v1` and `v1beta1`); 8 ExternalSecrets synced and the store `vault-backend` Ready. Istio: 15 `istio.io` CRDs; `istiod` `pilot:1.31.4` 1 of 1; `istio-cni-node` 4 of 4; Kiali `v2.35.0`; PeerAuthentication `apps/default` STRICT; adminer runs `istio-validation,istio-proxy`; the ESO, Istio and Kiali Applications Synced and Healthy. Tracing through `alloy-k8s-otlp.monitoring:4317` and the authenticated `4322` path, first seen end to end: trace `c25433c1…` (full ID in RUN-0003) at 15:25:26Z has root `traefik.traefik` (`adminer:8080/*`) and an `adminer.apps` span. NOT_RUN: the plaintext mTLS probe and a Rollout step, which change the cluster; ESO callers outside the cluster stay UNKNOWN | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | Cluster `k3d-hyhome` on 2026-12-10 around 16:03-16:15Z; temporary namespace `mtls-probe` without injection | kubectl and `curlimages/curl:8.11.1`, run by the operator because the tracked deny rules refuse `kubectl create`, `run` and `delete` for the agent | `kubectl create namespace mtls-probe`; `kubectl -n mtls-probe run probe` with `curl http://adminer.apps.svc.cluster.local:8080/`; `kubectl -n mtls-probe logs probe`; `kubectl delete namespace mtls-probe` | 0 | PASS | STRICT mTLS refuses plaintext from an uninjected client: `code=000`, `Recv failure: Connection reset by peer`, curl exit 56 at 16:04:19Z. The namespace was then deleted. Plaintext between injected workloads and a Rollout step stay NOT_RUN | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-004 | User message of 2026-12-02 in this session accepting SPEC-0272 AC-0001 and AC-0002; user message of 2026-12-11 in this session accepting EVD-003 and asking for the plaintext probe | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-004 | User message of 2026-12-02 in this session accepting SPEC-0272 AC-0001 and AC-0002; user message of 2026-12-11 in this session accepting EVD-003 and asking for the plaintext probe | user | platform | none |

##### Remaining Conditions

These remain:

- Clients outside the cluster that might call `external-secrets.io/v1beta1`
  cannot be observed from here.
- No mTLS handshake test was made.
- A chart version change needs these checks again.

#### Handoff

##### Promotion Receipt

None; runbook 0003 already owns the checks.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed;
the runbook owner repeats the checks
after a chart change.

## 적용과 확인

### 적용 방법

The runbook owner repeats the checks after a chart change.

### 확인 기준

The evidence is a read-only observation of the local cluster at one time.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0272 Plan](../plan.md) |
| verifies | [SPEC-0272](../spec.md) |

### 외부 근거

The Spec lists the sources.
