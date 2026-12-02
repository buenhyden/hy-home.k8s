---
title: "Bot Actor Policy Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0260-TSK-0001"
parent_ids: ["SPEC-0260-PLAN-0001"]
---

# Task: Bot Actor Policy

## 문서 개요

### 목적과 독자

This Task records the C08-RUNNERS-BOTS work and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/k8s/C08-RUNNERS-BOTS.md`
of package `workspace_governance_precutover_3_2_0_20261201`, authorizing
bounded work, verification and commit, push, pull request and merge. Work
starts at `main@8a30d23f` on branch `claude/c08-runners-bots`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope and the validation route
  of the Git policy.
- **Forbidden Paths**: workflows, `dependabot.yml`, remote settings, bot
  installations and tokens; other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: regressions, routing, coverage, profiles, links,
  lifecycle, Markdown lint and staged QA.
- **Live Validation**: read-only GitHub API reads of repository settings.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The parent read the live settings, added GIT-R017 with its registry record
and the Bot Actors table, and routed the Git policy to the CI contract check
so a GIT-R009 prefix edit runs the comparison. A native child
(`a747a175fc3af5f75`) added the actor-identity guard to the GitHub Actions
security check and the `CI-BRANCH-PREFIX` comparison to the CI contract
check, with their tests. A native read-only security reviewer
(`af3dfe2a9230a176c`) compared every claim with the live settings and probed
the guard; the parent then applied its four warnings: the Dependabot token
wording, GIT-R017's evidence scope, a wider guard pattern, and the Git policy
route.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- GitHub-hosted runners, the Dependabot configuration and the two
  maintenance workflows stay as they are; no bot, token or bypass is added.
- Renovate is recorded as inactive, not as a missing installation; whether
  its app is still installed is an owner setting the API does not show.
- The actor guard is a text tripwire: it rejects the common identity
  expressions, while reading the raw event payload stays undetected and is
  stated in GIT-R017.
- The table's settings claims rest on the 2026-12-02 read-back; earlier
  bot pull requests merged with a failed `ci-summary` before the current
  protection, which now enforces it for administrators too.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Read-back (EVD-002), regressions (EVD-003), checks (EVD-004), review (EVD-005) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/k8s/C08-RUNNERS-BOTS.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0260","SPEC-0260-PLAN-0001","SPEC-0260-TSK-0001"],"reviewed_spec_sha256":"ea49352edbcaf333b67745b6d9ae5c75b2fd065c77a9d13bff981d7502715dbd","reviewed_plan_sha256":"30149571430b0d06dcfc5cfab9b5465427b233e16a6b8ad95ea754428b41a631","request_revision":"132bf9fe99358e3882d919227382328ab8ad1baea41c8daa2fa9272eeba8e91b","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | Repository `buenhyden/hy-home.k8s` settings on 2026-12-02 | `gh api` read-only GET calls and `gh pr list` | Security and analysis, vulnerability alerts, automated security fixes, main protection, rulesets, workflow token permissions, merge settings, bot pull requests | 0 | PASS | Security updates enabled and used (#164, #172); version updates only for `github-actions`; required `ci-summary` and `style-pr`, strict, administrators enforced, 0 reviews; rulesets target tags only; default token read with no review approval; merge commits only, auto-merge off; no Actions or Dependabot secrets; Renovate configuration removed and its pull requests #14 to #18 closed on 2026-01-11; Renovate app installation unreadable | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | `tests/test_validate_github_actions_security.py`, `tests/test_validate_ci_python_contract.py`, `tests/test_validate_affected_surfaces.py` | Pinned validation venv, `unittest` | Before and after each guard change, then the `ci-metadata` and `validation-routing` suites | 0 | PASS | Actor guard: 5 failures before, then 5 more failing bypass cases before the wider pattern, then OK; prefix check: 10 errors before (missing constants), then OK; suites: ci-metadata 94 tests and validation-routing 177 tests passed | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | Working tree | Pinned validation venv; markdownlint-cli2 per file | `validate-github-actions-security.py`; `validate-ci-python-contract.py`; `validate-affected-surfaces.py`; `validate-markdown-profiles.py --mode strict`; `validate-links-and-owners.py`; `validate-document-contract-registry.py --mode strict` | 0 | PASS | Current workflows pass the actor guard; the four prefix lists agree; 864 paths covered once; no profile, link, registry or lint error | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | The uncommitted change | Native read-only Claude Code reviewer `af3dfe2a9230a176c`, 00:24:28Z to 00:31:04Z on 2026-12-02; child `a747a175fc3af5f75` ran 00:20:42Z to 00:22:20Z | Live read-back of every claim, bypass and over-match probes of the guard, drift probes of the prefix check | 0 | PASS | No blocking finding and no weakened gate; four warnings (token wording, evidence scope, guard bypass forms, Git policy route) applied before the commit; residual: raw event payload reads stay undetected | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #415, head `e1354b84` | GitHub Actions CI run 46782326922; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label, greeting and GitGuardian passed | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | The owner's installed GitHub Apps list on 2026-12-02 | GitHub account settings, read by the owner | The owner looked for Renovate in Settings, Integrations, Applications | 0 | PASS | Renovate is not listed, so the app is not installed; the Bot Actors table records it | false | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-005, EVD-006 | User answer of 2026-12-02 in this session accepting the SPEC-0260 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-006 | User answer of 2026-12-02 in this session accepting the SPEC-0260 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-006 | User answer of 2026-12-02 in this session accepting the SPEC-0260 criteria | user | platform | none |

##### Remaining Conditions

No condition remains: the owner confirmed on 2026-12-02 that the Renovate
app is not installed (EVD-007).

#### Handoff

##### Promotion Receipt

GIT-R017, the Bot Actors table and the two checks carry the bot policy.

##### Next Owner

The operator accepted the criteria on 2026-12-02. The next input is `prompts/k8s/C09-OBSERVABILITY.md`.

## 적용과 확인

### 적용 방법

The two checks run in staged QA and the hosted pull request route.

### 확인 기준

EVD-002 is a hosted settings read-back and EVD-005 a native review; the rest
is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0260 Plan](../plan.md) |
| verifies | [SPEC-0260](../spec.md) |

### 외부 근거

The Spec lists the sources.
