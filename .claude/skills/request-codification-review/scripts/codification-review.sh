#!/usr/bin/env bash
# codification-review.sh — Weekly request-to-harness codification analyzer for hy-home.k8s (#8, R3)
# Usage: bash .agents/skills/request-codification-review/scripts/codification-review.sh [--days N] [--help]
set -eu

DAYS=7
MIN_RECURRENCE=2
AGENTS_MAX_LINES=120
CLAUDE_MAX_LINES=25

usage() {
  cat <<'EOF'
Usage: bash .agents/skills/request-codification-review/scripts/codification-review.sh [--days N] [--help]

Reads .agents/config/workspace-profile.yaml cadence settings, enforces root instruction
token/line budgets (AGENTS.md <= 120, CLAUDE.md <= 25), and summarizes recurring commit
scopes over the last N days (default: 7, weekly cadence) with Merge-First `merge_target`
recommendations to prefer extending existing guards/skills before creating new files.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
  --days)
    shift
    DAYS="${1:-7}"
    ;;
  -h | --help)
    usage
    exit 0
    ;;
  *)
    printf 'ERR codification-review: unknown argument: %s\n' "$1" >&2
    exit 2
    ;;
  esac
  shift
done

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH='' cd -- "$SCRIPT_DIR/../../../.." && pwd)"
cd "$ROOT_DIR"

PROFILE="$ROOT_DIR/.agents/config/workspace-profile.yaml"
if [ ! -f "$PROFILE" ]; then
  printf 'ERR codification-review: missing %s\n' "$PROFILE" >&2
  exit 2
fi

# Enforce root instruction budgets (#8, R3)
agents_lines="$(wc -l <"$ROOT_DIR/AGENTS.md" | tr -d ' ')"
claude_lines="$(wc -l <"$ROOT_DIR/CLAUDE.md" | tr -d ' ')"
if [ "$agents_lines" -gt "$AGENTS_MAX_LINES" ]; then
  printf 'ERR CODIFICATION-BUDGET: AGENTS.md has %d lines (> %d ceiling); trim before adding rules.\n' \
    "$agents_lines" "$AGENTS_MAX_LINES" >&2
  exit 2
fi
if [ "$claude_lines" -gt "$CLAUDE_MAX_LINES" ]; then
  printf 'ERR CODIFICATION-BUDGET: CLAUDE.md has %d lines (> %d ceiling); keep thin @AGENTS.md wrapper.\n' \
    "$claude_lines" "$CLAUDE_MAX_LINES" >&2
  exit 2
fi

cadence="$(awk '/cadence:/ {gsub(/"/, "", $2); print $2; exit}' "$PROFILE")"
threshold="$(awk '/min_recurrence_threshold:/ {print $2; exit}' "$PROFILE")"
stale_days="$(awk '/stale_rule_prune_days:/ {print $2; exit}' "$PROFILE")"
MIN_RECURRENCE="${threshold:-$MIN_RECURRENCE}"

resolve_merge_target() {
  case "$1" in
  "(docs)" | "(references)" | "(adr)" | "(specs)" | "(requirements)")
    printf '%s' ".agents/skills/docs-upkeep/SKILL.md"
    ;;
  "(gitops)" | "(infra)" | "(rollouts)" | "(platform)" | "(headlamp)")
    printf '%s' ".agents/skills/k8s-validate/SKILL.md"
    ;;
  "(hooks)" | "(harness)" | "(agents)" | "(governance)" | "(scripts)" | "(tooling)")
    printf '%s' "scripts/verify-fast.sh"
    ;;
  "(policy)" | "(security)" | "(ci)" | "(quality)" | "(validation)")
    printf '%s' "scripts/validation/registry.json"
    ;;
  "(operations)" | "(runbooks)" | "(environment)")
    printf '%s' ".agents/skills/ops-runbook/SKILL.md"
    ;;
  *)
    printf '%s' ".agents/skills/workspace-harness-audit/SKILL.md"
    ;;
  esac
}

printf '=== request-codification-review ===\n'
printf 'cadence=%s window_days=%s min_recurrence=%s stale_rule_prune_days=%s\n' \
  "${cadence:-weekly}" "$DAYS" "$MIN_RECURRENCE" "${stale_days:-30}"
printf 'instruction_budget: AGENTS.md=%s/%s CLAUDE.md=%s/%s (Merge-First enabled)\n' \
  "$agents_lines" "$AGENTS_MAX_LINES" "$claude_lines" "$CLAUDE_MAX_LINES"

raw_candidates="$(git log --since="${DAYS} days ago" --pretty=format:'%s' 2>/dev/null |
  sed -nE 's/^[a-z]+(\([^)]+\))?:.*/\1/p' |
  sed '/^$/d' |
  sort | uniq -c | sort -rn |
  awk -v min="$MIN_RECURRENCE" '$1 >= min {printf "%s %s\n", $1, $2}' || true)"

if [ -n "$raw_candidates" ]; then
  printf 'Recurring scopes (>=%s, Merge-First targets):\n' "$MIN_RECURRENCE"
  while IFS=' ' read -r count scope; do
    [ -n "$count" ] || continue
    target="$(resolve_merge_target "$scope")"
    printf '  count=%s scope=%s merge_target=%s\n' "$count" "$scope" "$target"
  done <<EOF
$raw_candidates
EOF
else
  printf 'Recurring scopes (>=%s): none in last %s days\n' "$MIN_RECURRENCE" "$DAYS"
fi
printf 'PASS request-codification-review\n'
