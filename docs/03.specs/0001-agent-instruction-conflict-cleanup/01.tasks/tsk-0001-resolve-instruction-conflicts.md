---
title: "Resolve Conflicting and Stale Agent Instructions"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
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
- **Approval Required**: the operator decided the three rule conflicts in request `1a78637284f0f480` and requested this package, one review, push, pull request and merge in request `668bc143a58498a5`, both in the 2026-12-22 Claude Code session. The instruction edits in `46b8478` preceded this package and were authorized by requests `57c237cca8e26193`, `7a0d3507e158749e` and `1a78637284f0f480`, in that order. Request `348fc58ee89a5a25` authorizes correcting the five findings of the first review, and request `66c38835afe71f36` the two of the second. The hashes in a `Scoped execution approval` row cover only the Spec and Plan that work after it follows, never an earlier edit; the operator did not separately review those draft bytes.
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

The five `FIX` findings of EVD-005 were corrected and merged through pull
request 571: the ADR condition (F1), the meaning of the
approval hashes (F2), the Codex observations (F3), the Spec scope (F4) and the
maintenance runbook command (F5). The two of EVD-009 are corrected in the Spec (G1)
and in Inputs and Authority (G2), and EVD-011 reviewed that text.

On 2026-12-22 the operator approved the Spec and Plan and accepted all four criteria:
request `d55045f4a07ea5e6` accepted the criteria on the condition that the review found
no BLOCK or FIX, and request `69d248b514f073e7`, given after the operator saw the three
FIX findings of EVD-011, confirmed recording both decisions once those were delivered
separately. No blocker is open.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | PASS | EVD-002, EVD-003, EVD-005, EVD-008, EVD-009 and EVD-011 |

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
| EVD-007 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator request 348fc58ee89a5a25, Claude Code session of 2026-12-22", "scope": ["SPEC-0001", "SPEC-0001-PLAN-0001", "SPEC-0001-TSK-0001"], "reviewed_spec_sha256": "7153ee60fdabb8e8a80763083bb6cd12999097ad741db446906e5dbd7c8cd995", "reviewed_plan_sha256": "90e3b289dd3b41cc0cf47eaa56bbc354b3abdb466dba1be0fe70ed118263103e", "request_revision": "45dc6cc014e5c5c2094cca67fc8cf077abb7f0bb64e2454198547289ce335aef", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |
| EVD-008 | [AC-0001](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | F1 to F5 against AUTHOR-R013, the text of `.codex/provider.md` at `3cbbc525` and the diff of `46b8478` | none | Author comparison of the five corrected findings with their sources | none | PASS | Each finding was confirmed and corrected on `docs/fix-instruction-review-findings`; this is the author's check, not an independent review | true | none |
| EVD-009 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | review | Diff `2ceee2a2..8603470a` with changed files, owners and the original Codex note, copied outside the checkout | Claude Code 2.1.354, `opus` at high effort, new restricted session with Read and Write only | Independent read-only review, WS-ENV-0002 Claude route | 0 | PASS | Session output, 2026-12-22, 78 s, reported cost 1.44 USD. Enforcement `enforced`, source write `denied`, outside read denied, for its file tools. 0 BLOCK, 2 FIX, 2 NOTE. F2 to F5 of EVD-005 were judged corrected and F1 corrected in the rule texts only, so AC-0001 stays partly met and EVD-004 stays open. FIX for a tracked follow-up, owner platform: G1 the Behavior Contract of the Spec still states the architect rule without the conflict condition; G2 Inputs and Authority names no request for the earlier edits in `46b8478`, which were requests `57c237cca8e26193` and `7a0d3507e158749e` | true | none |
| EVD-010 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator request 66c38835afe71f36, Claude Code session of 2026-12-22", "scope": ["SPEC-0001", "SPEC-0001-PLAN-0001", "SPEC-0001-TSK-0001"], "reviewed_spec_sha256": "c9e27dbffd8cc72fb5c63eda244b2399c7550263eba26488b6a132b63291e3e3", "reviewed_plan_sha256": "0a258898fa34d0bd58dc0dbb77864eeb9cf6aec48c4376423de05a32d6ccd1a9", "request_revision": "974b0da3801e8ce3cbfdd0c92d7667ff286c1712b857b1941acf368629c0b8c5", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Inputs and Authority of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |
| EVD-011 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | review | Package diff and current text at `e4f9f44d` with owners and consumers, copied outside the checkout | Claude Code 2.1.354, `opus` at high effort, new restricted session with Read and Write only | Independent read-only review | 0 | PASS | Session output, 2026-12-22, 117 s, reported cost 2.50 USD. Enforcement `enforced`, source write `denied`, outside read denied, for its file tools. 0 BLOCK, 3 FIX, 1 NOTE; all four criteria judged met. H1, README edits on the package branch, was resolved by delivering them in pull request 572; H2 to H4, outside the criteria, were corrected there | true | EVD-004 |
| EVD-012 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor": "user", "approval_ref": "Operator requests d55045f4a07ea5e6 and 69d248b514f073e7, Claude Code session of 2026-12-22", "scope": ["SPEC-0001", "SPEC-0001-PLAN-0001", "SPEC-0001-TSK-0001"], "reviewed_spec_sha256": "ccecf12e3bad7039db8a432015b3d364203744e16224cb65eedb11dcf443ac22", "reviewed_plan_sha256": "ec45f5e19006c69c3010c985c6f276ca3d4ec979e9797650dce5553ce4507317", "request_revision": "974b0da3801e8ce3cbfdd0c92d7667ff286c1712b857b1941acf368629c0b8c5", "validity": "confirmed", "revocation": "none"} | none | Scoped execution approval | none | PASS | Blockers and Decisions of this Task; the SHA-256 values are document hashes # pragma: allowlist secret | true | none |

##### Resolution Links

EVD-011 closes EVD-004. EVD-006 was not required and stays as the record of the Codex route.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-011 | Operator requests `d55045f4a07ea5e6` and `69d248b514f073e7`, 2026-12-22 | operator | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-009, EVD-011 | Operator requests `d55045f4a07ea5e6` and `69d248b514f073e7`, 2026-12-22 | operator | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-002, EVD-011 | Operator requests `d55045f4a07ea5e6` and `69d248b514f073e7`, 2026-12-22 | operator | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-011 | Operator requests `d55045f4a07ea5e6` and `69d248b514f073e7`, 2026-12-22 | operator | platform | none |

##### Remaining Conditions

None for the criteria. Provider behavior after the change is not observed.

Exit decision for this package, under DOCLIFE-R008 and DOCLIFE-R014:

- **Consumers**: only `docs/03.specs/README.md` links the package; its rows leave with it.
- **Durable obligations**: in the owners the Promotion Receipt names.
- **Holds**: none known.
- **Authority**: operator request `69d248b514f073e7`, which includes deleting the package.
- **Method**: delete the three files in one commit; Git history keeps them.

#### Handoff

##### Promotion Receipt

| Promotion ID | Reflected in | On `main` since |
| --- | --- | --- |
| Session capture boundary | SAFE-R014 | `2ceee2a2` |
| Required review by risk class | GIT-R009 and QUAL-R048 | `2ceee2a2` |
| Operator-accepted ADR revision | Guardrails of the architect role | `3291d1f5` |

##### Next Owner

Risk class `high`: rules on review, approval and transcript handling changed. Rollback
is a revert of the merge commits. The next owner is platform, for the two items outside
this package: `python3` commands in `scripts/README.md` and `secrets/README.md`, and the
Codex model `gpt-6-sol`, which the account no longer offers.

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
