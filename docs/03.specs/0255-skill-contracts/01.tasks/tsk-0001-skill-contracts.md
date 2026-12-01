---
title: "Skill Contracts Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0255-TSK-0001"
parent_ids: ["SPEC-0255-PLAN-0001"]
---

# Task: Skill Contracts

## 문서 개요

### 목적과 독자

This Task records the C03A-SKILLS work and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0004. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator entered prompt `prompts/k8s/C03A-SKILLS.md` of
package `workspace_governance_precutover_3_2_0_20261201`, authorizing
bounded work, verification and commit, push, pull request and merge. Work
starts at `main@f52bb551` on branch `claude/c03a-skills`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the four
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: skill frontmatter, sidecars, symlinks, templates,
  validators and other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: the governance, profile, link, endpoint and
  Markdown checks, and staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The parent corrected the probability formulas of the rca-methodology
reference and delegated three units in one message to native children of
this session, with disjoint write sets:

- Child 1 (`ab35c3513bbc26658`) mapped ops-runbook to the runbook payload
  (Trigger and Scope, Preflight, Procedure, Verification, Escalation),
  incident-postmortem to Actions > Prevention, Owners and Checks and Review
  Decision, and risk-report to the Plan template's Risks and Mitigations
  heading; it removed the `_workspace` scratch rule in favour of QUAL-R025.
- Child 2 (`af32fd02987ac3adf`) replaced Archived Lineage citation, retired
  ID reservation, Git recovery as a deletion precondition, the P17-confusable
  repair wording and the ADR-0049 reference with current owners.
- Child 3 (`a551ce460c4b591d7`) stated Secret `list`/`watch` value exposure,
  conditional immutability and rotation, and mirrored-request side effects,
  with official sources.
- The parent removed a `_workspace` research-file citation from child 3's
  result, checked every cited heading and owner, and ran the checks.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The endpoint validator keeps its `ADR-0049` diagnostic string: the prompt
  limits this change to skill text, and the refusal itself is unchanged.
- No ESO link was added; no listed source names one.
- docs-stage-routing, execution-plan, gitops-workflow, k8s-validate and
  knowledge-map have no current consumer change and stay as they are.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | PASS | Read review (EVD-002), checks (EVD-003), native observation (EVD-004) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation entering prompts/k8s/C03A-SKILLS.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0255","SPEC-0255-PLAN-0001","SPEC-0255-TSK-0001"],"reviewed_spec_sha256":"e59ed5cad028d2a645a9935402102ef233a6ba38c90d01849b2a2850f4ee1bc2","reviewed_plan_sha256":"9b93c12d92ffb5edb48d5c8425693922c8df6895c679cf2a7324de95048629b7","request_revision":"368c0a16ea0d829172390541e3ef82a0bfdae317dcf2f5ae29a738b1f464b146","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | The twelve changed skills and references | Heading search in the runbook, postmortem and Plan templates; owner reads; skill text search | `grep` for each cited heading; reads of AD-0007, REQ-0004-FR-0003 and `gitops/platform/external-services/`; `git grep` for the stale phrases | 0 | PASS | All 17 cited headings exist once; Risks and Mitigations is an H6, not the H4 the skill named; each redirected owner says what the skill claims; no skill names `_workspace`, a retired ID rule, Git recovery as a precondition, the old section lists or `ADR-0049`, and one remaining Archived Lineage mention forbids its use as canon | true | none |
| EVD-003 | [AC-0004](../spec.md#criteria) | WORK-001 | automated | Working tree | Pinned validation venv; markdownlint-cli2 | `validate-agent-governance.py`; `validate-markdown-profiles.py`; `validate-links-and-owners.py`; `validate-service-endpoints.py`; `markdownlint-cli2` on the changed files | 0 | PASS | 17 skills, 51 projections and the symlinks pass; no profile or link violation; the endpoint joins pass; no Markdown error | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Claude Code session `7ee93fb0-68d8-4fad-ac9b-8c7ce7fcb9cc` on 2026-12-01; the provider's subagent transcripts and metadata | Claude Code native Agent delegation | Three units delegated in one message; first and last record times read from the provider's `subagents/agent-<id>.jsonl` | 0 | PASS | Children `ab35c3513bbc26658` 13:30:21.014Z to 13:32:59.997Z, `af32fd02987ac3adf` 13:30:21.085Z to 13:34:14.443Z and `a551ce460c4b591d7` 13:30:21.238Z to 13:31:36.952Z, all with session `7ee93fb0`, ran together for 75.714 s; each changed only its own files and the parent integrated them | false | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | observation | Pull request #404, head `d0bf64b4` | GitHub Actions CI run 46660725100; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label, greeting and GitGuardian passed | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-005 | User answer of 2026-12-01 in this session accepting the SPEC-0255 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-005 | User answer of 2026-12-01 in this session accepting the SPEC-0255 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-002, EVD-005 | User answer of 2026-12-01 in this session accepting the SPEC-0255 criteria | user | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-003, EVD-005 | User answer of 2026-12-01 in this session accepting the SPEC-0255 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- This change is pull request buenhyden/hy-home.k8s#404, merged as
  `97131e5f`.
- The user accepted AC-0001 to AC-0004 on 2026-12-01, and the Task is
  completed.
- Whether a session follows the changed skills is runtime behavior and is
  unobserved.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria. The next input is `prompts/k8s/C04-MEMORY-SESSIONS.md`.

## 적용과 확인

### 적용 방법

Sessions load the changed skills through their existing projections.

### 확인 기준

EVD-004 is a native runtime observation of this Claude session; the rest is
repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0255 Plan](../plan.md) |
| verifies | [SPEC-0255](../spec.md) |

### 외부 근거

The Spec lists the sources.
