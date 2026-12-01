---
title: "K8s Retirement Disposition Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0241-TSK-0001"
parent_ids: ["SPEC-0241-PLAN-0001"]
---

# Task: K8s Retirement Disposition

## 문서 개요

### 목적과 독자

This Task records the P13-L01 execution, the disposition table and its
evidence for the [Plan](../plan.md) and [Spec](../spec.md). The operator and
reviewers use it to see why each asset is kept, changed or removed.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the P13-L01 work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

The operator entered `prompts/kubernetes/P13-L01.md` from package
`llm-wiki-task-prompts-v6_1-2026-12-01` (`version: 6.1.0`) on 2026-12-01. The
request authorizes bounded implementation, verification and commit, push,
pull request and merge. The operator then chose to deliver P13-I01 first.
P13-I01 merged as PR #370 at `92da4970`, and this work starts there on branch
`claude/p13-l01-k8s-retirement`. The operator approved deleting the AAD Pod
Identity example, with its README fixes, in this conversation on 2026-12-01.
The next prompt, P13-T01, is not run here.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The current user P13-L01 message and the deletion answer are the scoped
request references, and EVD-001 records the execution receipt. The Spec and
Plan stay `draft`; the receipt grants no formal approval or criterion
acceptance.

- **Allowed Paths**: the [Plan WORK-001](../plan.md#work-units) write scope.
- **Forbidden Paths**: forbidden are the local desired state under `gitops/`
  and `infrastructure/`, charts, Applications, other repositories and the
  package directory.
- **Approval Required**: the operator approved the one deletion; ordinary Git
  delivery needs nothing more. No cluster is started.
- **Static Validation**: consumer searches, the recovery check and staged QA.
- **Live Validation**: none. No cluster object changes.
- **Secret / Vault Handling**: no secret is read or printed. The deleted file
  held placeholders only.
- **Rollback Plan**: revert the commit, or run `git show 92da4970:examples/azure/gitops/platform/managed-identity.yaml`.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The package's output contract `P13-L01-retirement-disposition.json` maps to
the table below. Each row is one `asset_path`, and the table's columns
correspond to the contract fields as follows:

- *Class* carries `lifecycle_class` and `deprecation_evidence`.
- *Consumers* carries `direct_consumers` and `indirect_consumers`.
- *Retention and replacement* carries `retention_obligation`, `replacement`
  and `compatibility_window`.
- *Disposition* carries `disposition` and `regression_evidence`.

`decision_owner` is platform, and the operator for the deletion.
`asset_version` is `92da4970`. `rollback` and `exact_write_set` are in the
Plan. The package's `P13-L01-execution-record.json` maps to this Task's
frontmatter, the intake facts above and the Results.

| Asset | Class | Consumers | Retention and replacement | Disposition |
| --- | --- | --- | --- | --- |
| `postgres-ha`/`pg-router` route, ports 15432/15433 (`postgres-write-external`, `postgres-read-external`) | Retired by ADR-0049 decision 2 | None in `gitops`, `infrastructure`, `scripts`, `policy` or `.github`. The only references are the SPEC-0240 guard and its test, which refuse the route | ADR-0049 and Git history keep the record. Its replacement is none: no K8s database route is current | NO_CHANGE. Regression: SPEC-0240 EVD-006 and EVD-007 |
| Loopback endpoints (`127.0.0.1`, host-loopback PostgreSQL publishes) | Retired from K8s by ADR-0049 decision 3 | None in `gitops` or `infrastructure` | Host-loopback services stay outside Kubernetes | NO_CHANGE. Regression: the existing `test_unroutable_endpoint_addresses_reject` |
| `independent-review` required status check | Retired on 2026-11-03 | The remote `main` protection requires only `ci-summary` and `style-pr` (EVD-002) | `.github/rulesets/main-protection.md` records the removal | NO_CHANGE, not restored |
| Monitoring metrics NodePorts and `examples/<provider>/docs/**` | Retired | None; no `type: NodePort` in `gitops`, and the docs paths are absent | READMEs record the retirement, and Git history keeps it | NO_CHANGE |
| `external-secrets.io/v1beta1` (13 manifests) | Deprecated upstream: ESO v0.17 stops serving it | Direct: the manifests under `gitops/platform` and `examples`. Indirect: the CRD kind list in `scripts/validation/platform/assurance.py` | Retain while the chart is pinned at 0.14.4, which serves only `v1beta1`. Replacement: `external-secrets.io/v1`, available from ESO 0.16. The window closes at a chart upgrade to 0.16 or later, which must migrate all 13 manifests and the `assurance.py` list in the same change, before any 0.17 upgrade | Retain |
| Istio `networking.istio.io/v1beta1` and `security.istio.io/v1beta1` (adminer) | Legacy; still served by Istio 1.25.2 | The adminer workload and the `assurance.py` list | `v1` is the replacement; no removal is scheduled | Retain |
| `examples/azure/gitops/platform/managed-identity.yaml` (`aadpodidentity.k8s.io/v1`) | Deprecated upstream on 2022-10-24 and archived in 2023 | No kustomization, validator, CI or registry entry names it (EVD-002). The sibling SecretProviderClass already sets `usePodIdentity: "false"`. Indirect: the policy-gates scan of `examples/`, which only loses an input | Replacement: `examples/azure/kubernetes/manifests/workload-identity.yaml`. Recovery: blob `9bd19d42` at `92da4970` (EVD-003) | Delete, approved by the operator. The two READMEs now name the replacement |

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The predecessor output `P13-T02-gitops-consumer-validation.json` does not
  exist because P13-T02 has not run. Each disposition here rests on its own
  consumer search and on the repository's decisions instead.
- Recovery was checked by comparing bytes at `92da4970`, without running
  `git restore` in the working tree.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Consumers (EVD-002), recovery (EVD-003), gates after deletion (EVD-004) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human P13-L01.md request of 2026-12-01 in this conversation for package llm-wiki-task-prompts-v6_1-2026-12-01, with the answer approving deletion of the AAD Pod Identity example, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0241","SPEC-0241-PLAN-0001","SPEC-0241-TSK-0001"],"reviewed_spec_sha256":"c5c96c4f904db75ea645bbd01264058b98fbc1ad0b025695eada6561b9b0ce32","reviewed_plan_sha256":"da2102c4cfa6c4394728513f04006afb59377d82c2e585bdb0e75269708c19a4","request_revision":"c8b1de7f49086799b3b735da414fcbfea95fc97b222ad8a17a1efb649b52ffd9","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current P13-L01 execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Checkout `92da4970`; GitHub branch protection of `main` | `git grep`; `gh api` | Search each candidate in `gitops`, `infrastructure`, `scripts`, `tests`, `policy`, `.github`, `examples` and the validation registry; read `branches/main/protection` | 0 | PASS | The consumers are as listed in the table. Required checks: `["ci-summary","style-pr"]` | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | `92da4970:examples/azure/gitops/platform/managed-identity.yaml` | `git show`, `git rev-parse`, `git hash-object`, `sha256sum` | Compare the committed blob with the working file before deletion | 0 | PASS | Both are blob `9bd19d42`, sha256 `f2fee277…`. The file was added in `ac626eb1` (2026-03-31) and never changed | true | none |
| EVD-004 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | Working tree after the deletion | conftest policies; kustomize; checker | `validate-policy-gates.sh .`; `validate-k8s-manifests.sh .`; `validate-service-endpoints.py --root .` | 0 | PASS | Policy gates: 816 of 816 tests passed; before the deletion it was 828, the difference being the two removed documents. Manifests: PASS. External services: PASS | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #371, head `3a68d19d` | GitHub Actions CI run 46557010810; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr (1 min 7 s), label, greeting and GitGuardian passed | true | none |

##### Resolution Links

No earlier failure is open.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-005 | User answer of 2026-12-01 in this session accepting the SPEC-0241 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004, EVD-005 | User answer of 2026-12-01 in this session accepting the SPEC-0241 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-005 | User answer of 2026-12-01 in this session accepting the SPEC-0241 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is completed.
- Hosted checks passed on `3a68d19d` (EVD-005).
- The ESO window closes with a chart upgrade, which belongs to whoever
  upgrades ESO.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria. The next prompt is P13-T01, the read-only source contract; it is not
run here. P13-T02 and P13-T03 remain.

Residual risk: the ESO and Istio `v1beta1` retentions depend on the pinned
chart versions.

## 적용과 확인

### 적용 방법

Use the disposition table before reusing or removing a K8s asset, and keep
criteria pending until the operator decides.

### 확인 기준

EVD-002 to EVD-004 are repository-static or GitHub-read evidence. No live
cluster is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0241 Plan](../plan.md) |
| verifies | [SPEC-0241](../spec.md) |

### 외부 근거

The Spec lists the external deprecation sources.
