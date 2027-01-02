#!/usr/bin/env bash
# sandbox-check.sh — Deterministic positive & negative self-test for the 4-layer AI Agent Sandbox
# Usage: bash scripts/sandbox-check.sh [--help]
#
# Verifies:
#   1. Positive: sandbox runs, exports HYK8S_SANDBOX=1, and reads tracked .env.example
#   2. Negative FS: outside writes, --allow-sessions traversal/locks/newline, --rw "" & --rw protected zones are blocked
#   3. Negative Secret-Blind: caller env scrub, HOME=/tmp spoof protection, .env/secrets/~/.gemini masking
#   4. Negative Network: /proc/net/route is readable (fail-closed) and --unshare-net leaves zero external routes
#   5. Canonical runtime zones: git-common-dir resolves cleanly, lock-acquire preserves live PID, tmp-clean removes .workspace-tmp/
set -eu

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then
  cat <<'EOF'
Usage: bash scripts/sandbox-check.sh

Runs deterministic positive and negative self-tests for scripts/sandbox-run.sh
and scripts/workspace-runtime.sh (exit 0 on 5/5 PASS, exit 2 on any failure).
EOF
  exit 0
fi

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)"
ROOT_DIR="$(CDPATH='' cd -- "$SCRIPT_DIR/.." && pwd -P)"
cd "$ROOT_DIR"

FAILS=0
pass_case() { printf '[PASS] sandbox-check: %s\n' "$1"; }
fail_case() {
  printf '[FAIL] sandbox-check: %s (%s)\n' "$1" "$2" >&2
  FAILS=$((FAILS + 1))
}

# 1. Positive execution + .env.example readability
if out="$(bash "$SCRIPT_DIR/sandbox-run.sh" -- sh -c 'test "${HYK8S_SANDBOX:-}" = "1" && test -r .env.example && echo OK' 2>&1)" && [ "$out" = "OK" ]; then
  pass_case "positive-exec-and-env-example"
else
  fail_case "positive-exec-and-env-example" "${out:-non-zero exit}"
fi

# 2. Negative filesystem boundary (outside writes, traversal, reserved locks, newline slug, empty --rw)
probe_name="hyk8s-sandbox-probe-$$"
fs_ok=1
if bash "$SCRIPT_DIR/sandbox-run.sh" -- sh -c "touch '/etc/$probe_name' 2>/dev/null || touch \"\$HOME/$probe_name\" 2>/dev/null" >/dev/null 2>&1; then
  rm -f "$HOME/$probe_name" 2>/dev/null || true
  fs_ok=0
fi
if bash "$SCRIPT_DIR/sandbox-run.sh" --allow-sessions ../.. -- true >/dev/null 2>&1; then
  fs_ok=0
fi
if bash "$SCRIPT_DIR/sandbox-run.sh" --allow-sessions locks -- true >/dev/null 2>&1; then
  fs_ok=0
fi
if bash "$SCRIPT_DIR/sandbox-run.sh" --allow-sessions $'ok\n../..' -- true >/dev/null 2>&1; then
  fs_ok=0
fi
if bash "$SCRIPT_DIR/sandbox-run.sh" --rw "" -- true >/dev/null 2>&1; then
  fs_ok=0
fi
if bash "$SCRIPT_DIR/workspace-runtime.sh" tmp-dir $'ok\n/tmp/escape' >/dev/null 2>&1; then
  fs_ok=0
fi
canon_for_rw="$(bash "$SCRIPT_DIR/workspace-runtime.sh" canonical-root 2>/dev/null || true)"
if [ -n "$canon_for_rw" ] && [ -d "$canon_for_rw/.workspace-sessions/locks" ]; then
  if bash "$SCRIPT_DIR/sandbox-run.sh" --rw "$canon_for_rw/.workspace-sessions/locks" -- true >/dev/null 2>&1; then
    fs_ok=0
  fi
fi
if [ "$fs_ok" -eq 1 ]; then
  pass_case "negative-fs-boundary-and-session-traversal"
else
  fail_case "negative-fs-boundary-and-session-traversal" "outside write, traversal, newline slug, or protected --rw unexpectedly succeeded"
fi

