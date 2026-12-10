---
title: "K8s Read Contract Binding Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0269-TSK-0001"
parent_ids: ["SPEC-0269-PLAN-0001"]
---

# Task: K8s Read Contract Binding

## 문서 개요

### 목적과 독자

This Task records the P13-T01 work, the source-boundary record and its
evidence for the [Plan](../plan.md) and [Spec](../spec.md). The operator and
reviewers use it before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/hy-home.k8s/P13-T01.md`
of package `llm-wiki-v6_5`, authorizing bounded work, verification and
commit, push, pull request and merge. Work starts at `main@529b313e`.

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
  repositories including the Wiki collector.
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

REQ-0004-IF-0002 already met the read contract the package asks for: one
fixed `main` commit, the allowlist (`gitops/`, `infrastructure/`, `policy/`,
`examples/`, `docs/00.workspace`, `docs/01.requirements`,
`docs/05.operations`, `docs/90.references`), the exclusions (`secrets/`,
`.secrets.baseline`, `docs/02.architecture`, `docs/03.specs`,
`docs/98.archive`, `docs/99.templates`, `CHANGELOG.md`, ignored paths),
desired-state labelling, observation only from an approved observation, no
retired or loopback endpoint and no Kubernetes object. It lacked the source
policy digest; IF-0002 now binds the policy by the Git blob ID of the
requirement file at the fixed commit, and REQ-0004 moves to 4.1.0.

The package's logical output `P13-T01-kubernetes-source-boundary.json` maps
to this record; no JSON file is created:

- `source_ref`: `main`; `source_sha` and `current_source_digest`: the merge
  commit of this change and the REQ-0004 blob at it, read again at each new
  revision.
- `allowed_paths` and `knowledge_source_policy`: REQ-0004-IF-0002.
- `desired_resources`: 99 declared objects of 23 kinds under `gitops/`,
  including 21 Argo CD Applications, labelled desired with the commit.
- `retired_resources`: the `postgres-ha`/`pg-router` route on 15432/15433
  and host-loopback endpoints, refused by the external-service validator and
  the policy (SPEC-0267); never presented as endpoints.
- `active_consumers` and `external_dependencies`: EndpointSlices to
  `192.168.0.13` for Loki 3100, Tempo 3200, Alloy 4317 and 4318, and Valkey
  26379; Valkey stays an external service with its own runtime owner.
- `observed_cluster`, `observed_at` and `observation_permission`: none;
  unobserved, never reported as running.
- `deployment_selected`: false; the Wiki on Kubernetes is NOT_SELECTED
  (SPEC-0244).
- `durable_semantic_owner` and `consumer_contract_revision`: REQ-0004 4.1.0;
  `runtime_input_role`: the collector's only K8s input is IF-0002 and the
  allowlisted files.
- `item_reuse_decisions`: SPEC-0242's audit and the SPEC-0240 to SPEC-0244
  results are reused; the earlier AD-0007 allowlist that included
  `docs/02.architecture` is history, not the current policy.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The digest is the Git blob ID, which Git already computes, so the
  collector needs no new tool to bind it.
- The plain-text AD-0007, the Archived Lineage section, the member-ID
  transfer note and the decision-log line in REQ-0004 stay for the P17
  owner; the link-type references were already removed by C06.
- `remaining_actual_acceptance`: the collector adopting the digest and
  reading under IF-0002 is observed only in its own repository.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | Readings and checks (EVD-002) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/hy-home.k8s/P13-T01.md of package llm-wiki-v6_5; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0269","SPEC-0269-PLAN-0001","SPEC-0269-TSK-0001"],"reviewed_spec_sha256":"99b12a0413e5dd5de658a5a5ee170a05a279f74154db9cae845179db4dd34045","reviewed_plan_sha256":"0cd841b11dfcbbdf093df5bb5eda4acd30d9f950e076d6c547b728062c22fdee","request_revision":"867425f42a91a4db646c7941163abc9ff64ce30a058de0e57f882f3f0a8df9a4","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | The tree at `529b313e` with this change; REQ-0004 | Pinned validation venv; Python YAML reads | `validate-links-and-owners.py`, `validate-markdown-profiles.py --mode strict`, `validate-document-lifecycle.py --mode staged`; markdownlint; reads of the `gitops/` objects and EndpointSlices; the pending-reference list | 0 | PASS | Checks pass; IF-0002, criterion 06 and its trace row name the policy blob ID; 99 objects of 23 kinds and 21 Applications; four EndpointSlices to `192.168.0.13`; no retired route; REQ-0004 is not a pending-reference source | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Package `llm-wiki-v6_7` prompt P13-T01; `main@19af2338`; REQ-0004 4.2.0, policy blob `bb171989` | Python with ruamel.yaml; `rtk proxy grep` | Compare the declared objects with every allowlisted text that names an external service or a database port | 0 | PASS | REUSE_ACCEPTED: REQ-0004-IF-0002 still holds the contract. Desired: 86 objects of 22 kinds, 21 Applications. External services at `192.168.0.13`: Tempo 3200, Alloy 4322, Valkey 26379; Loki 3100 left with ADR-0069. One text, `examples/sample-app/README.md`, presented the retired PostgreSQL route as allowed egress; it is corrected and a contract check refuses its return. Observed state is separate: `k3d-hyhome`, read-only, 2026-12-03 about 09:16Z, recorded in RUN-0003. Wiki deployment stays NOT_SELECTED; the collector's reading is not observed | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Package `llm-wiki-v6_11` prompt P13-T01, whose audit pins `main@69f1255f` as unchanged; REQ-0004 4.2.0, policy blob `bb171989`; `k3d-hyhome`, read-only, 2026-12-10 about 14:41Z | Python YAML reads; `git diff`; `kubectl get` | Compare the allowlisted paths between `19af2338` and `69f1255f`; count the declared objects; list the cluster's Applications and EndpointSlices | 0 | PASS | REUSE_ACCEPTED, NO_CHANGE: the policy blob is unchanged, and the allowlisted changes (OpenBao paths and observability interfaces in `gitops/README.md`, sync retry refresh, a removed Azure example Vault endpoint) add no source path or endpoint. Desired: 86 objects of 22 kinds, 21 Applications; EndpointSlices to `192.168.0.13` for Tempo 3200, Alloy 4322 and Valkey 26379. Observed separately: 22 Applications Synced and Healthy, the same three EndpointSlices, no retired route. IF-0002 already names server B, Linux 192.168.0.13; Wiki deployment stays NOT_SELECTED; the collector's reading is not observed | true | none |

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

- The Wiki collector binds the commit and the policy blob ID in its own
  repository (consumer P07-A01).
- The cluster stays unobserved; desired state is not reported as running.
- P17 removes the plain-text AD-0007, Archived Lineage and member-transfer
  mentions in REQ-0004.

#### Handoff

##### Promotion Receipt

PROMO-001: REQ-0004 4.1.0 states the policy digest in IF-0002.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed; the collector owner adopts the digest.
The next package input is the operator's choice; this Task runs none.

## 적용과 확인

### 적용 방법

The collector applies the contract at each new source revision.

### 확인 기준

All evidence is repository-static; no cluster was contacted.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0269 Plan](../plan.md) |
| verifies | [SPEC-0269](../spec.md) |

### 외부 근거

The Spec lists the sources.
