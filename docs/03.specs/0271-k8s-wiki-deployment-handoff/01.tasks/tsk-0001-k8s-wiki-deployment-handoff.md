---
title: "K8s Wiki Deployment Handoff Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0271-TSK-0001"
parent_ids: ["SPEC-0271-PLAN-0001"]
---

# Task: K8s Wiki Deployment Handoff

## 문서 개요

### 목적과 독자

This Task records the P13-T03 disposition, the durable handoff and their
evidence for the [Plan](../plan.md) and [Spec](../spec.md). The operator and
reviewers use it before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/hy-home.k8s/P13-T03.md`
of package `llm-wiki-v6_5`, authorizing bounded work, verification and
commit, push, pull request and merge. Work starts at `main@da9b6c50`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the two
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: manifests, charts, the live cluster, other
  repositories including the Wiki.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: profiles, links, lifecycle, Markdown lint and
  staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The package's logical output `P13-T03-kubernetes-deployment-disposition.json`
maps to the table below; no JSON file is created.

| Field | Value |
| --- | --- |
| `selected`, `kubernetes_selection_status` | false; `NOT_SELECTED_FOR_CURRENT_SCOPE`, reused from SPEC-0244 and stated in REQ-0004-IF-0002 |
| `decision_ref`, `not_selected_reason` | The user's placement: the Wiki runs on server B under Docker and calls server A's existing Ollama; no Kubernetes need exists in the current scope |
| `wiki_host_fixed` | Server B, Linux 192.168.0.13, Docker |
| `owner_task` | P13-T03; a later deployment request reopens it |
| `git_revision`, `current_source_digest` | Desired state at the merge commit of this change; the read policy is the REQ-0004 blob at that commit (SPEC-0269) |
| `external_database_contract` | No Kubernetes database interface; host-loopback PostgreSQL stays outside Kubernetes, and the retired PG route stays retired and refused (SPEC-0267, SPEC-0270) |
| `network_policy`, `secret_refs` | The current platform policies and ESO references; nothing is added for the Wiki |
| `conditionally_inapplicable_fields` | `namespace`, `image_digest`, `manifest_paths`, `ingress_policy`, `cluster_scope`, `sync_receipt`, `rollback_receipt`: NOT_APPLICABLE until a later request selects a Kubernetes deployment with an exact cluster, namespace and permission |
| `runtime_verdict` | NOT_OBSERVED; no approved cluster observation |
| `item_reuse_decisions` | Non-selection: REUSE_ACCEPTED (SPEC-0244); read contract: REUSE with the new policy digest (SPEC-0269); consumer validation: REUSE (SPEC-0243, SPEC-0270) |
| `durable_semantic_owner`, `consumer_contract_revision` | REQ-0004 4.1.0 |
| `runtime_input_role` | The Wiki reads only the allowlisted files at a fixed commit; no temporary document is a runtime input |

Handoff to the Wiki work, durable owners only (SPEC-0244 named AD-0007,
SPEC-0242 and SPEC-0241, which leave at P17):

- the read contract and the non-selection: REQ-0004-IF-0002 in
  `docs/01.requirements/0004-current-local-gitops-platform.md`, version 4.1.0;
- the external service interfaces: REQ-0004-FR-0003, `gitops/README.md` and
  `.agents/skills/external-service-contract-audit/references/external-service-contracts.md`;
- the retired-route refusal: `policy/conftest/kubernetes.rego` and the
  external-service validator.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The deployment fields stay not applicable rather than holding empty or
  invented success values.
- `remaining_actual_acceptance`: the ESO and Istio live observations, K8s
  native runs and scheduled work stay with their runbook owners.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | Readings and checks (EVD-002) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/hy-home.k8s/P13-T03.md of package llm-wiki-v6_5; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0271","SPEC-0271-PLAN-0001","SPEC-0271-TSK-0001"],"reviewed_spec_sha256":"a7cf1660de07149990ff11370d1378f7f73a1de740691c28e1f25e1d08ba6118","reviewed_plan_sha256":"3d888ffc9feeeebf01f821e02f974f999c8086450a6e3d3a4dd62d4e9fbad4a2","request_revision":"bd1d3ea43de253b8d27a2e857f20bf7a2fbcf9930ad4e74bd3d1f9aced265bf1","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | The tree at `da9b6c50` with SPEC-0270 | Pinned validation venv; reads | `validate-links-and-owners.py`, `validate-markdown-profiles.py --mode strict`, `validate-document-lifecycle.py --mode staged`; markdownlint; reads of REQ-0004, `gitops/README.md`, the external-service reference and the policy | 0 | PASS | Checks pass; REQ-0004 4.1.0 states the non-selection and the policy digest; the named durable owners exist; no Wiki object exists under `gitops/` | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Package `llm-wiki-v6_7` prompt P13-T03; the tree after `main@1b38679b`; `k3d-hyhome`, read-only, 2026-12-03 | Git search; `kubectl` | Search the declarations and the cluster for Wiki and Kafka objects; compare the handoff documents with the declared external services | 0 | PASS | REUSE_ACCEPTED: the Wiki on Kubernetes stays NOT_SELECTED and Kafka stays NOT_SELECTED_INITIAL_RELEASE; no Wiki, Kafka or Strimzi object is declared or running. Kafka cases: applicability KAFKA_SELECTED, execution NOT_RUN, SKIPPED_NOT_SELECTED; not a PASS. `gitops/README.md` now lists all five OpenBao paths and the Tempo and Alloy interfaces. The durable contract is REQ-0004 4.2.0 | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Package `llm-wiki-v6_11` prompt P13-T03, whose audit pins `main@69f1255f` as unchanged; `k3d-hyhome`, read-only, 2026-12-10 about 14:41Z | Git search; `kubectl get` | Search the declarations and the cluster for Wiki, Kafka, Strimzi and retired PostgreSQL objects; compare the new connector and host cases with REQ-0004-IF-0002 | 0 | PASS | REUSE_ACCEPTED, NO_CHANGE: the Wiki on Kubernetes stays NOT_SELECTED_FOR_CURRENT_SCOPE, with no Wiki, Kafka or Strimzi object declared or running. The server B endpoint `192.168.0.13` is unchanged and IF-0002 already uses the A/B name. The external-connector case adds no Kubernetes duty: the Wiki owns its connectors, and a placement grants no source permission beyond IF-0002. Deployment cases stay NOT_APPLICABLE and NOT_RUN; ESO and Istio live checks stay with their runbook owners | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004 | User message of 2026-12-02 in this session accepting SPEC-0269, SPEC-0270 and SPEC-0271 AC-0001 and AC-0002; user message of 2026-12-11 in this session accepting the llm-wiki v6.11 rebinding in EVD-004 | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004 | User message of 2026-12-02 in this session accepting SPEC-0269, SPEC-0270 and SPEC-0271 AC-0001 and AC-0002; user message of 2026-12-11 in this session accepting the llm-wiki v6.11 rebinding in EVD-004 | user | platform | none |

##### Remaining Conditions

These remain:

- The Wiki work adopts the durable owners and the policy digest in its own
  repository.
- Live cluster state is not observed here.
- Audit of 2026-12-02 (SPEC-0274): the `.agents/` reference and the
  external-service validator named in the handoff above lie outside the
  REQ-0004-IF-0002 read allowlist; the Wiki's readable owners are
  REQ-0004-IF-0002 and FR-0003, `gitops/README.md`, `infrastructure/README.md`
  and `policy/conftest/kubernetes.rego`.

#### Handoff

##### Promotion Receipt

None; the durable owners already state the contract.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed. This is the last P13 input for this
repository in the package; this Task runs no other.

## 적용과 확인

### 적용 방법

The Wiki work reads the durable owners at each new source revision.

### 확인 기준

All evidence is repository-static; no cluster was contacted.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0271 Plan](../plan.md) |
| verifies | [SPEC-0271](../spec.md) |

### 외부 근거

The Spec lists the sources.
