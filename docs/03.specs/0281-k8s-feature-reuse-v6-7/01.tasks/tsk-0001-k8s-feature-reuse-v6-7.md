---
title: "K8s Feature Reuse Review v6.7 Task"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0281-TSK-0001"
parent_ids: ["SPEC-0281-PLAN-0001"]
---

# Task: K8s Feature Reuse Review v6.7

## 문서 개요

### 목적과 독자

This Task records the P13-I01 evaluation of package `llm-wiki-v6_7` and its
evidence for the [Plan](../plan.md) and [Spec](../spec.md). The operator and
reviewers use it before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001. This Task owns the work state, results and
criterion decision.

## 내용 계약

### 입력과 전제

On 2026-12-03 the operator entered prompt `prompts/hy-home.k8s/P13-I01.md`
of package `llm-wiki-v6_7`, authorizing bounded work, verification and
commit, push, pull request and merge, and excluding a rerun of the eleven
earlier completed and merged prompts. Work starts at `main@ff836ab9` on
branch `claude/p13-i01-v6-7`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the
[Spec criterion](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: code, manifests, charts, the live cluster, other
  repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: platform assurance, the policy gates and tests, the
  external-service guard, the infrastructure contract script, profiles,
  links, lifecycle, Markdown lint and staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The package's logical output `P13-I01-accepted-feature-review.json` maps to
the table below; no JSON file is created. One row is one `feature`.
*Original acceptance* carries `original_acceptance_id`, `accepted_version`,
`accepted_environment` and `original_receipt`; *Current evidence* carries
`direct_acceptance_evidence`; *Changed consumer and gap* carries
`changed_consumer` and `verified_gap`; *Disposition* carries `disposition`,
`item_reuse_decisions`, `new_acceptance` and `not_selected_reason`.

Common fields: `baseline_dataset` and `current_source_digest` are
`ff836ab9`; `baseline_environment` is this host with Python 3.12.3,
kustomize v5.8.1 and conftest 0.69.0 (OPA 1.19.0); `metric` is the gate
result and the retired-route reintroduction count; `external_basis` is the
Kubernetes deprecation policy; `owner` is platform; `exact_write_set` and
`rollback` are in the Plan; `actual_search_scope` is `gitops`, `examples`,
`policy`, `scripts`, `infrastructure/argocd` and the delta
`5000db75..ff836ab9`; `consumer_contract_revision` is `ff836ab9`;
`runtime_input_role` is none, because no temporary document is a runtime
input. Durable semantic owners are the policy under `policy/conftest`, the
platform assurance, the external-service validator and its reference, and
`scripts/validate-infrastructure-contracts.sh`. No performance metric
exists, so `baseline_value` and `candidate_value` are not applicable.

The delta `5000db75..ff836ab9` holds SPEC-0280 and an `.env.example`
comment change. It touches no file under `policy/` or
`gitops/platform/network-policies/`; P13-L01 stays as SPEC-0267 accepted it.

| Feature | Original acceptance | Current evidence | Changed consumer and gap | Disposition |
| --- | --- | --- | --- | --- |
| GitOps declarations (root Applications, AppProject, kustomize trees) | SPEC-0268 AC-0001 at `2e115ed3`; SPEC-0240 | Assurance exit 0: 47 PASS, 37 DEFER, 17 SKIPPED, 1 NOT_APPLICABLE, no FAIL (EVD-002) | SPEC-0280 added the istiod `defaultProviders.metrics` value, accepted there; no gap | REUSE_ACCEPTED |
| External Service and EndpointSlice joins | SPEC-0268; ADR-0049 | External-service guard PASS; contract script PASS (EVD-002) | SPEC-0280 lets Argo CD manage the `platform-external-services` EndpointSlices, accepted there with a live Synced reading; the static joins are unchanged; no gap | REUSE_ACCEPTED |
| NetworkPolicy retired-port refusal, port range, all-ports and protocol-only, peer and selector scope | SPEC-0267, SPEC-0270, SPEC-0274 | Policy tests 25 of 25 and gate 1224 of 1224 (EVD-002) | No policy or NetworkPolicy file changed since `5000db75`; no new counterexample | REUSE_ACCEPTED; nothing handed to P13-T02 |
| Retired PG HA/pg-router exclusion | SPEC-0268 | Reintroduction count 0; the only name match is the retirement note at `gitops/README.md:102` (EVD-002) | none | REUSE_ACCEPTED |
| External Valkey ownership | ADR-0049 | Argo CD and app egress on 26379 (EVD-002) | none | NO_CHANGE |
| API currency: Istio 1.31.4 | SPEC-0268 | Pinned in Git; upstream lists 1.31 as supported on Kubernetes 1.32 to 1.37 (EVD-002, EVD-003) | none | NO_CHANGE |
| API currency: cert-manager v1.17.2 and ESO 0.17.0 | SPEC-0268 | Pinned in Git (EVD-002); both minors are past upstream end of life and list Kubernetes support only up to 1.33, while the cluster image is 1.35 (EVD-003) | Support ended; no functional failure is recorded | IMPLEMENT_GAP defined under Remaining Conditions, not implemented here |
| Document and check selection | SPEC-0268 | Staged QA of this change | none | REUSE_ACCEPTED |
| Selective Wiki deployment, sync and rollback | none | none | Not applicable | NOT_SELECTED (SPEC-0244, SPEC-0271); sync and rollback not run |
| Performance | none | none | No same-data baseline | NO_CHANGE; no improvement claimed (ADAPT evidence absent) |

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- A newer chart or API version alone is no reason to change; every change
  needs a verified gap or a same-baseline gain.
- `remaining_actual_acceptance`: live sync, rollback, Ready and mTLS stay
  with their runtime owners and are not observed here. P17 readiness
  (SPEC-0265 EVD-007) and the Codex live-refusal named limit stay as
  recorded; this Task starts no P17.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | Current readings (EVD-002) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-03 in this conversation entering prompts/hy-home.k8s/P13-I01.md of package llm-wiki-v6_7; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0281","SPEC-0281-PLAN-0001","SPEC-0281-TSK-0001"],"reviewed_spec_sha256":"7de0f39b8b4269bc80f87594d410cfde0d69555682a8989227ac3bf52c7cc726","reviewed_plan_sha256":"7505c5ca714f914dba5784a38c8a3bf2f6d19c67800aff0aba031e0ee53ce249","request_revision":"467391bbc2d1337aa6bd9d03f1b2b84daf6e11e729282f5790712c3b4f352ce6","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | The tree at `ff836ab9` | Validation venv Python 3.12.3; kustomize v5.8.1; conftest 0.69.0 | `assurance.py --root .`; `validate-service-endpoints.py --root .`; `conftest verify --policy policy/conftest`; `scripts/validate-policy-gates.sh`; `scripts/validate-infrastructure-contracts.sh`; `git diff 5000db75 HEAD`; reads of the chart pins and egress rules | 0 | PASS | Assurance 47 PASS, 37 DEFER, 17 SKIPPED, 1 NOT_APPLICABLE, no FAIL; guard PASS; 25 of 25 policy tests; 1224 of 1224 policy checks; contract script PASS; retired-route reintroduction 0; no policy or NetworkPolicy change in the delta | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | Upstream support pages read on 2026-12-03; `infrastructure/k3d/k3d-cluster.yaml` | Web pages read through a sub-agent | Read the cert-manager, Istio and ESO support tables | none | PASS | cert-manager 1.17: end of life 2025-10-07, Kubernetes 1.29 to 1.33. ESO 0.17: end of life 2025-07-17, Kubernetes 1.33. Istio 1.31: supported, expected end March 2027. Cluster image k3s v1.35.0 | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User answer of 2026-12-03 in this session accepting SPEC-0281 AC-0001 on the corrected table | user | platform | none |

##### Remaining Conditions

These remain:

- An earlier acceptance of 2026-12-03 was given on a table that wrongly stated
  no support gap. It was not carried over; the user accepted the corrected
  table the same day.
- The user chose to start the chart support increment. It runs in its own
  package.
- Live sync, rollback, Ready and mTLS are not observed here.

The support gap becomes one increment, which needs its own request:

| Item | Definition |
| --- | --- |
| Gap | cert-manager 1.17 ended on 2025-10-07 and ESO 0.17 on 2025-07-17. Neither gets upstream fixes, and Kubernetes 1.35 is outside both supported ranges. No recorded decision accepts this. |
| Keep the pins | No change risk now; security and compatibility fixes stay unavailable. |
| Move to a supported minor (recommended) | cert-manager lists 1.20 and 1.21; ESO supports only its newest minor, listed as 2.15 with Kubernetes 1.37. The breaking changes between the pins and these lines, and ESO on 1.35, are unknown and are read first. |
| Proposed criteria | The chosen minors are supported upstream and work on the cluster's Kubernetes version; charts render and every gate passes; after sync, certificates stay Ready and ExternalSecrets stay SecretSynced. |
| Write set | `gitops/apps/root/platform-cert-manager-app.yaml`, `gitops/apps/root/platform-external-secrets-operator-app.yaml`, manifests a breaking change requires, and runbook 0003. |
| Rollback | Revert the pin. CRD storage versions and a backup are checked first, because a CRD change may not revert with the chart. |
| Approval | Both Applications sync automatically, so a merge changes the live cluster. |

Other chart versions (Kiali, Rollouts, Traefik, Headlamp) were not checked
for support; their support status is unknown.

The package's acceptance cases read as follows:

| Case | Reading |
| --- | --- |
| AC-P13-I01-01, R64-P13-I01-01 | Met: valid acceptances are reused, and only the support gap is new. |
| AC-P13-I01-02, AC-P13-I01-05 | Met: no performance gain is claimed without a same-data baseline. |
| AC-P13-I01-03 | Met as a definition: alternatives, criteria, write set and rollback are stated; nothing is implemented. |
| AC-P13-I01-06 | Met: no earlier PASS is copied as a new result. |
| R64-P13-I01-02 | This change adds no durable-document dependency on a temporary package. SPEC-0280 had added plain-text Spec or ADR identifiers to `.env.example`, `gitops/README.md` and runbooks 0001, 0003 and 0009; the P17 owner's rewrite set covers such identifiers (SPEC-0274). P17 readiness was not re-evaluated. |
| R65-P13-I01-01 | Met: no policy or NetworkPolicy change, so nothing goes to P13-T02. |

#### Handoff

##### Promotion Receipt

None; no durable contract changed.

##### Next Owner

The platform owner moves this Task to completed after its first record
merges, and runs the chart support increment in its own package. The next
package input is the operator's choice; this Task runs none.

## 적용과 확인

### 적용 방법

The operator reads the evaluation table before the later P13 inputs.

### 확인 기준

All evidence is repository-static; no cluster was contacted.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0281 Plan](../plan.md) |
| verifies | [SPEC-0281](../spec.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [cert-manager releases](https://cert-manager.io/docs/releases/) | Support status (EVD-003) |
| [ESO stability and support](https://external-secrets.io/latest/introduction/stability-support/) | Support status (EVD-003) |
| [Istio supported releases](https://istio.io/latest/docs/releases/supported-releases/) | Support status (EVD-003) |
