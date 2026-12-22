# AGENTS.md

Agent instructions for `docs/` and every stage below it; each stage adds its
own `AGENTS.md`. The READMEs in this tree are for human readers; these rules
are for AI agents. The repository root gateway (`AGENTS.md` or `CLAUDE.md`)
and `.agents/governance/` still apply.

## Scope

### Allowed Scope

`docs/` is the staged documentation source of truth: the workspace layer
shared by people and agents (00), requirements (01),
architecture (02), change Specs (03), operations (05), references (90), the
unvalidated archive (98) and the Stage 99 registry and forms. Agents here
write or review governed documents; they do not change runtime state.

Pick the responsibility first, then read its common role and skills and the
projection for your provider.

| Work in `docs/` | Role (`.agents/roles/`) | Skills (`.agents/skills/<id>/SKILL.md`) | Claude | Codex |
| --- | --- | --- | --- | --- |
| Author or update a governed document | [doc-writer](../.agents/roles/doc-writer.md) | `docs-stage-routing`, `docs-stage-conformance`, `requirements-to-design` | `.claude/agents/doc-writer.md` | `.codex/agents/doc-writer.toml` |
| Stage 01 requirements | [doc-writer](../.agents/roles/doc-writer.md) | `requirements-to-design`, `docs-stage-routing` | `.claude/agents/doc-writer.md` | `.codex/agents/doc-writer.toml` |
| Stage 02 structure and decisions | [architect](../.agents/roles/architect.md) | `requirements-to-design`, `docs-stage-routing` | `.claude/agents/architect.md` | `.codex/agents/architect.toml` |
| Stage 03 Spec, Plan and Task breakdown | [supervisor](../.agents/roles/supervisor.md) | `task-breakdown`, `execution-plan`, `risk-report` | `.claude/agents/supervisor.md` | `.codex/agents/supervisor.toml` |
| Stage 05 runbooks and incident records | [doc-writer](../.agents/roles/doc-writer.md) | `ops-runbook`, `docs-stage-conformance` | `.claude/agents/doc-writer.md` | `.codex/agents/doc-writer.toml` |
| Stage 05 incident analysis and report drafts | [incident-responder](../.agents/roles/incident-responder.md) | `incident-postmortem`, `rca-methodology` | `.claude/agents/incident-responder.md` | `.codex/agents/incident-responder.toml` |
| Stage 90 sourcing (the [doc-writer](../.agents/roles/doc-writer.md) authors the pack) | [docs-researcher](../.agents/roles/docs-researcher.md) | `docs-stage-routing`, `knowledge-map` | `.claude/agents/docs-researcher.md` | `.codex/agents/docs-researcher.toml` |
| README navigation and cross-links | [wiki-curator](../.agents/roles/wiki-curator.md) | `docs-stage-conformance`, `knowledge-map` | `.claude/agents/wiki-curator.md` | `.codex/agents/wiki-curator.toml` |

Claude reads each skill through `.claude/skills/<id>`, a link to the common
skill. A documentation change request follows the
[doc-update prompt](../.agents/prompts/doc-update.md), exposed as
`.claude/commands/doc-update.md`. Native loading and permission limits are in
[`.claude/provider.md`](../.claude/provider.md) and
[`.codex/provider.md`](../.codex/provider.md).

#### Non-goals

Non-goals are stated in the opening text of Allowed Scope: agents here do not change runtime state.

### Instruction Precedence

#### Canonical Sources

Canonical sources are the documents linked or named in the opening paragraph and in the rules under Local Obligations.

## Workflow

### Intake

#### Local Obligations

1. Follow the [work lifecycle](../.agents/workflows/work-lifecycle.md),
   [document authoring](00.workspace/03.process/0002-document-authoring.md) and
   [document lifecycle](00.workspace/03.process/0003-document-lifecycle.md) policies.
2. Choose the owning stage and profile from `docs/99.templates/registry.json`
   and start from the matching form in `docs/99.templates/02.templates/`.
3. Write agent-executable sections such as `AI Agent Requirements` and
   `Agent Execution Notes` in English. Human-facing prose follows the
   document language contract of its profile.
4. Keep READMEs human-facing. Put agent rules for a folder in its
   `AGENTS.md`, never in a README.
5. Treat `docs/98.archive/` as unvalidated history. Never use it as current
   authority or design input; link the current owner instead.
6. Do not rewrite completed Task evidence to satisfy a later form.
7. Each stage has its own `AGENTS.md` with the stage's profiles, states and
   rules: [00](00.workspace/AGENTS.md), [01](01.requirements/AGENTS.md), 02 (`02.architecture/AGENTS.md`),
   03 (`03.specs/AGENTS.md`), [05](05.operations/AGENTS.md),
   [90](90.references/AGENTS.md) and [99](99.templates/AGENTS.md). Read the
   one for the stage you change; `docs/98.archive/` has none.
8. Select checks under the [quality policy](00.workspace/04.quality/0001-quality.md#ordinary-document-selection).
   Check the affected documents and incoming references for profile,
   relationship, link and lifecycle changes. Governance, Registry, form and
   executable changes select the focused checks registered for those surfaces.
   The staged delivery route checks the exact index.

### Execution

Inspecting and changing files follows the rules under Local Obligations.

## Boundaries

### Authority

#### Stop and Escalate

This folder adds no stop condition beyond the work lifecycle's stop rule and the approval and safety policy; if work here needs its own, state it here.

### Secrets and External Effects

#### Protected Actions

Protected actions are stated in the opening text of Allowed Scope: agents here do not change runtime state.

## Verification

### Checks

Required checks are stated in rule 8 under Local Obligations.

### Reporting

#### Evidence and Limits

This folder adds no evidence rule beyond the quality policy's handoff contract; if a check here has a limit to report, state it here.

#### Handoff

This folder hands off through the work lifecycle's Completion steps with no extra field; if it needs one, state it here.
