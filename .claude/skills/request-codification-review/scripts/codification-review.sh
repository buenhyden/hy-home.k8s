#!/usr/bin/env bash
# codification-review.sh — Weekly request-to-harness codification analyzer for hy-home.k8s
# Usage: bash .agents/skills/request-codification-review/scripts/codification-review.sh [--days N] [--help]
set -eu

DAYS=7
MIN_RECURRENCE=2

usage() {
  cat <<'EOF'
Usage: bash .agents/skills/request-codification-review/scripts/codification-review.sh [--days N] [--help]

Reads .agents/config/workspace-profile.yaml cadence settings and summarizes
recurring commit scopes over the last N days (default: 7, weekly cadence)
to identify candidates for 0-token guard, skill, rule, or governance promotion.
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

cadence="$(awk '/cadence:/ {gsub(/"/, "", $2); print $2; exit}' "$PROFILE")"
threshold="$(awk '/min_recurrence_threshold:/ {print $2; exit}' "$PROFILE")"
stale_days="$(awk '/stale_rule_prune_days:/ {print $2; exit}' "$PROFILE")"
MIN_RECURRENCE="${threshold:-$MIN_RECURRENCE}"

printf '=== request-codification-review ===\n'
printf 'cadence=%s window_days=%s min_recurrence=%s stale_rule_prune_days=%s\n' \
  "${cadence:-weekly}" "$DAYS" "$MIN_RECURRENCE" "${stale_days:-30}"

candidates="$(git log --since="${DAYS} days ago" --pretty=format:'%s' 2>/dev/null |
  sed -nE 's/^[a-z]+(\([^)]+\))?:.*/\1/p' |
  sed '/^$/d' |
  sort | uniq -c | sort -rn |
  awk -v min="$MIN_RECURRENCE" '$1 >= min {printf "  count=%s scope=%s\n", $1, $2}' || true)"

if [ -n "$candidates" ]; then
  printf 'Recurring scopes (>=%s):\n%s\n' "$MIN_RECURRENCE" "$candidates"
else
  printf 'Recurring scopes (>=%s): none in last %s days\n' "$MIN_RECURRENCE" "$DAYS"
fi
printf 'PASS request-codification-review\n'
