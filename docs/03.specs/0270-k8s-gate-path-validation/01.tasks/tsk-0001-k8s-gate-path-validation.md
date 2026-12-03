---
title: "K8s Gate Path Validation Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0270-TSK-0001"
parent_ids: ["SPEC-0270-PLAN-0001"]
---

# Task: K8s Gate Path Validation

## 문서 개요

### 목적과 독자

This Task records the P13-T02 work and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/hy-home.k8s/P13-T02.md`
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

- **Allowed Paths**: the Plan WORK-001 write scope; fixtures only in a
  temporary worktree.
- **Forbidden Paths**: the policy unless a fixture passes the gate,
  manifests, the live cluster, other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: the affected lane and its gates, profiles, links,
  lifecycle, Markdown lint and staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

Six NetworkPolicy fixtures were written outside the tree and placed one at a
time under `gitops/platform/network-policies/` in a temporary worktree of
`da9b6c50`, then moved back out; the worktree was removed clean. Each was
run through `scripts/validate-policy-gates.sh`, and the TCP range fixture
also through the full affected lane (`run-validation-lane.py --lane
affected` with that path), which selected and failed `policy-gates`.

| Fixture | Shape | `policy-gates` |
| --- | --- | --- |
| `fx-range-tcp` | TCP `port: 15000`, `endPort: 16000` to `192.168.0.13/32` | Refused: retired PG port 15432 and 15433 |
| `fx-range-udp` | UDP `port: 15433`, `endPort: 15440` to `192.168.0.13/32` | Refused: retired PG port 15433 |
| `fx-no-ports` | `192.168.0.13/32` with no `ports` key | Refused: all ports outside the cluster |
| `fx-empty-ports` | `192.168.0.13/32` with `ports: []` | Refused: all ports outside the cluster |
| `fx-no-peer-no-ports` | An egress rule with neither `to` nor `ports` | Refused: all ports outside the cluster |
| `fx-control-pods` | `10.42.0.0/16` with no `ports` | Passed |

`gitops-structure` also failed every run, the control included, because the
folder's `kustomization.yaml` did not list the fixture ("unreferenced
sibling manifest"); that refusal is independent of the policy. The full gate
already refuses every risky shape after SPEC-0267, so the policy is
NO_CHANGE.

The package's logical output `P13-T02-gitops-consumer-validation.json` maps
to this record and the table below; no JSON file is created.

| Item | Current evidence | Disposition |
| --- | --- | --- |
| GitOps consumers and validators | SPEC-0243 and SPEC-0268: assurance with no FAIL or UNSUPPORTED, external-service guard PASS | REUSE_ACCEPTED |
| Retired-port refusal | The fixtures above | NO_CHANGE; the v6.2 range and empty-ports follow-up is closed |
| Required checks | `main` requires `ci-summary` and `style-pr` | REUSE_ACCEPTED; the retired `independent-review` hosted check is not restored |
| Semantic review | QUAL-R015 and QUAL-R020 are active: author review for low risk, independent review where required | REUSE_ACCEPTED; an author review is never recorded as independent |
| Manual document disposition and lifecycle reader | SPEC-0243 and the current lifecycle policy | REUSE_ACCEPTED; no external approval service or automatic archive is added |
| Readiness | SPEC-0265 records `P17_READY: false` | Kept; neither this record nor the Wiki's non-selection changes it |
| Validation depths | Desired, render, schema and policy are static; live observation is DEFER | Kept apart; no static PASS is reported as reconciliation |

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- A fixture that passed the gate would have been a reproduced gap for the
  single policy writer; none did.
- The structure refusal of an unlisted file is a separate, correct gate and
  is not counted as a policy result.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | Gate path (EVD-002), readings (EVD-003) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/hy-home.k8s/P13-T02.md of package llm-wiki-v6_5; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0270","SPEC-0270-PLAN-0001","SPEC-0270-TSK-0001"],"reviewed_spec_sha256":"44f9e87e9e40cc1a2b3544d9b0d505983b51f7d81b6220354d253c72cdd5e2df","reviewed_plan_sha256":"69423c7da263b3cdca5330da1d301962255739c6e91f5c129fbc6e9c657de58e","request_revision":"56566066a007abd22ead2692173db5f74526391a55638730e793c853dfac349d","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Six fixtures in a temporary worktree of `da9b6c50` | Pinned validation venv; conftest 0.69.0 | `run-validation-lane.py --lane affected --paths-file <fx-range-tcp> --delimiter nul`; `validate-policy-gates.sh .` and `validate-gitops-structure.sh` per fixture | 1 | PASS | The lane selected and failed `policy-gates` for the TCP range fixture; the policy gate refused all five risky fixtures and passed the in-cluster control; `gitops-structure` refused each unlisted fixture; the worktree was removed clean | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Remote `main` protection; `docs/00.workspace/04.quality/quality.md`; SPEC-0243, SPEC-0265 and SPEC-0268 | GitHub CLI; reads | `gh api repos/buenhyden/hy-home.k8s/branches/main/protection/required_status_checks`; rule reads | 0 | PASS | Required checks `ci-summary` and `style-pr`; QUAL-R015 and QUAL-R020 active; `P17_READY: false` unchanged | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Package `llm-wiki-v6_7` prompt P13-T02; `main@1b38679b`; the diff since `ff836ab9` without Stage 03 and the schema files | Claude Code 2.1.335, `--restricted --safe-mode`, tools Read and Write with only Read allowed, no MCP, hooks disabled; model `claude-opus-5-5`, a fresh context that did not write the change | Independent review after the merges (QUAL-R015), because the changes of 2026-12-03 were merged without it; risk: medium for chart, validator and manifest changes, high for REQ-0004-NFR-0004 | none | PASS | Enforcement: `enforced`; source write: `denied` and the probe file unchanged. Verdict: request changes, 14 findings. Two were refuted (the schema files were left out of the packet; an unauthenticated 302 is the documented gateway answer), and twelve were fixed in the change that adds this row. No policy file changed since SPEC-0274 and its NetworkPolicy acceptance is reused; required checks are `ci-summary` and `style-pr`, and `independent-review` is not restored | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | The repair of the first review, before its merge | The same restricted Claude Code route in a second fresh context | Confirm the repair and look for new defects | none | PASS | Enforcement: `enforced`; source write: `denied`. Verdict: request changes, no BLOCK, 4 FIX and 3 NOTE, all in RUN-0014 and all applied before the merge. The last repairs were checked by the author, the shell syntax check and staged QA, not by a third review | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002 | User message of 2026-12-02 in this session accepting SPEC-0269, SPEC-0270 and SPEC-0271 AC-0001 and AC-0002 | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003 | User message of 2026-12-02 in this session accepting SPEC-0269, SPEC-0270 and SPEC-0271 AC-0001 and AC-0002 | user | platform | none |

##### Remaining Conditions

These remain:

- Live reconciliation, Ready and mTLS are not observed here.
- `P17_READY` stays false for the reasons in SPEC-0265.

#### Handoff

##### Promotion Receipt

None; no durable contract changed.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed. The next package input is the operator's
choice; this Task runs none.

## 적용과 확인

### 적용 방법

The lanes apply the policy on every manifest change.

### 확인 기준

All evidence is repository-static; no cluster was contacted.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0270 Plan](../plan.md) |
| verifies | [SPEC-0270](../spec.md) |

### 외부 근거

The Spec lists the sources.
