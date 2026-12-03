---
title: "Live and Native Observations Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0278-TSK-0001"
parent_ids: ["SPEC-0278-PLAN-0001"]
---

# Task: Live and Native Observations

## 문서 개요

### 목적과 독자

This Task records the observation lines, the skill repair and their evidence for
the [Plan](../plan.md) and [Spec](../spec.md). The operator and the runbook 0003
owner read it.

### 책임과 적용 범위

WORK-001 serves AC-0001, AC-0002 and AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator ran the live and native checks that the Spec lists
and reported them in this session. The agent that wrote this package ran none
of the live or native steps and records each with its source.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval, criterion acceptance or live-action authority.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: any cluster, kubectl or external model command, the
  Stage 03 README and residue ledger, the SPEC-0277 package and its policy,
  guide and workflow text, other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery; no protected action is taken.
- **Static Validation**: the skill and governance suites selected for the skill
  and provider notes, ruff, markdownlint, profiles, links and lifecycle.
- **Live Validation**: none by the agent; the live results are the operator's
  observations recorded in EVD-002 to EVD-006.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

Runbook 0003 now shows each live step as observed on 2026-12-02 with its
result and limit, and names what stays unobserved. `.claude/provider.md` and
`.codex/provider.md` carry the native skill runs and the Codex guard admit path
in their observed style. `.agents/skills/k8s-validate/SKILL.md` runs
`scripts/qa.py` through `"$HOME/.venvs/hyhome-validation/bin/python"` and links
guide 0011. No test pinned the old skill text, so no test changed.

##### Blockers and Decisions

