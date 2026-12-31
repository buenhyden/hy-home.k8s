# AGENTS.md

Agent instructions for `docs/02.architecture/` and its `01.descriptions/` and
`02.decisions/` collections. The parent [`docs/AGENTS.md`](../AGENTS.md) still
applies.

## Scope

### Allowed Scope

Stage 02 holds product design that is not implemented yet: the product (local k8s GitOps platform) Architecture
Descriptions (AD), which expand requirements into system boundaries, views and
quality attributes, and its Architecture Decision Records (ADR), which record
durable platform decisions. The product AD/ADR are not permanent owners. The owner of each kind of
durable product meaning, and when a document may leave, are stated in the
[Stage 02 transfer](../00.workspace/03.process/0003-document-lifecycle.md#stage-02-transfer) section.
Work-system records (documents, agents, QA, CI,
Git, release, disposition) belong in `docs/00.workspace/02.architecture/`.

| Work here | Role (`.agents/roles/`) | Skills | Claude | Codex |
| --- | --- | --- | --- | --- |
| Make or change a structural decision | [architect](../../.agents/roles/architect.md) | `requirements-to-design`, `docs-stage-routing` | `.claude/agents/architect.md` | `.codex/agents/architect.toml` |
| Author AD or ADR text | [doc-writer](../../.agents/roles/doc-writer.md) | `docs-stage-conformance`, `docs-stage-routing`, `requirements-to-design` | `.claude/agents/doc-writer.md` | `.codex/agents/doc-writer.toml` |
| Review a decision's risk | [code-reviewer](../../.agents/roles/code-reviewer.md) | `risk-report` | `.claude/agents/code-reviewer.md` | `.codex/agents/code-reviewer.toml` |
| Keep collection indexes current | [wiki-curator](../../.agents/roles/wiki-curator.md) | `docs-stage-conformance`, `knowledge-map` | `.claude/agents/wiki-curator.md` | `.codex/agents/wiki-curator.toml` |

#### Non-goals

Non-goals are stated in rules 5 and 6 under Local Obligations.

### Instruction Precedence

The canonical sources are the documents linked or named in the opening paragraph
and in the rules under Local Obligations.

## Workflow

### Intake

#### Local Obligations

1. The parent folder decides the type: `01.descriptions/####-<slug>.md` uses
   `product/architecture-description`, `02.decisions/####-<slug>.md` uses
   `product/architecture-decision`. Start from the matching form in
   `docs/99.templates/02.templates/02.architecture/`; a new ADR starts from the
   product decision form, in every status.
2. AD states are `draft`, `in-review` and `active`; ADR states are
   `proposed`, `accepted` and `rejected`. Moving an ADR to `accepted` needs
   the operator's recorded approval. `rejected` is the decision outcome that
   triggers the ADR's exit, not a state kept in the tree: once the manual
   disposition review is satisfied, delete it in the same change, as the
   [document lifecycle policy](../00.workspace/03.process/0003-document-lifecycle.md)
   requires; otherwise defer.
3. An accepted ADR uses the product decision form. A conflicting clause is revised in place, or replaced by a successor,
   only as AUTHOR-R013 in
   [document authoring](../00.workspace/03.process/0002-document-authoring.md)
   states. A heading or table move that keeps every sentence and fact is not
   a revision, and folding the still-valid clauses of a current-state
   amendment into the ADRs it amends is not one either; the emptied amendment
   leaves under the document lifecycle policy. Neither is naming the current owner at the top of a
   transferred ADR, nor removing a clause that the Stage 02 transfer already moved.
   When a successor is used, write an ADR whose
   `supersedes` and Traceability keep the predecessor ID, and delete the
   predecessor in the same change. There is no `superseded` state in this stage.
4. Trace every AD and ADR to full `REQ-####-(FR|NFR|IF)-####` IDs. Do not
   cite a Spec as a back-reference for meaning; the owner named in the
   Stage 02 transfer section carries any still-current meaning.
5. Apply arc42 sections proportionally and prefer C4 context and container
   views. Do not copy Kubernetes manifests or GitOps desired state into a
   document body; link the implementing path.
6. Hand implementer-level contracts to `docs/03.specs/` and operating
   procedures to `docs/05.operations/`.
7. Update `01.descriptions/README.md` or `02.decisions/README.md` in the same change
   that adds, retitles or deletes a document.

### Execution

Inspecting and changing files follows the rules under Local Obligations.

## Boundaries

### Authority

#### Stop and Escalate

Stop and escalation conditions are stated in rule 2 under Local Obligations.

### Secrets and External Effects

#### Protected Actions

Protected actions are stated in rules 2 and 3 under Local Obligations.

## Verification

### Checks

Select the document checks in the parent `AGENTS.md`.

### Reporting

The quality policy's handoff contract applies.

#### Handoff

Handoff is stated in rule 6 under Local Obligations.
