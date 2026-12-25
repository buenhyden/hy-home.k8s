# AGENTS.md

Agent instructions for `tests/`. The README is for human readers; these
rules are for AI agents. The repository root gateway (`AGENTS.md` or
`CLAUDE.md`) and `.agents/governance/` still apply.

## Scope

### Allowed Scope

Independent behavior coverage and synthetic fixtures for the repository validators: mutations, bad input, timeouts, staged-index ambiguity, zero consumers and failure diagnostics. A PASS here is repository-static evidence only.

| Work in `tests/` | Role (`.agents/roles/`) | Skills (`.agents/skills/<id>/SKILL.md`) | Claude | Codex |
| --- | --- | --- | --- | --- |
| Add or change regressions | [quality-engineer](../.agents/roles/quality-engineer.md) | `k8s-validate`, `workspace-harness-audit` | `.claude/agents/quality-engineer.md` | `.codex/agents/quality-engineer.toml` |
| Review test changes | [code-reviewer](../.agents/roles/code-reviewer.md) | `risk-report` | `.claude/agents/code-reviewer.md` | `.codex/agents/code-reviewer.toml` |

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

1. Every `tests/test_*.py` module belongs to exactly one suite file in `scripts/validation/contract-suites/` or has its own registry command. Put it in a suite that runs when a file it reads changes: a case that pins the gates of the registry belongs to `validation-routing`, and a routing case that reads other scripts or tests belongs to `tooling-ownership`.
2. Build fixtures synthetically; do not read pinned historical commits or deleted documents.
3. Delete a test whose only subject is removed behavior; rewrite, do not weaken, a test of a current contract.
4. Tests never reach a live cluster, provider or credential.

### Execution

Inspecting and changing files follows the rules under Local Obligations.

## Boundaries

### Authority

The work lifecycle's stop rule and the approval and safety policy apply.

### Secrets and External Effects

#### Protected Actions

Protected actions are stated in rule 4 under Local Obligations.

## Verification

### Checks

Before the commit, run
`"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick`, which selects
the regression suites from uncommitted changes. The commit hook runs `staged`,
which runs none of them. Focused checks:

- `"$HOME/.venvs/hyhome-validation/bin/python" scripts/run-contract-tests.py --root . --suite <suite>`
- `ruff check tests`

### Reporting

#### Evidence and Limits

Evidence limits are stated in the opening text of Allowed Scope: a PASS here is repository-static evidence only.

Hand off through the work lifecycle's Completion steps.
