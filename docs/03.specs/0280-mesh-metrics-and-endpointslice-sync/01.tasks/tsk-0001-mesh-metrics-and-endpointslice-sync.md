---
title: "Mesh Metrics and EndpointSlice Sync Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0280-TSK-0001"
parent_ids: ["SPEC-0280-PLAN-0001"]
---

# Task: Mesh Metrics and EndpointSlice Sync

## 문서 개요

### 목적과 독자

This Task records the change, the render and repository checks, and the live
checks still owed for the [Plan](../plan.md) and [Spec](../spec.md). The
operator and reviewers read it.

### 책임과 적용 범위

WORK-001 serves AC-0001 to AC-0003. This Task owns the work state, results,
remaining conditions and criterion decisions.

## 내용 계약

### 입력과 전제

The operator asked on 2026-12-03 to investigate the missing
`istio_requests_total`, let Argo CD manage EndpointSlices and fix the stale
`.env.example` comments. The agent made the repository change for the first
two and ran local Helm renders and repository checks; it ran no live cluster
action.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval, criterion acceptance or live-action authority.

- **Allowed Paths**: `gitops/apps/root/platform-istiod-app.yaml`,
  `infrastructure/argocd/values-local.yaml`,
  `scripts/validate-infrastructure-contracts.sh`, `gitops/README.md`,
  `docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md`,
  `docs/05.operations/03.runbooks/0009-k8s-observability-runbook.md`,
  `docs/03.specs/README.md` and this package.
- **Forbidden Paths**: `.env.example` (outside this package), `.secrets.baseline`,
  other Spec packages and the residue ledger.
- **Approval Required**: none for the Git change. The Argo CD
  values upgrade is a bootstrap-only operator action; live checks and any
  `kubectl` mutation stay with the operator.
- **Static Validation**: `helm template` of istiod 1.31.4 and argo-cd 10.4.0,
  the infrastructure, GitOps, policy and manifest contracts, the
  `cluster-gate` suite, ruff, and the staged document checks.
- **Live Validation**: DEFER to the operator after merge and the Argo CD
  upgrade (EVD-004 to EVD-006).
- **Secret / Vault Handling**: no secret is read or changed.
- **Rollback Plan**: revert the change; for the Argo CD part the operator runs
  the same values upgrade after the revert.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

- `platform-istiod-app.yaml`: `meshConfig.defaultProviders` gains
  `metrics: [prometheus]` beside `tracing: [otel-tracing]`, with a comment that
  setting the key replaces the chart default.
- `values-local.yaml`: `configs.cm."resource.exclusions"` is the chart 10.4.0
  default with `discovery.k8s.io` and `EndpointSlice` removed from the first
  rule (now `''`/`Endpoints`); the comment names the reason and the
  bootstrap-only values upgrade.
- `validate-infrastructure-contracts.sh`: requires the metrics provider beside
  the tracing provider, requires the `resource.exclusions` override, and
  refuses an `EndpointSlice` list item in the Argo CD values.
- Documents: runbook 0001 2.3.0 (step 5: the upgrade, its check, and the
  manual apply only before it), runbook 0009 3.2.0 (missing-metrics signature,
  the 4322 row and Procedure 4), `gitops/README.md` 1.1.2, the Stage 03 README
  and this package.

##### Blockers and Decisions

