# AGENTS.md

Agent instructions for `docs/01.requirements/`. The parent
[`docs/AGENTS.md`](../AGENTS.md) still applies; this file adds the rules of
the requirements stage.

## Scope

### Allowed Scope

Stage 01 holds Requirement Packages: the solution-independent problem, goals,
stakeholder needs, functional, non-functional and interface requirements,
constraints and acceptance criteria. Design belongs to Stage 02 and change
contracts to Stage 03.

| Work here | Role (`.agents/roles/`) | Skills | Claude | Codex |
| --- | --- | --- | --- | --- |
| Write or revise a requirement | [architect](../../.agents/roles/architect.md) | `requirements-to-design`, `docs-stage-routing` | `.claude/agents/architect.md` | `.codex/agents/architect.toml` |
| Author the package text and traceability | [doc-writer](../../.agents/roles/doc-writer.md) | `docs-stage-conformance`, `docs-stage-routing`, `requirements-to-design` | `.claude/agents/doc-writer.md` | `.codex/agents/doc-writer.toml` |
| Keep the README index current | [wiki-curator](../../.agents/roles/wiki-curator.md) | `docs-stage-conformance`, `knowledge-map` | `.claude/agents/wiki-curator.md` | `.codex/agents/wiki-curator.toml` |

#### Non-goals

Non-goals are stated in the opening text of Allowed Scope: design belongs to Stage 02 and change contracts to Stage 03.

### Instruction Precedence

#### Canonical Sources

Canonical sources are the documents linked or named in the opening paragraph and in the rules under Local Obligations.

## Workflow

### Intake

#### Local Obligations

1. Profile `sdlc/requirement`; start from
   `docs/99.templates/02.templates/01.requirements/requirement-package.template.md`
   and name the file `####-<slug>.md`. Reuse an existing package for the same
   problem instead of creating a duplicate.
2. Issue stable IDs `REQ-####-FR-####`, `REQ-####-NFR-####` and
   `REQ-####-IF-####`. Keep IDs stable on the current baseline; downstream AD,
   ADR and Spec rows trace the full ID. A final-baseline allocation follows
   only its explicitly approved conversion scope.
3. Valid states are `draft`, `in-review` and `approved`. Only `approved` is
   current requirement authority. Draft creation, revision, review and focused
   document checks may proceed within the writing scope. Before implementation,
   operation or completion, verify the applicable approved basis or separate
   scoped authority and keep the draft status intact. Follow the
   [document lifecycle policy](../00.workspace/03.process/document-lifecycle.md#requirements)
   for the authority and evidence boundary.
4. This stage has no `superseded`, `retired` or `deprecated` state. A replaced
   or completed document leaves the tree once its durable obligations are in
   the owning current document; no `Archived Lineage` entry is required, and
   Git history keeps the bytes. An existing `Archived Lineage` table stays
   until P17 removes it.
5. Keep requirements implementation-independent. Do not copy manifests,
   commands or change-scoped execution contracts here.
6. Agent capability requirements state allowed and forbidden actions and the
   human-in-the-loop points, in English.
7. When a requirement changes, update the linked AD, ADR and Spec traceability
   and this stage's README index in the same change.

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

Select the document checks in the parent `AGENTS.md`; the
lifecycle check enforces the state edges above.

### Reporting

#### Evidence and Limits

This folder adds no evidence rule beyond the quality policy's handoff contract; if a check here has a limit to report, state it here.

#### Handoff

This folder hands off through the work lifecycle's Completion steps with no extra field; if it needs one, state it here.
