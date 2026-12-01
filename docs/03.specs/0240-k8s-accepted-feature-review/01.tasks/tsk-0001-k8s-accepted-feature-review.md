---
title: "K8s Accepted Feature Review Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0240-TSK-0001"
parent_ids: ["SPEC-0240-PLAN-0001"]
---

# Task: K8s Accepted Feature Review

## 문서 개요

### 목적과 독자

This Task records the P13-I01 execution, the per-feature review and its
evidence for the [Plan](../plan.md) and [Spec](../spec.md). The operator and
reviewers use it to separate reused acceptance, the one adaptation and what
stays unobserved.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the P13-I01 work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

The operator entered `prompts/kubernetes/P13-I01.md` from package
`llm-wiki-task-prompts-v6_1-2026-12-01` (`version: 6.1.0`) on 2026-12-01. The
request authorizes bounded implementation, verification and commit, push,
pull request and merge, and limits the work to P13-I01. Intake found branch
`main` at `cbde9cd161c4a4dbf93564a1ca9179b42f9bc941` with a clean worktree.
That is the same HEAD the package audited (its references 131 and 142).
Previously merged package work is not re-executed.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The current user P13-I01 message is the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the [Plan WORK-001](../plan.md#work-units) write scope.
- **Forbidden Paths**: forbidden are product manifests, charts and
  Applications, other repositories, the package directory and the other P13
  prompts.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery; no cluster is started.
- **Static Validation**: the six GitOps and contract gates, the contract
  test, and staged QA.
- **Live Validation**: none. Kubernetes deployment of the Wiki is
  `NOT_SELECTED`, so there is no sync or rollback to observe.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The package's output contract `P13-I01-accepted-feature-review.json` maps to
the table below. Each row is one `feature`. The table's columns correspond
to the contract fields as follows:

- *Original acceptance* carries `original_acceptance_id`, `accepted_version`
  and `original_receipt`.
- *Current evidence* carries `direct_acceptance_evidence` and
  `actual_search_scope`.
- *Gap and consumer* carries `verified_gap` and `changed_consumer`.

The common fields are the same for every row:

- `baseline_dataset`: the checkout `cbde9cd1`.
- `baseline_environment`: this host, Python 3.12.3 and kustomize v5.8.1,
  with schemas for Kubernetes 1.35.0.
- `metric`: the gate exit code and the reintroduction count of the retired
  route.
- `owner`: platform.

There is no performance metric, so `baseline_value` and `candidate_value`
apply only to the retired-route row (before: accepted; after: refused). The
package's `P13-I01-execution-record.json` maps to this Task's frontmatter,
the intake facts above and the Results.

| Feature | Original acceptance | Current evidence | Gap and consumer | Disposition | Reason or new acceptance |
| --- | --- | --- | --- | --- | --- |
| GitOps declarations (root Applications, AppProject, kustomize trees) | AD-0007 and ADR-0002; SPEC-0237 AC-0001, accepted 2026-11-24 | EVD-002: render PASS for all 13 targets, product-semantic PASS, no schema FAIL | none; Wiki deployment adds no Kubernetes consumer | REUSE_ACCEPTED | Same tree, tools and criteria as the accepted run |
| External Service and EndpointSlice joins (Valkey, Loki, Tempo, Alloy) | ADR-0049 from SPEC-0106 (recoverable from Git history) | EVD-002: `external-service-contracts` PASS; every endpoint is 192.168.0.13 | none; 192.168.0.13 is server B, which hosts hy-home.docker, matching the confirmed topology. No route to server A (192.168.0.22) exists or is needed | REUSE_ACCEPTED | Topology unchanged by the package |
| NetworkPolicy LAN egress and test isolation | SPEC-0229 EVD-088 and EVD-089 (live), SPEC-0237 AC-0002, accepted | EVD-002: policy gates, 828 of 828 tests passed; infrastructure contracts PASS | none | REUSE_ACCEPTED | The live boundary evidence is reused, not repeated |
| Retired PG HA/pg-router exclusion | ADR-0049 decision 2 | EVD-004: a synthetic `pg-router` Service and EndpointSlice (15432 to 192.168.0.13) passed all six gates | Verified gap: retirement held only by prose; reintroduction count 0 today but unguarded | ADAPT | New: Spec AC-0003, with write set and rollback in the Plan. Alternative (keep review-only) not selected because the gap is reproducible |
| Valkey ownership (`mng-valkey`, port 6379 to 26379) | ADR-0049 decision 1 | EVD-002 | none | NO_CHANGE | Not touched; the guard leaves port 26379 allowed |
| API currency | Kubernetes deprecation policy (RS-K8S-DEPRECATION) | EVD-003 | none: every core kind uses a GA `v1` API valid against the 1.35 schema. `external-secrets.io/v1beta1` matches the pinned chart 0.14.4. The k3s patch drift (`v1.35.0-k3s1`) is already recorded in research m0007 | NO_CHANGE | Upgrading is a new-technology change with no consumer failure and no baseline (AC-0002) |
| Document and check selection | SPEC-0237 AC-0003, accepted | Staged QA of this change | none | REUSE_ACCEPTED | Same selector and registry |
| Selective deployment, sync and rollback of the Wiki | none: never selected | Package references 112 and 134 | Not applicable: Wiki on Kubernetes is `NOT_SELECTED` | NO_CHANGE | Sync and rollback stay not run. Desired state in Git is not reported as observed cluster state |
| Performance | none | none | No same-data baseline exists | NO_CHANGE | ADAPT is not supported without a measurement (AC-0002) |

The adaptation adds four retired names and the 15432/15433 ports to the
existing checker. A matching Service, a selector Service or an EndpointSlice
appends one bounded diagnostic. The test was written first and failed
(EVD-005), and now passes (EVD-007). The repository reproduction now fails
as intended (EVD-006). The skill reference states the refusal.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The predecessor output `P13-L01-retirement-disposition.json` does not exist
  because P13-L01 has not run. It is not needed for this review: the
  retirement boundary used here is ADR-0049 itself.
- The guard covers only the reproduced Service and EndpointSlice surface. A
  NetworkPolicy egress rule to ports 15432/15433 is not checked. No such rule
  exists today, and adding one is P13-T02's static-contract scope.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Gates (EVD-002), API review (EVD-003), reproduction (EVD-004, EVD-006), regression (EVD-005, EVD-007) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human P13-I01.md request of 2026-12-01 in this conversation for package llm-wiki-task-prompts-v6_1-2026-12-01, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0240","SPEC-0240-PLAN-0001","SPEC-0240-TSK-0001"],"reviewed_spec_sha256":"3d7af74641286438a2262ccba55374fd87e573ba72d99bb2f88bf3acbebbf970","reviewed_plan_sha256":"f028d07286574ba6ede1fcca1cd216be68e71374e0009c2d8afcda15b8638970","request_revision":"e5c93b732e778b3e44f3bf7f145d9d8724491addc16b453c40509fe38647e841","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current P13-I01 execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Checkout `cbde9cd1`, unchanged tree | Python 3.12.3; kustomize v5.8.1; schemas k8s 1.35.0; conftest policies | `validate-service-endpoints.py --root .`; `validate-gitops-structure.sh`; `validate-k8s-manifests.sh .`; `validation/platform/assurance.py --root .`; `validate-policy-gates.sh .`; `validate-infrastructure-contracts.sh` | 0 | PASS | All six exited 0. Policy gates: 828 of 828 tests passed. Assurance: render PASS on 13 targets, product-semantic PASS, CRD kinds DEFER (no schema), live-observation DEFER | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-001 | review | Tracked YAML under `gitops`, `infrastructure`, `examples`, `policy`; `infrastructure/k3d/k3d-cluster.yaml`; root Applications | `git grep`; source card RS-K8S-DEPRECATION (read 2026-11-11, not re-read) | Count `apiVersion` values; read chart pins; search `192.168.0.22` | 0 | PASS | Core APIs are `v1`, `apps/v1`, `networking.k8s.io/v1`, `discovery.k8s.io/v1`, `rbac.authorization.k8s.io/v1` and `gateway.networking.k8s.io/v1`, with no beta core API. `external-secrets.io/v1beta1` (13 files) is served by the pinned chart 0.14.4. Istio `v1beta1` is used with Istio 1.25.2. No manifest addresses server A | true | none |
| EVD-004 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | `git archive cbde9cd1` scratch copy plus a synthetic `pg-router` Service and EndpointSlice (port 15432, 192.168.0.13, namespace `platform`) added to its kustomization | Checker at `cbde9cd1` | `python3 .agents/skills/external-service-contract-audit/scripts/validate-service-endpoints.py --root <scratch>` | 0 | FAIL | The retired route was accepted. The other five gates also exited 0 on the same copy (policy gates: 840 tests passed) | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | New `test_retired_postgres_route_cannot_return` before the checker change | Python 3.12.3 unittest | `python3 -m unittest tests.test_external_service_contracts` | 1 | FAIL | Four failures, `'retired' not found in '[]'`, as expected before the guard | true | none |
| EVD-006 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | Same scratch copy as EVD-004; changed checker | Working-tree checker | `python3 .agents/skills/external-service-contract-audit/scripts/validate-service-endpoints.py --root <scratch>` | 1 | PASS | Printed `[FAIL] external-services: retired postgres-ha/pg-router route (ADR-0049)`. The repository tree itself still prints PASS | true | EVD-004 |
| EVD-007 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | Changed checker and test | Python 3.12.3 unittest; Ruff | `python3 -m unittest tests.test_external_service_contracts` | 0 | PASS | All 15 tests ran OK. `ruff check` and `ruff format --check` were clean | true | EVD-005 |
| EVD-008 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #370, head `654917b5` | GitHub Actions CI run 46553324317; GitGuardian | Hosted pull request checks | 1 | FAIL | style-pr passed (1 min 41 s), and GitGuardian, label and greeting passed. ci-summary failed with `PR title does not match the reviewed message schema`, because the first title was not a Conventional Commit subject. The title was corrected through the REST API, but the re-run kept the original event's title. The next push revalidates the PR metadata; no code or document check failed | false | none |
| EVD-009 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #370, head `b007c9c2` | GitHub Actions CI run 46554771642; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label and GitGuardian passed with the corrected title; PR #370 merged as `92da4970` | true | none |

##### Resolution Links

EVD-006 closes EVD-004, and EVD-007 closes EVD-005.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-009 | User answer of 2026-12-01 in this session accepting the SPEC-0240 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-009 | User answer of 2026-12-01 in this session accepting the SPEC-0240 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-006, EVD-007, EVD-009 | User answer of 2026-12-01 in this session accepting the SPEC-0240 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is completed.
- Hosted checks: EVD-008 records the first run on `654917b5`. Its only failure was the PR title; EVD-009 records the passing run on the next head.
- Live sync, rollback and cluster observed state are not run, because Wiki
  deployment on Kubernetes is not selected.

#### Handoff

##### Promotion Receipt

P13I01-RETIRED-ROUTE: [ADR-0049](../../../02.architecture/02.decisions/0049-external-data-service-contract-alignment.md)
decision 2 stays the durable owner and is unchanged. The external-service
checker now enforces it (EVD-006), and the skill reference
`.agents/skills/external-service-contract-audit/references/external-service-contracts.md`
states the refused names and ports.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria. The package's other P13 prompts are not run here:

- P13-T01: current declarations survey.
- P13-L01: retirement disposition, the missing predecessor output.
- P13-T02: GitOps consumers and QA. It owns any NetworkPolicy port guard.
- P13-T03: the deployment `NOT_SELECTED` handoff.

Residual risk: the guard matches exact names and ports only. A renamed
route on another port would need review.

## 적용과 확인

### 적용 방법

Use the review table to reuse each feature's accepted evidence, and keep
criteria pending until the operator decides.

### 확인 기준

The evidence covers different trust boundaries:

- EVD-002, EVD-003, EVD-005 and EVD-007 are repository-static evidence.
- EVD-004 and EVD-006 are local scratch evidence.
- No live cluster is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0240 Plan](../plan.md) |
| verifies | [SPEC-0240](../spec.md) |

### 외부 근거

The [Kubernetes deprecation policy](https://kubernetes.io/docs/reference/deprecation-policy/)
is used through the package's dated source card.
