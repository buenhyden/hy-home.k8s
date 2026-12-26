---
title: "Istio Sidecar Right-Sizing, PriorityClass Assignment, and Traefik Telemetry Hardening Execution"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0003-TSK-0003"
parent_ids: ["SPEC-0003-PLAN-0001"]
---

# Task: Istio Sidecar Right-Sizing, PriorityClass Assignment, and Traefik Telemetry Hardening Execution

## 문서 개요

### 목적과 독자

This Task tracks execution, verification evidence, criterion decisions, and
handoff for `WORK-001` through `WORK-003` of
[SPEC-0003-PLAN-0001](../plan.md).

### 책임과 적용 범위

This Task owns execution state and observed verification evidence for
[SPEC-0003](../spec.md). The change contract stays in [SPEC-0003](../spec.md)
and the work order stays in [SPEC-0003-PLAN-0001](../plan.md).

## 내용 계약

### 입력과 전제

Branch `feat/k8s-workload-priority-and-sidecar-tuning` starts from `main` at
`d4b47155`. On `2026-12-26`, following an interactive `/grill-me` review, the
operator authorized closing `SPEC-0002`, adding the `t1` decision matrix to
`RUN-0001`, implementing `SPEC-0003`, opening a PR, merging with `--merge`
after Hosted CI passes, and verifying live Argo CD sync and `run-all.sh`.

### 본문과 규칙

#### Scope

##### Objective and Parent

