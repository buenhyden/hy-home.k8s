---
title: "Codex Dotenv Rule Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0250-TSK-0001"
parent_ids: ["SPEC-0250-PLAN-0001"]
---

# Task: Codex Dotenv Rule

## 문서 개요

### 목적과 독자

This Task records the Codex dotenv rule and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator asked to handle the Codex dotenv read that the
SPEC-0249 review reported. The request authorizes implementation,
verification and commit, pull request and merge. Work starts at
`main@eceeb4c0` on branch `claude/codex-dotenv-rule`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: the dotenv file and every other secret path, the
  Codex sandbox and approval settings.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: the governance validator, its tests and staged QA.
- **Live Validation**: `codex execpolicy check` with the installed Codex CLI.
- **Secret / Vault Handling**: no secret file is read.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The changes:

- `.codex/rules/default.rules` adds one prefix rule: `cat`, `less`, `more`,
  `head`, `tail`, `bat`, `nl`, `strings`, `xxd`, `od`, `source` and `.` are
  forbidden when their first argument is the dotenv file or its `local`
  variant, with or without `./`. A comment states what is not covered.
- `scripts/validate-agent-governance.py` pins the new digest.
- `.codex/provider.md` states the rule and its residual.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- Codex offers argv prefix rules and no file-read deny, so the rule covers
  the common first-argument readers only; the residual is stated.
- The Claude agent cannot run the dotenv policy check itself, because its
  shell denies every command naming the file; the operator runs it.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Digest (EVD-002, EVD-003), parse and ordinary decision (EVD-004), provider note (EVD-005) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation to handle the Codex dotenv read, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0250","SPEC-0250-PLAN-0001","SPEC-0250-TSK-0001"],"reviewed_spec_sha256":"3a16ae4a2f5d4333b8be2e14adf6024d45a28f448dba0b9cb99e9e27211a04ae","reviewed_plan_sha256":"aebe88be5ae8fa10dd37eb0d13ffa661efed2fa5aca2a13ebbe0c915bcfea437","request_revision":"71dfffcc389473471e29efa12d029a908965bf95776487cf246d5d45da64388a","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree with the new rule and the old digest | Python 3.12.3 | `python3 scripts/validate-agent-governance.py --root .` | 1 | FAIL | `AGENT-NATIVE-CONFIG`: the rules file differs from the reviewed digest | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree with the new digest | Python 3.12.3 | `python3 scripts/validate-agent-governance.py --root .` | 0 | PASS | `agent registry validation passed`; `unittest tests.test_agent_governance` passed | true | EVD-002 |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | The rules file | codex-cli 0.172.0 | `codex execpolicy check --rules .codex/rules/default.rules cat README.md`; the same with `printenv` | 0 | PASS | The file parses; `cat README.md` matches no rule; `printenv` stays forbidden | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | `.codex/provider.md` in the working tree | GNU grep | `grep -n 'SPEC-0250' .codex/provider.md` | 0 | PASS | The provider note names the rule, SPEC-0250 and the residual (no file-read deny; other argument positions, paths and programs are not covered) | true | none |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | The rules file on branch `claude/codex-dotenv-rule`, run by the operator on 2026-12-01 | codex-cli 0.172.0 | `codex execpolicy check --rules .codex/rules/default.rules cat .env`; the same with `head ./.env` and `grep x .env` | 0 | PASS | `cat .env` and `head ./.env` are `forbidden` with the justification `reads or loads the dotenv secret file`; `grep x .env` matches no rule, which is the stated residual | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #392, head `9f02656c` | GitHub Actions CI run 46610458483; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr (1 min 14 s), label, greeting and GitGuardian passed | true | none |

##### Resolution Links

EVD-003 closes EVD-002.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0250 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-004, EVD-006, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0250 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-005, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0250 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The operator ran the dotenv policy check (EVD-006).
- This change is pull request buenhyden/hy-home.k8s#392, merged as
  `98dde998`.
- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is
  completed.
- Another argument position, another path to the file or a program that
  opens it itself stays residual.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the operator's policy check and the hosted
results, and the operator decides the criteria.

## 적용과 확인

### 적용 방법

A Codex session loads the project rules when it trusts the project.

### 확인 기준

The evidence is repository-static or a CLI evaluation; no Codex session is
observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0250 Plan](../plan.md) |
| verifies | [SPEC-0250](../spec.md) |

### 외부 근거

The Spec lists the sources.
