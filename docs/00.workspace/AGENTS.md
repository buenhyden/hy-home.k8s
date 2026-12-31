# AGENTS.md

Agent instructions for `docs/00.workspace/`, the workspace (W) layer shared by
people and agents, plus the baseline architecture of the implemented local k3d
GitOps platform. The parent [`docs/AGENTS.md`](../AGENTS.md) still applies.

## Scope

### Allowed Scope

This stage owns how work is done here and the current baseline architecture:
local Kubernetes vocabulary (`01.project/`), workspace work-system and
implemented platform baseline architecture (`02.architecture/`), SDLC, document
and Git process (`03.process/`), quality, formatting and approval
(`04.quality/`), reproducible local validation preparation (`05.environment/`)
and maintenance (`06.maintenance/`), as `SDLC-R036` and `WS-ADR-0018` assign
the W layer.

| Work here | Role (`.agents/roles/`) | Skills | Claude | Codex | Antigravity |
| --- | --- | --- | --- | --- | --- |
| Write a workspace policy change the operator decided | [doc-writer](../../.agents/roles/doc-writer.md) | `docs-stage-conformance`, `docs-stage-routing` | `.claude/agents/doc-writer.md` | `.codex/agents/doc-writer.toml` | `.agents/agents/doc-writer.md` |
| Work-system or baseline platform AD, or work-system ADR | [architect](../../.agents/roles/architect.md) | `requirements-to-design`, `docs-stage-routing` | `.claude/agents/architect.md` | `.codex/agents/architect.toml` | `.agents/agents/architect.md` |
| Author vocabulary, guide, runbook or README text | [doc-writer](../../.agents/roles/doc-writer.md) | `ops-runbook`, `docs-stage-conformance`, `docs-stage-routing` | `.claude/agents/doc-writer.md` | `.codex/agents/doc-writer.toml` | `.agents/agents/doc-writer.md` |
| Indexes and owner navigation | [wiki-curator](../../.agents/roles/wiki-curator.md) | `docs-stage-conformance`, `knowledge-map` | `.claude/agents/wiki-curator.md` | `.codex/agents/wiki-curator.toml` | `.agents/agents/wiki-curator.md` |

#### Non-goals

Product requirements and operations stay in Stages 01 and 05; product
design and decisions that are not implemented yet (`PROD-AD-*`, `PROD-ADR-*`)
stay in Stage 02 (`docs/02.architecture/`). Agent execution rules stay in
`.agents/governance/`; provider-native values stay in `.claude/`, `.codex/`,
and Antigravity's tracked native surface (`.agents/hooks.json`,
`.agents/agents/`, `.agents/providers/antigravity/`). Antigravity runtime
enforcement and unobserved capabilities stay separate evidence in its provider
note; Gemini CLI is not a target.

### Instruction Precedence

The canonical sources are the documents linked or named in the opening paragraph
and in the rules under Local Obligations.

## Workflow

### Intake

#### Local Obligations

1. One meaning has one active owner. A rule ID is owned by one policy; `SAFE`
   and `GIT` are split between this stage and `.agents/governance/`, and the
   registry `policy_rule_ids` record of each half lists its rule IDs.
2. Do not copy a policy body into `.agents/`, a provider file or a form; link
   the owner instead.
3. Put a decision about how work is done (documents, agents, QA, CI, Git,
   release, disposition) in `02.architecture/02.decisions/` (`WS-ADR-####`); a
   product platform decision starts in `docs/02.architecture/02.decisions/`
   (`PROD-ADR-####`) and, once implemented, moves as the [Stage 02 transfer](03.process/0003-document-lifecycle.md#stage-02-transfer)
   states. Put durable workspace and implemented platform baseline
   descriptions (`WS-AD-0001`~`0005`) in `02.architecture/01.descriptions/`.
   Each architecture folder numbers its own family (A02B); a new number exceeds
   every number of its family in the comparison base. Never renumber an
   existing document (A02B, `WS-ADR-0019`).
4. Create a numbered category folder only when it holds a real document;
   update this stage's README in the same change.
5. A move keeps document IDs, rule IDs and historical bodies (`DOCLIFE-R023`).

### Execution

Inspecting and changing files follows the rules under Local Obligations.

## Boundaries

### Authority

The work lifecycle's stop rule and the approval and safety policy apply.

### Secrets and External Effects

The approval and safety policy applies.

## Verification

### Checks

Select the document checks in the parent `AGENTS.md`; a policy change also
selects the governance checks registered for it.

### Reporting

The quality policy's handoff contract and the work lifecycle's Completion steps apply.
