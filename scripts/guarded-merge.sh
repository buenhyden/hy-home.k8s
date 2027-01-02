#!/usr/bin/env bash
# guarded-merge.sh — 4-condition Guarded Autonomous Merge gate for hy-home.k8s (#16)
# Usage: bash scripts/guarded-merge.sh --pr <number> --evaluator-verdict <file> [--brief-id <id>] [--dry-run] [--help]
#
# Enforces all 4 non-negotiable conditions plus serialized merge-queue.lock and
# latest base freshness before running `gh pr merge --merge`:
#   1. Local native `bash scripts/verify-fast.sh` exits 0
#   2. Independent evaluator evidence file records `VERDICT: PASS`
#   3. All remote PR checks completed with passing state
#   4. PR has zero merge conflicts (`mergeable == MERGEABLE`) and is not BEHIND base
set -eu

PR_NUMBER=""
VERDICT_FILE=""
BRIEF_ID=""
DRY_RUN=0

usage() {
  cat <<'EOF'
Usage: bash scripts/guarded-merge.sh --pr <number> --evaluator-verdict <file> [--brief-id <id>] [--dry-run] [--help]

Checks all 4 Guarded Autonomous Merge conditions under serialized merge-queue.lock (exit 2 on failure):
  1. Local native `bash scripts/verify-fast.sh` PASS
  2. Independent evaluator file contains `VERDICT: PASS` (and no `VERDICT: FAIL`)
  3. Remote CI workflow runs for the PR head commit all pass (with CI present)
  4. PR is `MERGEABLE` with zero conflicts and not `BEHIND` base via `gh pr view`
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
  --pr)
    if [ "$#" -lt 2 ]; then
      printf 'ERR GUARDED-MERGE-ARG: --pr requires a PR number.\n' >&2
      exit 2
    fi
    shift
    PR_NUMBER="$1"
    ;;
  --evaluator-verdict)
    if [ "$#" -lt 2 ]; then
      printf 'ERR GUARDED-MERGE-ARG: --evaluator-verdict requires a file path.\n' >&2
      exit 2
    fi
    shift
    VERDICT_FILE="$1"
    ;;
  --brief-id)
    if [ "$#" -lt 2 ]; then
      printf 'ERR GUARDED-MERGE-ARG: --brief-id requires a brief identifier.\n' >&2
      exit 2
    fi
    shift
    BRIEF_ID="$1"
    ;;
  --dry-run)
    DRY_RUN=1
    ;;
  -h | --help)
    usage
    exit 0
    ;;
  *)
    printf 'ERR guarded-merge: unknown argument: %s\n' "$1" >&2
    usage >&2
    exit 2
    ;;
  esac
  shift
done

if [ -z "$PR_NUMBER" ] || ! printf '%s' "$PR_NUMBER" | grep -qE '^[0-9]+$'; then
  printf 'ERR GUARDED-MERGE-ARG: pass a numeric --pr <number>.\n' >&2
  exit 2
fi

if [ -z "$VERDICT_FILE" ] || [ ! -f "$VERDICT_FILE" ] || [ -L "$VERDICT_FILE" ]; then
  printf 'ERR GUARDED-MERGE-EVALUATOR: pass an existing regular --evaluator-verdict <file> containing VERDICT: PASS.\n' >&2
  exit 2
fi

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH='' cd -- "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

LOCK_HELD=0
release_merge_lock() {
  if [ "$LOCK_HELD" -eq 1 ] && [ -f "$SCRIPT_DIR/workspace-runtime.sh" ]; then
    bash "$SCRIPT_DIR/workspace-runtime.sh" lock-release merge-queue >/dev/null 2>&1 || true
  fi
}
trap release_merge_lock EXIT

if [ -f "$SCRIPT_DIR/workspace-runtime.sh" ]; then
  bash "$SCRIPT_DIR/workspace-runtime.sh" lock-acquire merge-queue 300 --pid "$$" >/dev/null
  LOCK_HELD=1
fi

# 1. Local native fast verification
if ! bash "$SCRIPT_DIR/verify-fast.sh"; then
  printf 'ERR GUARDED-MERGE-VERIFY: scripts/verify-fast.sh failed; fix local failures before merging PR #%s.\n' "$PR_NUMBER" >&2
  exit 2
fi

# 2. Independent evaluator anti-tampering verdict
if grep -qE '^[[:space:]]*VERDICT:[[:space:]]*FAIL' "$VERDICT_FILE" || ! grep -qE '^[[:space:]]*VERDICT:[[:space:]]*PASS' "$VERDICT_FILE"; then
  printf 'ERR GUARDED-MERGE-EVALUATOR: %s does not record an unambiguous VERDICT: PASS.\n' "$VERDICT_FILE" >&2
  exit 2
