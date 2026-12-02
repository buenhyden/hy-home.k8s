---
title: "Governance Prose Selection Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0259-TSK-0001"
parent_ids: ["SPEC-0259-PLAN-0001"]
---

# Task: Governance Prose Selection

## 문서 개요

### 목적과 독자

This Task records the C07-QUALITY work and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/k8s/C07-QUALITY.md` of
package `workspace_governance_precutover_3_2_0_20261201`, authorizing bounded
work, verification and commit, push, pull request and merge. Work starts at
`main@45420d9b` on branch `claude/c07-quality`.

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
- **Forbidden Paths**: the document contract regressions themselves; other
  surfaces; the local `.env`; other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: routing regressions, coverage, profiles, links,
  lifecycle, Markdown lint and staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The parent split the `governance-documents` surface: governance prose now
selects agent governance, the document registry, lifecycle, knowledge,
links, profiles and repository quality without the document contract
regressions. The new `governance-named-reads` surface keeps those
regressions for the workspace architecture, which they open by folder, and
for the 0010, 0011 and 0012 guides, the document authoring and lifecycle
policies and the agent execution policy, which they open by path. The guard
test now finds every governance document that a suite module opens within
three lines of a file read; the routing tests and the surface fixture follow
the new route; QUAL-R026 states the rule.

A native read-only reviewer of this session (`aef5749e2c8622c64`) compared
the old and new routes over every tracked path and 20 synthetic paths and
read every real-tree access of the 34 document suite modules.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The earlier route kept the regressions for policy owners because suite
  tests named them. Only files a suite test opens keep them; the other
  real-tree tests repeat the strict profile, link and registry validators,
  which stay selected.
- The review's two warnings were applied: the three policies the suite opens
  by path joined the named-read surface, and the guard test now scans every
  governance path, not only numbered guides.
- `repository-quality` fails on this host before and after because the
  operator's untracked local `.env` and `.env.example` differ in keys; the
  file was not read or changed, and staged QA and hosted CI have no `.env`.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Regressions (EVD-002), measurement (EVD-003), review (EVD-004) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/k8s/C07-QUALITY.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0259","SPEC-0259-PLAN-0001","SPEC-0259-TSK-0001"],"reviewed_spec_sha256":"d58b15108042256f6cddd26ef182aa5bb8fac3568037b6c15f991fe2244aa82a","reviewed_plan_sha256":"bd1d84ffc235fce98ae78ef0a8bc66c56742946fd98ba27313715519a2fe0d0b","request_revision":"8d5b6722ec534cdda93e1b3fc9f4c89d37026af4efd96aae0498795c997ffe12","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | `tests/test_validation_profiles.py`, `tests/test_validate_affected_surfaces.py` and the surface fixture | Pinned validation venv | Routing module before the route change, then the `validation-routing` suite after; `validate-affected-surfaces.py` | 0 | PASS | Before: the routing module failed 4 subtests; after: the suite ran 177 tests, OK, and coverage reported 861 paths with none uncovered or ambiguous | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | The PR363 input `.agents/governance/git.md` on this host, 2026-12-02 | Pinned validation venv, `/usr/bin/time` | `run-validation-lane.py --lane affected` with that one path, before and after the route change | 0 | PASS | Before: 8 checks in 727.78 s, of which `document-contract-tests` took 632.212 s; after: 7 checks in 101.98 s with that suite not selected; `repository-quality` failed in both runs only on the local `.env` key difference | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | The uncommitted route change | Native read-only Claude Code reviewer `aef5749e2c8622c64`, 22:38:59Z to 22:43:56Z on 2026-12-01 | Old and new selection over every tracked path and 20 synthetic paths; static read of the 34 document suite modules | 0 | PASS | No blocking finding; only the document contract regressions left the 27 governance prose paths; two warnings were applied before the commit | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #413, head `9c7b7f71`, whose only change is the governance prose rule GIT-R004 | GitHub Actions CI run 46773477662 | Hosted `style-pr` job and its selected checks | 0 | PASS | `style-pr` ran 80 s (23:50:17Z to 23:51:37Z on 2026-12-01) without `document-contract-tests`; its slowest selected checks were links 34.959 s and lifecycle 20.958 s. The PR363 hosted job of a one-file governance prose change had run `style-pr` 295 s with `document-contract-tests` 233.418 s | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #412, head `eea033f6` | GitHub Actions CI run 46764974824; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label, greeting and GitGuardian passed | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004, EVD-006 | User answer of 2026-12-02 in this session accepting the SPEC-0259 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004, EVD-006 | User answer of 2026-12-02 in this session accepting the SPEC-0259 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003, EVD-006 | User answer of 2026-12-02 in this session accepting the SPEC-0259 criteria | user | platform | none |

##### Remaining Conditions

These remain:


#### Handoff

##### Promotion Receipt

QUAL-R026 and the validation registry carry the selection rule.

##### Next Owner

The operator accepted the criteria on 2026-12-02. The next input is `prompts/k8s/C08-RUNNERS-BOTS.md`.

## 적용과 확인

### 적용 방법

The selector applies the routes on every local and hosted run.

### 확인 기준

EVD-003 is a local runtime observation and EVD-004 a native review; the rest
is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0259 Plan](../plan.md) |
| verifies | [SPEC-0259](../spec.md) |

### 외부 근거

The Spec lists the sources.