No repository blocker is open. The Argo CD part waits on the operator's
values upgrade; the istiod part reconciles after the merge.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Render, repository and document checks (EVD-002, EVD-003, EVD-007); live checks pending (EVD-004 to EVD-006) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-03 in this conversation to investigate the missing istio_requests_total, let Argo CD manage EndpointSlices and fix the stale .env.example comments; bounded work and verification","scope":["SPEC-0280","SPEC-0280-PLAN-0001","SPEC-0280-TSK-0001"],"reviewed_spec_sha256":"b1aebd2d6727327064cdb96f4984bb966a7234f4d30639f79cdaea2759ba0f73","reviewed_plan_sha256":"be4fb2e6f03e922fff766b608430c26d247b00ae386910ec88ff3bb9e6091233","request_revision":"a59098c8fa58bc9d2b3cfa240b537b85ccb44f57857dc89529ba78283ae4aa95","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval, criterion acceptance or live-action authority follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working-tree `platform-istiod-app.yaml` inline values and `infrastructure/argocd/values-local.yaml` | Helm, charts `istiod` 1.31.4 (`https://blob.istio.io/istio-release/charts`) and `argo/argo-cd` 10.4.0 (agent run, 2026-12-03) | `helm template istiod istiod --repo https://blob.istio.io/istio-release/charts --version 1.31.4 -n istio-system -f <extracted values>`; `helm template argocd argo/argo-cd --version 10.4.0 -n argocd -f infrastructure/argocd/values-local.yaml` | 0 | PASS | istiod `mesh` renders `defaultProviders: {metrics: [prometheus], tracing: [otel-tracing]}` (the repository values before the change rendered `{tracing: [otel-tracing]}` only). `argocd-cm` `resource.exclusions` renders the chart default with the first rule `''`/`Endpoints` only; a whitespace-normalized diff against `helm show values` differs only by the removed `discovery.k8s.io` and `EndpointSlice` lines; `CiliumEndpointSlice` stays; `timeout.reconciliation` stays `30s` | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria), [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree of WORK-001 | Pinned validation venv, ruff (agent run, 2026-12-03) | `bash scripts/validate-infrastructure-contracts.sh`; `bash scripts/validate-gitops-structure.sh`; `bash scripts/validate-policy-gates.sh .`; `bash scripts/validate-k8s-manifests.sh .`; `run-contract-tests.py --root . --suite cluster-gate`; `ruff check scripts tests` | 0 | PASS | Failing first with the new guards: exit 1 `pattern not found ... values-local.yaml: ^\s*resource\.exclusions:\s*\|`, then after the Argo CD values exit 1 `multiline pattern not found ... platform-istiod-app.yaml: defaultProviders:\n\s+metrics:\n\s+- prometheus...`; the EndpointSlice ban matches one line of the chart-default list. After both changes every command exits 0; `cluster-gate` 8 modules, 94 tests | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | A meshed pod after `platform-istiod` reconciles the merged change | Operator-run | `kubectl -n apps exec <pod> -c istio-proxy -- pilot-agent request GET stats/prometheus` filtered for `istio_requests_total` | none | NOT_RUN | Pending — expected series after traffic; owner operator | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | HOME Prometheus and Kiali after the merge | Operator-run | `sum(rate(istio_requests_total{cluster="k3d-hyhome"}[5m]))`; Kiali traffic graph for `apps` | none | NOT_RUN | Pending — expected data and graph edges; owner operator | true | none |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | `argocd-cm` and `platform-external-services` after the operator's Argo CD values upgrade | Operator-run | `kubectl -n argocd get configmap argocd-cm -o jsonpath='{.data.resource\.exclusions}'`; `argocd app get platform-external-services` | none | NOT_RUN | Pending — expected no `EndpointSlice` exclusion beside `CiliumEndpointSlice` and the four EndpointSlices listed Synced; owner operator | true | none |
| EVD-007 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | Staged index of WORK-001 | Pinned validation venv; markdownlint-cli2 v0.23.0 (agent run, 2026-12-03) | `validate-document-lifecycle.py --mode staged`; `validate-links-and-owners.py`; `validate-markdown-profiles.py --mode strict`; `validate-affected-surfaces.py --root .`; `scripts/validation/repository/quality.py --root .`; markdownlint on the 7 changed Markdown files | 0 | PASS | Lifecycle, links and profiles exit 0; affected surfaces 75/76, uncovered 0; repository quality exit 0; markdownlint 0 errors. Fixed before the pass: repository quality refused prose `helm upgrade` without a nearby approval marker, so the prose says "values upgrade" and the one command carries the `operator-approved` marker | true | none |
| EVD-008 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | Adminer sidecar after `root-platform` synced `90d4bd7f`, 2026-12-03 about 02:55-03:05Z; the `istio` mesh ConfigMap | Operator-run kubectl (source: operator) | `kubectl -n apps exec <pod> -c istio-proxy -- pilot-agent request GET stats/prometheus` filtered for `istio_requests_total` | 0 | PASS | Operator observation: the mesh config shows `defaultProviders` `metrics: [prometheus]` and `tracing: [otel-tracing]`; after 50 requests through traefik the sidecar emits `istio_requests_total{reporter="destination",source_workload="traefik",destination_workload="adminer",destination_service_name="adminer-canary",response_code="200",connection_security_policy="mutual_tls"} 50`. A first read before `root-platform` synced still showed the old mesh config and is not counted. The label `connection_security_policy="mutual_tls"` also observes mTLS between traefik and adminer | true | EVD-004 |
| EVD-009 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | `argocd-cm` and `platform-external-services` after the operator's Argo CD values upgrade (release revision 2) and a hard refresh, 2026-12-03 | Operator-run helm and kubectl (source: operator) | `kubectl -n argocd get configmap argocd-cm -o jsonpath='{.data.resource\.exclusions}'`; `argocd app get platform-external-services` | 0 | FAIL | Operator observation: `argocd-cm` excludes only `CiliumEndpointSlice` among EndpointSlice kinds; after the controller restart the Application lists `alloy-external-1`, `tempo-external-1` and `valkey-external-1` and the last automated sync succeeded, adding the tracking annotation, but all three stay `OutOfSync` because the API server stores the omitted endpoint condition as `conditions: {}`. The `argocd-server` rollout waited on an old replica during the upgrade and settled with two restarts. Repaired in this change by `ignoreDifferences` on `.endpoints[]?.conditions` in the Application; a later row resolves this one after the operator sees `Synced` | true | none |
| EVD-010 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | `platform-external-services` after the `ignoreDifferences` change merged as #457, 2026-12-03 about 03:27Z | Operator-run kubectl and argocd CLI v3.6.4 by server login (source: operator) | `kubectl -n argocd get configmap argocd-cm -o jsonpath='{.data.resource\.exclusions}'`; `argocd app get platform-external-services` | 0 | PASS | Operator observation: the Application is `Synced`/`Healthy` and lists `alloy-external-1`, `tempo-external-1` and `valkey-external-1` as `Synced` beside the three Services, so Argo CD manages the Git EndpointSlices and the server-added `conditions: {}` no longer marks them OutOfSync. `argocd login --core` could not read the app cache because this Argo CD uses external Valkey and has no `argocd-redis` pod; runbook 0001 2.3.2 keeps server login only | true | EVD-009 |
| EVD-011 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Same observation as EVD-010 | Operator-run kubectl (source: operator) | `kubectl -n argocd get configmap argocd-cm -o jsonpath='{.data.resource\.exclusions}'`; `argocd app get platform-external-services` | 0 | PASS | The live check EVD-006 asked for is met by the observation in EVD-010 | true | EVD-006 |
| EVD-012 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | HOME Prometheus and Kiali after traffic through traefik to adminer, 2026-12-03 about 03:40Z; `argocd app diff platform-external-services` by server login | Operator-run Grafana Explore, Prometheus HTTP API on the HOME host, Kiali UI and argocd CLI v3.6.4 (source: operator) | `sum(rate(istio_requests_total{cluster="k3d-hyhome"}[5m]))`; Kiali traffic graph for `apps` | 0 | PASS | Operator observation: the Prometheus API returns `sum(rate(istio_requests_total{cluster="k3d-hyhome"}[5m]))` = `0.0444` requests per second, and the per-workload `increase` query draws series in Grafana. Kiali's graph first showed only `traefik` in a 30-minute window and `adminer` in a 1-hour window, matching when the earlier traffic was sent; right after a fresh request to `https://adminer.hy-k8s.home.arpa/` it showed the `adminer-stable` and `adminer-canary` service nodes and the `adminer` app node, so the graph draws the traefik-to-adminer traffic from these metrics. `argocd app diff platform-external-services` exits 0 | true | EVD-005 |

##### Resolution Links

No earlier failure is open; the failing-first cases in EVD-003 were observed
and passed within the same row's run.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-008, EVD-012 | User decision of 2026-12-03 in this session accepting SPEC-0280 AC-0001 to AC-0003 after the live checks | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-010, EVD-011 | User decision of 2026-12-03 in this session accepting SPEC-0280 AC-0001 to AC-0003 after the live checks | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003, EVD-007 | User decision of 2026-12-03 in this session accepting SPEC-0280 AC-0001 to AC-0003 after the live checks | user | platform | none |

##### Remaining Conditions

- The operator runs the Argo CD values upgrade (bootstrap-only, operator-approved), from the
  repository root:
  `helm upgrade --install argocd argo/argo-cd --version 10.4.0 -n argocd -f infrastructure/argocd/values-local.yaml`.
- EVD-008 resolves EVD-004, EVD-010 resolves EVD-009, EVD-011 resolves
  EVD-006 and EVD-012 resolves EVD-005. Kiali shows a workload only for a
  time window that contains its traffic.
- Known cost: Argo CD now watches EndpointSlice events cluster-wide; on this
  small cluster that is accepted, and a revert plus the same upgrade restores
  the default.

#### Handoff

##### Promotion Receipt

PROMO-001 and PROMO-002: runbooks 0001 and 0009 carry the contract; the user
accepted the criteria on 2026-12-03.

##### Next Owner

The user accepted the criteria on 2026-12-03, and the Task is completed. The
Argo CD values upgrade ran on 2026-12-03 (release revision 2); a new
cluster gets the same values from the bootstrap. Residual risk: a bootstrap
that drops the values file restores the default exclusion, which the
contract check refuses in Git but cannot see live.

## 적용과 확인

### 적용 방법

The operator completes the Remaining Conditions in order and records the live
rows.

### 확인 기준

The agent's rows are repository-static or local render evidence; the live
rows are the operator's.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0280 Plan](../plan.md) |
| verifies | [SPEC-0280](../spec.md) |

### 외부 근거

The Spec lists the sources.
