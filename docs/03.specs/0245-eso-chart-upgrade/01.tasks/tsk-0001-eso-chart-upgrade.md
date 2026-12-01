---
title: "ESO Chart Upgrade Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0245-TSK-0001"
parent_ids: ["SPEC-0245-PLAN-0001"]
---

# Task: ESO Chart Upgrade

## 문서 개요

### 목적과 독자

This Task records the ESO chart upgrade, its review and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before any reconciliation.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator asked to proceed with the ESO upgrade to 0.16 or
later. In the same conversation the operator then chose two things:

- 0.16.2 as the target version;
- retry blocks for the two config Applications, after the review.

The request authorizes implementation, verification and commit, push, pull
request and merge. Work starts at `main@a4b71b1e` on branch
`claude/eso-0-16-2`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's messages above are the scoped request references, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the [Plan WORK-001](../plan.md#work-units) write scope.
- **Forbidden Paths**: forbidden are chart values, secret paths and keys,
  other Applications, other repositories and the package directory.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery. A live pre-flight check, a backup, a sync or a downgrade each
  need the operator.
- **Static Validation**: assurance before and after, the schema check, the
  gates, the related tests and staged QA.
- **Live Validation**: none; no cluster is observable.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: before reconciliation, revert the commit; after it, see
  the Spec's Failure Behavior.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The changes:

- `platform-external-secrets-operator` pins chart 0.16.2.
- Thirteen documents in eleven files move to `external-secrets.io/v1`:
  - 8 files under `gitops/platform`, in `argocd`, `eso`, `kiali` and
    `monitoring`;
  - 3 files under `examples`.
- `KNOWN_CR` in `scripts/validation/platform/assurance.py` lists the `v1`
  kinds.
- `gitops/README.md` and GDE-0013 name chart 0.16.2.
- After the review, `platform-argocd-config` and `platform-eso-config` gained
  the same retry block as the operator Application.

The Spec now states three things:

- the intended `crds.conversion.enabled` default change;
- the live pre-flight check and backup;
- why a revert cannot downgrade after reconciliation.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The review (EVD-006) found that "revert the commit" was not a safe
  rollback. The Spec and Plan were corrected before the commit.
- `examples/sample-app/external-secret.yaml` keeps its `<appname>-secret`
  placeholder. It fails the CRD name pattern under 0.14.4 and 0.16.2 alike,
  and its README requires replacing it.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Assurance (EVD-002, EVD-003), schema (EVD-004), gates (EVD-005), review (EVD-006) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation to proceed with the ESO upgrade to 0.16 or later, with the answers choosing 0.16.2 and the retry blocks, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0245","SPEC-0245-PLAN-0001","SPEC-0245-TSK-0001"],"reviewed_spec_sha256":"10895e1fc3f8d39fea897a57ea5bce24de167fb4a891dd2d8e9d4bab0490a559","reviewed_plan_sha256":"0930ac44355924417989b17072d50bfbbb48e17bea43519398ebd94d23c0b09a","request_revision":"f4e741d7446f9ffa86be7424f2ab09151720deb47c4577abfd7d9354fe2ea601","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree with the `v1` manifests and the old `KNOWN_CR` | Python 3.12.3 | `python3 scripts/validation/platform/assurance.py --root .` | 0 | FAIL | Five targets returned FAIL: the `external-secrets.io/v1` ExternalSecret and ClusterSecretStore under `argocd`, `eso`, `kiali` and `monitoring` | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree with `KNOWN_CR` on `v1` | Python 3.12.3 | `python3 scripts/validation/platform/assurance.py --root .` | 0 | PASS | No FAIL. The ESO kinds are DEFER (`external-crd-schema-unavailable`), as before the upgrade | true | EVD-002 |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | The 13 `v1` documents; the `v1` `openAPIV3Schema` of the chart 0.16.2 CRDs `externalsecret`, `clustersecretstore` and `secretstore` | jsonschema Draft 7 in the validation environment | Validate each document against its kind's schema | 0 | PASS | 12 of 13 documents are valid. The thirteenth is the `examples/sample-app` placeholder name, which fails the same pattern under the 0.14.4 `v1beta1` schema. Chart 0.16.2 serves `v1` (storage) and `v1beta1`; 0.14.4 serves `v1beta1` (storage) and `v1alpha1`. No `external-secrets.io/v1beta1` remains in `gitops` or `examples` | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | Working tree, before and after the retry blocks | Python 3.12.3; conftest 0.69.0; kustomize v5.8.1 | `validate-vault-eso-contracts.py`; `validate-infrastructure-contracts.sh`; `validate-policy-gates.sh`; `validate-k8s-manifests.sh`; `validate-gitops-structure.sh`; external services; `unittest tests.test_platform_assurance tests.test_validate_vault_eso_contracts tests.test_test_cluster` | 0 | PASS | Every gate exited 0, and 60 tests passed. Store, paths, keys and refresh intervals are unchanged in the diff | true | none |
| EVD-006 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | The uncommitted diff against `main`; chart 0.14.4 and 0.16.2 sources; the operator's requirement, without the author's conclusions | A separate `code-reviewer` agent in a fresh context; read-only by instruction only (advisory, not enforced) | Medium-risk focused review (QUAL-R015) | 0 | PASS | The verdict was approve with findings: 1 high, 3 medium and 2 low. The high one (a revert cannot downgrade after `v1` is stored) and the three medium ones (conversion default, `v1alpha1` pre-flight, sync race) were applied in the Spec and Plan text and the two retry blocks. The two low ones (no `apiVersion` guard in the ESO validator, additive chart RBAC and CRDs) are recorded without change. Enforcement: `unobserved`; source write: `unobserved` | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #377, head `8174775b` | GitHub Actions CI run 46567274136; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr (1 min 57 s; it ran `gitops-change-set`, `gitops-structure`, `k8s-manifests` and `platform-assurance`), label, greeting and GitGuardian passed | true | none |

##### Resolution Links

EVD-003 closes EVD-002.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-004, EVD-005, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0245 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0245 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-005, EVD-006, EVD-007 | User message of 2026-12-01 in this session accepting the SPEC-0245 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is completed.
- Hosted checks passed on `8174775b` (EVD-007).
- Before reconciliation, the operator checks the live `storedVersions` and
  backs up the ESO objects.
- ExternalSecret readiness after reconciliation stays unobserved.
- A later chart line (0.17 and later, 1.x, 2.x) is a separate change; the user asked for 0.17 on 2026-12-01.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria and runs the live pre-flight and observation when a cluster is
available.

## 적용과 확인

### 적용 방법

Run the pre-flight check and backup before Argo CD reconciles this commit,
and observe ExternalSecret readiness afterwards.

### 확인 기준

All evidence is static or a scratch-local check, and the review is advisory.
No live cluster is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0245 Plan](../plan.md) |
| verifies | [SPEC-0245](../spec.md) |

### 외부 근거

The Spec lists the chart sources.
