---
title: "Authenticated OTLP Export Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0279-TSK-0001"
parent_ids: ["SPEC-0279-PLAN-0001"]
---

# Task: Authenticated OTLP Export

## 문서 개요

### 목적과 독자

This Task records the change, the offline and repository checks, and the live
checks still owed for the [Plan](../plan.md) and [Spec](../spec.md). The
operator, the hy-home.docker operator and reviewers read it.

### 책임과 적용 범위

WORK-001 serves AC-0001 to AC-0006. This Task owns the work state, results,
remaining conditions and criterion decisions.

## 내용 계약

### 입력과 전제

The operator asked on 2026-12-03 to process hy-home.docker's reply
`_workspace/hy-home-k8s-reply-20261203c.md`. The agent made the repository
change and ran the offline and repository checks; it ran no live cluster,
OpenBao or HOME action.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the six
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval, criterion acceptance, ADR acceptance or live-action
authority.

- **Allowed Paths**: `gitops/platform/monitoring/`,
  `gitops/platform/external-services/`,
  `gitops/apps/root/platform-istiod-app.yaml`,
  `gitops/platform/network-policies/apps-egress.yaml`,
  `gitops/platform/network-policies/monitoring-egress.yaml`,
  `infrastructure/vault/policies/eso-read.hcl`,
  `infrastructure/verify/verify-external-services.sh`,
  `infrastructure/bootstrap-local.sh`,
  `scripts/validate-infrastructure-contracts.sh`,
  `scripts/validate-vault-eso-contracts.py`,
  `tests/test_external_service_contracts.py`,
  `tests/test_infrastructure_tempfiles.py`,
  `.agents/skills/external-service-contract-audit/references/external-service-contracts.md`,
  `docs/02.architecture/02.decisions/0069-authenticated-otlp-trace-and-log-export.md`,
  `docs/02.architecture/02.decisions/README.md`,
  `docs/02.architecture/01.descriptions/0007-current-local-gitops-platform.md`,
  `docs/05.operations/02.policies/0005-observability-platform-operations-policy.md`,
  `docs/05.operations/02.policies/0007-app-gitops-onboarding-policy.md`,
  `docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md`,
  `docs/05.operations/03.runbooks/0003-platform-expansion-bootstrap-runbook.md`,
  `docs/05.operations/03.runbooks/0009-k8s-observability-runbook.md`,
  `docs/03.specs/README.md` and this package.
- **Forbidden Paths**: `.env.example`, the accepted
  ADR-0045 and ADR-0046, other Spec packages, the residue ledger, and any other
  repository (hy-home.docker is read-only).
- **Approval Required**: none for the Git change; the merge waits on the HOME
  prerequisites below. Live checks, OpenBao writes and any `kubectl` mutation
  stay with the operator.
- **Static Validation**: `alloy fmt` and an offline `alloy run`, the offline
  mapping check, kustomize renders, the infrastructure, Vault/ESO, GitOps,
  manifest and policy contracts, the `cluster-gate` suite, ruff, and the staged
  document checks.
- **Live Validation**: DEFER to the operator after merge (EVD-007 to
  EVD-010).
- **Secret / Vault Handling**: the token is referenced only by OpenBao path
  `secret/platform/k8s-otlp`, property `token`, Secret
  `monitoring/k8s-otlp-token` and mount `/etc/k8s-otlp`; no value was read or
  printed. The offline check used a stub string.
- **Rollback Plan**: revert the change while HOME still serves the anonymous
  receiver and Loki push.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

- `alloy-k8s-logs.yaml`: logs and events go through `otelcol.receiver.loki`
  and `otelcol.processor.transform` (label to resource attribute, record
  attributes emptied), traces through `otelcol.receiver.otlp` on 4317, then one
  `otelcol.processor.batch` and `otelcol.exporter.otlphttp` to
  `alloy-external:4322` with `otelcol.auth.bearer` from `local.file`
  (`is_secret = true`). `loki.write` and the `cluster`/`env` log labels are
  removed; the metric pipeline is unchanged. The Deployment gains port
  `grpc-otlp` 4317 and the read-only token mount; `checksum/config` is
  `dee5d782d2b8aa57ac1cef098c41d50e66a9fedca79f557f4c5eb15505a3b372`. A new
  ClusterIP Service `alloy-k8s-otlp` serves 4317.
