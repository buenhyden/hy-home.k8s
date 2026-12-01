---
title: "K3d Subnet Pin Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0248-TSK-0001"
parent_ids: ["SPEC-0248-PLAN-0001"]
---

# Task: K3d Subnet Pin

## 문서 개요

### 목적과 독자

This Task records the k3d subnet pin, its review and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the cluster rebuild.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator chose to pin a dedicated subnet and rebuild, and
to reserve `10.250.0.0/24` in hy-home.docker. The request authorizes
implementation, verification and commit, push, pull request and merge. Work
starts at `main@4b5378c3` on branch `claude/k3d-subnet-pin`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's messages are the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: `.env.example`, the accepted ADRs and other
  repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery. The cluster delete and rebuild belong to the operator.
- **Static Validation**: the gates, the contract tests and staged QA.
- **Live Validation**: none; the new network does not exist yet.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit and rebuild at the reverted commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The changes:

- `infrastructure/k3d/k3d-cluster.yaml` pins `subnet: "10.250.0.0/24"`.
- These moved from `172.18` to `10.250.0`:
  - the API CIDR in the five NetworkPolicies;
  - the MetalLB pool (`.240`–`.250`);
  - Traefik's `metallb.io/loadBalancerIPs`;
  - `ROUTER_ADDRESS` in `ingress.py` and its test;
  - two `require_pattern` lines in `validate-infrastructure-contracts.sh`;
  - AD-0007, RUN-0001 and `infrastructure/README.md`.
- After the review:
  - the bootstrap compares the reused network's subnet with the pin and
    stops with the delete step on a mismatch;
  - the node-address guard also rejects a hard-coded `10.250.0.x` address.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The operator chose a dedicated subnet over reclaiming `172.18` or a live
  patch.
- `10.250.0.0/24` lies inside hy-home.docker's `10.250.0.0/16` range, and
  is unused there today. The operator chose to reserve it in that
  repository.
- `.env.example` line 45 still names `172.18.0.240`; that path is outside
  the agent's permissions and stays with the operator.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Cases (EVD-002 to EVD-005), gates (EVD-006), review (EVD-007) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation choosing to pin a dedicated k3d subnet and rebuild, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0248","SPEC-0248-PLAN-0001","SPEC-0248-TSK-0001"],"reviewed_spec_sha256":"33b667c7baf06377f6f939da6217a268acb947f216fccee81010e126bbe3ff33","reviewed_plan_sha256":"1c0fe8e85a5e565a0ff237196e9210922a288ef10cb3595d683849f201048525","request_revision":"2632b206e7719f767858663027c1a02d5756bca49d98f1c7972e22219174b197","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree with Traefik on `10.250.0.240` and the validator still on `172.18.0.240` | Python 3.12.3 | `python3 scripts/validation/platform/assurance.py --root .` | 0 | FAIL | `gitops/platform/ingress-routes` product-semantic FAIL | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree with every address moved | Python 3.12.3 | `python3 scripts/validation/platform/assurance.py --root .` | 0 | PASS | Assurance reports no FAIL. No current manifest, validator or document outside history names `172.18.0.240` or `172.18.0.0/24`, apart from `.env.example` | true | EVD-002 |
| EVD-004 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | The live `k3d-hyhome` network (`172.23.0.0/16`) before its delete, and the pin | Docker; the reuse check's expressions | The bootstrap's subnet comparison | 0 | PASS | The comparison refused the stale `172.23.0.0/16` network against `10.250.0.0/24`; `bash -n` passes | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Four sample lines | GNU grep -P | The node-address guard pattern | 0 | PASS | Rejects `10.250.0.17` and `10.250.0.5/32`; allows `10.250.0.0/24` and `192.168.0.13` | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree | conftest 0.69.0; kustomize v5.8.1 | `validate-gitops-structure.sh`; `validate-k8s-manifests.sh`; `validate-policy-gates.sh`; `validate-infrastructure-contracts.sh`; `unittest tests.test_platform_ingress tests.test_platform_assurance` | 0 | PASS | Every gate exited 0, `static contract verification passed`, and the tests passed | true | none |
| EVD-007 | [AC-0003](../spec.md#criteria) | WORK-001 | review | The diff against `main`, the host's Docker networks and the sibling repository, without the author's conclusions | A separate `code-reviewer` agent in a fresh context; read-only by instruction only (advisory, not enforced) | Medium-risk focused review (QUAL-R015) | 0 | PASS | Approve with findings. Applied: the reuse-path subnet check and the merge-before-rebuild order (medium); the `10.250.0.x` guard (low). Recorded without change: the hy-home.docker range overlap (operator chose to reserve it there), `.env.example` and the ADR-0042, ADR-0043 and ADR-0050 statements. Not verified: the k3d 5.9 schema for `subnet`. Enforcement: `unobserved`; source write: `unobserved` | true | none |
| EVD-008 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #385, head `946814fe` | GitHub Actions CI run 46589846344; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr (1 min 28 s), label, greeting and GitGuardian passed | true | none |

##### Resolution Links

EVD-003 closes EVD-002.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-003, EVD-006, EVD-008 | User message of 2026-12-01 in this session accepting the SPEC-0248 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-005, EVD-008 | User message of 2026-12-01 in this session accepting the SPEC-0248 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-007, EVD-008 | User message of 2026-12-01 in this session accepting the SPEC-0248 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- This change is pull request buenhyden/hy-home.k8s#385, merged as
  `23217512`.
- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is
  completed.
- The bootstrap at the merged commit created the pinned network
  `10.250.0.0/24` and finished. The live checks after it are tracked in
  [inc-2026-0001](../../../05.operations/04.incidents/2026/inc-0001-k3d-subnet-api-egress/incident.md).
- hy-home.docker records the reservation in AD-0026 and GDE-0077, and
  AD-0026 references this Spec and #385. That change is
  buenhyden/hy-home.docker#1389, merged as `efe4621e9`.
- A change to the MetalLB pool (`infrastructure/ipaddresspool.yaml`) or to
  Traefik's LoadBalancer address also updates the `k3d-hyhome` row in
  hy-home.docker AD-0026, in the same delivery.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria and runs the rebuild.

## 적용과 확인

### 적용 방법

Merge first, then bootstrap and run the live checks.

### 확인 기준

All evidence is static or a local read of the host, and the review is
advisory. The new network is not observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0248 Plan](../plan.md) |
| verifies | [SPEC-0248](../spec.md) |

### 외부 근거

The Spec lists the sources. Cross-repository references: hy-home.docker
AD-0026 (network table), GDE-0077 (IP address management) and SPEC-0273
TSK-0005, which references this Spec.
