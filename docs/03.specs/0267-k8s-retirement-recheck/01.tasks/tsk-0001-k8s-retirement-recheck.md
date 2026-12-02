---
title: "K8s Retirement Recheck Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0267-TSK-0001"
parent_ids: ["SPEC-0267-PLAN-0001"]
---

# Task: K8s Retirement Recheck

## 문서 개요

### 목적과 독자

This Task records the P13-L01 work, the current disposition table and its
evidence for the [Plan](../plan.md) and [Spec](../spec.md). The operator and
reviewers use it before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/hy-home.k8s/P13-L01.md`
of package `llm-wiki-v6_5`, authorizing bounded work, verification and
commit, push, pull request and merge. Work starts at `main@82c2c019` on
branch `claude/p13-l01-retirement`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the two
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: GitOps manifests, charts, the live cluster, other
  repositories, any retired route, check or example.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: policy tests, the policy gate over every declared
  manifest, the external-service guard, consumer tests, profiles, links,
  lifecycle, Markdown lint and staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The package's logical output `P13-L01-retirement-disposition.json` maps to
the table below; no JSON file is created. One row is one `asset_path`.
*Class* carries `lifecycle_class` and `deprecation_evidence`; *Consumers*
carries `direct_consumers` and `indirect_consumers`; *Retention and
replacement* carries `retention_obligation`, `replacement` and
`compatibility_window`; *Disposition* carries `disposition`,
`item_reuse_decisions` and `regression_evidence`. `asset_version` and
`current_source_digest` are `82c2c019`; `decision_owner` is platform;
`exact_write_set` and `rollback` are in the Plan; `preserved_history` is the
SPEC-0241 Task and Git history; `actual_search_scope` is `gitops`,
`examples`, `infrastructure`, `scripts`, `policy`, `.agents`, `.github` and
the remote branch protection. The durable semantic owners are the policy
file, the external-service validator and its reference
`.agents/skills/external-service-contract-audit/references/external-service-contracts.md`,
and `gitops/README.md`; no temporary document is a runtime input.

| Asset | Class | Consumers | Retention and replacement | Disposition |
| --- | --- | --- | --- | --- |
| `postgres-ha`/`pg-router` route, ports 15432/15433 | Retired by ADR-0049 | The external-service validator, its tests and the policy refuse it; nothing declares it | No replacement; ADR-0049 and Git keep the record | NO_CHANGE, reused from SPEC-0240 and SPEC-0241; guard PASS (EVD-003) |
| NetworkPolicy retired-port rule | Current gate | The policy gate over `gitops` and `examples` | Refused only an exact 15432 or 15433 port | UPDATE (R62-18): also refuses a covering `endPort` range and an all-ports rule outside `10.42.0.0/16` and `10.43.0.0/16` (EVD-002, EVD-003) |
| Loopback endpoints | Retired from K8s by ADR-0049 | None declared | Host-loopback services stay outside Kubernetes | NO_CHANGE, reused; guard PASS (EVD-003) |
| `independent-review` required check | Retired 2026-11-03 | `main` protection requires `ci-summary` and `style-pr` (EVD-003) | `.github/rulesets/main-protection.md` records the removal | NO_CHANGE, not restored |
| Metrics NodePorts and `examples/<provider>/docs/**` | Retired | No `type: NodePort` in `gitops`; the paths are absent | READMEs and Git keep the record | NO_CHANGE |
| `external-secrets.io/v1beta1` | Deprecated upstream; ESO 0.17 stops serving it | None: 11 manifests use `v1`, none `v1beta1`, and `assurance.py` lists only `v1` kinds | Replaced by `v1` with ESO 0.17.0 (SPEC-0245, SPEC-0246); the window SPEC-0241 kept open is closed | NO_CHANGE; SPEC-0241's retain row is superseded, not reverted |
| Istio `networking.istio.io/v1beta1` and `security.istio.io/v1beta1` (adminer) | Legacy, not deprecated: the Istio 1.31.4 CRDs serve `v1beta1` without a deprecation mark and store `v1` (EVD-003) | The three adminer manifests and the `assurance.py` kind list | Replacement `v1`; the window closes when a pinned Istio marks `v1beta1` deprecated | Retain (NO_CHANGE) |
| `examples/azure/gitops/platform/managed-identity.yaml` (AAD Pod Identity) | Deprecated upstream 2022, archived 2023 | None; the file is absent and the README names Workload Identity | Replacement `examples/azure/kubernetes/manifests/workload-identity.yaml`; recovery blob `9bd19d42` at `92da4970` | NO_CHANGE; deleted by SPEC-0241, not restored |
| External Valkey ownership | Current | Argo CD and app egress on 26379 to `192.168.0.13` | Kept external | NO_CHANGE |
| K8s Wiki deployment | Not selected | None | The read-only knowledge source REQ-0004-IF-0002 | NOT_SELECTED, reused from SPEC-0244 |

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The current manifests open no retired port: their all-ports rules reach
  only the pod network; the rule change closes a gate gap, not an exposure.
- An all-ports rule with no peer or a peer outside the pod and service
  networks is refused, because it opens the retired ports on the external
  host as well.
- The adminer Istio resources stay on `v1beta1`; moving them is an
  improvement without a deprecation driver and would change live manifests.
- `remaining_actual_acceptance`: live Ready, mTLS, ESO `storedVersions` and
  backups stay with their runtime owners; this Task observes none of them.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | Policy tests (EVD-002), current readings (EVD-003) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/hy-home.k8s/P13-L01.md of package llm-wiki-v6_5; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0267","SPEC-0267-PLAN-0001","SPEC-0267-TSK-0001"],"reviewed_spec_sha256":"cefa7ffa5508c1ec2e7127e7892362d1590f960028e44f2e6fe61aadab2a3312","reviewed_plan_sha256":"27950a9212668208ef24dc6d3c570d9ee06275bdbd851fc780f093d62923882b","request_revision":"7eb794053eb37bb16c7c4e67fa88014d47fb6a821de1e0c25531bdeb6508ff85","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | `policy/conftest/kubernetes.rego`, `policy/conftest/kubernetes_test.rego` | conftest 0.69.0, OPA 1.19.0 | `conftest verify --policy policy/conftest`, before and after the rule change; `conftest fmt --check` | 0 | PASS | Before: the range and all-ports tests failed (2 of 22); after: 22 of 22 pass, including the allowed in-cluster all-ports rule and clear range; format clean | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Every YAML file under `gitops` and `examples` except kustomizations; the tree at `82c2c019`; Istio `base` chart 1.31.4; remote `main` protection | conftest; pinned validation venv; Helm; GitHub CLI | `conftest test --policy policy/conftest --all-namespaces`; `validate-service-endpoints.py --root .`; `python -m unittest tests.test_validate_k8s_manifests tests.test_platform_assurance`; `helm template base base --repo https://blob.istio.io/istio-release/charts --version 1.31.4`; `gh api .../branches/main/protection/required_status_checks`; tree reads | 0 | PASS | 936 policy checks passed; external-service guard PASS; 32 consumer tests OK; Istio 1.31.4 CRDs for DestinationRule, VirtualService and PeerAuthentication serve `v1beta1` with no deprecation mark and store `v1`; protection requires `ci-summary` and `style-pr`; no NodePort, no AAD example, 11 ESO `v1` manifests and no `v1beta1` | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User answer of 2026-12-02 in this session accepting SPEC-0267 AC-0001 and AC-0002 and SPEC-0268 AC-0001 | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003 | User answer of 2026-12-02 in this session accepting SPEC-0267 AC-0001 and AC-0002 and SPEC-0268 AC-0001 | user | platform | none |

##### Remaining Conditions

These remain:

- The predecessor P13-T02 has no new run in this package; this Task relies
  on its own consumer readings (EVD-003) and on SPEC-0243.
- Live reconciliation, Ready, mTLS, `storedVersions` and backups are not
  observed here.
- The rule's ADR-0049 citation and the plain-text identifiers follow the P17
  renumbering.

#### Handoff

##### Promotion Receipt

The policy file carries the rule and its reason.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed. The next package input is the operator's
choice; this Task runs none.

## 적용과 확인

### 적용 방법

The policy gate applies the rule on every manifest change.

### 확인 기준

All evidence is repository-static or a read of a pinned public chart; no
cluster was contacted.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0267 Plan](../plan.md) |
| verifies | [SPEC-0267](../spec.md) |

### 외부 근거

The Spec lists the sources.
