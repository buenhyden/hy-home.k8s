# AGENTS.md

Agent instructions for `gitops/`. The README is for human readers; these
rules are for AI agents. The repository root gateway (`AGENTS.md` or
`CLAUDE.md`) and `.agents/governance/` still apply.

## Scope

### Allowed Scope

The Git desired state that Argo CD reconciles for the local k3d platform: cluster bootstrap, AppProjects and ApplicationSets (`clusters/local`), root Applications (`apps/root`), shared platform components (`platform/*`) and workload patterns (`workloads/*`). `platform/external-services` is the source of truth for external service endpoints.

| Work in `gitops/` | Role (`.agents/roles/`) | Skills (`.agents/skills/<id>/SKILL.md`) | Claude | Codex |
| --- | --- | --- | --- | --- |
| Change manifests | [k8s-implementer](../.agents/roles/k8s-implementer.md) | `gitops-workflow`, `deployment-strategies`, `k8s-validate`, `external-service-contract-audit` | `.claude/agents/k8s-implementer.md` | `.codex/agents/k8s-implementer.toml` |
| Review sync, ownership and drift | [gitops-reviewer](../.agents/roles/gitops-reviewer.md) | `gitops-workflow`, `k8s-validate`, `external-service-contract-audit` | `.claude/agents/gitops-reviewer.md` | `.codex/agents/gitops-reviewer.toml` |
| Review ingress, DNS and NetworkPolicy | [network-reviewer](../.agents/roles/network-reviewer.md) | `risk-report` | `.claude/agents/network-reviewer.md` | `.codex/agents/network-reviewer.toml` |
| Review metrics, logs and alerts | [observability-reviewer](../.agents/roles/observability-reviewer.md) | `risk-report` | `.claude/agents/observability-reviewer.md` | `.codex/agents/observability-reviewer.toml` |
| Review RBAC, secrets and isolation | [security-auditor](../.agents/roles/security-auditor.md) | `k8s-security-audit`, `vulnerability-patterns` | `.claude/agents/security-auditor.md` | `.codex/agents/security-auditor.toml` |

Claude reads each skill through `.claude/skills/<id>`. Native loading and
permission limits are in [`.claude/provider.md`](../.claude/provider.md) and
[`.codex/provider.md`](../.codex/provider.md); approval boundaries are in
[approval and safety](../docs/00.workspace/04.quality/0002-approval-and-safety.md).

### Instruction Precedence

The canonical sources are the documents linked or named in the opening paragraph
and in the rules under Local Obligations.

## Workflow

### Intake

#### Local Obligations

1. Change the platform only through this tree, a reviewed pull request and Argo CD reconciliation. Never run `kubectl apply`, `delete`, `patch` or `argocd app sync` against the live cluster; those are bootstrap-only or break-glass and need explicit approval.
2. Never commit a secret value. Reference secrets through ExternalSecret and the Vault/OpenBao store; Vault and ESO own the values.
3. Keep AppProject boundaries, sync waves and namespace ownership consistent with the GitOps and service mesh policies (`docs/05.operations/02.policies/README.md`) and the accepted ADRs.
4. Change external endpoints only in `platform/external-services/` and keep them consistent with REQ-0004.
5. Static checks are repository evidence; live sync and health need a separate read-only observation.
6. When a change alters a request path, Service, volume, secret link, canary step or sync behavior shown in the WS-AD-0005 diagrams, update the Mermaid source, the SVG and the alternative text in the same pull request, as its [diagram maintenance rules](../docs/00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#diagram-maintenance) state.

### Execution

Inspecting and changing files follows the rules under Local Obligations.

## Boundaries

### Authority

#### Stop and Escalate

Stop and escalation conditions are stated in rule 1 under Local Obligations.

### Secrets and External Effects

#### Protected Actions

Protected actions are stated in rules 1 and 2 under Local Obligations.

## Verification

### Checks

Run the selected checks with
`"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py staged`, or these
directly:

- `bash scripts/validate-gitops-structure.sh`
- `bash scripts/validate-k8s-manifests.sh .`
- `bash scripts/validate-policy-gates.sh .`
- `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-gitops-change-set.py --root . --base-ref HEAD`
- `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-vault-eso-contracts.py --root .`

### Reporting

#### Evidence and Limits

Evidence limits are stated in rule 5 under Local Obligations.

Hand off through the work lifecycle's Completion steps.
