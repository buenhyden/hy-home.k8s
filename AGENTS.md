Read `.agents/workflows/work-lifecycle.md` before acting.
Read `RTK.md` before acting.

# AGENTS.md

## Scope

### Allowed Scope

This file states no separate allowed-surface rule; it is a provider gateway.

### Instruction Precedence

#### Canonical Sources

Thin Codex and Antigravity provider gateway for `hy-home.k8s`. The common core comes
first; the Codex-only reads follow in their own block.

- Shared execution policy: `.agents/governance/agent-execution.md`
- Role and skill authority: `.agents/roles/registry.json`
- Responsibilities: `.agents/roles/README.md`
- Validation and handoff: `docs/00.workspace/04.quality/0001-quality.md`
- Approval and safety: `docs/00.workspace/04.quality/0002-approval-and-safety.md`
- Document authoring: `docs/99.templates/README.md`

Codex-only provider reads:

Read `.codex/provider.md` before acting.

Antigravity-only provider reads: an Antigravity session reads
`.agents/providers/antigravity/provider.md` first. Antigravity loads no folder
`AGENTS.md` below this root, so it reads every `AGENTS.md` from this root down
to a file's folder before reading or changing that file.

## Workflow

### Intake

#### Local Obligations

This gateway adds no obligation beyond the reads above and below.

### Execution

Read each selected role and its required `.agents/skills/<id>/SKILL.md`
procedures explicitly before acting; explicit reads complement native discovery; invocation grants no authority
([EXEC-R005](.agents/governance/agent-execution.md#requirements)).

## Boundaries

### Authority

The work lifecycle's stop rule and the approval and safety policy apply.

### Secrets and External Effects

The approval and safety policy applies.

## Verification

### Checks

The checks the invoking task selects under the quality policy apply.
- Fast native gate (`verify:fast` + `sandbox-check`): `bash scripts/verify-fast.sh`
- Permanent root routers: `docs/`, `examples/`, `gitops/`, `infrastructure/`, `policy/`, `scripts/`, `secrets/`, `tests/` (`README.md`)

### Reporting

#### Evidence and Limits

Tracked projections are repository-static configuration, not native discovery
or runtime enforcement evidence.

Hand off through the work lifecycle's Completion steps.
