---
title: "Strict Kube-Linter Enforcement, Traefik TLS and Security Headers, Istio L7 Default-Deny, and Platform Namespace Quotas Execution"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-26"
artifact_id: "SPEC-0006-TSK-0006"
parent_ids: ["SPEC-0006-PLAN-0001"]
---

# Task: Strict Kube-Linter Enforcement, Traefik TLS and Security Headers, Istio L7 Default-Deny, and Platform Namespace Quotas Execution

## 문서 개요

### 목적과 독자

This Task tracks execution, verification evidence, criterion decisions, and
handoff for `WORK-001` through `WORK-003` of
[SPEC-0006-PLAN-0001](../plan.md).

### 책임과 적용 범위

This Task owns execution state and observed verification evidence for
[SPEC-0006](../spec.md). The change contract stays in [SPEC-0006](../spec.md)
and the work order stays in [SPEC-0006-PLAN-0001](../plan.md).

## 내용 계약

### 입력과 전제

Branch `feat/strict-lint-traefik-headers-l7-deny-and-quotas` starts from `main`
at `9e438e8b`. On `2026-12-26`, following an interactive `/grill-me` review,
the operator authorized implementing `SPEC-0006` across chained PRs and then
exiting completed packages `SPEC-0002` through `SPEC-0006` per `WS-ADR-0019`.

### 본문과 규칙

#### Scope

##### Objective and Parent