Execute `WORK-001`, `WORK-002`, and `WORK-003` of
[SPEC-0003-PLAN-0001](../plan.md) for criteria `AC-0001` through `AC-0004` of
[SPEC-0003](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: `docs/03.specs/`, `docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md`, `gitops/apps/root/`, `gitops/platform/monitoring/`, `gitops/workloads/adminer/rollout.yaml`, `examples/sample-app/rollout.yaml`, `scripts/validate-infrastructure-contracts.sh`
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `.github/`, `.agents/hooks.json`, `policy/`, `infrastructure/k3d/k3d-cluster.yaml`, and any path outside `hy-home.k8s`
- **Approval Required**: operator `/grill-me` authorization (`2026-12-26`) covers closing `SPEC-0002`, updating `RUN-0001`, implementing `SPEC-0003`, PR creation, `--merge` after Hosted CI, and read-only live verification.
- **Static Validation**: `scripts/qa.py quick`, commit-hook `staged-qa`, `bash scripts/validate-infrastructure-contracts.sh`, `scripts/run-contract-tests.py --root . --suite cluster-gate`
- **Live Validation**: read-only `kubectl` inspection (`priorityClassName`, `istio-proxy` resources, 22/22 Argo CD apps) and `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh`
- **Secret / Vault Handling**: no secret value, token, or kubeconfig content is read or written
- **Rollback Plan**: revert the merge commit on `main` so Argo CD restores prior values
- **Evidence Location**: this Task

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | completed | none |
| WORK-002 | WORK-002 | platform | completed | none |
| WORK-003 | WORK-003 | platform | completed | none |

Completed `WORK-001` (`aa13203`), `WORK-002` (`5b76169`), and `WORK-003`
(`e962423`), merged PR #614 (`f6d8369e`), PR #615 (`d498c3e0`), PR #616
(`c6a4e4f8`), and PR #617 (`b5dd78e1`), and verified live `traefik`/`adminer`
`istio-proxy` `500m/256Mi`, `adminer` `readOnlyRootFilesystem: true`,
`apps-resource-quota` `700m/384Mi`, and monitoring `startupProbe` zero-restart
rollout. Task rows advance along the declared `in-progress -> completed`
lifecycle edge with explicit operator criterion acceptance recorded below.

##### Blockers and Decisions

- `infrastructure/k3d/k3d-cluster.yaml` and `--disable=local-storage` remain
  deferred until the `t1` (`2026-12-27T10:03:58+09:00`) datastore decision
  (`RUN-0001`).
- Host-level optimizations (`sysctl dirty_bytes`, `zram`, Docker `daemon.json`
  log rotation, `cadvisor` tuning, Airflow Celery concurrency, `/srv/k3d-hyhome/server-db`
  SSD bind mount) are delivered separately to the operator to avoid
  contaminating the `t0` → `t1` baseline.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-004 |
| WORK-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | EVD-005 |
| WORK-003 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | PASS | EVD-006, EVD-007, EVD-008, EVD-009 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | `SPEC-0002` closure, `RUN-0001` `t1` matrix, and `SPEC-0003` package | `hyhome-validation` venv | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` | none | NOT_RUN | Pending | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-002 | automated | Modified `gitops/` and `examples/` manifests | `hyhome-validation` venv | `qa.py quick` and `staged-qa` | none | NOT_RUN | Pending | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-003 | automated | Contract guards, PR CI, and live cluster | `cluster-gate`, GitHub Actions, `run-all.sh` | `run-contract-tests.py --suite cluster-gate`, `gh pr checks`, `run-all.sh` | none | NOT_RUN | Pending | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Commit `aa13203` (`SPEC-0002` `approved` + `EVD-006`, `RUN-0001` `t1` matrix, `SPEC-0003` package, `docs/03.specs/README.md`) | `hyhome-validation` venv (`qa.py quick` + `staged-qa`) | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` | 0 | PASS | Local output, 2026-12-26: document lifecycle, registry, links, profiles, and `staged-qa` PASS on `aa13203` | true | EVD-001 |
| EVD-005 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-002 | automated | Commit `5b76169` (11 files: Istio `global.proxy.resources` `25m/64Mi -> 500m/256Mi`, Traefik phone-home disabled, `priorityClassName` across GitOps platform and app workloads) | `hyhome-validation` venv (`qa.py quick` 10/10 + `staged-qa`) | `qa.py quick` and `staged-qa` | 0 | PASS | Local output, 2026-12-26: 10/10 affected gates PASS (`platform-assurance`, `policy-gates`, `gitops-structure`, `k8s-manifests`, `repository-quality`) and `staged-qa` PASS on `5b76169` | true | EVD-002 |
| EVD-006 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-003 | automated | Commit `e962423`, PR #614 Hosted CI (`ci-summary` run `51890342287`, `style-pr` run `51890342166`, `label` run `51890342147`, GitGuardian), merge `f6d8369e`, follow-up commit `250755f` (sidecar re-injection trigger + bootstrap PriorityClass), and live `k3d-hyhome` verification | `cluster-gate`, GitHub Actions, `infrastructure/verify/run-all.sh` | `run-contract-tests.py --suite cluster-gate`, `gh pr checks`, `run-all.sh` | 0 | PASS | 2026-12-26 12:44 KST: `staged-qa` PASS (`e962423`, `250755f`), PR #614 Hosted CI 4/4 PASS, merged `f6d8369e`, Argo CD 22/22 `Synced/Healthy`, 0 non-ready pods, `istio-sidecar-injector` `25m/64Mi -> 500m/256Mi`, Traefik version check disabled, live `priorityClassName` assigned, `run-all.sh` 6/6 PASS | true | EVD-003 |
| EVD-007 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-003 | automated | PR #615 (`head=ea3e72ba`, merge `d498c3e0`: GitOps sidecar rollout trigger, bootstrap `PriorityClass`, doc reconciliation), Hosted CI (`style-pr` run `51893381607`, `ci-summary` run `51893381503`, `label` run `51893381733`, GitGuardian), follow-up `adminer` `readOnlyRootFilesystem` commit `cce9084`, and live post-sync `k3d-hyhome` verification | GitHub Actions, `kubectl`, `infrastructure/verify/run-all.sh`, `validate-infrastructure-contracts.sh` | `gh pr checks 615`, `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` | 0 | PASS | 2026-12-26 13:10 KST: PR #615 Hosted CI 4/4 PASS, merged `d498c3e0`, `traefik` and `adminer` rolled via GitOps to `istio-proxy` `25m/64Mi -> 500m/256Mi`, `apps-resource-quota` reduced `2200m/1152Mi -> 700m/384Mi`, Argo CD 22/22 `Synced/Healthy`, 0 non-ready pods, `run-all.sh` 6/6 PASS, `staged-qa` PASS on `cce9084` | true | none |
| EVD-008 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-003 | automated | PR #616 (`head=26700133`, merge `c6a4e4f8`), Hosted CI (`style-pr` run `51896769663`, `ci-summary` run `51896769646`, `label` run `51896769766`, GitGuardian), live `adminer` `readOnlyRootFilesystem: true` canary promotion, and commit `012451b` (`sample-app` `seccompProfile: RuntimeDefault` + monitoring `startupProbe` guards) | GitHub Actions, `kubectl`, `curl`, `validate-infrastructure-contracts.sh` | `gh pr checks 616`, live `adminer` canary & HTTPS verification, `staged-qa` on `012451b` | 0 | PASS | 2026-12-26 13:47 KST: PR #616 Hosted CI 4/4 PASS, merged `c6a4e4f8`, `adminer-5c4c76fdfc-sz4xb` `Healthy` (`readOnlyRootFilesystem=true`, `istio-proxy` `500m/256Mi`, `https=200 css=200`), `apps-resource-quota` `700m/384Mi`, Argo CD 22/22 `Synced/Healthy`, `K3sContainerRestartingHourly` 0 firing, `staged-qa` PASS on `012451b` | true | none |
| EVD-009 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-003 | automated | PR #617 (`head=288db33`, merge `b5dd78e1`), Hosted CI (`style-pr` run `51899626246`, `ci-summary` run `51899626192`, `label` run `51899626207`, GitGuardian), and live `platform-monitoring` `startupProbe` rollout verification | GitHub Actions, `kubectl`, `infrastructure/verify/run-all.sh` | `gh pr checks 617`, `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` | 0 | PASS | 2026-12-26 14:01 KST: PR #617 Hosted CI 4/4 PASS, merged `b5dd78e1`, `alloy-k8s-logs` and `kube-state-metrics` rolled out with `startupProbe` and 0 restarts, Argo CD 22/22 `Synced/Healthy`, `run-all.sh` 6/6 PASS | true | none |

##### Resolution Links

`EVD-004` closes `EVD-001`, `EVD-005` closes `EVD-002`, and `EVD-006` closes `EVD-003`. `EVD-007` through `EVD-009` record PR #615–#617 Hosted CI and live post-sync verification. No earlier failure is open.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-004 | Accepted by operator during 2026-12-26 /grill-me review | operator | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-005 | Accepted by operator during 2026-12-26 /grill-me review | operator | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-005, EVD-006, EVD-007, EVD-008, EVD-009 | Accepted by operator during 2026-12-26 /grill-me review | operator | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-006, EVD-007, EVD-008, EVD-009 | Accepted by operator during 2026-12-26 /grill-me review | operator | platform | none |

##### Remaining Conditions

None — all work items are `completed` and all criteria (`AC-0001` through
`AC-0004`) are `accepted` by the operator; package records remain in the tree
as completed history per operator choice.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract (`none`); durable `t1` datastore
decision and bootstrap procedures live in `RUN-0001`.

##### Next Owner

- **Snapshot**: PR #614 (`f6d8369e`), PR #615 (`d498c3e0`), PR #616 (`c6a4e4f8`), and PR #617 (`b5dd78e1`) merged to `main` and live-verified `2026-12-26 14:01 KST`; all work items `completed` and all criteria `accepted`.
- **Next owner**: `none` (completed; optional package exit remains with `platform` when desired).

## 적용과 확인

### 적용 방법

Append observed static QA, Hosted CI, and live verification evidence rows as
`WORK-001` through `WORK-003` complete.

### 확인 기준

Static checks verify repository contracts; Hosted CI verifies PR checks; live
`run-all.sh` and `kubectl` verify post-merge reconciliation.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0003-PLAN-0001](../plan.md) |
| cites | [SPEC-0003](../spec.md) |
| cites | [RUN-0001](../../../05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