fi
printf '[PASS] independent-evaluator (%s)\n' "$VERDICT_FILE"

if ! command -v gh >/dev/null 2>&1 || ! command -v jq >/dev/null 2>&1; then
  printf 'ERR GUARDED-MERGE-TOOL: gh and jq are required to verify remote CI and mergeability.\n' >&2
  exit 2
fi

# 3. Fetch PR metadata and verify remote CI workflow runs for exact head SHA
pr_json="$(gh pr view "$PR_NUMBER" --json headRefOid,mergeable,mergeStateStatus,baseRefName,state 2>/dev/null || true)"
head_sha="$(printf '%s' "$pr_json" | jq -r '.headRefOid // empty')"
if [ -z "$head_sha" ]; then
  printf 'ERR GUARDED-MERGE-PR: could not resolve headRefOid for PR #%s.\n' "$PR_NUMBER" >&2
  exit 2
fi

runs_json="$(gh run list --commit "$head_sha" --json workflowName,status,conclusion 2>/dev/null || true)"
if [ -z "$runs_json" ] || [ "$runs_json" = "[]" ]; then
  printf 'ERR GUARDED-MERGE-CI: no workflow runs observed for PR #%s (%s); wait for CI registration.\n' "$PR_NUMBER" "$head_sha" >&2
  exit 2
fi
has_ci="$(printf '%s' "$runs_json" | jq -r '[.[] | select(.workflowName == "CI")] | length')"
if [ "$has_ci" -lt 1 ]; then
  printf 'ERR GUARDED-MERGE-CI: required CI workflow has not registered for PR #%s (%s).\n' "$PR_NUMBER" "$head_sha" >&2
  exit 2
fi
bad_runs="$(printf '%s' "$runs_json" | jq -r '[.[] | select(.status != "completed" or (.conclusion != "success" and .conclusion != "skipped")) | "\(.workflowName)=\(.status)/\(.conclusion // "pending")"] | join(", ")')"
if [ -n "$bad_runs" ]; then
  printf 'ERR GUARDED-MERGE-CI: non-passing workflow runs on PR #%s (%s); resolve before merge.\n' "$PR_NUMBER" "$bad_runs" >&2
  exit 2
fi
printf '[PASS] remote-ci (PR #%s @ %.12s)\n' "$PR_NUMBER" "$head_sha"

# 4. Zero merge conflicts and clean up-to-date base branch (#16)
mergeable="$(printf '%s' "$pr_json" | jq -r '.mergeable // empty')"
merge_state="$(printf '%s' "$pr_json" | jq -r '.mergeStateStatus // empty')"
pr_state="$(printf '%s' "$pr_json" | jq -r '.state // empty')"
if [ "$pr_state" != "OPEN" ] || [ "$mergeable" != "MERGEABLE" ]; then
  printf 'ERR GUARDED-MERGE-CONFLICT: PR #%s state=%s mergeable=%s; resolve conflicts before merge.\n' "$PR_NUMBER" "${pr_state:-unknown}" "${mergeable:-unknown}" >&2
  exit 2
fi
case "$merge_state" in
CLEAN | HAS_HOOKS) ;;
*)
  printf 'ERR GUARDED-MERGE-STATE: PR #%s mergeStateStatus=%s (must be CLEAN or HAS_HOOKS); resolve base drift/draft/blocks before merge.\n' "$PR_NUMBER" "${merge_state:-unknown}" >&2
  exit 2
  ;;
esac
printf '[PASS] mergeable (PR #%s state=%s)\n' "$PR_NUMBER" "$merge_state"

if [ -n "$BRIEF_ID" ]; then
  printf '[INFO] traceability Brief-ID=%s Evaluator-Verdict=PASS\n' "$BRIEF_ID"
fi

if [ "$DRY_RUN" -eq 1 ]; then
  printf 'PASS guarded-merge dry-run (4/4 conditions met for PR #%s)\n' "$PR_NUMBER"
  exit 0
fi

if [ -n "$BRIEF_ID" ]; then
  gh pr merge "$PR_NUMBER" --merge --body "Brief-ID: $BRIEF_ID"$'\n'"Evaluator-Verdict: PASS"
else
  gh pr merge "$PR_NUMBER" --merge --body "Evaluator-Verdict: PASS"
fi
printf 'PASS guarded-merge merged PR #%s (--merge)\n' "$PR_NUMBER"