Execute `WORK-001`, `WORK-002`, and `WORK-003` of
[SPEC-0006-PLAN-0001](../plan.md) for criteria `AC-0001` through `AC-0004` of
[SPEC-0006](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: `.kube-linter.yaml`, `examples/azure/kubernetes/sample-app.yaml`, `docs/03.specs/`, `docs/02.architecture/01.descriptions/0003-current-local-gitops-platform.md`, `docs/05.operations/02.policies/0005-app-gitops-onboarding-policy.md`, `gitops/`, `infrastructure/verify/`, `scripts/validate-infrastructure-contracts.sh`, `tests/test_infrastructure_tempfiles.py`
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, `.github/`, `.agents/hooks.json`, `policy/`, `infrastructure/k3d/k3d-cluster.yaml`, and any path outside `hy-home.k8s`
- **Approval Required**: operator `/grill-me` authorization (`2026-12-26`) covers `SPEC-0006` implementation, PR creation, `--merge` after Hosted CI, branch cleanup, read-only live verification, lifecycle closure, and `WS-ADR-0019` package exit.
- **Static Validation**: `scripts/qa.py staged`, `bash scripts/validate-infrastructure-contracts.sh`, `scripts/run-contract-tests.py --root . --suite cluster-gate`, `scripts/validate-document-lifecycle.py --mode ci`
- **Live Validation**: read-only `kubectl` inspection, 5/5 HTTPS `200` + response security headers (`curl -I`), and `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh`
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

Completed `WORK-001` through `WORK-003`, merged PR #630 (`5b8a3e97`), PR #631
(`4fb49434`), PR #632 (`af1288c2`), and PR #633 (`7aed726c`), and verified
strict `kube-linter` (0 findings), Traefik `VersionTLS12` + 4 security response
headers, `apps/AuthorizationPolicy/deny-all`, 7-namespace
`ResourceQuota`/`LimitRange`, 5/5 HTTPS `200`, Argo CD 22/22 `Synced/Healthy`,
and `run-all.sh` 6/6 PASS. Task rows advance along `in-progress -> completed`
with explicit operator criterion acceptance recorded below.

##### Blockers and Decisions

- Upstream Helm chart upgrades (Phase 2) remain deferred until after Phase 1
  completion report.
- `infrastructure/k3d/k3d-cluster.yaml`, `SPEC-0001`, and cluster rebuild
  remain deferred until `t1` (`2026-12-27T10:03:58+09:00`, `RUN-0001`).

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-004 |
| WORK-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | EVD-005 |
| WORK-003 | [AC-0004](../spec.md#criteria) | PASS | EVD-006 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | `SPEC-0006` package and updated docs (`POL-0005`, `AD-0003`, READMEs) | `hyhome-validation` venv | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py staged` | none | NOT_RUN | Pending | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-002 | automated | `.kube-linter.yaml`, Azure example, `platform-traefik`, `apps/deny-all`, and 6 platform quotas/LimitRanges | `hyhome-validation` venv (`kube-linter`, `qa.py staged`) | `qa.py staged`, `validate-infrastructure-contracts.sh` | none | NOT_RUN | Pending | true | none |
| EVD-003 | [AC-0004](../spec.md#criteria) | WORK-003 | automated | `verify-cluster.sh`, unit tests, PR CI, and live cluster | `cluster-gate`, GitHub Actions, `curl`, `run-all.sh` | `run-contract-tests.py --suite cluster-gate`, `gh pr checks`, `run-all.sh` | none | NOT_RUN | Pending | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | PR #630 (`head=204f7ce`, merge `5b8a3e97`: `SPEC-0006` package, `docs/03.specs/README.md`, `POL-0005`, `AD-0003`, `gitops/platform/README.md`, `infrastructure/verify/README.md`) | `hyhome-validation` venv (`qa.py staged` 21/21) | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py staged` | 0 | PASS | Local output, 2026-12-26: 21/21 staged QA gates and `validate-document-lifecycle.py --mode ci` PASS on `204f7ce` | true | EVD-001 |
| EVD-005 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-002 | automated | PR #630 (`5b8a3e97`: strict `.kube-linter.yaml` + `quality.py` lock + hardened Azure example, Traefik `VersionTLS12` + `security-headers@file`, `apps/AuthorizationPolicy/deny-all`, 6 platform namespace Quotas/LimitRanges) | `hyhome-validation` venv (`kube-linter`, `qa.py staged`, `validate-infrastructure-contracts.sh`) | `qa.py staged`, `validate-infrastructure-contracts.sh` | 0 | PASS | Local output, 2026-12-26: strict `kube-linter` 0 findings across all tracked manifests, `validate-infrastructure-contracts.sh` PASS, `tooling` 251/251 PASS | true | EVD-002 |
| EVD-006 | [AC-0004](../spec.md#criteria) | WORK-003 | automated | PR #630 Hosted CI (`style-pr` `51944062699`, `ci-summary` `51944062731`, `label` `51944062771`, GitGuardian), `cluster-gate` (113 tests), and live `k3d-hyhome` post-sync verification on `5b8a3e97` | `cluster-gate`, GitHub Actions, `curl`, `run-all.sh` | `run-contract-tests.py --suite cluster-gate`, `gh pr checks`, `run-all.sh` | 0 | PASS | 2026-12-26 21:05 KST: `cluster-gate` 113/113 PASS, PR #630 Hosted CI 4/4 PASS, live 7-namespace ResourceQuotas/LimitRanges, `apps/deny-all` + `adminer-allow-traefik`, Traefik `VersionTLS12` + `HSTS`/`nosniff`/`SAMEORIGIN`/`strict-origin-when-cross-origin`, 5/5 HTTPS `200`, Argo CD 22/22 `Synced/Healthy`, 0 non-ready pods, `run-all.sh` 6/6 PASS | true | EVD-003 |

##### Resolution Links

`EVD-004` closes `EVD-001`, `EVD-005` closes `EVD-002`, and `EVD-006` closes `EVD-003`. No earlier failure is open.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-004 | Accepted by operator during 2026-12-26 /grill-me review | operator | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-005 | Accepted by operator during 2026-12-26 /grill-me review | operator | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-005 | Accepted by operator during 2026-12-26 /grill-me review | operator | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-006 | Accepted by operator during 2026-12-26 /grill-me review | operator | platform | none |

##### Remaining Conditions

None — all work items are `completed` and all criteria (`AC-0001` through
`AC-0004`) are `accepted` by the operator; durable owners (`POL-0005`,
`AD-0003`, `gitops/platform/README.md`, `infrastructure/verify/README.md`) hold
all ongoing obligations, and the operator authorized `WS-ADR-0019` package exit
in the next cleanup PR.

#### Handoff

##### Promotion Receipt

The Plan promotes no new durable contract (`none`); durable owners (`POL-0005`,
`AD-0003`, `gitops/platform/README.md`, `infrastructure/verify/README.md`) are
updated in place.

##### Next Owner

- **Snapshot**: PR #630 (`5b8a3e97`), PR #631 (`4fb49434`), PR #632 (`af1288c2`), and PR #633 (`7aed726c`) merged to `main` and live-verified `2026-12-26 21:05 KST`; all work items `completed` and all criteria `accepted`.
- **Next owner**: `none` (completed; ready for `WS-ADR-0019` package exit).

## 적용과 확인

### 적용 방법

Append observed static QA, Hosted CI, and live verification evidence rows as
`WORK-001` through `WORK-003` execute.

### 확인 기준

Static checks verify strict `kube-linter`, repository contracts, and unit tests;
Hosted CI verifies PR checks; live `run-all.sh` and HTTPS response header
probes verify post-merge reconciliation.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0006-PLAN-0001](../plan.md) |
| cites | [SPEC-0006](../spec.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
