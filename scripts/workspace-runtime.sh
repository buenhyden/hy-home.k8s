#!/usr/bin/env bash
# workspace-runtime.sh — Canonical 3-runtime-zone manager for hy-home.k8s
# Manages .workspace-tmp/, .workspace-memory/, and .workspace-sessions/ anchored
# to the single top-level repository root resolved via `git rev-parse --git-common-dir`
# so all linked .worktrees/<id> checkouts share one runtime state (#13, #20).
set -eu

usage() {
  cat <<'EOF'
Usage: bash scripts/workspace-runtime.sh <command> [args...]

Commands:
  canonical-root                              Print the canonical top-level repo root via git-common-dir
  tmp-dir <session-id>                        Create and print <root>/.workspace-tmp/<session-id> (0700)
  tmp-clean <session-id>                      Delete <root>/.workspace-tmp/<session-id> and empty .workspace-tmp/
  session-init <session-id> [role] [--pid P]  Initialize <root>/.workspace-sessions/<session-id>/state.json
  lock-acquire <name> [ttl_sec] [--pid P]     Acquire PID+TTL lock under .workspace-sessions/locks/<name>.lock
  lock-release <name>                         Release lock under .workspace-sessions/locks/<name>.lock
  recover                                     Reclaim dead-PID/expired locks, orphan .workspace-tmp, verify JSON
  status                                      Print canonical root and runtime zone status
EOF
}

validate_slug() {
  val="$1"
  if [[ -z "$val" || "$val" == *$'\n'* || ! "$val" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$ ]]; then
    printf 'ERR RUNTIME-SLUG: invalid identifier "%s" (expected single-line [A-Za-z0-9][A-Za-z0-9._-]{0,63}).\n' "$val" >&2
    exit 2
  fi
}

validate_session_slug() {
  validate_slug "$1"
  if [ "$1" = "locks" ]; then
    printf 'ERR RUNTIME-SLUG: "locks" is a reserved runtime directory name.\n' >&2
    exit 2
  fi
}

validate_pid() {
  val="$1"
  if [[ -z "$val" || "$val" == *$'\n'* || ! "$val" =~ ^[1-9][0-9]*$ ]]; then
    printf 'ERR RUNTIME-PID: invalid PID "%s".\n' "$val" >&2
    exit 2
  fi
}

validate_ttl() {
  val="$1"
  if [[ -z "$val" || "$val" == *$'\n'* || ! "$val" =~ ^[1-9][0-9]*$ ]]; then
    printf 'ERR RUNTIME-TTL: invalid ttl_sec "%s".\n' "$val" >&2
    exit 2
  fi
}

reject_symlink() {
  target_path="$1"
  if [ -L "$target_path" ]; then
    printf 'ERR RUNTIME-SYMLINK: refusing symlink path "%s".\n' "$target_path" >&2
    exit 2
  fi
}

resolve_canonical_root() {
  common_dir="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)"
  if [ -z "$common_dir" ]; then
    printf 'ERR RUNTIME-ROOT: not inside a Git repository.\n' >&2
    exit 2
  fi
  base="$(basename -- "$common_dir")"
  if [ "$base" != ".git" ]; then
    printf 'ERR RUNTIME-ROOT: unsupported separate git common dir (%s).\n' "$common_dir" >&2
    exit 2
  fi
  parent="$(dirname -- "$common_dir")"
  (CDPATH='' cd -- "$parent" && pwd -P)
}

remove_empty_tmp_root() {
  tmp_root="$1"
  if [ -d "$tmp_root" ] && [ ! -L "$tmp_root" ]; then
    if [ -z "$(ls -A "$tmp_root" 2>/dev/null || true)" ]; then
      rmdir "$tmp_root" 2>/dev/null || true
    fi
  fi
}

pid_alive() {
  check_pid="$1"
  if [[ -z "$check_pid" || "$check_pid" == *$'\n'* || ! "$check_pid" =~ ^[1-9][0-9]*$ ]]; then
    return 1
  fi
  kill -0 "$check_pid" 2>/dev/null
}

safe_remove_lock_dir() {
  target_lock="$1"
  reject_symlink "$target_lock"
  if [ ! -d "$target_lock" ]; then
    return 0
  fi
  stale_tmp="${target_lock}.reclaim.$$"
  if mv -- "$target_lock" "$stale_tmp" 2>/dev/null; then
    rm -rf -- "$stale_tmp"
  fi
}

cmd="${1:-}"
if [ -z "$cmd" ] || [ "$cmd" = "-h" ] || [ "$cmd" = "--help" ]; then
  usage
  exit 0
fi
shift

CANONICAL_ROOT="$(resolve_canonical_root)"
TMP_ROOT="$CANONICAL_ROOT/.workspace-tmp"
MEM_ROOT="$CANONICAL_ROOT/.workspace-memory"
SESS_ROOT="$CANONICAL_ROOT/.workspace-sessions"
LOCKS_ROOT="$SESS_ROOT/locks"

case "$cmd" in
canonical-root)
  printf '%s\n' "$CANONICAL_ROOT"
  ;;

