---
title: "Resolve Conflicting and Stale Agent Instructions"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "platform"
updated: "2026-12-22"
artifact_id: "SPEC-0001-TSK-0001"
parent_ids: ["SPEC-0001-PLAN-0001"]
---

# Task: Resolve Conflicting and Stale Agent Instructions

## 문서 개요

### 목적과 독자

This record tells the operator and the next owner what was changed, under which
authority, and what was observed.

### 책임과 적용 범위

It owns the execution and evidence of WORK-001. The contract stays in the
[Spec](../spec.md) and the order in the [Plan](../plan.md).

## 내용 계약

### 입력과 전제

The change was made and committed before this package existed. The rows below
separate what was observed then from what is observed now.

### 본문과 규칙

#### Scope

##### Objective and Parent

Carry out WORK-001 of the [Plan](../plan.md) for criteria AC-0001 to AC-0004 of
the [Spec](../spec.md).

##### Inputs and Authority

- **Allowed Paths**: the write scope of WORK-001 in the Plan
- **Forbidden Paths**: `secrets/`, `docs/98.archive/`, accepted ADR bodies, settings, hooks, bindings, scripts and workflows
- **Approval Required**: the operator decided the three rule conflicts in request `1a78637284f0f480` and requested this package, one review, push, pull request and merge in request `668bc143a58498a5`, both in the 2026-12-22 Claude Code session. The operator did not separately review the draft Spec and Plan bytes; the hashes in EVD-001 bind the inputs that authorized work used.
- **Static Validation**: `qa.py staged` through the commit hook, governance and policy tests
- **Live Validation**: DEFER; no live target is involved
- **Secret / Vault Handling**: no secret value is read; `secrets/` is not opened
- **Rollback Plan**: revert the merge commit through a new pull request
- **Evidence Location**: this Task and the pull request

#### Execution Log

##### Work Performed

Commit `46b8478` holds the instruction edits in 35 Markdown files. This package
and the review follow it.

##### Blockers and Decisions

The operator decided on 2026-12-22:

1. Keeping redacted, expiring transcript content is intended, so SAFE-R014 was
   corrected to match CTX-R022.
2. GIT-R009 keeps the review QUAL-R015 requires; only a further review is optional.
3. The architect role follows AUTHOR-R013 for a clause revision the operator accepts.

No blocker is open.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | NOT_RUN | EVD-002 and EVD-003 passed; the independent review EVD-004 has not run |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator requests 1a78637284f0f480 and 668bc143a58498a5, Claude Code session of 2026-12-22", "scope": ["SPEC-0001", "SPEC-0001-PLAN-0001", "SPEC-0001-TSK-0001"], "reviewed_spec_sha256": "4fc2072947d54dc9fb1b8725f9a075b493b75aeb0ddee653a6f6864a7413d723", "reviewed_plan_sha256": "657d04e383d77d90fea195db3cf37e4f27dbd34ff326348c6bc6e8681b8095f0", "request_revision": "42874121eead854aa72df31ae07b5fca557c4280f9148cd0d60e666287331012", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |
| EVD-002 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | Commit `46b8478` | Repository hooks with the pinned validation environment | staged-qa, commitizen and commit-message-exceptions hooks | 0 | PASS | Local commit output of `46b8478` | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | Working tree committed as `46b8478` | Python `unittest`, pinned validation environment | Governance, policy-rule, Task-contract and link-boundary tests, 251 tests | 0 | PASS | Local test output, 2026-12-22 | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | review | Candidate diff against `main` | none | Independent read-only review | none | NOT_RUN | none | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | review | Diff `main..b7d3d67a` with changed files and consumers, copied outside the checkout | Claude Code 2.1.354, `opus` at high effort, new restricted session with Read and Write only | Independent read-only review, WS-ENV-0002 Claude route | 0 | PASS | Session output, 2026-12-22, 131 s, reported cost 2.43 USD. Enforcement `enforced`, source write `denied`, outside read denied, for its file tools. 0 BLOCK, 5 FIX, 5 NOTE. AC-0001 was judged partly met, so EVD-004 stays open. FIX for a tracked follow-up, owner platform: F1 four texts on in-place ADR edits omit the conflict condition of AUTHOR-R013; F2 the hashes in EVD-001 cover the review and delivery work, not the edits in `46b8478`, which request `1a78637284f0f480` authorized; F3 condensed Codex records misattribute the sandbox observation and drop limits; F4 the Spec scope omits the severity cells, the recovery-proof condition, the pre-push row and the RCA count; F5 the reference maintenance runbook still names the system `python3` | true | none |
| EVD-006 | [AC-0004](../spec.md#criteria) | WORK-001 | observation | Same packet | codex-cli 0.179.0, `gpt-6-sol` | Independent read-only review, WS-ENV-0002 Codex route | 1 | DEFER | The sandbox preflight denied the source write, the outside read and the network; no review ran, because the ChatGPT account no longer offers `gpt-6-sol` | false | none |

##### Resolution Links

EVD-004 is open until the review runs; its PASS row names it.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0002](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0003](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |
| [AC-0004](../spec.md#criteria) | undecided | pending | none | none | none | platform | none |

##### Remaining Conditions

The operator approves the Spec and Plan and decides the four criteria. The
package then leaves the tree under the document lifecycle policy.

#### Handoff

##### Promotion Receipt

The three durable owners in the Plan hold their text on the branch. The
promotion counts only once that text is on `main`.

##### Next Owner

Risk class `high`: rules on review, approval and transcript handling change.
The next owner is the operator, for approval, acceptance and package exit.

## 적용과 확인

### 적용 방법

Append a new evidence row for each later observation; do not edit a recorded row.

### 확인 기준

Static results show repository state only. Provider behavior after the change is
not observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |

### 외부 근거

No external source is adopted.
