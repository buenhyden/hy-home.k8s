---
title: "K8s Feature Reuse Recheck Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0268-TSK-0001"
parent_ids: ["SPEC-0268-PLAN-0001"]
---

# Task: K8s Feature Reuse Recheck

## 문서 개요

### 목적과 독자

This Task records the P13-I01 evaluation and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001. This Task owns the work state, results and
criterion decision.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/hy-home.k8s/P13-I01.md`
of package `llm-wiki-v6_5`, authorizing bounded work, verification and
commit, push, pull request and merge. Work starts at `main@2e115ed3` on
branch `claude/p13-i01-review`.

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
- **Static Validation**: platform assurance, the policy gate and tests, the
  external-service guard, profiles, links, lifecycle, Markdown lint and
  staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The package's logical output `P13-I01-accepted-feature-review.json` maps to
the table below; no JSON file is created. One row is one `feature`.
*Original acceptance* carries `original_acceptance_id`, `accepted_version`
and `original_receipt`; *Current evidence* carries
`direct_acceptance_evidence`; *Gap* carries `verified_gap` and
`changed_consumer`; *Disposition* carries `disposition`,
`item_reuse_decisions`, `new_acceptance` and `not_selected_reason`. Common
fields: `baseline_dataset` and `current_source_digest` are `2e115ed3`;
`baseline_environment` is this host with Python 3.12.3, kustomize v5.8.1 and
conftest 0.69.0; `metric` is the gate result and the retired-route
reintroduction count; `owner` is platform; `exact_write_set` and `rollback`
are in the Plan; `actual_search_scope` is `gitops`, `examples`, `policy`,
`scripts` and `.agents`. No performance metric exists, so `baseline_value`
and `candidate_value` are not applicable. Durable semantic owners are the
policy, the platform assurance, the external-service validator and its
reference; no temporary document is a runtime input.

| Feature | Original acceptance | Current evidence | Gap | Disposition |
| --- | --- | --- | --- | --- |
| GitOps declarations (root Applications, AppProject, kustomize trees) | SPEC-0240 at `cbde9cd1`; SPEC-0237 AC-0001 | Platform assurance exit 0: 47 PASS, 37 DEFER, 17 SKIPPED, 1 NOT_APPLICABLE, no FAIL or UNSUPPORTED (EVD-002) | none | REUSE_ACCEPTED |
| External Service and EndpointSlice joins | SPEC-0240; ADR-0049 | External-service guard PASS (EVD-002) | none | REUSE_ACCEPTED |
| NetworkPolicy exact-port retired-port refusal | SPEC-0243 | Policy tests 22 of 22 and gate 936 of 936 (EVD-002) | The range and all-ports candidate was reproduced at the policy level and closed in SPEC-0267; no live exposure is claimed | REUSE_ACCEPTED; the candidate is IMPLEMENT_GAP done in SPEC-0267; the full selector run stays with P13-T02 (VERIFY_REMAINING) |
| Retired PG HA/pg-router exclusion | SPEC-0240 adaptation, accepted | Guard PASS; reintroduction count 0 (EVD-002) | none | REUSE_ACCEPTED |
| External Valkey ownership | ADR-0049 | Argo CD and app egress on 26379 (EVD-002) | none | NO_CHANGE |
| API currency | SPEC-0240 recorded ESO 0.14.4 `v1beta1` and Istio 1.25.2 | Charts pinned at ESO 0.17.0 and Istio 1.31.4; ESO manifests on `v1`; Istio `v1beta1` served and not deprecated (SPEC-0267) | none: the move was made by SPEC-0245 to SPEC-0247 and ADR-0066, not by this Task | NO_CHANGE; the earlier text is history and is not reverted |
| Document and check selection | SPEC-0237 AC-0003 | Staged QA of this change | none | REUSE_ACCEPTED |
| Selective Wiki deployment, sync and rollback | none | none | Not applicable | NOT_SELECTED (SPEC-0244); sync and rollback not run |
| Performance | none | none | No same-data baseline | NO_CHANGE; no improvement claimed |

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- A newer chart or API version alone is no reason to change; every change
  needs a verified gap or a same-baseline gain.
- `remaining_actual_acceptance`: live sync, rollback, Ready and mTLS stay
  with their runtime owners and are not observed here.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | Current readings (EVD-002) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/hy-home.k8s/P13-I01.md of package llm-wiki-v6_5; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0268","SPEC-0268-PLAN-0001","SPEC-0268-TSK-0001"],"reviewed_spec_sha256":"7d544cde5396af3727abbc205204f12c2186ba0b2e7d60c28c9d69bf99404b2b","reviewed_plan_sha256":"29c0466d9e91b672db6e0b135188c8ce3387457ce17489040e09f1ca0ecafce4","request_revision":"32548e0541f3a8fcbabf765a77c6db54d199990a851d5f20f54b90dde2c8340e","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | The tree at `2e115ed3` | Pinned validation venv; kustomize v5.8.1; conftest 0.69.0 | `scripts/validation/platform/assurance.py --root .`; `validate-service-endpoints.py --root .`; `conftest verify --policy policy/conftest`; `conftest test --policy policy/conftest --all-namespaces` over `gitops` and `examples`; reads of the chart pins and egress rules | 0 | PASS | Assurance exit 0 with 47 PASS, 37 DEFER, 17 SKIPPED, 1 NOT_APPLICABLE and no FAIL or UNSUPPORTED; guard PASS; 22 of 22 policy tests; 936 of 936 policy checks; ESO 0.17.0, Istio 1.31.4, cert-manager v1.17.2 | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002 | User answer of 2026-12-02 in this session accepting SPEC-0267 AC-0001 and AC-0002 and SPEC-0268 AC-0001 | user | platform | none |

##### Remaining Conditions

These remain:

- The full selector validation of the range candidate stays with P13-T02.
- Live sync, rollback, Ready and mTLS are not observed here.

#### Handoff

##### Promotion Receipt

None; no durable contract changed.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed. The next package input is the
operator's choice; this Task runs none.

## 적용과 확인

### 적용 방법

The operator reads the evaluation table before the later P13 inputs.

### 확인 기준

All evidence is repository-static; no cluster was contacted.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0268 Plan](../plan.md) |
| verifies | [SPEC-0268](../spec.md) |

### 외부 근거

The Spec lists the sources.
