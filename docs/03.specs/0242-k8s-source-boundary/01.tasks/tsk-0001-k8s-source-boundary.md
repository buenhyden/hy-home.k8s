---
title: "K8s Source Boundary Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0242-TSK-0001"
parent_ids: ["SPEC-0242-PLAN-0001"]
---

# Task: K8s Source Boundary

## 문서 개요

### 목적과 독자

This Task records the P13-T01 execution, the field-level read source contract
and its evidence for the [Plan](../plan.md) and [Spec](../spec.md). The
operator, reviewers and the Wiki collector owner use it.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the P13-T01 work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

The operator entered `prompts/kubernetes/P13-T01.md` from package
`llm-wiki-task-prompts-v6_1-2026-12-01` (`version: 6.1.0`) on 2026-12-01. The
request authorizes bounded implementation, verification and commit, push,
pull request and merge. The operator first chose to deliver P13-L01. P13-L01
merged as PR #371 at `17dd75e3`, and this work starts there on branch
`claude/p13-t01-k8s-source-boundary`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The current user P13-T01 message is the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the [Plan WORK-001](../plan.md#work-units) write scope.
- **Forbidden Paths**: forbidden are `gitops/`, `infrastructure/`, `policy/`,
  `examples/`, other repositories and the package directory.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery. No cluster observation is approved, so none is made.
- **Static Validation**: inventory searches and staged QA.
- **Live Validation**: none, because no approved cluster exists (EVD-003).
- **Secret / Vault Handling**: no secret is read or printed. The contract
  excludes `secrets/` and `.secrets.baseline`.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The [AD-0007](../../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
Interfaces table now has a "Read-only knowledge source for the Wiki" row. The
package's output `P13-T01-kubernetes-source-boundary.json` maps to the table
below, one row per field. `P13-T01-execution-record.json` maps to this Task's
frontmatter, the intake facts above and the Results.

| Field | Value at `17dd75e3` |
| --- | --- |
| `source_ref`, `source_sha` | `main`, commit `17dd75e32ab69646984f7ec2702280ee1b0dec65`, tree `5221269e123b1d6399ad91062137100a6e67e11d`, 810 tracked paths |
| `allowed_paths` | `gitops/`, `infrastructure/`, `policy/`, `examples/`, `docs/00.workspace`, `docs/01.requirements`, `docs/02.architecture`, `docs/05.operations`, `docs/90.references` |
| Excluded paths | `secrets/`, `.secrets.baseline`, `docs/03.specs` (temporary change packages), `docs/98.archive`, `docs/99.templates`, `CHANGELOG.md`, and ignored paths such as `sessions/` and `graphify-out/`. `scripts/` and `tests/` are code and are `NOT_SCANNED` as knowledge in this contract |
| `desired_resources` | 20 root Applications under `gitops/apps/root` (`platform-argocd-config` through `platform-traefik`). External `Service` and `EndpointSlice` pairs: `valkey-external` 6379→26379, `loki-external` 3100, `tempo-external` 3200, `alloy-external` 4317 and 4318, all to 192.168.0.13. Ingress hosts under `*.hy-k8s.home.arpa` |
| `retired_resources` | The `postgres-ha`/`pg-router` route on 15432/15433, loopback endpoints, the `independent-review` required check, monitoring NodePorts, `examples/<provider>/docs/**` and the AAD Pod Identity example. Each disposition is in SPEC-0241 |
| `active_consumers` | Valkey→ArgoCD; Loki→in-cluster Alloy; Tempo→Kiali; Alloy OTLP→mesh sidecars; OpenBao→ESO; Prometheus→Alloy remote write, Rollouts analysis and Kiali; Grafana→Kiali and browsers (`gitops/README.md` interface table) |
| `external_dependencies` | Management Valkey, Loki, Tempo and Alloy at 192.168.0.13, plus `openbao.hy.home.arpa`, `prometheus.hy.home.arpa` and `grafana.hy.home.arpa` over HTTPS. Their runtime owner is `hy-home.docker` on server B. The host-loopback `mng-pg` and `dev-pg` at `127.0.0.1:25432/25433` are outside Kubernetes (ADR-0049 decision 3) and never become endpoints |
| `observed_cluster`, `observed_at` | none: `NOT_OBSERVED` (EVD-003) |
| `observation_permission` | none granted by this request |
| `deployment_selected` | false: Kubernetes deployment of the Wiki is `NOT_SELECTED`; the Wiki runs on server B under Docker |
| `knowledge_source_policy` | Read one commit, label every fact with that commit and as desired state, and never call a resource running from Git. An observed fact needs an approved observation with its cluster identity and time. A new commit is a new source revision. Reading creates nothing |
| `item_reuse_decisions` | External joins, NetworkPolicy and GitOps declarations: REUSE_ACCEPTED (SPEC-0240). Retirement dispositions: REUSE_ACCEPTED (SPEC-0241). Knowledge source interface: NEW (AD-0007 row) |

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The predecessor outputs of P07-A01 do not exist. The inventory here comes
  from the fixed commit itself.
- The ingestion scope is a default chosen here. The Wiki repository's
  collector task may narrow it, but must not widen it into the excluded
  paths.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Inventory (EVD-002), observation check (EVD-003) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human P13-T01.md request of 2026-12-01 in this conversation for package llm-wiki-task-prompts-v6_1-2026-12-01, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0242","SPEC-0242-PLAN-0001","SPEC-0242-TSK-0001"],"reviewed_spec_sha256":"932187fd4b8a6b1a67237ffce893f6542b7c48c34600819d6c90943925b819dc","reviewed_plan_sha256":"a841a504e518d924848d903b2e6718803e3f39e4b6f3c8d335435d3d5ed92617","request_revision":"e54755a437398d92d94201476d0ddc5bb2c16c76944d38c6d78054c416eed5c6","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current P13-T01 execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | Commit `17dd75e3`, tree `5221269e` | `git ls-files`, `git grep`, `git rev-parse` | List the root Applications; read the external service ports and addresses; search the Valkey consumers and external hosts; read ADR-0049 decision 3 | 0 | PASS | The inventory is as listed in the table: 810 tracked paths and 20 root Applications. Every external endpoint is 192.168.0.13, and no `127.0.0.1` endpoint exists | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | This host on 2026-12-01 | kubectl client; Docker | `kubectl config get-contexts`; `docker ps` filtered on `k3d` | 0 | PASS | No kubectl context and no k3d container, so no cluster is observable. Observed state is `NOT_OBSERVED` | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #372, head `8fcf0a9c` | GitHub Actions CI run 46559001493; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr (1 min 6 s), label, greeting and GitGuardian passed | true | none |

##### Resolution Links

No earlier failure is open.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-004 | User answer of 2026-12-01 in this session accepting the SPEC-0242 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004 | User answer of 2026-12-01 in this session accepting the SPEC-0242 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004 | User answer of 2026-12-01 in this session accepting the SPEC-0242 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is completed.
- Hosted checks passed on `8fcf0a9c` (EVD-004).
- Observed state stays `NOT_OBSERVED` until an approved observation exists.

#### Handoff

##### Promotion Receipt

P13T01-SOURCE-BOUNDARY: the
[AD-0007](../../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
Interfaces table has the "Read-only knowledge source for the Wiki" row, with
its paths, its desired-state labeling and its observation rule.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria. The Wiki repository's collector task consumes the AD-0007 row. The
package's P13-T02 and P13-T03 are not run here.

## 적용과 확인

### 적용 방법

Read the field table with its commit; treat every value as desired state.

### 확인 기준

EVD-002 is repository-static, and EVD-003 is a local read-only check. No live
cluster is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0242 Plan](../plan.md) |
| verifies | [SPEC-0242](../spec.md) |

### 외부 근거

The Spec lists the external source.
