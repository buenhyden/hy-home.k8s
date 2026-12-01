---
title: "Native Environment Boundary Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0252-TSK-0001"
parent_ids: ["SPEC-0252-PLAN-0001"]
---

# Task: Native Environment Boundary

## 문서 개요

### 목적과 독자

This Task records the C02-NATIVE work, its review and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0004. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator entered prompt `prompts/k8s/C02-NATIVE.md` of
package `workspace_governance_precutover_3_2_0_20261201`, authorizing
bounded work, verification and commit, push, pull request and merge. Work
starts at `main@f73ae0fb` on branch `claude/c02-native`.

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
- **Forbidden Paths**: other repositories, the user's provider
  configuration, hook registration (C02A) and native delegation (C03).
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: the selected contract suites, Ruff and staged QA.
- **Live Validation**: read-only local observations; no cluster, VM or
  container starts.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The work ran as a breakdown with one writer per file. A native subagent
removed the retired VM route from the selective test cluster code and tests;
another rewrote GDE-0013; the parent corrected `request_brief.py`, the Codex
provider note, a stale test fixture and the residue ledger, and wrote this
package. The changes:

- GDE-0013 covers the host route only (dedicated kubeconfig, loopback API,
  isolated network, production-LAN refusal, shared admission, disk watchdog,
  ownership and cleanup) and adds an Agent Environment boundary that links
  the execution and approval owners: a document-only change never needs a
  cluster, and no task starts the whole platform.
- The three VM modules and two VM test modules are deleted; `--vm`, the VM
  branches of `down`, `expire`, `sweep` and `status`, the VM helpers and the
  VM-only cases are removed; the registry, the `test-cluster` suite and
  `scripts/README.md` follow. `up` always builds the host profile.
- `request_brief.py record` reports a store write failure as `BRIEF-STORE`
  with its reason; invalid JSON stays `BRIEF-SHAPE`. The Codex provider note
  records the `workspace-write` limit and the `--add-dir` workaround.
- A fixture in `tests/test_repository_quality_rules.py` read the live
  incident README, which lists a real record since PR #386; it now builds the
  "no records" state from that README.
- W10-H01 and W08-H03 close with SPEC-0223 EVD-048; AGENT-04 stays open.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The VM route was retired by the operator on 2026-11-24 (SPEC-0229); this
  change removes its code only.
- From the review: the sweep guard that skips a lease with a VM unit stays.
  A lease left by the retired route would hold the host budget until removed
  by hand; whether one exists is unobserved, because the admission store's
  path is outside this agent's shell permissions. The `VM_READY` error code
  prefix on the host route and `SECONDS_LIMIT["cluster"]` of 1200 s, above
  the host route's 600 s, stay unchanged.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | PASS | Regressions (EVD-002 to EVD-005), suites (EVD-006), documents (EVD-007), residue (EVD-008), review (EVD-009) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation entering prompts/k8s/C02-NATIVE.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0252","SPEC-0252-PLAN-0001","SPEC-0252-TSK-0001"],"reviewed_spec_sha256":"c3ff858366046323a6e3ca4a6ba10e79ae7cffaa3c85fba4c4cb7ee1ac399b9b","reviewed_plan_sha256":"521d528f8c4ccb6438ca066e65706641fc73e0cd713df8bb52d7f6c3086ae717","request_revision":"b860c4d92585c1be5851d9feefe5452642da116cc213f0f4311586eea3d7132d","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | New store-failure case before the change | Pinned validation venv, `unittest` | `python -m unittest tests.test_request_brief` | 1 | FAIL | The store `OSError` was reported as `BRIEF-SHAPE: the brief is not valid JSON` | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | Working tree after the change | Pinned validation venv, `unittest` | `python -m unittest tests.test_request_brief` | 0 | PASS | All cases pass; the store failure reports `BRIEF-STORE` with `Read-only file system` | true | EVD-002 |
