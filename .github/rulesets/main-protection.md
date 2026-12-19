# Main Protection and Actions Policy Intended State and Recovery

This file is a local record of intended `main` protection and repository
Actions settings in `buenhyden/hy-home.k8s`. It is not an agent instruction
surface and does not apply remote settings by itself. Nothing here is evidence
that a setting is in force; only a dated authenticated read-back is.

## Observation Boundary

- A read-back belongs in the active Task with its date, the exact fields read,
  and the account that read them.
- Evidence from another repository does not transfer.
- Environment, deployment, release, and unobserved control-plane state remain
  `unverified` unless an approved observation records them.

## Target Main Protection

- Target branch: `main`.
- Require pull requests before merge.
- Require zero approving reviews. The repository has a single collaborator who
  authors every pull request, and GitHub forbids self-approval, so any non-zero
  count names an approver who cannot exist and makes administrator bypass the
  only merge path.
- Do not require CODEOWNERS review, for the same reason. `.github/CODEOWNERS`
  stays as the ownership record it is and does not gate merges.
- Require conversations to be resolved before merge.
- Block force pushes.
- Block branch deletion.
- Require the latest branch head to pass required checks before merge
  (`strict: true`).
- Require both `ci-summary` and PR-only `style-pr` from GitHub Actions App
  `15368` on a pull request; the former checks branch metadata and the latter
  checks selected style and affected purpose leaves. Their separate required
  results carry any selected failure to the merge decision.
- Allow merge commits only: squash and rebase merges are disabled at the
  repository level, and linear history is not required, so a merge keeps
  every commit a Task references.
- Protect `main` with classic branch protection, not a ruleset. Rulesets are
  used only for tags (`immutable-main-sha-tags`, `immutable-semver-tags`,
  `publisher-only-main-sha-tag-creation`, `publisher-only-semver-tag-creation`),
  which branch protection cannot cover.
- Keep `enforce_admins` enabled, so the owner also uses a pull request and the
  required checks for `main`. A recovery exception requires its own reviewed
  operator decision and remote read-back; this document grants no bypass.

Branch, merge, finish and recovery rules themselves are owned by
`docs/00.workspace/03.process/0004-git.md`. This file records only the remote settings that
support them.

## Repository Actions Policy Target

Keep Actions enabled, default workflow token permissions at `read`, and PR
creation/approval by Actions disabled. Run only registered Actions:
`allowed_actions: selected`, with GitHub-owned and verified creators not
allowed by default and these patterns registered: `actions/checkout@*`,
`actions/setup-python@*`, `actions/cache@*`, and `actions/labeler@*`
(`actions/first-interaction@*` was retired with `.github/workflows/greetings.yml`
and removed from the remote allowlist on 2026-12-19). A change that adds an Action registers its
pattern in the remote setting and in this list in the same change. Require
`sha_pinning_required: true` at the repository setting while every external
`uses:` reference in tracked workflows remains a full commit SHA. Hosted
compatibility for the next PR still needs that PR's exact SHA and run result.

This server-side requirement protects Action dependency identity across
future workflow edits. When upgrading an Action, review its new full SHA and
the affected workflow checks before delivery. A failed run calls for repairing
the pin and verifying the actual PR run, not silently disabling the setting.
Changing the remote setting back requires a new reviewed before-state,
operator decision and after-state. SHA pinning does not protect the body of a
PR-editable `pull_request` workflow, its shell steps, or required job names.
The repository's default read token is not a hard ceiling on workflow-defined
permissions. Both required checks come from GitHub Actions App `15368`, so a
pull request that edits a `pull_request` workflow can still produce passing
results under those names. The 2026-11-03 removal of the `independent-review`
check reopened that required-check forgery risk; the CI and security operator
owns it as HIGH, together with the PR-editable workflow body as MEDIUM.
The PR-editable workflow body is recorded as the same MEDIUM risk.

Read back 2026-11-04 after the operator's change: merge commits only
(`allow_squash_merge` and `allow_rebase_merge` false), `allowed_actions:
selected` with the four patterns above, `sha_pinning_required: true`.
Read back 2026-12-19 (`gh api repos/buenhyden/hy-home.k8s/actions/permissions/selected-actions`):
`github_owned_allowed: false`, `verified_allowed: false`, and `patterns_allowed`
contains the exact four patterns: `actions/checkout@*`, `actions/setup-python@*`,
`actions/labeler@*`, and `actions/cache@*` (`actions/first-interaction@*` removed).

On 2026-11-04 the operator accepted that HIGH risk for this single-owner
repository. A forged check needs a workflow of the author's own to run here.
Accounts with write access can already change far more, and a fork pull
request's workflows wait for approval because the fork contributor approval
policy is `all_external_contributors` (read back 2026-11-04, together with a
`read` default token, no Actions review approval and required SHA pinning).
A base-branch `pull_request_target` check was rejected: every Actions job
reports as App `15368`, so a pull request can still post a job under the same
name. Required code-owner review was rejected because a sole owner cannot
approve their own pull requests. Revisit this decision when a second
maintainer or untrusted writer joins, or if the fork approval policy changes:
when transitioning to multi-maintainer collaboration, enable
`required_approving_review_count: 1`, `require_code_owner_reviews: true`, and
`dismiss_stale_reviews: true` in GitHub branch protection.

Read back 2026-12-19 (`gh api repos/buenhyden/hy-home.k8s/branches/main/protection`):
`enforce_admins: true`, `allow_force_pushes: false`, `allow_deletions: false`,
`required_status_checks.strict: true` with `ci-summary` and `style-pr`
(App `15368`), and `required_pull_request_reviews` at
`required_approving_review_count: 0`, `require_code_owner_reviews: false`,
`dismiss_stale_reviews: false`.

