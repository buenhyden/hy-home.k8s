# AGENTS.md

Agent instructions for `infrastructure/`. The README is for human readers; these
rules are for AI agents. The repository root gateway (`AGENTS.md` or
`CLAUDE.md`) and `.agents/governance/` still apply.

## Scope

### Allowed Scope

Bootstrap assets for the local platform: the Linux server, Docker Engine and k3d cluster definition, external service contracts, Argo CD install values, MetalLB manifests and the `bootstrap-local.sh` entrypoint. Steady-state changes go through `gitops/`, not here.

| Work in `infrastructure/` | Role (`.agents/roles/`) | Skills (`.agents/skills/<id>/SKILL.md`) | Claude | Codex |
| --- | --- | --- | --- | --- |
| Change bootstrap assets | [k8s-implementer](../.agents/roles/k8s-implementer.md) | `deployment-strategies`, `k8s-validate`, `external-service-contract-audit` | `.claude/agents/k8s-implementer.md` | `.codex/agents/k8s-implementer.toml` |
| Review network and ingress addressing | [network-reviewer](../.agents/roles/network-reviewer.md) | `risk-report` | `.claude/agents/network-reviewer.md` | `.codex/agents/network-reviewer.toml` |
| Review bootstrap secret handling | [security-auditor](../.agents/roles/security-auditor.md) | `k8s-security-audit` | `.claude/agents/security-auditor.md` | `.codex/agents/security-auditor.toml` |

Claude reads each skill through `.claude/skills/<id>`. Native loading and
permission limits are in [`.claude/provider.md`](../.claude/provider.md) and
[`.codex/provider.md`](../.codex/provider.md); approval boundaries are in
[approval and safety](../docs/00.workspace/04.quality/0002-approval-and-safety.md).

#### Non-goals

Non-goals are stated in rule 2 under Local Obligations.

### Instruction Precedence

The canonical sources are the documents linked or named in the opening paragraph
and in the rules under Local Obligations.

## Workflow

### Intake

#### Local Obligations

1. Do not run bootstrap scripts, `k3d`, `helm` or `kubectl` against a live host or cluster without explicit operator approval; bootstrap is an operator action.
2. Do not move steady-state platform configuration here; it belongs in `gitops/`.
3. Keep MetalLB pools, ingress addresses and external endpoints consistent with `gitops/platform/external-services/` and REQ-0004.
4. Never commit kubeconfigs, tokens, certificates or secret values.
5. When a change alters a request path, Service, volume, secret link, canary step or sync behavior shown in the WS-AD-0005 diagrams, update the Mermaid source, the SVG and the alternative text in the same pull request, as its [diagram maintenance rules](../docs/00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#diagram-maintenance) state.

### Execution

Inspecting and changing files follows the rules under Local Obligations.

## Boundaries

### Authority

#### Stop and Escalate

Stop and escalation conditions are stated in rule 1 under Local Obligations.

### Secrets and External Effects

#### Protected Actions

Protected actions are stated in rules 1 and 4 under Local Obligations.

## Verification

### Checks

Before the commit, run
`"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick`, which selects
the regression suites from uncommitted changes. The commit hook runs `staged`,
which runs none of them. Focused checks:

- `bash scripts/validate-infrastructure-contracts.sh`
- `bash scripts/validate-k8s-manifests.sh .`
- `"$HOME/.venvs/hyhome-validation/bin/python" scripts/run-contract-tests.py --root . --suite cluster-gate`

### Reporting

The quality policy's handoff contract and the work lifecycle's Completion steps apply.
