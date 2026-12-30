# PULL REQUEST TEMPLATE

## 1. Description

A clear and concise description of what changed and why.

## 2. Related Issue

Fixes # (link to issue or owning Spec/Task if applicable)

## 3. Branch Target & Risk Class

> Automated enforcement: `ci-summary` validates `main` target, source branch prefix, PR title, and `base..head` Conventional Commit messages; `style-pr` enforces formatting, linting, 13 non-style security/syntax hooks, and affected purpose checks; `labeler` applies `area/*` and `review/high-risk` labels automatically. Do not duplicate style/lint checks in manual review.

- The source branch uses an approved prefix: `feat/`, `fix/`, `docs/`, `refactor/`, `test/`, `chore/`, `ci/`, `release/`, `hotfix/`, `codex/`, `claude/`, `antigravity/`, or `dependabot/`.
- [ ] Draft/WIP status is intentional; this PR is not ready for merge until required checks pass and semantic review is complete.

**Risk Class** ([QUAL-R016](../docs/00.workspace/04.quality/0001-quality.md#requirements)):

- [ ] `low`: Non-normative prose or factual evidence only (author core-diff review)
- [ ] `medium`: Bounded reversible behavior, parser, validator, template, or test change (fresh-context non-implementer review)
- [ ] `high`: Security/secret/permission boundary, CI workflow, registry, policy, deletion/migration, or governance authority change (`review/high-risk` label; read-only independent review required)

## 4. Scope & Size

- One logical concern per PR, recommended ≤ 400 changed lines. Do not count the removal of a finished Spec package or one mechanical change across many files; name them instead. If the rest is larger, state why:

## 5. Breaking Changes & Rollback

- [ ] Breaking Change: Yes (describe impact and migration path below)
- [ ] Breaking Change: No
- **Rollback path**: (e.g., revert merge commit on `main` via forward revert PR, or bounded recovery procedure)

## 6. Verification & Review Evidence

Follow [Quality Policy](../docs/00.workspace/04.quality/0001-quality.md#canonical-completion-sequence). Classify every applicable lane explicitly as `PASS`, `NOT_RUN`, `FAIL`, `DEFER`, or `NOT_APPLICABLE`:

- **Local QA (`qa.py quick` / `staged` / contract suites)**: (commands, target snapshot, outcomes)
- **Hosted CI (`ci-summary` & `style-pr` — style, 13 non-style security/syntax hooks, and affected purpose checks)**: (`NOT_RUN` until observed at exact PR SHA/run; static config or local PASS never proves hosted execution)
- **Live cluster / external runtime**: (`NOT_APPLICABLE` or `DEFER` with next owner; never inferred from static PASS)
- **Review & Delta (`QUAL-R015`, `QUAL-R054`)**:
  - Reviewer role/surface & read-only enforcement (for `medium`/`high`):
  - Findings disposition (`BLOCK` / `FIX` / `NOTE`):
  - Follow-up delta check (`python3 scripts/review_delta.py --reviewed <sha>` if commits were appended after review):

Merges use a **merge commit only** (recorded in [`.github/rulesets/main-protection.md`](./rulesets/main-protection.md)). Link the owning Task for full execution evidence rather than duplicating its progress table here.

## 7. Semantic Code Review Checklist (Core-Diff)

Focus human and independent review on design, correctness, security, and maintainability (formatting, linting, commit grammar, and secret patterns are enforced automatically):

- [ ] Acceptance criteria and downstream consumers/contracts match the actual diff
- [ ] No existing validation check, security boundary, or policy rule was weakened or removed without justification
- [ ] Error handling, edge cases, and failure modes fail closed where required
- [ ] ArgoCD/GitOps, workflow triggers/permissions, or cloud example boundaries were reviewed (if applicable)
- [ ] Documentation stays aligned with current implementation contracts (and no obsolete numbered stage docs remain active)
- [ ] No live cluster mutation, external Vault mutation, or unintended side effect was introduced
- [ ] Tracked `CHANGELOG.md` updates were prepared via PR before tagging (if release-facing)

## 8. Harness Impact

The `area/*` labels show which harness paths changed. Record only what a label cannot show:

- [ ] Bootstrap-only behavior changed
- [ ] Live runtime evidence is required
- [ ] Secret, Vault, ExternalSecret, SecretStore, or ClusterSecretStore contract changed

Secret handling (redaction boundary):

- [ ] Only path, key, property, mount, and redacted evidence appear in PR prose and logs (no raw secret material)

See [Approval Boundaries](../docs/00.workspace/04.quality/0002-approval-and-safety.md) and the [Agent Responsibilities](../.agents/roles/README.md).
