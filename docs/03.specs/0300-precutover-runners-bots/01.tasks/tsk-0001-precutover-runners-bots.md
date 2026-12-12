---
title: "Precutover Runners and Bots Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0300-TSK-0001"
parent_ids: ["SPEC-0300-PLAN-0001"]
---

# Task: Precutover Runners and Bots

## 문서 개요

### 목적과 독자

This Task records A09-RUNNERS-BOTS for the [Plan](../plan.md) and
[Spec](../spec.md). The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 to WORK-003 serve AC-0001 to AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-12 the operator asked to continue the prompts in order ("이어서
계속 진행한다. 완료하고, 순서에 따라 다음 프롬프트를 이어서 계속 진행한다."); work
starts at `main@bdf2308f`.

### 본문과 규칙

#### Scope

##### Objective and Parent

The work units execute the [Plan work units](../plan.md#work-units) for the
three [Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Spec in-scope paths.
- **Forbidden Paths**: every remote setting, ruleset and bot configuration,
  `.workspace-memory/` contents and other repositories.
- **Approval Required**: none beyond the operator's request; the P17 remote
  writes need their own approval later.
- **Static Validation**: focused tests, the CI Python contract and staged QA.
- **Live Validation**: a read-only API read-back of rulesets and protection.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | in-progress | none |
| WORK-002 | WORK-002 | platform | in-progress | none |
| WORK-003 | WORK-003 | platform | in-progress | none |

- PR 486 is Dependabot's security-update regeneration of the CI lock: it ran
  pip-compile without the `--pip-args` that had written the
  `--only-binary :all:` directive, so the directive disappeared and the lock
  contract rightly refused it; it is not a main install failure. The `.in`
  now opens with the directive, which pip-compile copies into the lock under
  any arguments, and the contract requires it there; the lock's own
  binary-only and hash rules are unchanged, and hosted install still reads
  only the hashed lock with `--only-binary=:all: --require-hashes`.
- `.github/dependency-policy.json` holds patch and minor 7, major 14,
  security 0 and trusted 1 to 3 (default 2) days, and
  `scripts/validation/dependency_release_age.py` computes the earliest
  adoption from the artifact's own release time: a trusted entry never
  shortens a major wait, an expired one is ignored, an unknown, zoneless or
  future time is `UNKNOWN`, a security wait of 0 needs a named advisory, and
  the clock is not a caller input. It joins the CI metadata surface and suite;
  it is not a new gate. Dependabot keeps its native `cooldown.default-days: 7`
  for GitHub Actions and no unsupported key was added.
- The live read-back (below) matches the protection record. The record now
  holds the P17 freeze, read-back, narrow exception with a separate approval
  for each remote write, ref-set confirmation, restore and new-lineage
  resume; nothing was applied.
- Residual: nothing runs the checker automatically, so a major update can
  open a pull request after Dependabot's 7 days and the reviewer applies the
  14-day wait with the checker; the bump class and the advisory come from the
  person who runs it.

##### Blockers and Decisions

None.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002, EVD-003, EVD-006 |
| WORK-002 | [AC-0002](../spec.md#criteria) | PASS | EVD-004, EVD-007 |
| WORK-003 | [AC-0003](../spec.md#criteria) | PASS | EVD-005, EVD-008 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-12 in this conversation to continue with A09-RUNNERS-BOTS of package workspace-governance-precutover 6.1.0 in order","scope":["SPEC-0300","SPEC-0300-PLAN-0001","SPEC-0300-TSK-0001"],"reviewed_spec_sha256":"92edf412aaef809a2b09604dee314c98c8803765503f129d395177724371fa14","reviewed_plan_sha256":"9ea93a1e2e61e45682970af41c958410c4222913ae4bb404b13e6073f9e28d0f","request_revision":"42c12b9c1fb343fea3c73cdde0d2cae3ca4dda9a55ee8d50791a95590ea0c0aa","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_validate_ci_python_contract`; `validate-ci-python-contract.py --root .` | 0 | PASS | 86 tests, including a `.in` without the directive, with it last and with it twice; the repository contract passes | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | A scratch copy of the `.in` with the directive and the current lock | pip-tools 7.7.0 in a scratch venv | `pip-compile --generate-hashes --no-emit-index-url --no-emit-trusted-host --strip-extras --upgrade-package filelock` without `--pip-args` | 0 | PASS | The regenerated lock keeps `--only-binary :all:` at line 7 and upgrades filelock to 4.5.1 | true | none |
| EVD-004 | [AC-0002](../spec.md#criteria) | WORK-002 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_dependency_release_age`; the checker on filelock | 0 | PASS | 5 tests on the 7, 14, 0 and trusted 1 to 3 boundaries, expiry, unknown and future times and weaker policies; a major released 2026-12-01 waits until 2026-12-15, and with an advisory it is ready | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria) | WORK-003 | observation | Repository rulesets and `main` protection on 2026-12-12 | GitHub REST API, operator account | `gh api repos/buenhyden/hy-home.k8s/rulesets`; each ruleset; `gh api repos/buenhyden/hy-home.k8s/branches/main/protection` | 0 | PASS | Four active tag rulesets: `immutable-main-sha-tags` and `immutable-semver-tags` (update, deletion, no bypass), `publisher-only-main-sha-tag-creation` (no bypass) and `publisher-only-semver-tag-creation` (one user bypass); `main` requires `ci-summary` and `style-pr` from app 15368, strict, conversation resolution, admins enforced, no force push or deletion | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The diff | separate code-reviewer agent | one review round | 0 | PASS | No blocking finding; the `--now` override was removed, a security wait now needs an advisory, and the procedure names GIT-R005 and SAFE-R004, needs approval per remote write and freezes open pull requests, old branches, GitOps consumers, forks and bypass actors; the unwired checker and caller-given bump class stay residual; the reviewer had a shell | true | none |
| EVD-007 | [AC-0002](../spec.md#criteria) | WORK-002 | review | The diff | separate code-reviewer agent | one review round | 0 | PASS | No blocking finding; the `--now` override was removed, a security wait now needs an advisory, and the procedure names GIT-R005 and SAFE-R004, needs approval per remote write and freezes open pull requests, old branches, GitOps consumers, forks and bypass actors; the unwired checker and caller-given bump class stay residual; the reviewer had a shell | true | none |
| EVD-008 | [AC-0003](../spec.md#criteria) | WORK-003 | review | The diff | separate code-reviewer agent | one review round | 0 | PASS | No blocking finding; the `--now` override was removed, a security wait now needs an advisory, and the procedure names GIT-R005 and SAFE-R004, needs approval per remote write and freezes open pull requests, old branches, GitOps consumers, forks and bypass actors; the unwired checker and caller-given bump class stay residual; the reviewer had a shell | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-006 | User answer of 2026-12-12 in this session accepting the SPEC-0300 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-004, EVD-007 | User answer of 2026-12-12 in this session accepting the SPEC-0300 criteria on their recorded evidence | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-005, EVD-008 | User answer of 2026-12-12 in this session accepting the SPEC-0300 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

None remain beyond the operator's decisions.

#### Handoff

##### Promotion Receipt

None: the CI contract, the policy file and the protection record are their
own owners.

##### Next Owner

The next input is A10-FORECAST-OBSERVABILITY; PR 486 can be recreated by
Dependabot after this merge.

## 적용과 확인

### 적용 방법

P17 follows the recorded procedure under its own approval.

### 확인 기준

Evidence is repository-static, one scratch regeneration and one read-back.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0300 Plan](../plan.md) |
| verifies | [SPEC-0300](../spec.md) |

### 외부 근거

The Spec lists the sources.