tmp-dir)
  sid="${1:-}"
  validate_session_slug "$sid"
  reject_symlink "$TMP_ROOT"
  reject_symlink "$TMP_ROOT/$sid"
  umask 077
  mkdir -p "$TMP_ROOT/$sid"
  chmod 700 "$TMP_ROOT" "$TMP_ROOT/$sid"
  printf '%s\n' "$TMP_ROOT/$sid"
  ;;

tmp-clean)
  sid="${1:-}"
  validate_session_slug "$sid"
  reject_symlink "$TMP_ROOT"
  target="$TMP_ROOT/$sid"
  reject_symlink "$target"
  if [ -d "$target" ]; then
    rm -rf -- "$target"
  fi
  remove_empty_tmp_root "$TMP_ROOT"
  printf 'PASS tmp-clean (%s)\n' "$sid"
  ;;

session-init)
  sid="${1:-}"
  validate_session_slug "$sid"
  shift || true
  role="implementer"
  owner_pid="${PPID:-$$}"
  while [ "$#" -gt 0 ]; do
    case "$1" in
    --pid)
      if [ "$#" -lt 2 ]; then
        printf 'ERR RUNTIME-ARG: --pid requires a numeric PID.\n' >&2
        exit 2
      fi
      shift
      owner_pid="$1"
      ;;
    explorer | evaluator | implementer | curator)
      role="$1"
      ;;
    *)
      printf 'ERR RUNTIME-ROLE: unsupported argument/role "%s" (expected explorer|evaluator|implementer|curator or --pid <pid>).\n' "$1" >&2
      exit 2
      ;;
    esac
    shift
  done
  validate_pid "$owner_pid"
  reject_symlink "$SESS_ROOT"
  reject_symlink "$LOCKS_ROOT"
  sdir="$SESS_ROOT/$sid"
  reject_symlink "$sdir"
  reject_symlink "$sdir/briefs"
  reject_symlink "$sdir/state.json"
  umask 077
  mkdir -p "$sdir/briefs" "$LOCKS_ROOT"
  chmod 700 "$SESS_ROOT" "$sdir" "$sdir/briefs" "$LOCKS_ROOT"
  now_utc="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  cur_branch="$(git symbolic-ref --short -q HEAD 2>/dev/null || git rev-parse --short HEAD 2>/dev/null || printf 'unknown')"
  cur_head="$(git rev-parse HEAD 2>/dev/null || printf 'unknown')"
  worktree_top="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
  tmp_state="$sdir/state.json.tmp.$$"
  cat >"$tmp_state" <<EOF
{
  "schema_version": "1.0.0",
  "session_id": "$sid",
  "role": "$role",
  "canonical_root": "$CANONICAL_ROOT",
  "worktree_root": "$worktree_top",
  "branch": "$cur_branch",
  "head_sha": "$cur_head",
  "pid": $owner_pid,
  "updated_at": "$now_utc",
  "status": "active"
}
EOF
  mv -f "$tmp_state" "$sdir/state.json"
  printf '%s\n' "$sdir/state.json"
  ;;

lock-acquire)
  name="${1:-}"
  validate_slug "$name"
  shift || true
  ttl="600"
  owner_pid="${PPID:-$$}"
  while [ "$#" -gt 0 ]; do
    case "$1" in
    --pid)
      if [ "$#" -lt 2 ]; then
        printf 'ERR RUNTIME-ARG: --pid requires a numeric PID.\n' >&2
        exit 2
      fi
      shift
      owner_pid="$1"
      ;;
    *)
      ttl="$1"
      ;;
    esac
    shift
  done
  validate_ttl "$ttl"
  validate_pid "$owner_pid"
  reject_symlink "$SESS_ROOT"
  reject_symlink "$LOCKS_ROOT"
  umask 077
  mkdir -p "$LOCKS_ROOT"
  chmod 700 "$SESS_ROOT" "$LOCKS_ROOT"
  lock_dir="$LOCKS_ROOT/$name.lock"
  reject_symlink "$lock_dir"
  now_ts="$(date +%s)"
  if ! mkdir "$lock_dir" 2>/dev/null; then
    meta="$lock_dir/owner.json"
    stale=0
    if [ ! -f "$meta" ] || [ -L "$meta" ]; then
      stale=1
    else
      holder_pid="$(grep -oE '"pid":[[:space:]]*[0-9]+' "$meta" | head -n 1 | grep -oE '[0-9]+' || true)"
      acquired_ts="$(grep -oE '"acquired_epoch":[[:space:]]*[0-9]+' "$meta" | head -n 1 | grep -oE '[0-9]+' || true)"
      holder_ttl="$(grep -oE '"ttl_sec":[[:space:]]*[0-9]+' "$meta" | head -n 1 | grep -oE '[0-9]+' || printf '600')"
      if ! pid_alive "$holder_pid"; then
        stale=1
      elif [ -n "$acquired_ts" ] && [ $((now_ts - acquired_ts)) -gt "$holder_ttl" ]; then
        stale=1
      fi
    fi
    if [ "$stale" -eq 1 ]; then
      safe_remove_lock_dir "$lock_dir"
      if ! mkdir "$lock_dir" 2>/dev/null; then
        printf 'ERR RUNTIME-LOCK-BUSY: lock "%s" contested during recovery.\n' "$name" >&2
        exit 2
      fi
    else
      printf 'ERR RUNTIME-LOCK-BUSY: active lock "%s" held by live PID %s.\n' "$name" "${holder_pid:-unknown}" >&2
      exit 2
    fi
  fi
  tmp_meta="$lock_dir/owner.json.tmp.$$"
  cat >"$tmp_meta" <<EOF
{
  "lock": "$name",
  "pid": $owner_pid,
  "acquired_epoch": $now_ts,
  "ttl_sec": $ttl
}
EOF
  mv -f "$tmp_meta" "$lock_dir/owner.json"
  printf 'PASS lock-acquire (%s)\n' "$name"
  ;;

