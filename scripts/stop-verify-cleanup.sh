#!/usr/bin/env bash
# stop-verify-cleanup.sh — Bounded Stop verification loop, oscillation breaker, and .workspace-tmp cleanup
# Usage: bash scripts/stop-verify-cleanup.sh [--session <sid>] [--skip-verify] [--help]
#
# Exit codes:
#   0  - Cleanup, anti-tamper, and verify-fast passed
#   2  - Validation failed (first occurrence; eligible for self-healing retry)
#   3  - Oscillation breaker triggered (same failure signature >= max_repeat=2; escalate to Tier S)
set -eu

SESSION_ID=""
SKIP_VERIFY=0
MAX_REPEAT=2

usage() {
  cat <<'EOF'
Usage: bash scripts/stop-verify-cleanup.sh [--session <sid>] [--skip-verify]

1. Cleans .workspace-tmp/<sid> (and removes empty .workspace-tmp/) via workspace-runtime.sh.
2. Runs bash scripts/check-anti-tamper.sh and bash scripts/verify-fast.sh (unless --skip-verify).
3. Tracks normalized failure signatures per session and triggers oscillation breaker
   (exit 3) when the same signature repeats >= 2 times.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
  --session)
    if [ "$#" -lt 2 ]; then
      printf 'ERR STOP-ARG: --session requires a session identifier.\n' >&2
      exit 2
    fi
    shift
    SESSION_ID="$1"
    ;;
  --skip-verify)
    SKIP_VERIFY=1
    ;;
  -h | --help)
    usage
    exit 0
    ;;
  *)
    printf 'ERR STOP-ARG: unknown argument "%s".\n' "$1" >&2
    exit 2
    ;;
  esac
  shift
done

if [ -n "$SESSION_ID" ]; then
  if [[ "$SESSION_ID" == *$'\n'* || ! "$SESSION_ID" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$ || "$SESSION_ID" = "locks" ]]; then
    printf 'ERR STOP-SESSION: invalid or reserved session identifier "%s".\n' "$SESSION_ID" >&2
    exit 2
  fi
fi

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH='' cd -- "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

CANONICAL_ROOT="$(bash "$SCRIPT_DIR/workspace-runtime.sh" canonical-root)"

if [ -n "$SESSION_ID" ]; then
  bash "$SCRIPT_DIR/workspace-runtime.sh" tmp-clean "$SESSION_ID" >/dev/null
else
  bash "$SCRIPT_DIR/workspace-runtime.sh" recover >/dev/null
fi

if [ "$SKIP_VERIFY" -eq 1 ]; then
  printf 'PASS stop-verify-cleanup (cleanup only)\n'
  exit 0
fi

# Enforce anti-tamper guard alongside verify-fast (#17)
if [ -f "$SCRIPT_DIR/check-anti-tamper.sh" ]; then
  if ! bash "$SCRIPT_DIR/check-anti-tamper.sh"; then
    printf 'ERR STOP-ANTI-TAMPER: reward-hacking/suppression additions detected; remove before completing.\n' >&2
    exit 2
  fi
fi

verify_rc=0
verify_out="$(bash "$SCRIPT_DIR/verify-fast.sh" 2>&1)" || verify_rc=$?
if [ "$verify_rc" -eq 0 ]; then
  if [ -n "$SESSION_ID" ]; then
    rm -f "$CANONICAL_ROOT/.workspace-sessions/$SESSION_ID/stop-failures.log" 2>/dev/null || true
  fi
  printf '%s\n' "$verify_out"
  printf 'PASS stop-verify-cleanup\n'
  exit 0
fi

printf '%s\n' "$verify_out" >&2
fail_lines="$(printf '%s\n' "$verify_out" | grep -E '^\[FAIL\]|^ERR ' || true)"
if [ -n "$fail_lines" ]; then
  sig="$(printf '%s\n' "$fail_lines" | sha256sum | awk '{print $1}')"
else
  sig="$(printf '%s\n' "$verify_out" | sha256sum | awk '{print $1}')"
fi

if [ -n "$SESSION_ID" ]; then
  sdir="$CANONICAL_ROOT/.workspace-sessions/$SESSION_ID"
  umask 077
  mkdir -p "$sdir"
  log_file="$sdir/stop-failures.log"
  printf '%s\n' "$sig" >>"$log_file"
  repeats="$(grep -c -F "$sig" "$log_file" || true)"
  repeats="${repeats:-0}"
  if [ "$repeats" -ge "$MAX_REPEAT" ]; then
    printf 'ERR STOP-OSCILLATION: identical failure signature %s repeated %d times (>= %d). Abort loop and escalate to Tier S (gemini-4-carbon / fable-5.2 / gpt-6.3-astra).\n' \
      "$sig" "$repeats" "$MAX_REPEAT" >&2
    exit 3
  fi
fi

exit 2
