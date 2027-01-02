#!/usr/bin/env bash
# guarded-merge.sh — 4-condition Guarded Autonomous Merge gate for hy-home.k8s
# Usage: bash scripts/guarded-merge.sh --pr <number> --evaluator-verdict <file> [--dry-run] [--help]
#
# Enforces all 4 non-negotiable conditions before running `gh pr merge --merge`:
#   1. Local native `bash scripts/verify-fast.sh` exits 0
#   2. Independent evaluator evidence file records `VERDICT: PASS`
#   3. All remote PR checks completed with passing state
#   4. PR has zero merge conflicts (`mergeable == MERGEABLE`)
set -eu

PR_NUMBER=""
VERDICT_FILE=""
DRY_RUN=0

usage() {
  cat <<'EOF'
Usage: bash scripts/guarded-merge.sh --pr <number> --evaluator-verdict <file> [--dry-run] [--help]

Checks all 4 Guarded Autonomous Merge conditions (exit 2 on any failure):
  1. Local native `bash scripts/verify-fast.sh` PASS
  2. Independent evaluator file contains `VERDICT: PASS` (and no `VERDICT: FAIL`)
  3. Remote PR checks via `gh pr checks` all pass with zero pending/failing checks
  4. PR is `MERGEABLE` with zero conflicts via `gh pr view`
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
  --pr)
    shift
    PR_NUMBER="${1:-}"
    ;;
  --evaluator-verdict)
    shift
    VERDICT_FILE="${1:-}"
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

# 3. Remote CI required checks
checks_json="$(gh pr checks "$PR_NUMBER" --json name,bucket,state 2>/dev/null || true)"
if [ -z "$checks_json" ] || [ "$checks_json" = "[]" ]; then
  printf 'ERR GUARDED-MERGE-CI: no remote PR checks observed for PR #%s; wait for CI registration.\n' "$PR_NUMBER" >&2
  exit 2
fi
bad_checks="$(printf '%s' "$checks_json" | jq -r '[.[] | select(.bucket != "pass" and .bucket != "skipping") | "\(.name)=\(.bucket)"] | join(", ")')"
if [ -n "$bad_checks" ]; then
  printf 'ERR GUARDED-MERGE-CI: non-passing checks on PR #%s (%s); resolve before merge.\n' "$PR_NUMBER" "$bad_checks" >&2
  exit 2
fi
printf '[PASS] remote-ci (PR #%s)\n' "$PR_NUMBER"

# 4. Zero merge conflicts
pr_json="$(gh pr view "$PR_NUMBER" --json mergeable,baseRefName,state 2>/dev/null || true)"
mergeable="$(printf '%s' "$pr_json" | jq -r '.mergeable // empty')"
pr_state="$(printf '%s' "$pr_json" | jq -r '.state // empty')"
if [ "$pr_state" != "OPEN" ] || [ "$mergeable" != "MERGEABLE" ]; then
  printf 'ERR GUARDED-MERGE-CONFLICT: PR #%s state=%s mergeable=%s; resolve conflicts before merge.\n' "$PR_NUMBER" "${pr_state:-unknown}" "${mergeable:-unknown}" >&2
  exit 2
fi
printf '[PASS] mergeable (PR #%s)\n' "$PR_NUMBER"

if [ "$DRY_RUN" -eq 1 ]; then
  printf 'PASS guarded-merge dry-run (4/4 conditions met for PR #%s)\n' "$PR_NUMBER"
  exit 0
fi

gh pr merge "$PR_NUMBER" --merge
printf 'PASS guarded-merge merged PR #%s (--merge)\n' "$PR_NUMBER"