lock-release)
  name="${1:-}"
  validate_slug "$name"
  reject_symlink "$SESS_ROOT"
  reject_symlink "$LOCKS_ROOT"
  lock_dir="$LOCKS_ROOT/$name.lock"
  safe_remove_lock_dir "$lock_dir"
  printf 'PASS lock-release (%s)\n' "$name"
  ;;

recover)
  reclaimed_locks=0
  reclaimed_tmp=0
  corrupt_states=0
  now_ts="$(date +%s)"
  reject_symlink "$SESS_ROOT"
  reject_symlink "$LOCKS_ROOT"
  reject_symlink "$TMP_ROOT"
  if [ -d "$LOCKS_ROOT" ]; then
    for lock_dir in "$LOCKS_ROOT"/*.lock; do
      [ -d "$lock_dir" ] || continue
      [ ! -L "$lock_dir" ] || continue
      meta="$lock_dir/owner.json"
      reclaim=0
      if [ ! -f "$meta" ] || [ -L "$meta" ]; then
        reclaim=1
      else
        holder_pid="$(grep -oE '"pid":[[:space:]]*[0-9]+' "$meta" | head -n 1 | grep -oE '[0-9]+' || true)"
        acquired_ts="$(grep -oE '"acquired_epoch":[[:space:]]*[0-9]+' "$meta" | head -n 1 | grep -oE '[0-9]+' || true)"
        holder_ttl="$(grep -oE '"ttl_sec":[[:space:]]*[0-9]+' "$meta" | head -n 1 | grep -oE '[0-9]+' || printf '600')"
        if ! pid_alive "$holder_pid"; then
          reclaim=1
        elif [ -n "$acquired_ts" ] && [ $((now_ts - acquired_ts)) -gt "$holder_ttl" ]; then
          reclaim=1
        fi
      fi
      if [ "$reclaim" -eq 1 ]; then
        safe_remove_lock_dir "$lock_dir"
        reclaimed_locks=$((reclaimed_locks + 1))
      fi
    done
  fi
  if [ -d "$TMP_ROOT" ]; then
    for entry in "$TMP_ROOT"/*; do
      [ -e "$entry" ] || continue
      [ ! -L "$entry" ] || continue
      sname="$(basename -- "$entry")"
      state_file="$SESS_ROOT/$sname/state.json"
      orphan=1
      if [ -f "$state_file" ] && [ ! -L "$state_file" ]; then
        spid="$(grep -oE '"pid":[[:space:]]*[0-9]+' "$state_file" | head -n 1 | grep -oE '[0-9]+' || true)"
        if pid_alive "$spid"; then
          orphan=0
        fi
      fi
      if [ "$orphan" -eq 1 ]; then
        rm -rf -- "$entry"
        reclaimed_tmp=$((reclaimed_tmp + 1))
      fi
    done
    remove_empty_tmp_root "$TMP_ROOT"
  fi
  if [ -d "$SESS_ROOT" ] && command -v jq >/dev/null 2>&1; then
    for sfile in "$SESS_ROOT"/*/state.json; do
      [ -f "$sfile" ] || continue
      [ ! -L "$sfile" ] || continue
      if ! jq empty "$sfile" >/dev/null 2>&1; then
        mv -f "$sfile" "$sfile.corrupt.$now_ts"
        corrupt_states=$((corrupt_states + 1))
      fi
    done
  fi
  printf 'PASS recover (locks=%d tmp=%d corrupt_states=%d)\n' "$reclaimed_locks" "$reclaimed_tmp" "$corrupt_states"
  ;;

status)
  tmp_present="absent"
  mem_present="absent"
  sess_present="absent"
  [ -d "$TMP_ROOT" ] && tmp_present="present"
  [ -d "$MEM_ROOT" ] && mem_present="present"
  [ -d "$SESS_ROOT" ] && sess_present="present"
  printf 'canonical_root=%s tmp=%s memory=%s sessions=%s\n' \
    "$CANONICAL_ROOT" "$tmp_present" "$mem_present" "$sess_present"
  ;;

*)
  printf 'ERR RUNTIME-CMD: unknown command "%s".\n' "$cmd" >&2
  usage >&2
  exit 2
  ;;
esac
