Read `.agents/workflows/work-lifecycle.md` before acting.
Read `RTK.md` before acting.

# AGENTS.md

## Scope

### Allowed Scope

This file states no separate allowed-surface rule; it is a provider gateway.

#### Non-goals

This gateway adds no non-goal beyond the governance policies it loads; if work through it must be excluded, state it here.

### Instruction Precedence

#### Canonical Sources

Thin Codex and Antigravity provider gateway for `hy-home.k8s`. The common core comes
first; the Codex-only reads follow in their own block.

- Shared execution policy: `.agents/governance/agent-execution.md`
- Role and skill authority: `.agents/roles/registry.json`
- Responsibilities: `.agents/roles/README.md`
- Validation and handoff: `docs/00.workspace/04.quality/0001-quality.md`
- Document authoring: `docs/99.templates/README.md`

Codex-only provider reads:

Read `.codex/provider.md` before acting.
Read `.codex/CODEX.md` before acting.

Antigravity-only provider reads: an Antigravity session reads
`.agents/providers/antigravity/provider.md` first. Antigravity loads no folder
`AGENTS.md` below this root, so it reads every `AGENTS.md` from this root down
to a file's folder before reading or changing that file.

## Workflow

### Intake

#### Local Obligations

This gateway is a thin provider gateway and adds no obligation beyond the reads above and below; if it needs one, state it here.

### Execution

Read each selected role and its required `.agents/skills/<id>/SKILL.md`
procedures explicitly before acting; explicit reads complement native discovery; invocation grants no authority
([EXEC-R005](.agents/governance/agent-execution.md#requirements)).

## Boundaries

### Authority

#### Stop and Escalate

This gateway adds no stop condition beyond the work lifecycle's stop rule and the approval and safety policy; if work through it needs its own, state it here.

### Secrets and External Effects

#### Protected Actions

This gateway adds no protected action beyond the approval and safety policy; if work through it can start one, name it here.

## Verification

### Checks

This gateway runs no check of its own; the checks the invoking task selects under the quality policy apply. If it needs a required check, state it here.

### Reporting

#### Evidence and Limits

Tracked projections are repository-static configuration, not native discovery
or runtime enforcement evidence.

#### Handoff

This gateway hands off through the work lifecycle's Completion steps with no extra field; if it needs one, state it here.
