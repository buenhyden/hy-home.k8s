---
title: "GitOps Consumer Validation Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0243-TSK-0001"
parent_ids: ["SPEC-0243-PLAN-0001"]
---

# Task: GitOps Consumer Validation

## 문서 개요

### 목적과 독자

This Task records the P13-T02 execution, the validation table and its
evidence for the [Plan](../plan.md) and [Spec](../spec.md). The operator and
reviewers use it to see what each consumer surface is checked by and what
stays unobserved.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the P13-T02 work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

The operator entered `prompts/kubernetes/P13-T02.md` from package
`llm-wiki-task-prompts-v6_1-2026-12-01` (`version: 6.1.0`) on 2026-12-01. The
request authorizes bounded implementation, verification and commit, push,
pull request and merge. Intake found `main` at `fe9471c6` with a clean
worktree. In this conversation on 2026-12-01 the operator chose to add the
deny rule, and work runs on branch `claude/p13-t02-gitops-consumers`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The current user P13-T02 message and the deny-rule answer are the scoped
request references, and EVD-001 records the execution receipt. The Spec and
Plan stay `draft`; the receipt grants no formal approval or criterion
acceptance.

- **Allowed Paths**: the [Plan WORK-001](../plan.md#work-units) write scope.
- **Forbidden Paths**: forbidden are `gitops/`, `infrastructure/`,
  `examples/`, `.github/` and the branch protection setting, other
  repositories and the package directory.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery. No cluster is started.
- **Static Validation**: conftest verify, the policy gates, the reproduction
  and staged QA.
- **Live Validation**: none; no cluster object changes.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The package's output `P13-T02-gitops-consumer-validation.json` maps to the
table below, one row per consumer surface:

- the *Check identity* column carries `validation_command` and
  `check_identity`;
- the *Result* column carries `static_result` and `runtime_observation`.

`P13-T02-execution-record.json` maps to this Task's frontmatter, the intake
facts above and the Results.

| Surface | Consumer and reference | Check identity | Result | Disposition |
| --- | --- | --- | --- | --- |
| External `Service` and `EndpointSlice` joins | Valkey→ArgoCD, Loki→Alloy, Tempo→Kiali, Alloy OTLP→sidecars, all to 192.168.0.13 | `external-service-contracts`, with the retired-route guard from SPEC-0240 | Static PASS; runtime `NOT_OBSERVED` | REUSE_ACCEPTED |
| NetworkPolicy egress | 12 policy files; egress to 192.168.0.13 on 26379, 3100, 3200, 4317 and 443 only | `policy-gates` (conftest) and `infrastructure-contracts` | Gap reproduced: egress to 15432 passed (EVD-002). Fixed by the new deny rule (EVD-003, EVD-004) | FIX |
| Secret references | ESO `vault-backend` ClusterSecretStore to OpenBao; ArgoCD Valkey secret through ESO | `vault-eso-contracts`, `secret-handling` | Static PASS in staged QA; runtime `NOT_OBSERVED` | REUSE_ACCEPTED |
| Validation registry and the purpose runner | `scripts/validation/registry.json`, 42 entries; `scripts/qa.py` | `affected-surface-contract` | PASS in every staged QA of P13 | REUSE_ACCEPTED |
| Required checks | Remote `main` protection: `ci-summary`, `style-pr` (EVD-005) | GitHub Actions App `15368` | Matches `.github/rulesets/main-protection.md` | NO_CHANGE. The `independent-review` check, removed on 2026-11-03, is not restored |
| Semantic review | QUAL-R015 and QUAL-R020 in the quality policy; SPEC-0228 owns the read-only review boundary | The author's review for a low-risk change; an independent review is required only for medium and high risk | This change is low risk: a restriction-only rule that the current tree passes. The author reviewed it with focused checks | Kept separate from the GitHub checks |
| Current docs naming the retired route | AD-0007, GITOPS-R002, ONBOARD-R019, the bootstrap runbook, `gitops/README.md` | Document review | Each states the route is retired; none is stale | NO_CHANGE |
| Document disposition and the lifecycle reader | The document lifecycle policy (DOCLIFE rules) and `scripts/validate-document-lifecycle.py`; the deletion in SPEC-0241 used byte recovery at a fixed commit | `document-lifecycle` | PASS in staged QA | REUSE_ACCEPTED; no automatic archive enforcement was added |
| Cutover state | SPEC-0239 verdict `cutover_ready: false` | Document review | Unchanged; the Wiki build is not a cutover reason | NO_CHANGE |

Static PASS above is Git desired-state acceptance only. No Application
reconciliation, sync or rollback was observed.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- `P07-A03-exact-write-set.json` does not exist. The write set is the Plan's.
- The stale-blocker reconciliation found no conflicting residue text. The
  old blockers and FAIL rows of earlier Tasks stay as history with their
  resolving rows.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Reproduction (EVD-002, EVD-004), rule tests (EVD-003), required checks (EVD-005), cutover and desired-state review (EVD-006) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human P13-T02.md request of 2026-12-01 in this conversation for package llm-wiki-task-prompts-v6_1-2026-12-01, with the answer choosing the deny rule, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0243","SPEC-0243-PLAN-0001","SPEC-0243-TSK-0001"],"reviewed_spec_sha256":"28f5c58251885ff1e4f4976c8637ecddbbeb3bdbde3bf058e57a328400c97dd8","reviewed_plan_sha256":"4158952e3023a3942bbc761e6cc0398bc71b74b99062b7d06cda37798499b797","request_revision":"e74f1c705a181e1ed0334e3cae56ca64b5d20cd08b1f29f0cbcaf4ad740870d8","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current P13-T02 execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | `git archive fe9471c6` scratch copy plus a NetworkPolicy `allow-apps-egress-to-pg-router` (egress to 192.168.0.13:15432) | conftest 0.69.0 at `fe9471c6` | `bash scripts/validate-policy-gates.sh .` in the scratch copy | 0 | FAIL | 822 of 822 passed, so the retired port was accepted. Infrastructure contracts, manifests and external services also passed | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | New tests `test_network_policy_retired_pg_port_is_denied` and `test_network_policy_current_port_is_allowed`, before and after the rule | conftest 0.69.0 | `conftest verify --policy policy/conftest` | 0 | PASS | Before the rule: 17 of 18 passed, and the denial test failed. After it: 18 of 18 passed | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | The same scratch copy as EVD-002, with the new rules | conftest 0.69.0 | `bash scripts/validate-policy-gates.sh .` in the scratch copy | 1 | PASS | It printed `NetworkPolicy must not allow the retired PG HA port 15432 (ADR-0049): allow-apps-egress-to-pg-router`. On the repository tree: 952 of 952 passed | true | EVD-002 |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | GitHub branch protection of `main` on 2026-12-01 | `gh api` | `gh api repos/buenhyden/hy-home.k8s/branches/main/protection` | 0 | PASS | `required_status_checks.contexts`: `["ci-summary","style-pr"]`; no `independent-review` | true | none |
| EVD-006 | [AC-0003](../spec.md#criteria) | WORK-001 | review | SPEC-0239 Task at `fe9471c6`; this Task's validation table | Source read | Read the SPEC-0239 readiness verdict and check that every static result here is labelled as desired state | 0 | PASS | SPEC-0239 still records `cutover_ready: false`. Every runtime cell here is `NOT_OBSERVED`, and no reconciliation is claimed | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #373, head `e4712784` | GitHub Actions CI run 46561260987; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr (50 s), label, greeting and GitGuardian passed | true | none |

##### Resolution Links

EVD-004 closes EVD-002.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0243 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-005, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0243 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-006, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0243 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is completed.
- Hosted checks passed on `e4712784` (EVD-007).
- Reconciliation, sync and rollback stay unobserved.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria. The next prompt is P13-T03, the deployment `NOT_SELECTED`
handoff; it is not run here.

## 적용과 확인

### 적용 방법

Use the validation table to see each surface's check, and keep criteria
pending until the operator decides.

### 확인 기준

EVD-002 to EVD-006 are repository-static, local scratch or GitHub-read
evidence. No live cluster is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0243 Plan](../plan.md) |
| verifies | [SPEC-0243](../spec.md) |

### 외부 근거

The Spec lists the external sources.