No blocker is open. The corrected skill has not been re-run in Codex or Claude;
that stays with the operator.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Operator observations (EVD-002 to EVD-006), repository checks (EVD-007), reviews (EVD-008, EVD-009), Codex re-run (EVD-010) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation to record the operator's live and native observations and repair the k8s-validate interpreter; bounded work and verification","scope":["SPEC-0278","SPEC-0278-PLAN-0001","SPEC-0278-TSK-0001"],"reviewed_spec_sha256":"746e1aef9d7bec2d38e543073b66bfff556f5b25bc45d4ee91cff3e9fcef1cc8","reviewed_plan_sha256":"0ad0b7c495540c4649b8fee9b6f74bb28922d471332f7f3e55c10827c0300a8d","request_revision":"c1d5cc9c01b94b347808e55ca2b2217eddba5eb473fed65a151f908a1b651a66","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval, criterion acceptance or live-action authority follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | Runbook 0003 live steps on `k3d-hyhome`, about 12:40-13:30Z | Operator-run `kubectl` (source: operator, reported in this session; not an agent run) | ESO CRD conversion, v1beta1 client metrics, adminer Rollout, istiod CNI redirection, mTLS plaintext probe, Kiali, tracing end to end | none | PASS | 2026-12-02 operator observation. ESO CRD conversion `None` on all four CRDs; no `apiserver_request_total` for `external-secrets.io` `v1beta1` (limit: counters since an API server start about a day earlier, an unserved version may be labelled differently); adminer Rollout Healthy, ready 1 want 1; meshed pods have `istio-validation,istio-proxy` and no `istio-init`, four `istio-cni-node` pods; unmeshed curl pod in temporary `mtls-probe` got `000`, `Connection reset by peer`, exit 56, namespace deleted; Kiali graph shows adminer traffic, no prometheus, grafana or tracing errors in 24 h; tracing provider `otel-tracing` to `alloy-external.platform.svc.cluster.local:4317`, sidecar `/clusters` cx_connect_fail 0 rq_total 4 rq_success 4 rq_error 0 healthy, Tempo trace `9b0bb30bf745e97dbd1c71da25faf07c` rooted at `traefik.traefik` with an `adminer.apps` span. Pre-upgrade backup not applicable (ESO 0.17.0 already applied). Server-B findings were handed off to `hy-home.docker` outside this repository; recorded in Runbook 0003 observation lines | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | External platform charts: cert-manager v1.17.2, external-secrets 0.17.0, headlamp 0.41.0, istio base/cni/istiod 1.31.4, kiali-operator 2.10.0, argo-rollouts 2.40.9, traefik 42.1.3 | Operator-run `scripts/render-platform-chart-kinds.sh` (source: operator, reported in this session) | `bash scripts/render-platform-chart-kinds.sh .` | none | PASS | 2026-12-02 operator observation: `[PASS] rendered platform chart kinds are covered by the platform AppProject allow-lists`; recorded in Operator report | true | none |
| EVD-004 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Claude `/k8s-validate` run, 11:31-11:32Z | Operator-run Claude skill (source: operator; client version not recorded) | `/k8s-validate` | none | PASS | 2026-12-02 operator observation: discovered natively through the `.claude/skills` link; YAML 104 OK, assurance render 14 PASS and 9 DEFER, schema 20 PASS and 17 SKIPPED, kube-linter v0.8.3 PASS, structure, external-service and secrets PASS; recorded in `.claude/provider.md` | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Codex `$k8s-validate` run, 11:30-11:35Z | Operator-run codex-cli 0.172.0 (source: operator) | `$k8s-validate` | none | FAIL | 2026-12-02 operator observation: discovered and ran; `selected-nonstyle` FAILED because the skill told Codex to run `python3 scripts/qa.py` and the system python3 lacks `pre_commit` (guide 0011 requires the validation environment interpreter); recorded in `.codex/provider.md` | true | none |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | Codex write guard, 2026-12-02 11:36:58 | Operator-run codex-cli 0.172.0 (source: operator) | A `README.md` blank-line edit asked of Codex after brief 7a529a66 was recorded | none | PASS | 2026-12-02 operator observation: the guard's `PreToolUse` context fired on a nested `apply_patch` and admitted it; the change was reverted at the operator's request; recorded in `.codex/provider.md` | true | none |
| EVD-007 | [AC-0003](../spec.md#criteria), [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree and staged index of the seven WORK-001 files | Pinned validation venv (agent's own run, 2026-12-02 15:00-15:20Z); `unittest` suites; markdownlint-cli2 v0.23.0 | `run-contract-tests.py --suite agent-governance`, `--suite document-lifecycle`, `--suite document`; `unittest tests.test_native_skill_envelope`; the registry, lifecycle (staged), knowledge-surface, markdown-profiles, repository-quality and external-service-contracts validators; markdownlint | 0 | PASS | agent-governance 109 OK, document-lifecycle 95 OK, document 1274 OK (4 skipped), native skill envelope 3 OK; the six validators PASS; markdownlint 0 errors. No test pinned the old `python3 scripts/qa.py` text, so no test changed and no failing-first case exists. Not run by the agent: `validate-links-and-owners.py` fails only on this package's missing Stage 03 README row, which the parent adds before commit; `validate-work-residue-ledger.py` then failed only on a separate package outside this change. The corrected skill is not re-run in Codex or Claude; recorded in the working tree and index | true | none |
| EVD-008 | [AC-0003](../spec.md#criteria) | WORK-001 | review | The `k8s-validate` 1.1.1 change and the WGOV-CORE extension "Kubernetes/GitOps/bootstrap/external-service procedures" in `docs/99.templates/registry.json` | Repository review | Read the extension's applicability, checks, review and retirement fields against the changed skill | 0 | PASS | The extension review that any `k8s-validate` change requires: the change names the validation interpreter only; the extension still applies, its checks are unchanged and its retirement condition is not met | true | none |
| EVD-009 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | The uncommitted change of this package | Native read-only `code-reviewer` subagent | Independent review of the observations, attribution, limits and skill command | 0 | PASS | No blocking finding. Taken: the runbook names the existing cluster, the canary item says only the steady state was seen and the mTLS item says injected-to-injected plaintext was not tried; the Codex time carries `Z`; EVD-007 no longer depends on another package; the extension review is EVD-008. Not taken: EVD-003's chart render stays only in this Task, as the render is a check result, not a durable contract; other readers that still name `python3 scripts/qa.py` are outside this scope | true | none |
| EVD-010 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Codex `$k8s-validate` run on 2026-12-03 at HEAD `e2094725`, after the corrected skill merged | Operator-run Codex, client version not recorded (source: operator) | `$k8s-validate` | none | PASS | Operator observation: no blocking failure; kube-linter passed through its pinned v0.8.3 hook, the path that failed in EVD-005; YAML syntax, GitOps structure, external Service and EndpointSlice, secret and Conftest checks passed; 14 Kustomize renders (v5.8.1) and 20 built-in schema targets (jsonschema 4.26.0, Kubernetes 1.35.0) passed. Limits: the changed-path `quick` profile selected nothing, the full `staged` profile was not run, 17 custom-resource schemas were skipped and 9 external chart renders and live state were deferred; recorded in `.codex/provider.md` 2.1.3 | true | EVD-005 |
| EVD-011 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Native `/k8s-validate` invoked by the operator in Claude Code on 2026-12-03, `main@b6d93f3f`, clean tree | Claude Code session; validation venv interpreter; kustomize v5.8.1; jsonschema 4.26.0 with Kubernetes 1.35.0 schemas; kube-linter v0.8.3 pinned hook | `/k8s-validate` | 0 | PASS | The skill was discovered through `.claude/skills` and ran with the validation environment interpreter. `qa.py quick` selects no target on a clean tree, so the registered checks ran directly, each exit 0: k8s-manifests, gitops-structure, infrastructure-contracts, policy-gates, secret-handling, vault-eso-contracts, external-service-contracts; platform assurance render 14 PASS and 9 DEFER (external charts), schema 20 PASS and 17 SKIPPED (custom resources); `check-yaml` and kube-linter through the pinned pre-commit hooks passed on 99 files. Not reached: the full `staged` profile (nothing staged), the document and regression suites, live state (DEFER) | true | none |

##### Resolution Links

EVD-010 resolves EVD-005: the operator re-ran the corrected skill in Codex on
2026-12-03, and the lane that failed passed.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User decision of 2026-12-03 in this session accepting SPEC-0278 AC-0001 after the independent review; AC-0002 and AC-0003 wait for the Codex re-run that resolves EVD-005 | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-004, EVD-006, EVD-010 | User decision of 2026-12-03 in this session accepting SPEC-0278 AC-0002 and AC-0003 after the Codex re-run resolved EVD-005 | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-007, EVD-008, EVD-010 | User decision of 2026-12-03 in this session accepting SPEC-0278 AC-0002 and AC-0003 after the Codex re-run resolved EVD-005 | user | platform | none |

##### Remaining Conditions

- Clients outside the cluster that call `external-secrets.io/v1beta1` are not
  excluded, because the API server counters are limited; owner operator.
- The Server-B findings belong to `hy-home.docker` and were handed off outside
  this repository; this Task holds no detail of them.

#### Handoff

##### Promotion Receipt

PROMO-001: the observed steps and limits are in runbook 0003, the native observations in the provider notes and the interpreter in the skill; the user accepted AC-0001 to AC-0003 on 2026-12-03.

##### Next Owner

The user accepted the criteria on 2026-12-03, and the Task is completed; the platform owner
holds the remaining conditions above.

## 적용과 확인

### 적용 방법

The runbook owner reads the observation lines and repeats the live steps after
a chart change.

### 확인 기준

The live and native rows are the operator's observations; the agent's checks
are repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0278 Plan](../plan.md) |
| verifies | [SPEC-0278](../spec.md) |

### 외부 근거

The Spec lists the sources.