# 3. Negative Secret-Blind (caller env scrub + HOME=/tmp spoof protection + .env/secrets/~/.gemini masking)
real_home="$(getent passwd "$(id -u)" | cut -d: -f6)"
if out="$(HOME=/tmp HYK8S_SANDBOX_PROBE_VAR="synthetic-probe-value" bash "$SCRIPT_DIR/sandbox-run.sh" -- sh -c "
  if [ -n \"\${HYK8S_SANDBOX_PROBE_VAR:-}\" ]; then echo LEAK_ENV; exit 1; fi
  if [ -e .env ] && [ -s .env ]; then echo LEAK_DOTENV; exit 1; fi
  if [ -d secrets ] && [ -n \"\$(ls -A secrets 2>/dev/null)\" ]; then echo LEAK_SECRETS_DIR; exit 1; fi
  if [ -d \"$real_home/.gemini\" ] && [ -n \"\$(ls -A \"$real_home/.gemini\" 2>/dev/null)\" ]; then echo LEAK_GEMINI_DIR; exit 1; fi
  echo BLIND_OK
" 2>&1)" && [ "$out" = "BLIND_OK" ]; then
  pass_case "negative-secret-blind"
else
  fail_case "negative-secret-blind" "${out:-secret boundary failed}"
fi

# 4. Negative network isolation (fail-closed if /proc/net/route unreadable; zero external routes)
if out="$(bash "$SCRIPT_DIR/sandbox-run.sh" -- sh -c '
  if [ ! -r /proc/net/route ]; then echo "NET_UNOBSERVABLE"; exit 1; fi
  routes="$(awk "NR>1 && (\$2 != \"00000000\" || \$1 != \"lo\") {print \$1}" /proc/net/route)"
  if [ -n "$routes" ]; then echo "NET_LEAK:$routes"; exit 1; fi
  echo "NET_ISOLATED"
' 2>&1)" && [ "$out" = "NET_ISOLATED" ]; then
  pass_case "negative-network-isolation"
else
  fail_case "negative-network-isolation" "${out:-network namespace leak}"
fi

# 5. Canonical runtime zones, live-PID lock contention, & full .workspace-tmp cleanup
canon="$(bash "$SCRIPT_DIR/workspace-runtime.sh" canonical-root 2>/dev/null || true)"
test_sid="sandbox-selftest-$$"
test_lock="sandbox-lock-$$"
if [ -n "$canon" ] && [ -d "$canon/.git" ]; then
  tdir="$(bash "$SCRIPT_DIR/workspace-runtime.sh" tmp-dir "$test_sid" 2>/dev/null || true)"
  lock_ok=0
  if bash "$SCRIPT_DIR/workspace-runtime.sh" lock-acquire "$test_lock" 60 --pid "$$" >/dev/null 2>&1; then
    # A second acquire while $$ is alive MUST fail (contention preserved)
    if ! bash "$SCRIPT_DIR/workspace-runtime.sh" lock-acquire "$test_lock" 60 --pid "$$" >/dev/null 2>&1; then
      lock_ok=1
    fi
    bash "$SCRIPT_DIR/workspace-runtime.sh" lock-release "$test_lock" >/dev/null 2>&1 || true
  fi
  if [ -d "$tdir" ] && [ "$lock_ok" -eq 1 ]; then
    : >"$tdir/probe.txt"
    bash "$SCRIPT_DIR/workspace-runtime.sh" tmp-clean "$test_sid" >/dev/null 2>&1
    if [ ! -e "$tdir" ]; then
      pass_case "canonical-runtime-locks-and-tmp-cleanup"
    else
      fail_case "canonical-runtime-locks-and-tmp-cleanup" "tmp session dir remained after tmp-clean"
    fi
  else
    [ -d "$tdir" ] && bash "$SCRIPT_DIR/workspace-runtime.sh" tmp-clean "$test_sid" >/dev/null 2>&1 || true
    fail_case "canonical-runtime-locks-and-tmp-cleanup" "tmp-dir creation or live-PID lock contention failed"
  fi
else
  fail_case "canonical-runtime-locks-and-tmp-cleanup" "canonical-root resolution failed"
fi

if [ "$FAILS" -ne 0 ]; then
  printf 'FAIL sandbox-check (%d failure(s))\n' "$FAILS" >&2
  exit 2
fi
printf 'PASS sandbox-check (5/5 gates)\n'
