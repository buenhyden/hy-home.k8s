---
title: "Bootstrap Sidecar Check Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0251-TSK-0001"
parent_ids: ["SPEC-0251-PLAN-0001"]
---

# Task: Bootstrap Sidecar Check

## 문서 개요

### 목적과 독자

This Task records the bootstrap sidecar check, its review and its evidence
for the [Plan](../plan.md) and [Spec](../spec.md). The operator and
reviewers use it before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator asked to check the Kiali UI and trace arrival,
and chose a bootstrap sidecar check after the check found Traefik without
its sidecar. The request authorizes implementation, verification and
commit, pull request and merge. Work starts at `main@853c313f` on branch
`claude/bootstrap-sidecar-check`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's messages are the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: the Argo CD configuration and Application waves.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery. Restarting the live Traefik Deployment belongs to the operator.
- **Static Validation**: the contract check, `bash -n` and staged QA.
- **Live Validation**: the detection run read-only on the live cluster.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The changes:

- `infrastructure/bootstrap-local.sh` adds `ensure_injected_sidecars` and
  step `[10.5/11]`: wait for istiod and the injector webhook, then restart
  each Deployment once whose pods lack `istio-proxy`; other owners only warn,
  and a failure only warns.
- `scripts/validate-infrastructure-contracts.sh` requires the function and
  the step.
- RUN-0001 states the step, the Rollout limit and a 502 troubleshooting row.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The operator chose this step over Argo CD Application health with
  re-waved Applications, which would deadlock on the wave-0 Applications
  that need the ESO CRDs from wave 1.
- From the review: wait for the injector webhook, check every call's exit
  explicitly, and restart each Deployment once.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Contract (EVD-002, EVD-003), detection (EVD-004), review (EVD-005) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation to check the Kiali UI and trace arrival and the operator's choice of a bootstrap sidecar check, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0251","SPEC-0251-PLAN-0001","SPEC-0251-TSK-0001"],"reviewed_spec_sha256":"de74d32db63a4e48621f910c4e91c981892b0851803e5407c1b97325d8c9c406","reviewed_plan_sha256":"90f019cfa27ed4562767babdd2c660131372c2d35e0c5a391f2545d2a96a5dc7","request_revision":"858ca6699c389c0e9de17b368f8fb11d7c5302c6e38b3fae619bef8fc2ad3568","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree with the new contract lines and no step | Bash | `bash scripts/validate-infrastructure-contracts.sh` | 1 | FAIL | `pattern not found ... bootstrap-local.sh: ^ensure_injected_sidecars\(\)` | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree with the step | Bash | `bash scripts/validate-infrastructure-contracts.sh` | 0 | PASS | `static contract verification passed`; `bash -n infrastructure/bootstrap-local.sh` passes | true | EVD-002 |
| EVD-004 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Live cluster `k3d-hyhome` on 2026-12-01, Traefik pod created before istiod | kubectl; the step's detection pipeline, read-only | Detection over namespaces labelled `istio-injection=enabled` | 0 | PASS | Selected `Deployment/traefik` (no `istio-proxy`); left `apps` alone (adminer has `istio-proxy`, owned by a Rollout); webhook `istio-sidecar-injector` present | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria) | WORK-001 | review | The diff against `main` and the live cluster, without the author's conclusions | A separate `code-reviewer` agent in a fresh context; read-only by instruction only (advisory, not enforced) | Medium-risk focused review (QUAL-R015) | 0 | PASS | Approve with findings. Applied: wait for the injector webhook (medium); explicit exit checks under `if !` (low-medium); restart once per Deployment (low); RUN-0001 states the Rollout limit. Recorded without change: `hostNetwork` pods that Istio never injects could be restarted needlessly (none today). No conflict expected with Argo CD selfHeal; not observed. Enforcement: `unobserved`; source write: `unobserved` | true | none |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Live cluster `k3d-hyhome` on 2026-12-01 after the operator restarted `deployment/traefik` | kubectl; curl with the public mkcert CA through router `192.168.0.14`; Tempo search API at `192.168.0.13:3200` | Before the restart: 40 GETs to `https://adminer.hy-k8s.home.arpa/`; after it: Traefik pod containers, 60 GETs, Tempo `service.name` values and a search for `traefik.traefik`; Kiali `/kiali/` and `/kiali/api/status` | 0 | PASS | Before: 40 of 40 returned 502 and Tempo held no mesh service. After: the new Traefik pod has `istio-validation,istio-proxy`; 60 of 60 returned 200; Tempo lists `traefik.traefik` and `adminer.apps`, and traces run from `traefik.traefik` (`adminer:8080/*`) into `adminer.apps` in 2 to 3 ms. Kiali `/kiali/` returned 200 and its status reported `v2.10.0` running with Kubernetes, Prometheus, Grafana and Tempo connected and no warning | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #395, head `5a93f25c`, and #396 | GitHub Actions CI runs 46618052246 and 46619913603; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label, greeting and GitGuardian passed on both | true | none |

##### Resolution Links

EVD-003 closes EVD-002.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-003, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0251 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-004, EVD-006, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0251 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-005, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0251 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is
  completed.
- The bootstrap restart path runs on the next bootstrap; it is not observed
  yet. The same restart, run by the operator, fixed the 502 and the trace
  gap (EVD-006).
- This change is pull request buenhyden/hy-home.k8s#395, merged as
  `8970d53c`.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria.

## 적용과 확인

### 적용 방법

The next bootstrap runs the step.

### 확인 기준

All evidence is static or a read-only observation, and the review is
advisory.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0251 Plan](../plan.md) |
| verifies | [SPEC-0251](../spec.md) |

### 외부 근거

The Spec lists the sources.
