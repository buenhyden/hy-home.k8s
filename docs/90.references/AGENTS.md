# AGENTS.md

Agent instructions for `docs/90.references/` and its `01.research/`, `02.audits/` and
`03.data/` collections. The parent [`docs/AGENTS.md`](../AGENTS.md) still
applies.

## Scope

### Allowed Scope

Stage 90 holds evidence: external research, audits and data packs with their
observation dates, claims and coverage. It informs Stages 01 to 05 but is
never policy or current authority by itself.

| Work here | Role (`.agents/roles/`) | Skills | Claude | Codex |
| --- | --- | --- | --- | --- |
| Collect and classify source evidence | [docs-researcher](../../.agents/roles/docs-researcher.md) | `docs-stage-routing`, `knowledge-map` | `.claude/agents/docs-researcher.md` | `.codex/agents/docs-researcher.toml` |
| Author pack members | [doc-writer](../../.agents/roles/doc-writer.md) | `docs-stage-conformance`, `docs-stage-routing`, `requirements-to-design` | `.claude/agents/doc-writer.md` | `.codex/agents/doc-writer.toml` |
| Keep collection and pack routers current | [wiki-curator](../../.agents/roles/wiki-curator.md) | `docs-stage-conformance`, `knowledge-map` | `.claude/agents/wiki-curator.md` | `.codex/agents/wiki-curator.toml` |

`docs-researcher` is read-only (`read-only-research`); a writing role records
its findings.

#### Non-goals

Non-goals are stated in rule 5 under Local Obligations.

### Instruction Precedence

#### Canonical Sources

Canonical sources are the documents linked or named in the opening paragraph and in the rules under Local Obligations.

## Workflow

### Intake

#### Local Obligations

1. Every collection keeps three levels: the collection `README.md`, a pack
   router `####-<slug>/README.md` with the `reference/<kind>-pack` profile,
   and members `####-<slug>/m####-<slug>.md` with `reference/audit`,
   `reference/research` or `reference/data`.
2. Record each claim with its source, observation date and verification
   state. Prefer official and primary sources, and keep past local
   observations apart from current external knowledge.
3. Do not rewrite a published member to follow a later rename or form; add a
   new member or a dated addendum instead.
4. A pack README lists exactly its members. Stage the pack README together
   with member changes: the registry check compares the staged and worktree
   pack sets.
5. Never present a Stage 90 claim as a requirement, decision or policy; link
   the Stage 01, 02 or 05 owner that adopts it.

### Execution

Inspecting and changing files follows the rules under Local Obligations.

## Boundaries

### Authority

#### Stop and Escalate

This folder adds no stop condition beyond the work lifecycle's stop rule and the approval and safety policy; if work here needs its own, state it here.

### Secrets and External Effects

#### Protected Actions

This folder adds no protected action beyond the approval and safety policy; if work here can start one, name it here.

## Verification

### Checks

Select the document checks in the parent `AGENTS.md`. When pack topology
changes, use `validate-document-contract-registry.py` for that boundary.

### Reporting

#### Evidence and Limits

Evidence rules are stated in rule 2 under Local Obligations.

#### Handoff

Handoff is stated in rule 5 under Local Obligations.