- New ExternalSecret `k8s-otlp-token` (wave `-1`, `vault-backend`,
  `platform/k8s-otlp`, `token`).
- `alloy-external` carries only `http-otlp-auth` 4322; `loki-external` is
  removed.
- istiod provider `otel-tracing` names
  `alloy-k8s-otlp.monitoring.svc.cluster.local:4317`.
- `monitoring` egress: 3100 replaced by 4322. `apps` egress: the host 4317 rule
  replaced by the monitoring Alloy pod on 4317. `traefik` has no
  NetworkPolicy and `monitoring` has no ingress policy, so no further allow is
  needed.
- ESO read policy and its validator add `secret/{data,metadata}/platform/k8s-otlp`.
- Contract script, external-service verifier, bootstrap warnings, tests and the
  skill reference follow the new shape.
- Alloy offers no secret-preserving trim (`string.trim_space` needs
  `convert.nonsensitive`, which shows the value in the UI), so the token value
  must carry no trailing newline; recorded in runbook 0009, the ExternalSecret
  comment and ADR-0069.
- Documents: ADR-0069 (proposed, supersedes ADR-0045) and its README row,
  AD-0007 3.4.0, policy 0005 2.1.0, policy 0007 2.1.0, runbooks 0001 2.2.2,
  0003 2.1.3 and 0009 3.1.0.

##### Blockers and Decisions

