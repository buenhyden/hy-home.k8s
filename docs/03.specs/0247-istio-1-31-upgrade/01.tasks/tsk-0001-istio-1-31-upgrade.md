---
title: "Istio 1.31 Upgrade Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0247-TSK-0001"
parent_ids: ["SPEC-0247-PLAN-0001"]
---

# Task: Istio 1.31 Upgrade

## 문서 개요

### 목적과 독자

This Task records the Istio 1.31 upgrade, its review and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the cluster rebuild.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator accepted carrying out ADR-0051. The request
authorizes implementation, verification and commit, push, pull request and
merge. Work starts at `main@0637d45a` on branch `claude/istio-1-31-4`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope, plus
  `scripts/validate-infrastructure-contracts.sh` and
  `docs/02.architecture/02.decisions/README.md`, both found by the review.
- **Forbidden Paths**: forbidden are the chart values, the accepted ADRs,
  other repositories and the package directory.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery. The rebuild, or pausing automated sync, needs the operator.
- **Static Validation**: the render comparison, the gates and staged QA.
- **Live Validation**: none; no cluster is observable.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: before a rebuild, revert the commit; after it, rebuild
  at the reverted commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The changes:

- The three Istio Applications moved to `https://blob.istio.io/istio-release/charts`
  at 1.31.4, and AppProject `platform` allows that host instead of the old
  one.
- `gitops/README.md` and GDE-0013 state 1.31.4. The istiod render list no
  longer names a PodDisruptionBudget.
- The cni values comment covers 1.31.4.
- After the review, three more things changed:
  - `validate-infrastructure-contracts.sh` requires the new host;
  - RUN-0003 and the Spec state that the merge is paired with the rebuild or
    a paused sync, along with the storage-version change, the redirect and
    the native-sidecar check;
  - the ADR index no longer says the declaration is 1.25.2.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The target is 1.31.4, the latest patch of the 1.31 line that ADR-0051
  fixed. 1.32.0 exists but is not adopted without a new decision.
- The accepted ADR-0008 and ADR-0051 still name the old host and version.
  They are kept, because accepted ADRs are not edited in place.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Render (EVD-002), contract fix (EVD-003, EVD-004), gates (EVD-005), review (EVD-006) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation accepting the ADR-0051 Istio upgrade from 1.25.2, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0247","SPEC-0247-PLAN-0001","SPEC-0247-TSK-0001"],"reviewed_spec_sha256":"e33be0b1d7abc3d0a2abe8aa2b0ec7d2451c62533f35af73c3f5ca84b43d029a","reviewed_plan_sha256":"7fc6cd5435ecf8b540c165dd2e1945f1642e2bc8c25be1a2ee5a91d69af2259f","request_revision":"177919e04e327dc961302ee22d33f985947c3d0443a323bfdcea2d231d042227","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Charts `base`, `cni` and `istiod` 1.25.2 and 1.31.4 from `blob.istio.io`, with the unchanged Application values | Helm template with `--kube-version 1.35.0`; YAML comparison | Render both versions and compare kinds, Pod and container security contexts, CNI paths, seccomp, CNI redirection and the tracing provider | 0 | PASS | All six renders succeeded. The kinds differ only by the new CRD `trafficextensions.extensions.istio.io`, the istiod `values` ConfigMap and the istiod PDB that 1.31 renders only above one replica. Security contexts differ only in image tags. The k3s CNI paths, seccomp, CNI redirection and tracing provider are all present | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree with the new AppProject host and the old contract line | Bash | `bash scripts/validate-infrastructure-contracts.sh` | 1 | FAIL | `pattern not found ... appproject-platform.yaml: https://istio-release\.storage\.googleapis\.com/charts`; the review found it | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree with the contract on `blob.istio.io` | Bash | `bash scripts/validate-infrastructure-contracts.sh` | 0 | PASS | `static contract verification passed`. No current manifest or document outside history names 1.25.2 or the old host | true | EVD-003 |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree | Python 3.12.3; conftest 0.69.0; kustomize v5.8.1 | `validate-gitops-structure.sh`; `validate-k8s-manifests.sh`; `validate-policy-gates.sh`; `validate-gitops-change-set.py --base-ref HEAD`; `assurance.py`; `unittest tests.test_test_cluster` | 0 | PASS | Every gate exited 0, assurance reports no FAIL, and the tests passed | true | none |
| EVD-006 | [AC-0003](../spec.md#criteria) | WORK-001 | review | The diff against `main`; charts and renders; ADR-0051; the operator's requirement, without the author's conclusions | A separate `code-reviewer` agent in a fresh context; read-only by instruction only (advisory, not enforced) | Medium-risk focused review (QUAL-R015) | 0 | PASS | The verdict was request changes: 1 high, 3 medium and 2 low. Applied: the old host in the contract check (high); the unsupported in-place jump and storage-version change, the r2 redirect, and the native-sidecar check (medium); the stale ADR index sentence (low). Recorded without change: the Kubernetes 1.35 and Kiali compatibility, which could not be verified. Enforcement: `unobserved`; source write: `unobserved` | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #382, head `2005742c` | GitHub Actions CI run 46574880911; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr (1 min 52 s), label, greeting and GitGuardian passed | true | none |
| EVD-008 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | This host on 2026-12-01, before the merge | Docker; k3d; kubectl client | `docker ps -a` filtered on `k3d`; `k3d cluster list`; `kubectl config get-contexts` | 0 | PASS | No k3d container, cluster or context exists, so no running 1.25.2 mesh can reconcile the merge in place; the next bootstrap installs 1.31.4 fresh, which is the ADR-0051 rebuild | true | none |

##### Resolution Links

EVD-004 closes EVD-003.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-004, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0247 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-005, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0247 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-006, EVD-007, EVD-008 | User message of 2026-12-01 in this session accepting the SPEC-0247 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is completed.
- Hosted checks passed on `2005742c` (EVD-007).
- No cluster ran on this host at merge time (EVD-008). The next bootstrap
  is the rebuild, and the checks after it stay with the operator.
- Kiali 2.10.0 with Istio 1.31 is untested.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria and runs the rebuild.

## 적용과 확인

### 적용 방법

Pair the merge with the rebuild, then run the post-rebuild checks.

### 확인 기준

All evidence is static or scratch-local, and the review is advisory. No mesh
is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0247 Plan](../plan.md) |
| verifies | [SPEC-0247](../spec.md) |

### 외부 근거

The Spec lists the sources.
