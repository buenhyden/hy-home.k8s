---
title: "Workload Zero-Trust, Kine Object Hygiene, Alloy Modernization, and Live Guardrail Verification Execution"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0004-TSK-0004"
parent_ids: ["SPEC-0004-PLAN-0001"]
---

# Task: Workload Zero-Trust, Kine Object Hygiene, Alloy Modernization, and Live Guardrail Verification Execution

## 문서 개요

### 목적과 독자

This Task tracks execution, verification evidence, criterion decisions, and
handoff for `WORK-001` through `WORK-003` of
[SPEC-0004-PLAN-0001](../plan.md).

### 책임과 적용 범위

This Task owns execution state and observed verification evidence for
[SPEC-0004](../spec.md). The change contract stays in [SPEC-0004](../spec.md)
and the work order stays in [SPEC-0004-PLAN-0001](../plan.md).

## 내용 계약

### 입력과 전제

Branch `feat/zero-trust-kine-hygiene-and-alloy-v1-22` starts from `main` at
`a3d0a811`. On `2026-12-26`, following an interactive `/grill-me` review, the
operator authorized implementing `SPEC-0004` across 2 chained PRs (PR 1:
implementation, static/unit validation, Hosted CI, `--merge`, and live
verification; PR 2: `SPEC-0004` `approved` promotion with live evidence).

### 본문과 규칙

#### Scope

##### Objective and Parent