## Required Status Checks

The target requires two separate checks.
`.github/workflows/ci.yml` owns both Actions job identities and
`.github/repository-surface.md` explains their roles. A third check,
`independent-review` from review App `5341483`, was removed from the remote
setting on 2026-11-03 at the operator's request and is no longer a current
check; the owner deleted that review App on 2026-12-02.

- `ci-summary` (App `15368`)
- `style-pr` (App `15368`)

`ci-summary` checks pull-request base and source-prefix
metadata directly, and reports branch policy as `NOT_APPLICABLE` on main
push/manual dispatch. Success establishes only this metadata policy; local QA
has its own input and evidence. The P01 workflow extends `style-pr` to aggregate selected style, selected non-style security/syntax hooks (13 hooks from reviewed base), and affected
purpose checks from the cumulative PR merge candidate. Style and non-style configurations and
the hashed dependency lock use reviewed-base copies; purpose validators and
their regressions execute candidate code with read-only permission and no
secrets. Its job result remains separately required. A main push or manual dispatch skips the
PR-only job. A read-back on 2026-11-16 observed both required contexts and
`strict`.

GitHub treats a whole workflow skipped by a path or branch filter as an
expected check that may remain pending. No CI workflow here declares a `paths`
filter. `ci-summary` runs on each configured event; `style-pr` is conditional
on a main-targeting pull request excluding metadata-only `edited` events
(`github.event_name == 'pull_request' && github.event.action != 'edited'`),
where `ci-summary` re-validates the edited PR title without replaying unchanged
code checks. See the
[official required-check troubleshooting guide](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks).

A past merge blockage cannot be attributed to a skipped job without the actual
check-run, PR head or test-merge SHA, expected source app, and contemporaneous
protection configuration.

## Rollback State

A difference from this intended contract is a prompt to inspect, not permission
to restore old settings. Obtain a fresh authenticated read-back and bind any
approved correction to the exact field, before-state, target and recovery.

Capture a fresh reading before changing any field, and record it in the active
Task when a package is open. Do not import a before-state from another
repository. Local Git recovery restores tracked definitions only; it never
restores remote settings.

## P17 Cutover Exception

The P17 history reset is the only planned departure from this contract. It
runs only after its own operator approval, and each remote write in it, the
force push, each tag deletion and each rule change, needs that approval by
name; the force-push and history-rewrite ban (GIT-R005) and the protected
action rules (SAFE-R004) otherwise stay in force. Nothing here applies it.

1. Freeze first, in this order: pause Dependabot version and security update
   pull requests, close no candidate on the bot's behalf, stop the release
   producer (`scripts/release.py`), disable the labeler
   workflow, and stop every scheduled writer and local clone that could push
   or tag. Disable auto-merge on every open pull request and hold them, since
   one could merge an old-lineage branch onto the new `main`; list the old
   branches, forks and mirrors that can still push; pause Argo CD or any
   other consumer that tracks `main`; and list the tokens, apps and
   administrators on a bypass list. Record each stop with its time and owner
   in the active Task.
2. Read back the before-state with the two commands under Application
   Boundary and keep it in the Task: the four tag rulesets with their IDs,
   includes, bypass actors and rules, and the `main` protection fields.
3. Apply only the narrow exception the approved plan names: allow one force
   push of the new root to `main`, and delete only the listed `main-*` and
   `v*` tags by exact ref. Do not widen a bypass list, disable a ruleset
   wholesale, or lift `enforce_admins` beyond the exception's window.
4. Confirm the result by re-reading the full ref set
   (`git ls-remote --refs origin`), not by counting delete events, and compare
   it with the planned new set.
5. Restore every field to its read-back value, then read back again and
   record both readings; a mismatch stops resumption.
6. Resume the frozen actors on the new lineage only: a bot, runner or clone
   still holding an old branch, tag or SHA must not push it again, so each
   clone is re-cloned or reset to the new root before it writes.

The required checks of the first pull request on the new root bind the new
SHA; old artifacts, runs and tags are not reused as its evidence.

## Application Boundary

Apply changes only after explicit owner approval. Perform remote changes
through the GitHub UI or an audited `gh api` command, then re-check against
this repository:

- `gh api repos/buenhyden/hy-home.k8s/rulesets --paginate`
- `gh api repos/buenhyden/hy-home.k8s/branches/main/protection`
- `gh api repos/buenhyden/hy-home.k8s/actions/permissions`
- `gh api repos/buenhyden/hy-home.k8s/actions/permissions/workflow`
- `gh api repos/buenhyden/hy-home.k8s/actions/permissions/selected-actions`
- `gh api repos/buenhyden/hy-home.k8s --jq '{allow_merge_commit,allow_squash_merge,allow_rebase_merge}'`

Every dated read-back is point-in-time evidence, not a perpetual guarantee.
Any later claim of remote enforcement requires a new authenticated read-back;
tracked workflow or policy files alone prove only repository configuration.

## Document Contract

This file is a native GitHub control surface, so the Stage 99 document
profile registry routes `.github/rulesets/*.md` to
`common/github-native-control` alongside the pull request and security
templates. That profile carries no frontmatter and requires no section
list, which is why this file reads as GitHub's own documentation rather
than an authored Stage document.

The current selected local document contract check classifies an applicable
changed ruleset note against the Stage 99 registry and requires exactly one
profile.