No repository blocker is open. The merge is held by the HOME prerequisites
under Remaining Conditions. ADR-0045 stays until the operator accepts ADR-0069.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria), [AC-0005](../spec.md#criteria), [AC-0006](../spec.md#criteria) | PASS | Offline and repository checks (EVD-002 to EVD-005, EVD-011); live checks pending (EVD-006 to EVD-010) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria), [AC-0005](../spec.md#criteria), [AC-0006](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-03 in this conversation to process hy-home.docker's reply hy-home-k8s-reply-20261203c.md and move k8s traces and logs to the authenticated 4322 receiver, merge held until the HOME steps; bounded work and verification","scope":["SPEC-0279","SPEC-0279-PLAN-0001","SPEC-0279-TSK-0001"],"reviewed_spec_sha256":"502601220e670dcde5b2fea7123966d4ec3721ca14f75f00cb96e4607b38beb4","reviewed_plan_sha256":"0db469be84514808b1599462016307e1ecba1cf6767451fab989006763545bd7","request_revision":"35ff604832b29c38854f536e6cacb573f90129c2ccb4f1743676a4d2e3905daf","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval, criterion acceptance, ADR acceptance or live-action authority follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | `config.alloy` extracted from the working-tree ConfigMap | `grafana/alloy:v1.18.1` in Docker (agent run, 2026-12-03) | `docker run --rm -v <dir>:/cfg:ro grafana/alloy:v1.18.1 fmt /cfg/config.alloy` | 0 | PASS | Parses; the formatted output differs only in tab indentation; recorded in this row | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Same `config.alloy` with stub token, Basic Auth and CA files mounted | `grafana/alloy:v1.18.1` in Docker, default stability level (agent run, 2026-12-03) | `alloy run --storage.path=/tmp/a /cfg/config.alloy` under `timeout 25` | 1 | PASS | The only evaluation errors are `discovery.kubernetes.*`, `loki.source.kubernetes` and `loki.source.kubernetes_events` failing "unable to load in-cluster configuration", expected outside a cluster; no `otelcol.*`, `local.file` or stability-level error, so every component used is generally available; recorded in this row | true | none |
| EVD-004 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | Test config cut from the real `config.alloy` text: `loki.source.api` in place of the Kubernetes sources, the real transform, batch, bearer and exporter blocks, exporter endpoint pointed at a local capture server, plus `otelcol.exporter.debug` | `grafana/alloy:v1.18.1` with `--stability.level=experimental` for the debug exporter only; `python:3.13-alpine` driver in the same network namespace (agent run, 2026-12-03) | Push two pod streams (with and without `app`) and one event stream, then read the capture and debug output | 0 | PASS | Pushes 204. Capture: `POST /v1/logs`, scheme `Bearer`, token equal to the stub. Resource attributes: pod with app `k8s.namespace.name=apps, k8s.pod.name=adminer-abc, k8s.container.name=adminer, k8s.node.name=k3d-hyhome-agent-0, service.name=adminer, deployment.environment=dev`; pod without app `service.name=coredns` (container fallback); event `service.name=kubernetes-events, deployment.environment=dev`; no record attributes and no `cluster`; recorded in this row | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria), [AC-0005](../spec.md#criteria) | WORK-001 | automated | Working tree of WORK-001 | Pinned validation venv, kubectl kustomize, ruff (agent run, 2026-12-03) | `bash scripts/validate-infrastructure-contracts.sh`; `validate-vault-eso-contracts.py --root .`; `bash scripts/validate-gitops-structure.sh`; `bash scripts/validate-policy-gates.sh .`; `bash scripts/validate-k8s-manifests.sh .`; `run-contract-tests.py --root . --suite cluster-gate`; `ruff check scripts tests`; `kubectl kustomize` of monitoring, external-services and network-policies | 0 | PASS | Failing first: the old contract script stopped at `required file not found: .../loki-external.yaml`; the updated tests against the old verifier failed 3 (`[FAIL] missing loki-external`); the split-slice test failed on the single-port file; the validator refused the new policy path (`must not contain additional platform paths`). After the change: contracts PASS, Vault/ESO PASS, structure, policy gates and manifests exit 0, `cluster-gate` 94 tests OK, ruff clean, renders 13, 6 and 6 documents. The remote write block, Basic Auth, CA and `cluster="k3d-hyhome"` are unchanged in the diff. `test_external_services_accept_split_named_ports` was deleted because its only subject, a two-port live route, is gone; recorded in the working tree | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Offline trace send through `otelcol.receiver.otlp` to the capture server | `telemetrygen` image | Pending | none | NOT_RUN | Pending — the session's auto-mode classifier refused the unpinned `telemetrygen:latest` pull; a limit of this run, not a failure. The trace receiver started without error (EVD-003). Next owner: operator, through EVD-008 | false | none |
| EVD-007 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | A pod in the cluster after merge and the LAN guard | Operator-run | Request to `http://alloy-external.platform.svc.cluster.local:4322/v1/logs` without a token, then Alloy export logs | none | NOT_RUN | Pending — expected 401 without a token and no 401 in the Alloy export; owner operator | true | none |
| EVD-008 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | Tempo after the switch | Operator-run | `{ resource.service.name = "adminer.apps" }` | none | NOT_RUN | Pending — expected a trace sent after the switch; owner operator | true | none |
| EVD-009 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Loki after the switch | Operator-run | `{cluster="hy-k8s"}` | none | NOT_RUN | Pending — expected streams with `pod` and `container` labels; owner operator | true | none |
| EVD-010 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Loki after the switch | Operator-run | `{cluster="hy-k8s", job="kubernetes-events"}` | none | NOT_RUN | Pending — expected event streams; owner operator | true | none |
| EVD-011 | [AC-0006](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | automated | Staged index of WORK-001 | Pinned validation venv; markdownlint-cli2 v0.23.0 (agent run, 2026-12-03) | `validate-document-lifecycle.py --mode staged`; `validate-links-and-owners.py`; `validate-markdown-profiles.py --mode strict`; `validate-affected-surfaces.py --root .`; `scripts/validation/repository/quality.py --root .`; markdownlint on the 13 changed Markdown files | 0 | PASS | Lifecycle PASS; links and profiles exit 0; affected surfaces 75/76, uncovered 0; repository quality exit 0; markdownlint 0 errors. Fixed before the pass: `layer` is not allowed on a proposed ADR, and an ADR may not link a Stage 03 package (REF-008). A leftover current-path scan finds only `.env.example` L23 and L25 (Remaining Conditions) and the dated 2026-12-02 observation in runbook 0003; recorded in the staged index | true | none |
| EVD-012 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria), [AC-0005](../spec.md#criteria), [AC-0006](../spec.md#criteria) | WORK-001 | review | The staged change of this package | Native `code-reviewer` subagent with shell access (not a verified read-only surface), 2026-12-03 | Independent review of the Alloy pipeline, Istio and network, ESO, validators and documents | 0 | PASS | No blocking finding. It read the Alloy v1.18.1 Loki receiver source: one resource per Loki entry, so the log-context resource transform never mixes pods. It confirmed bearer auth over plain OTLP/HTTP works, the metric section is byte-identical to HEAD, the checksum matches, `monitoring` is not injected and only `apps` is STRICT, and the receipts equal the staged blobs. Taken: three README lines still naming the retired Loki and anonymous Alloy paths (EVD-011's scan matched only literal tokens) are corrected; the OpenBao policy is the fourth merge gate and the cutover gap is recorded; `.secrets.baseline` leaves Forbidden Paths; a missing Secret is stated to stop metrics after an Alloy restart. Not taken: a redundant `apps` rule kept as documentation; per-entry resources and the unchanged 512Mi limit are watched in the live check; the cleartext token and the unauthenticated in-cluster 4317 receiver follow the HOME contract and the earlier path | true | none |
| EVD-013 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | Merged `f37f38e9` on `k3d-hyhome`, 2026-12-03 about 00:30-00:50Z: the four Argo CD Applications, the ExternalSecret, the Alloy rollout, a tokenless probe pod in `monitoring` and the Alloy export logs | Operator-run kubectl and curlimages/curl:8.11.1 (source: operator) | Request to `http://alloy-external.platform.svc.cluster.local:4322/v1/logs` without a token, then Alloy export logs | 0 | PASS | Operator observation: `platform-network-policies`, `platform-external-services` and `platform-monitoring` at `f37f38e9` and `platform-istiod` Synced and Healthy; ExternalSecret `k8s-otlp-token` `SecretSynced`, the token 64 bytes without a trailing newline; rollout complete; `alloy-k8s-otlp` Service present. A tokenless POST to `http://192.168.0.13:4322/v1/traces` returned 401. Through the Service the probe and Alloy's export first got `connection refused` because the live EndpointSlice still carried 4317/4318 (EVD-017); after the operator applied the Git file, the Alloy log showed no refusal, no 401 and no `Exporting failed` | true | EVD-007 |
| EVD-014 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | Tempo on the HOME host after 200 requests to `adminer.hy-k8s.home.arpa`, 2026-12-03 about 01:00Z; the adminer and traefik sidecar clusters; the Alloy metrics | Operator-run `pilot-agent request`, Alloy `/metrics`, Tempo `/api/search` (source: operator) | `{ resource.service.name = "adminer.apps" }` | 0 | PASS | Operator observation: the adminer sidecar tracer names cluster `outbound\|4317\|\|alloy-k8s-otlp.monitoring.svc.cluster.local` with `service_name adminer.apps`; adminer sent 5 and traefik 6 requests to it, all successful, so Istio's plaintext gRPC to the non-meshed Service works; Alloy accepted 44 spans, refused 0 and sent 44 to `4322/v1/traces` with no failed series; Tempo returned traces such as `22266e8a22cdfcff78fd6fb628a203bf` rooted at `traefik.traefik` `adminer:8080/*` with an `adminer.apps` span starting 01:00:17Z | true | EVD-008 |
| EVD-015 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Grafana Loki after the switch, 2026-12-03 | Operator-run Grafana Explore (source: operator) | `{cluster="hy-k8s"}` | 0 | PASS | Operator observation: `{cluster="hy-k8s"}` and `{cluster="hy-k8s", namespace="apps", container="adminer"}` return streams, so the `namespace` and `container` labels come from the resource attributes | true | EVD-009 |
| EVD-016 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Grafana Loki after the switch, 2026-12-03 | Operator-run Grafana Explore (source: operator) | `{cluster="hy-k8s", job="kubernetes-events"}` | 0 | PASS | Operator observation: event streams are returned | true | EVD-010 |
| EVD-017 | [AC-0004](../spec.md#criteria), [AC-0005](../spec.md#criteria) | WORK-001 | observation | The live EndpointSlice `alloy-external-1`, Argo CD `argocd-cm`, the orphan `loki-external-1` and Prometheus after the switch, 2026-12-03 | Operator-run kubectl and Grafana (source: operator) | `kubectl -n argocd get cm argocd-cm -o jsonpath='{.data.resource\.exclusions}'`; `kubectl apply -f gitops/platform/external-services/alloy-external.yaml`; `kubectl -n platform delete endpointslice loki-external-1`; `count(up{cluster="k3d-hyhome"})` | 0 | PASS | Finding missed by the Plan and the review: Argo CD's default `resource.exclusions` excludes `discovery.k8s.io/EndpointSlice`, so the applications showed Synced while the bootstrap-applied slice kept 4317/4318 and the Service port 4322 had no endpoint. The operator applied the Git file (break-glass) and the slice now carries `4322 http-otlp-auth`; the orphan `loki-external-1` was deleted after its Service was confirmed pruned. Runbooks 0001 2.2.3 and 0009 3.1.1 now carry this step. Metrics: `count(up{cluster="k3d-hyhome"})` returns data. `sum(rate(istio_requests_total{cluster="k3d-hyhome"}[5m]))` is empty, which predates this change (hy-home.docker reported no Istio request labels in HOME on 2026-12-03; the metric pipeline is byte-identical, EVD-012) and stays a separate open item | true | none |

##### Resolution Links

No earlier failure is open; the failing-first cases in EVD-005 were observed
and passed within the same row's run. EVD-013 to EVD-016 resolve the live rows
EVD-007 to EVD-010; EVD-006 stays NOT_RUN and optional, the live trace path
(EVD-014) covering it.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-003, EVD-014 | User decision of 2026-12-03 in this session accepting SPEC-0279 AC-0001 to AC-0006 and ADR-0069 after the live checks | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-004, EVD-015, EVD-016 | User decision of 2026-12-03 in this session accepting SPEC-0279 AC-0001 to AC-0006 and ADR-0069 after the live checks | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-013 | User decision of 2026-12-03 in this session accepting SPEC-0279 AC-0001 to AC-0006 and ADR-0069 after the live checks | user | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-005, EVD-017 | User decision of 2026-12-03 in this session accepting SPEC-0279 AC-0001 to AC-0006 and ADR-0069 after the live checks | user | platform | none |
| [AC-0005](../spec.md#criteria) | accept | accepted | EVD-012, EVD-017 | User decision of 2026-12-03 in this session accepting SPEC-0279 AC-0001 to AC-0006 and ADR-0069 after the live checks | user | platform | none |
| [AC-0006](../spec.md#criteria) | accept | accepted | EVD-011, EVD-012 | User decision of 2026-12-03 in this session accepting SPEC-0279 AC-0001 to AC-0006 and ADR-0069 after the live checks | user | platform | none |

##### Remaining Conditions

The HOME prerequisites were met and confirmed by hy-home.docker on 2026-12-03
(receiver 401 without a token, OpenBao value, the HOME `eso-read-platform`
policy carrying `platform/k8s-otlp`, LAN guard); the change merged as
`f37f38e9` and the live checks passed (EVD-013 to EVD-017). These remain:

- `.env.example` L23 and L25 still describe Loki 3100 and Alloy 4317/4318;
  stale comments left for the operator's decision.
- `istio_requests_total` is absent from HOME Prometheus for this cluster; it
  predates this change and is a separate item (owner platform).
- Argo CD does not manage EndpointSlices; the runbooks now name the operator
  step. Letting Argo CD manage them for `platform-external-services` is a
  separate decision.
- HOME records SPEC-0204 criterion 31 from these results.
- The user accepted the criteria and ADR-0069 on 2026-12-03; ADR-0045 was
  deleted in that change.

#### Handoff

##### Promotion Receipt

PROMO-001 and PROMO-002: runbook 0009 and policy 0005 carry the contract; the
user accepted the criteria on 2026-12-03.

##### Next Owner

The user accepted the criteria and ADR-0069 on 2026-12-03, ADR-0045 left the
tree in that change, and the Task is completed; the platform owner holds the
remaining conditions above. Residual risk: a wrong token or a down receiver
stops traces and logs while metrics continue.

## 적용과 확인

### 적용 방법

The operator completes the Remaining Conditions in order, merges, and records
EVD-007 to EVD-010.

### 확인 기준

The agent's rows are repository-static or local-container evidence; the live
rows are the operator's.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0279 Plan](../plan.md) |
| verifies | [SPEC-0279](../spec.md) |

### 외부 근거

The Spec lists the sources.