Execute `WORK-001`, `WORK-002`, and `WORK-003` of
[SPEC-0004-PLAN-0001](../plan.md) for criteria `AC-0001` through `AC-0004` of
[SPEC-0004](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: `docs/03.specs/`, `gitops/README.md`, `gitops/apps/root/`, `gitops/clusters/local/`, `gitops/platform/monitoring/`, `gitops/workloads/adminer/rollout.yaml`, `examples/sample-app/rollout.yaml`, `infrastructure/verify/`, `scripts/validate-infrastructure-contracts.sh`, `tests/test_infrastructure_tempfiles.py`
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `.github/`, `.agents/hooks.json`, `policy/`, `infrastructure/k3d/k3d-cluster.yaml`, and any path outside `hy-home.k8s`
- **Approval Required**: operator `/grill-me` authorization (`2026-12-26`) covers `SPEC-0004` implementation, PR creation, `--merge` after Hosted CI, branch cleanup, read-only live verification, and PR 2 `approved` promotion.
- **Static Validation**: `alloy validate`, `scripts/qa.py staged`, `bash scripts/validate-infrastructure-contracts.sh`, `scripts/run-contract-tests.py --root . --suite cluster-gate`, `scripts/validate-document-lifecycle.py --mode ci`
- **Live Validation**: read-only `kubectl` inspection and `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh`
- **Secret / Vault Handling**: no secret value, token, or kubeconfig content is read or written
- **Rollback Plan**: revert the merge commit on `main` so Argo CD restores prior manifests
- **Evidence Location**: this Task

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | completed | none |
| WORK-002 | WORK-002 | platform | completed | none |
| WORK-003 | WORK-003 | platform | completed | none |

Completed `WORK-001` (`da6d0dc`), `WORK-002` (`c267071`), and `WORK-003`
(`4872fa2`), merged PR #619 (`dd21c091`), PR #620 (`615daeeb`), PR #621
(`fba2fb06`), and PR #622 (`0bf9ded0`), applied operator-approved `argocd`
rev 3 and `metallb` rev 5 `platform-critical` upgrades live, and verified live
`apps`/`headlamp`/`monitoring` Ingress NetworkPolicies plus `apps` Istio
`AuthorizationPolicy` and `Sidecar`. Task rows advance along the declared
`in-progress -> completed` lifecycle edge with explicit operator criterion
acceptance recorded below.

##### Blockers and Decisions

- `infrastructure/k3d/k3d-cluster.yaml` and cluster rebuild remain deferred
  until `t1` (`2026-12-27T10:03:58+09:00`, `RUN-0001`).
- Multi-replica `PodDisruptionBudget` manifests remain deferred until workloads
  scale to `replicas >= 2`.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-004 |
| WORK-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | EVD-005 |
| WORK-003 | [AC-0004](../spec.md#criteria) | PASS | EVD-006, EVD-007, EVD-008 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | `SPEC-0004` package and `docs/03.specs/README.md` | `hyhome-validation` venv | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` | none | NOT_RUN | Pending | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-002 | automated | Modified `gitops/` and `examples/` manifests | `grafana/alloy:v1.22.0`, `hyhome-validation` venv | `alloy validate`, `qa.py staged`, `validate-infrastructure-contracts.sh` | none | NOT_RUN | Pending | true | none |
| EVD-003 | [AC-0004](../spec.md#criteria) | WORK-003 | automated | `verify-cluster.sh`, unit tests, PR CI, and live cluster | `cluster-gate`, GitHub Actions, `run-all.sh` | `run-contract-tests.py --suite cluster-gate`, `gh pr checks`, `run-all.sh` | none | NOT_RUN | Pending | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Commit `da6d0dc` (`SPEC-0004` package and `docs/03.specs/README.md`) | `hyhome-validation` venv (`staged-qa` 7/7) | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` | 0 | PASS | Local output, 2026-12-26: document contract registry, lifecycle, links, profiles, style, and nonstyle checks PASS on `da6d0dc` | true | EVD-001 |
| EVD-005 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-002 | automated | Commit `c267071` (27 files: `automountServiceAccountToken: false` on `adminer`/`sample-app`, `revisionHistoryLimit: 3` across owned Deployments/Rollouts/Argo CD Applications, `grafana/alloy:v1.22.0`, `gitops/README.md`) | `grafana/alloy:v1.22.0`, `hyhome-validation` venv (`staged-qa`) | `alloy validate`, `qa.py staged`, `validate-infrastructure-contracts.sh` | 0 | PASS | Local output, 2026-12-26: `alloy validate` on `grafana/alloy:v1.22.0` PASS, `staged-qa` PASS on `c267071`, `validate-infrastructure-contracts.sh` PASS | true | EVD-002 |
| EVD-006 | [AC-0004](../spec.md#criteria) | WORK-003 | automated | Commit `4872fa2`, PR #619 Hosted CI (`style-pr` run `51903432460`, `ci-summary` run `51903432541`, `label` run `51903432404`, GitGuardian), merge `dd21c091`, and live `k3d-hyhome` post-sync verification | `cluster-gate` (108 tests), GitHub Actions, `infrastructure/verify/run-all.sh` | `run-contract-tests.py --suite cluster-gate`, `gh pr checks`, `run-all.sh` | 0 | PASS | 2026-12-26 14:40 KST: `cluster-gate` 108/108 PASS, PR #619 Hosted CI 4/4 PASS, merged `dd21c091`, `alloy-k8s-logs` running `grafana/alloy:v1.22.0` (0 restarts), `adminer-847b496469-n79bd` `Healthy` (`automountServiceAccountToken=false`, `has_k8s_sa_mount=false`, `has_istio_token=true`, `ro=true`, `https=200 css=200`), Argo CD 22/22 `Synced/Healthy`, `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` 6/6 PASS | true | EVD-003 |
| EVD-007 | [AC-0004](../spec.md#criteria) | WORK-003 | automated | PR #621 (`head=f341d56`, merge `fba2fb06`), Hosted CI (`style-pr` run `51905612630`, `ci-summary` run `51905612660`, `label` run `51905612606`, GitGuardian), and operator-approved live `argocd` rev 3 + `metallb` rev 5 `platform-critical` upgrades | `cluster-gate` (109 tests), GitHub Actions, `helm`, `infrastructure/verify/run-all.sh` | `gh pr checks 621`, `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` | 0 | PASS | 2026-12-26 15:06 KST: PR #621 Hosted CI 4/4 PASS, merged `fba2fb06`, 0 non-`kube-system` pods missing `PriorityClass` (100%), `external-secrets-webhook` `256Mi`, 4 Helm charts (9 Deployments) `revLimit=3`, `VirtualService/adminer` `timeout=30s`/`retries`, Argo CD 22/22 `Synced/Healthy`, 0 non-ready pods, `run-all.sh` 6/6 PASS | true | none |
| EVD-008 | [AC-0004](../spec.md#criteria) | WORK-003 | automated | PR #622 (`head=3c04729`, merge `0bf9ded0`), Hosted CI (`style-pr` run `51908591647`, `ci-summary` run `51908591628`, `label` run `51908591698`, GitGuardian), and live `k3d-hyhome` Ingress NetworkPolicy + Istio `AuthorizationPolicy`/`Sidecar` verification | `cluster-gate` (110 tests), GitHub Actions, `curl`, `infrastructure/verify/run-all.sh` | `gh pr checks 622`, `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` | 0 | PASS | 2026-12-26 15:29 KST: PR #622 Hosted CI 4/4 PASS, merged `0bf9ded0`, live `allow-ingress-apps`/`allow-ingress-headlamp`/`allow-ingress-monitoring`, `AuthorizationPolicy/adminer-allow-traefik`, `Sidecar/default`, `adminer_https=200`, `adminer_css=200`, `headlamp_https=200`, Argo CD 22/22 `Synced/Healthy`, 0 non-ready pods, `run-all.sh` 6/6 PASS | true | none |

##### Resolution Links

`EVD-004` closes `EVD-001`, `EVD-005` closes `EVD-002`, and `EVD-006` closes `EVD-003`. `EVD-007` and `EVD-008` record PR #621 and PR #622 Hosted CI and live runtime verification. No earlier failure is open.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-004 | Accepted by operator during 2026-12-26 review | operator | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-005 | Accepted by operator during 2026-12-26 review | operator | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-005 | Accepted by operator during 2026-12-26 review | operator | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-006, EVD-007, EVD-008 | Accepted by operator during 2026-12-26 review | operator | platform | none |

##### Remaining Conditions

None — all work items are `completed` and all criteria (`AC-0001` through
`AC-0004`) are `accepted` by the operator; package records remain in the tree
as completed history.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract (`none`); `POL-0005`, `AD-0003`,
`gitops/README.md`, `gitops/platform/README.md`, and
`infrastructure/verify/README.md` reflect the current Alloy pin, Ingress
NetworkPolicies, Istio `AuthorizationPolicy`/`Sidecar`, and live guardrail
verification surface.

##### Next Owner

- **Snapshot**: PR #619 (`dd21c091`), PR #620 (`615daeeb`), PR #621 (`fba2fb06`), and PR #622 (`0bf9ded0`) merged to `main` and live-verified `2026-12-26 15:29 KST`; all work items `completed` and all criteria `accepted`.
- **Next owner**: `none` (completed; optional package exit remains with `platform` when desired).

## 적용과 확인

### 적용 방법

Append observed static QA, Hosted CI, and live verification evidence rows as
`WORK-001` through `WORK-003` complete.

### 확인 기준

Static checks verify repository contracts and unit tests; Hosted CI verifies PR
checks; live `run-all.sh` with `CHECK_PLATFORM_GUARDRAILS=true` verifies
post-merge reconciliation.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0004-PLAN-0001](../plan.md) |
| cites | [SPEC-0004](../spec.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