| EVD-004 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree with the VM removal, before the fixture change | Pinned validation venv | `python scripts/run-contract-tests.py --root . --suite tooling` | 1 | FAIL | 191 tests, 1 failure: `test_incident_state_tracks_each_record_kind_independently` read the live incident README, which lists `inc-2026-0001` since PR #386 | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree with the synthetic fixture | Pinned validation venv | `python scripts/run-contract-tests.py --root . --suite tooling` | 0 | PASS | `tooling contract regressions passed: modules=9 tests=191` | true | EVD-004 |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree | Pinned validation venv; Ruff | `run-contract-tests.py --suite test-cluster`, `cluster-gate`, `tooling-ownership`, `validation-routing`; `ruff check scripts tests`; `test_cluster.py catalog`; `test_cluster.py doctor`; `grep` for the removed symbols | 0 | PASS | 49, 87, 15 and 177 tests pass; Ruff clean; `catalog` and `doctor` exit 0; no remaining reference to the VM modules, `--vm` or `VmError` in `scripts`, `tests`, `.github` or `.agents` | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | GDE-0013 after the rewrite | Pinned validation venv; markdownlint-cli2 | `validate-markdown-profiles.py --root .`; `validate-links-and-owners.py --root .`; `markdownlint-cli2` over `docs/00.workspace` | 0 | PASS | No profile or link violation; 44 files, 0 lint errors | true | none |
| EVD-008 | [AC-0004](../spec.md#criteria) | WORK-001 | automated | The ledger after closing W10-H01 and W08-H03 on SPEC-0223 EVD-048 | Python 3.12.3 | `python3 scripts/validate-work-residue-ledger.py --root .` | 0 | PASS | `work residue ledger: 30 entries`; W10-H01 and W08-H03 terminal; AGENT-04 open for Codex compaction | true | none |
| EVD-009 | [AC-0002](../spec.md#criteria) | WORK-001 | review | The VM removal diff, the deleted files and `HEAD`, without the author's conclusions | A separate `code-reviewer` agent in a fresh context; read-only by instruction only (advisory, not enforced) | Focused review of the removal | 0 | PASS | Approve with findings: no remaining consumer; the host `up`, `down`, `expire` and `sweep` paths unchanged; host tests kept. Recorded without change: a stale VM lease would be skipped by sweep (unobserved), the `VM_READY` prefix, the 1200 s cluster limit. Enforcement: `unobserved`; source write: `unobserved` | true | none |
| EVD-010 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Pull request #399, head `542e5e1e` | GitHub Actions CI run 46630482687 | Hosted pull request checks | 1 | FAIL | `style-pr` planning failed with `PR-PLAN`: the deleted `tests/test_test_cluster_vm.py` and `tests/test_test_cluster_vm_boundaries.py` had no validation owner, because their exact routes were removed and an exact route cannot name a missing file. A family regex route on the `test-cluster-tests` surface now owns them; the planner, `validate-affected-surfaces.py` (841 paths, 0 uncovered) and the `validation-routing` suite pass locally | true | none |
| EVD-011 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Pull request #399, head `700b8b7b` | GitHub Actions CI run 46631772479; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label and GitGuardian passed after the family regex route | true | EVD-010 |
| EVD-012 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | The selective test cluster admission store on this host, read by the operator on 2026-12-01 after the merge | Python standard library `sqlite3`, read-only | A read-only count of the `leases` table and of rows carrying a VM `unit` | 0 | PASS | One table `leases` with 0 rows and 0 VM-unit rows: no lease left by the retired VM route holds the host budget | true | none |

##### Resolution Links

EVD-003 closes EVD-002, EVD-005 closes EVD-004, and EVD-011 closes EVD-010.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0252 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-005, EVD-006, EVD-009, EVD-011, EVD-012 | User message of 2026-12-01 in this session accepting the SPEC-0252 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003 | User message of 2026-12-01 in this session accepting the SPEC-0252 criteria | user | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-008 | User message of 2026-12-01 in this session accepting the SPEC-0252 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- This change is pull request buenhyden/hy-home.k8s#399, merged as
  `ddffe5e5`.
- The user accepted AC-0001 to AC-0004 on 2026-12-01, and the Task is
  completed.
- The admission store holds no lease left by the retired VM route
  (EVD-012).
- AGENT-04 waits for a Codex compaction; hook timing belongs to C02A and
  native delegation to C03.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria. The next input is `prompts/k8s/C02A-HOOKS.md`.

## 적용과 확인

### 적용 방법

The next selective validation uses the host route only.

### 확인 기준

All evidence is repository-static or a read-only local observation, and the
review is advisory.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0252 Plan](../plan.md) |
| verifies | [SPEC-0252](../spec.md) |

### 외부 근거

The Spec lists the sources.
