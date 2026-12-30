# AGENTS.md

Agent instructions for `.github/`. `repository-surface.md` is for human readers; these
rules are for AI agents. The repository root gateway (`AGENTS.md` or
`CLAUDE.md`) and `.agents/governance/` still apply.

## Scope

### Allowed Scope

GitHub automation: the `pr-metadata.yml` branch, PR title and commit checks, the selected `ci.yml` PR checks, the labeler, cache-warm and upstream version workflows, pinned CI requirements, rulesets and repository templates. Report local QA and hosted evidence against their respective inputs.

| Work in `.github/` | Role (`.agents/roles/`) | Skills (`.agents/skills/<id>/SKILL.md`) | Claude | Codex |
| --- | --- | --- | --- | --- |
| Change workflows, actions or rulesets | [ci-workflow-engineer](../.agents/roles/ci-workflow-engineer.md) | `risk-report` | `.claude/agents/ci-workflow-engineer.md` | `.codex/agents/ci-workflow-engineer.toml` |
| Review workflow permissions and supply chain | [security-auditor](../.agents/roles/security-auditor.md) | none for Actions; use the checks below | `.claude/agents/security-auditor.md` | `.codex/agents/security-auditor.toml` |

Claude reads each skill through `.claude/skills/<id>`. Native loading and
permission limits are in [`.claude/provider.md`](../.claude/provider.md) and
[`.codex/provider.md`](../.codex/provider.md); approval boundaries are in
[approval and safety](../docs/00.workspace/04.quality/0002-approval-and-safety.md).

#### Non-goals

Non-goals are stated in rule 7 under Local Obligations.

### Instruction Precedence

The canonical sources are the documents linked or named in the opening paragraph
and in the rules under Local Obligations.

## Workflow

### Intake

#### Local Obligations

1. Give `GITHUB_TOKEN` least privilege: `contents: read` at workflow level, and only the job-level permission a step needs.
2. Pin every Action to a full commit SHA, and use only Actions registered in the allowlist recorded in `.github/rulesets/main-protection.md`. To add one, ask the operator to register its pattern in the remote setting before the pull request runs, and list it in `main-protection.md` in the same change.
3. Leave no credential behind: keep `persist-credentials: false` and never write a token to disk or to an artifact.
4. Never print a secret or token to the log, and mask any derived sensitive value.
5. Treat PR titles, bodies, branch names and commit messages as untrusted input: pass them through `env:` and quote them; never interpolate `${{ }}` expressions into `run:` scripts.
6. A `pull_request_target` or other privileged workflow must never check out, build or run the candidate's code; it may read the diff only as data.
7. Do not add hosted full QA, deployment or publication jobs; local QA and `scripts/release.py` own those.
8. Change `requirements/ci-validation.txt` only with hashes and run the CI Python contract.
9. Do not change remote settings, rulesets or secrets; document the intended state for the operator.

### Execution

Inspecting and changing files follows the rules under Local Obligations.

## Boundaries

### Authority

#### Stop and Escalate

Stop and escalation conditions are stated in rules 2 and 9 under Local Obligations.

### Secrets and External Effects

#### Protected Actions

Protected actions are stated in rules 3, 4, 6 and 9 under Local Obligations.

## Verification

### Checks

Before the commit, run
`"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick`, which selects
the regression suites from uncommitted changes. The commit hook runs `staged`,
which runs none of them. Focused checks:

- `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-github-actions-security.py --root .`
- `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-ci-python-contract.py --root .`
- `"$HOME/.venvs/hyhome-validation/bin/python" scripts/run-contract-tests.py --root . --suite ci-metadata`

### Reporting

#### Evidence and Limits

Record the selected hosted guarantees and their exact run identity.

Hand off through the work lifecycle's Completion steps.
