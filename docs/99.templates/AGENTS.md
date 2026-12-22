# AGENTS.md

Agent instructions for `docs/99.templates/`: the Document Profile Registry,
its contracts and the form catalog. The parent
[`docs/AGENTS.md`](../AGENTS.md) still applies.

## Scope

### Allowed Scope

Stage 99 is the machine contract every governed document is validated
against. `registry.json` declares each profile's path pattern, frontmatter,
role payload form, lifecycle and relationships; `01.contracts/` holds the shared
document contract and JSON Schemas; `02.templates/` holds the forms that authors copy.

| Work here | Role (`.agents/roles/`) | Skills | Claude | Codex |
| --- | --- | --- | --- | --- |
| Change the registry, schemas or the registered validators that read them | [quality-engineer](../../.agents/roles/quality-engineer.md) | `k8s-validate`, `workspace-harness-audit` | `.claude/agents/quality-engineer.md` | `.codex/agents/quality-engineer.toml` |
| Change the lifecycle module or shared helpers those validators use | [repo-tooling-engineer](../../.agents/roles/repo-tooling-engineer.md) | `workspace-harness-audit`, `docs-stage-conformance` | `.claude/agents/repo-tooling-engineer.md` | `.codex/agents/repo-tooling-engineer.toml` |
| Review a contract change | [code-reviewer](../../.agents/roles/code-reviewer.md) | `risk-report` | `.claude/agents/code-reviewer.md` | `.codex/agents/code-reviewer.toml` |
| Form text, governance and provider forms included | [doc-writer](../../.agents/roles/doc-writer.md) | `docs-stage-conformance`, `docs-stage-routing`, `requirements-to-design` | `.claude/agents/doc-writer.md` | `.codex/agents/doc-writer.toml` |

#### Non-goals

This folder adds no non-goal beyond the parent `AGENTS.md` and the governance policies; if work here must be excluded, state it here.

### Instruction Precedence

#### Canonical Sources

Canonical sources are the documents linked or named in the opening paragraph and in the rules under Local Obligations.

## Workflow

### Intake

#### Local Obligations

1. A change to `registry.json`, a schema or a form is a contract change, not
   an ordinary document edit. Scope it in a Spec, add the focused regression
   in `tests/`, and update the validators that consume it in the same change.
2. Every `template_source` must exist and every form must be referenced by a
   profile. Add or remove a form together with its profile.
3. Keep authored forms free of example facts: placeholders stay placeholders and
   stable-identity templates keep the `{{ARTIFACT_ID}}` placeholder. Native
   Markdown template wrappers carry their raw payload in the registered fence.
4. A state or field removed from a profile must also leave the templates,
   schemas and the policy that described it.
5. `docs/98.archive/**` has no profile; do not add one.
6. Moving lines in `registry.json` can shift a baselined secret-scan finding.
   When it does, move the `.secrets.baseline` line number in its own commit
   first; the non-style gate scans against the HEAD baseline.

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

`"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-document-contract-registry.py --root . --mode strict`,
the strict Markdown-profile and lifecycle checks from the parent `AGENTS.md`,
and `"$HOME/.venvs/hyhome-validation/bin/python" scripts/run-contract-tests.py --root . --suite document`.

### Reporting

#### Evidence and Limits

This folder adds no evidence rule beyond the quality policy's handoff contract; if a check here has a limit to report, state it here.

#### Handoff

This folder hands off through the work lifecycle's Completion steps with no extra field; if it needs one, state it here.
