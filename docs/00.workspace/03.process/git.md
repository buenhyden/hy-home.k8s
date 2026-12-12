---
title: "Git Policy"
version: "3.2.0"
type: "governance/rule"
status: "active"
owner: "platform"
updated: "2026-12-11"
---

# Git Policy

## 문서 개요

### 목적과 독자

Workers and reviewers use Git Policy for the rules in its stated scope.

### 책임과 적용 범위

The policy's coverage is defined in [Purpose and Scope](#purpose-and-scope) and [Applies To](#applies-to).

## 내용 계약

### 입력과 전제

Read the current request, owner and rule conditions before applying this policy.

### 본문과 규칙

#### Purpose and Scope

##### Objective

Keep local changes small, reviewable, and traceable to the active Spec and
Task. `main` is the default integration base unless repository evidence or the
approved Plan specifies another base.

##### Applies To

Inspect whether work is in a checkout, linked worktree, or detached HEAD.
Preserve user changes and host-managed workspaces. Use the active provider's
branch convention; Codex-created branches normally use `codex/`.

###### Exclusions

This policy excludes no subject within its scope; if one is excluded, name it and its owner here.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| GIT-R001 | Before staging | Before staging, inspect status and the relevant unstaged diff. Stage only the logical change and inspect `git diff --cached`. | Semantic review | none |
| GIT-R002 | Always | Use Conventional Commits with an imperative, specific summary; include the reason when it is not obvious. Keep commits aligned to Plan/Task units. | `commitizen` hook of `.pre-commit-config.yaml` | none |
| GIT-R003 | When committing | Commit through the active hooks: the `staged-qa` hook validates the exact index with the selected staged profile, which includes the selected lint and format gate, as one run. Local QA owns selected repository-static quality evidence. Follow the [quality sequence](../04.quality/0001-quality.md#canonical-completion-sequence) and do not repeat an identical leaf across hook, command, push or delivery phases. Never use `--no-verify`. | `staged-qa` hook of `.pre-commit-config.yaml` | none |
| GIT-R004 | For a prose-only authored document or README router commit | For a prose-only authored document or README router commit, keep the common diff, applicable style and Commitizen message checks and the selected document-content checks. Follow [ordinary document selection](../04.quality/0001-quality.md#ordinary-document-selection); a governance prose edit keeps the governance and document checks without the document contract regressions, and a provider, native, schema, registry or executable change needs the focused contract checks its actual consumer selects. Preserve active hooks. | `document-contract-tests` | none |
| GIT-R005 | Without explicit approval for that operation | Do not reset, restore away edits, clean, amend, rebase, force-push, delete branches, or remove worktrees without explicit approval for that operation. Prefer a forward corrective commit to rewriting shared history. | Semantic review | none |
| GIT-R006 | When opening or merging a pull request | Determine the PR base and inspect its diff. State scope, motivation, risk, validation, rollback, and limitations. Creating a PR or merging it requires the user's selection; a passing check is not permission. | Semantic review | none |
| GIT-R007 | After verified implementation | After verified implementation, honor the user's already selected finish action. If none is selected, ask; no passing check grants integration or cleanup authority. | Semantic review | none |
| GIT-R008 | Before a destructive discard | Before destructive discard, identify the branch, commits, and worktree and obtain exact confirmation. Clean only workflow-owned worktrees, never the user's main or host-managed workspace. | Semantic review | none |
| GIT-R009 | Always | `main` is the only long-lived branch; feature branches and the `release/<tag>` preparation branch are short-lived (ADR-0030 in the ADR log). Develop each independently reviewable Spec package on an owned feature branch and linked worktree when needed. Run changed-behavior and affected checks while editing, exact-index and message checks at logical commits, then applicable named purpose and unit checks on the bounded final branch snapshot. Compare the integrated main tree and history with what was checked; a changed merge input gets only its invalidated checks. The hosted `ci-summary` job owns the PR branch and commit-metadata verdict directly; `style-pr` owns its selected style, purpose and document-content verdicts on the separate merge candidate ([QUAL-R006](../04.quality/0001-quality.md#requirements)). Each observed result has its own SHA and trust boundary and never stands in for a local QA run. `ci-summary` accepts a pull request only when its base is `main` and its head branch starts with one of `feat/`, `fix/`, `docs/`, `refactor/`, `test/`, `chore/`, `ci/`, `release/`, `hotfix/`, `codex/`, `claude/` or `dependabot/`. Every change to `main` arrives by pull request; the intended protection blocks direct and force pushes. A pull request completes only when the required checks pass, the review requirement is met (no approving review is required, count 0, and no CODEOWNERS review, because a sole owner cannot approve their own pull request) and the core-diff checklist of the final diff records no unresolved `BLOCK` finding ([semantic review](../04.quality/0001-quality.md#semantic-review)); an extra agent review is optional and never required. The repository owner (`@buenhyden`) merges the pull request, or explicitly directs its merge, using a merge commit only, so the commits a Task cites stay reachable; an administrator bypass (`--admin`) is never used. The intended repository merge setting is recorded in `.github/rulesets/main-protection.md`. Required checks, the checklist review and the owner's merge or explicit merge direction together offset the missing second reviewer; no automated check, App or signature replaces the owner's approval. A deployment style result requires an actual deployment workflow and run; absent that input, keep it unobserved. | `ci-python-contract` | none |
| GIT-R010 | Always | Use one producer, `scripts/release.py` (ADR-0026 in the ADR log), for a `v`-prefixed strict SemVer tag and its matching GitHub Release, bound to an exact reviewed main commit. A development push or merge does not create a release or move an existing tag. The producer verifies the version, tag collision, main ancestry and canonical changelog before any publication; an invalid or mismatched input fails closed. The current release-preparation PR targeting `main` updates the tracked `CHANGELOG.md` from integrated changes. The committed main file is the release history; a temporary generated artifact is only review input and is never its owner. Publication verifies changelog bytes captured from the exact main commit, not a later working-tree edit. The remote draft and published Release must match the reviewed tag, target, prerelease state, release notes and required assets before the operation counts as complete; the tag and prior changelog sections are immutable history. If immutable Releases are enabled, attach every required asset to the draft before publication. Actual tag/Release publication, remote immutable-release settings and rulesets require direct observation and their operator approval route; a local script or workflow declaration is not such evidence. Keep release procedure with the Stage 05 operations owner and execution evidence with the Task and Git. | `release-tests` | none |
| GIT-R014 | Always | Remote protection and rulesets are recorded in [`.github/rulesets/main-protection.md`](../../../.github/rulesets/main-protection.md) and are proven only by a dated read-back. | Semantic review | none |
| GIT-R015 | Always | [`.cz.toml`](../../../.cz.toml) is the single Commitizen grammar owner for supported types, optional scope, subject and body/footer syntax of ordinary authored messages. [`.gitmessage`](../../../.gitmessage) explains that grammar to authors; a second commitlint grammar must not duplicate it. The configured commit-msg hook is the local enforcement point. Exact generated Git `Merge` and `Revert` syntax exceptions grant no merge or history rewrite authority. The pinned Commitizen hook accepts these two prefixes; the paired `scripts/commit-message-exceptions.py` hook narrows that acceptance using the generated patterns in `.cz.toml`. These checks validate syntax only: a manually authored message with the same shape also passes. They authenticate neither Git generation, an actual merge/revert, nor its provenance or authority. A prefix alone, `Pull request`, `fixup!`, `squash!`, or `amend!` does not receive an exception. The configured commit-msg stage permits an empty message so Git can abort the commit. | `commit-message-exceptions` hook of `.pre-commit-config.yaml` | none |
| GIT-R016 | Always | Bind each Git point to its own subject: a commit to the exact staged index, a push to ref protection and transfer, a pull request to the cumulative `base..candidate` impact, and a merge to the new guarantee of the final candidate. Never select a check from only the last commit. Each event names its check, where it runs and its evidence lane in the table under this rule; a cell that reads `none` is a decision, not a gap. A hosted or remote lane is established only by an observed run or dated read-back. | Semantic review | none |
| GIT-R017 | Always | A bot follows the same branch, check and merge rules as a person. Its actor name grants no approval, secret, skipped check or merge; a workflow never conditions a permission, secret or check on the actor's identity, and the GitHub Actions security check rejects the common identity expressions as a text check (reading the raw event payload is not detected). `dependabot[bot]` proposes version updates for the GitHub Actions ecosystem from `.github/dependabot.yml` and security updates for the hashed CI lock and the pinned Actions on `dependabot/` branches; `github-actions[bot]` only greets issues and pull requests and labels pull requests with the read-only default token plus the job's own `pull-requests` or `issues` write; Renovate is inactive and its branches are not admitted. A bot pull request passes `ci-summary` and `style-pr` and the owner merges it under GIT-R009. Changing the admitted branch prefixes changes `ci.yml`, its contract check, the pull request template and GIT-R009 together. [`.github/repository-surface.md`](../../../.github/repository-surface.md#bot-actors) records the actor table; its settings claims rest on that dated read-back, not on these checks. | `ci-python-contract`, `github-actions-security` | none |


| Rule ID | Level | Status |
| --- | --- | --- |
| GIT-R001 | required | active |
| GIT-R002 | required | active |
| GIT-R003 | required | active |
| GIT-R004 | required | active |
| GIT-R005 | required | active |
| GIT-R006 | required | active |
| GIT-R007 | required | active |
| GIT-R008 | required | active |
| GIT-R009 | required | active |
| GIT-R010 | required | active |
| GIT-R014 | required | active |
| GIT-R015 | required | active |
| GIT-R016 | required | active |
| GIT-R017 | required | active |

###### Branch and integration routing

`GIT-R009`

###### Same-request handoff and dependency cooldown

A same-request or same-Task move to another branch or linked worktree carries
the Task, scope and approvals it already has and grants no new push, merge,
discard or protected-action authority. Re-review before the first write on the
new branch or worktree: confirm its identity, base and status, and that the
pending change still fits the approved write boundary. Ask or block only for the
changed impact; do not re-ask what the request already decided.

A bot's dependency version update follows this cooldown policy, which the bot
configuration must follow; this text does not show that the configuration
already applies it. A patch or minor update waits 7 days, a major update at
least 14 days, and a security update 0 days. An explicit trusted allowlist of 1
to 3 entries may use a shorter cooldown that the configuration names per entry.
This does not enable the inactive Renovate and merges no pending bot pull
request; GIT-R017 and GIT-R009 still govern every bot pull request.

###### Release ownership

`GIT-R010`

The repository owner may publish through the producer, or an agent may on the
owner's current request that names the version and assets. The publishing Task
records that request through the operator approval route, together with the
producer command, the tag, the target `main` SHA and a read-back of the
published Release (`gh release view`). Every Release therefore traces to a
request, a reviewed `main` commit and the committed changelog section. A
direct `gh release create`, `gh release edit` or `gh release upload`, or a
hand-made `v` tag, is not a second producer: it stays forbidden although the
Claude settings no longer prompt for it.

###### Agent delivery commands

The agent delivery boundary (GIT-R011 to GIT-R013) is owned once by the
[agent delivery policy](../../../.agents/governance/git.md#agent-delivery-commands);
this policy keeps the common Git rules every agent and person follows.

###### Commit-message validation

`GIT-R015`

New authored messages require a supported type, an optional nonempty scope and
a nonblank subject. Unicode, type capitalization and final punctuation are
permitted. The grammar excludes embedded header line breaks and requires a blank
line before an optional body/footer. `type!:` and `type(scope)!:` mark breaking
changes, as do `BREAKING CHANGE:` and `BREAKING-CHANGE:` footers. Git-cliff's
case-consistent grouping consumes its native parsed breaking result, rather than
arbitrary prose elsewhere in a body. Generated Git `Revert` messages remain
non-conventional and are filtered from the changelog; use `revert(scope): subject`
when changelog inclusion is intended. Prefer an imperative, specific subject
under 72 characters; length, capitalization and body wrapping are guidance.
History is read without rewriting older messages.

Hosted `ci-summary` checks a PR title only against the trusted base's
`.cz.toml` authoring schema; generated-message exceptions do not apply to
titles. It checks newly introduced commit messages in `base..head`, including
merge commits, against that base's grammar and generated `Merge` and `Revert`
patterns. It first binds the exact PR event base, head, and merge SHA and the
merge commit's parent relationship. The [CI workflow](../../../.github/workflows/ci.yml)
and [its static validator](../../../scripts/validate-ci-python-contract.py) own
the execution conditions; the [hosted surface](../../../.github/repository-surface.md)
explains where results are consumed. Tracked configuration alone does not
prove execution. Hosted results remain `NOT_RUN` until an actual PR SHA and
run are observed. Grammar checks do not authenticate Git generation, origin,
approval, or merge authority. PR title and selected style results do not
validate a merge commit message, so check the merge message that would be
generated before remote merge with both local message checks.

Selected local file checks do not validate a commit message. Inspect the
effective `core.hooksPath` source and
hook connection, and preserve active hooks and private settings.

Git honours one hook directory, so a user-global `core.hooksPath` makes this
repository's own hooks unreachable and silently drops the commit-message checks
and mandatory selected staged QA and style checks. The supported repair widens
what runs: this repository's `core.hooksPath` points at
`scripts/githooks`, whose entries run the user's global hook first and then the
workspace hook, returning the first non-zero status unchanged. Enable it once
per clone with `git config core.hooksPath scripts/githooks`; it is local
configuration, not tracked state, so a fresh clone runs whatever the user's
global configuration alone provides until it is set.

The chain reaches exactly the hooks that directory has an entry for. A global
hook of any other name stops running the moment this repository's
`core.hooksPath` is set, which is the same silent loss the repair exists to
prevent, so widening it to a new hook means adding the matching entry rather
than assuming the chain already covers the name.

The workspace hook runs with one pinned validation environment first on
`PATH`, named by the Git option `hyhome.validationVenv`. Prepare the
account-owned environment outside every checkout from the hashed lock using
the [local validation environment guide](../05.environment/0001-local-validation-environment.md).
Connect the prepared environment to the hook with
`git config --global hyhome.validationVenv "$HOME/.venvs/hyhome-validation"`
after reviewing the existing option and the applicable authority. Git owns
this hook connection; the guide owns environment preparation.

The chain refuses the workspace hook with `HOOK-ENV` when the option is unset
or empty, or when the environment lies inside a worktree. It also refuses an
environment that lacks an executable `bin/python3` or `bin/pre-commit`, or
whose files are writable by group or other, or owned by another account.
Git configuration is not tracked, so a commit under review cannot choose the
environment. Rebuild the environment when the lock changes; the chain does not
compare it with the lock. The pin covers the hook's interpreter, pre-commit,
the `language: system` Python entries, `scripts/qa.py` and the Python gates it
runs. It does not cover shell validators, which use the closed system `PATH`
`scripts/qa.py` builds, or `language: python` hooks, which use pre-commit's own
environments. Unsetting the option blocks the hook, so it is no way around a
check.

Commit QA reads the exact index, including staged configuration and the first
commit. It never stages, stashes or formats the user's working tree. Selected
syntax, style, secret and content checks remain local; implementation
regression suites run through affected quick checks and PR CI. An empty index
diff performs no selected checks. The chain retains environment ownership and
mode checks; it installs nothing during commit. When no workspace or global
pre-push hook is installed, pre-push drains its ref input without preparing
the validation environment or replaying QA.

If the same message is not checked by an active commit-msg hook, validate the
actual UTF-8 message file in the pinned validation environment before
committing:

```bash
pre-commit run commitizen --hook-stage commit-msg --commit-msg-filename "$MESSAGE_FILE"
pre-commit run commit-message-exceptions --hook-stage commit-msg --commit-msg-filename "$MESSAGE_FILE"
```

Both checks must succeed on that same file. Use that file
for the real commit. When unrelated unstaged configuration would
make pre-commit stash or refuse, use an isolated temporary Git repository with
the index's Commitizen pin, `.cz.toml`, exception guard and both hook registrations,
and the same candidate message. This
is explicit message evidence, not proof of hook installation or delivery in
the source repository. Never change hooksPath, disable a hook, or set a skip
variable in order to make a failing check pass or to leave a check unrun;
widening the set of hooks that run is the only supported change.

###### Git-point binding

`GIT-R016`

| Point | Before | During | After |
| --- | --- | --- | --- |
| Commit (exact staged index) | `commit-msg` and `pre-commit` entries of `scripts/githooks` via `chained-hook.sh`; installed hooks `staged-qa`, `commitizen`, `commit-message-exceptions` of `.pre-commit-config.yaml`; lane: local staged QA | The same installed hooks over the staged index | none: no `post-commit` hook is installed or dispatched; the record is the active Task's evidence row |
| Push (ref protection and transfer) | none from this repository: `scripts/githooks/pre-push` dispatches to an installed workspace or global `pre-push` hook if one exists and otherwise drains input and exits 0; lane: none | Ref protection is the GitHub classic `main` branch protection ([record](../../../.github/rulesets/main-protection.md)) and the provider deny rules, not a local hook; lane: dated remote read-back | none |
| Pull request (cumulative `base..candidate`) | Local QA on the bounded final branch snapshot; lane: local | Hosted `ci-summary` (branch metadata, PR title and `base..head` messages) and `style-pr` (selected style and purpose checks from one cumulative base-to-merge plan, including affected implementation/document regressions and static manifest/render/schema/policy checks) of `ci.yml` on `pull_request`; lane: hosted, per PR SHA | none |
| Merge (final candidate) | Required `ci-summary` and `style-pr`, `strict` latest head, from the main-protection record; lane: remote read-back | GitHub merge commit under the same protection | `ci.yml` runs only `ci-summary` on `push` to `main`; it reports `NOT_APPLICABLE` for the ref and adds no regression check, so no post-merge regression lane is adopted. Strict protection requires the PR checks on the latest head and `style-pr` checks the exact merge with both parents, so a replay on the merged tree would repeat a proven leaf (QUAL-R001). The merged `main` is compared with what was checked (GIT-R009), and the run is the observed push record |

##### Exceptions

Exception and escalation conditions are stated under Requirements.

###### Approval and Review

Approval and review conditions are stated under Requirements.

#### Enforcement

##### Mechanisms

Inspect both staged and unstaged diffs after formatters. Rerun the affected
checks against final bytes. Do not claim a remote check ran from a local workflow-syntax result.

##### Limits

A local workflow-syntax result does not show that a remote check ran, and a static workflow file cannot establish hosted execution or remote branch protection. Commit-message validation is explicit message evidence, not proof of hook installation or delivery in the source repository.

#### Ownership

##### Owner

The user owns push, publication, merge, discard, and history recovery decisions.
Remote branch protection owns any required hosted metadata checks and cannot
be inferred from local evidence: observe it before reporting that an
integration met its required checks; Acceptance stays a criterion decision.
[Approval and safety](../04.quality/0002-approval-and-safety.md)
governs protected actions and exceptions.

- [Quality Policy](../04.quality/0001-quality.md)
- [Approval and Safety](../04.quality/0002-approval-and-safety.md)
- [Work Lifecycle](../../../.agents/workflows/work-lifecycle.md)

###### Responsibilities

Responsibilities are stated under Owner and Requirements.

##### Review Triggers

This policy changes as a governed-document change under the work lifecycle and the document lifecycle policy, with no adoption step of its own; if it needs one, state it here.

## 적용과 확인

### 적용 방법

Apply the rule, enforcement and exception clauses in the payload together.

### 확인 기준

Check named enforcement on actual input and report its evidence level accurately.

## 관계와 출처

### 관련 문서

The ownership and related documents in the payload link adjacent owners.

### 외부 근거

Repository decisions and cited sources support these rules; external sources alone grant no authority.
