#!/usr/bin/env bash
# worktree-bootstrap.sh — Isolated .worktrees/<task-id> cold-start bootstrap (#11, #13)
# Usage: bash scripts/worktree-bootstrap.sh <task-id> [--prefix <branch-prefix>] [--base <ref>] [--help]
set -eu

PREFIX="antigravity"
BASE_REF="main"
TASK_ID=""

usage() {
  cat <<'EOF'
Usage: bash scripts/worktree-bootstrap.sh <task-id> [--prefix <prefix>] [--base <ref>]

Creates an isolated Git worktree at <canonical-root>/.worktrees/<task-id> on branch
<prefix>/<task-id>, verifies canonical git-common-dir binding, checks relative
core.hooksPath, and runs dead-lock/orphan-tmp crash recovery.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
  --prefix)
    if [ "$#" -lt 2 ]; then
      printf 'ERR WORKTREE-ARG: --prefix requires a branch prefix.\n' >&2
      exit 2
    fi
    shift
    PREFIX="$1"
    ;;
  --base)
    if [ "$#" -lt 2 ]; then
      printf 'ERR WORKTREE-ARG: --base requires a base ref.\n' >&2
      exit 2
    fi
    shift
    BASE_REF="$1"
    ;;
  -h | --help)
    usage
    exit 0
    ;;
  -*)
    printf 'ERR WORKTREE-ARG: unknown option "%s".\n' "$1" >&2
    exit 2
    ;;
  *)
    if [ -z "$TASK_ID" ]; then
      TASK_ID="$1"
    else
      printf 'ERR WORKTREE-ARG: unexpected extra argument "%s".\n' "$1" >&2
      exit 2
    fi
    ;;
  esac
  shift
done

if [ -z "$TASK_ID" ] || ! printf '%s' "$TASK_ID" | grep -qE '^[a-z0-9][a-z0-9-]{0,62}$'; then
  printf 'ERR WORKTREE-ID: pass a lowercase slug <task-id> matching [a-z0-9][a-z0-9-]{0,62}.\n' >&2
  exit 2
fi

case "$PREFIX" in
antigravity | claude | codex | feat | fix | docs | refactor | test | chore | ci | hotfix) ;;
*)
  printf 'ERR WORKTREE-PREFIX: unsupported branch prefix "%s" (see GIT-R009).\n' "$PREFIX" >&2
  exit 2
  ;;
esac

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
CANONICAL_ROOT="$(bash "$SCRIPT_DIR/workspace-runtime.sh" canonical-root)"
WT_PATH="$CANONICAL_ROOT/.worktrees/$TASK_ID"
BRANCH_NAME="$PREFIX/$TASK_ID"

if [ -e "$WT_PATH" ]; then
  printf 'ERR WORKTREE-EXISTS: %s already exists; reuse or remove it cleanly first.\n' "$WT_PATH" >&2
  exit 2
fi

mkdir -p "$CANONICAL_ROOT/.worktrees"
git -C "$CANONICAL_ROOT" worktree add -b "$BRANCH_NAME" "$WT_PATH" "$BASE_REF"

# Verify canonical root resolution inside the new worktree
wt_canon="$(cd "$WT_PATH" && bash scripts/workspace-runtime.sh canonical-root)"
if [ "$wt_canon" != "$CANONICAL_ROOT" ]; then
  printf 'ERR WORKTREE-BINDING: worktree canonical root mismatch (%s != %s).\n' "$wt_canon" "$CANONICAL_ROOT" >&2
  exit 2
fi

# Verify relative core.hooksPath when configured locally
hooks_path="$(git -C "$CANONICAL_ROOT" config --get core.hooksPath 2>/dev/null || true)"
case "$hooks_path" in
"" | scripts/githooks) ;;
/*)
  printf '[WARN] core.hooksPath is absolute (%s); prefer relative "scripts/githooks" so worktrees run their own hooks.\n' "$hooks_path" >&2
  ;;
esac

# Run crash recovery on canonical runtime zones
bash "$SCRIPT_DIR/workspace-runtime.sh" recover >/dev/null
printf 'PASS worktree-bootstrap: path=%s branch=%s base=%s canonical_root=%s\n' \
  "$WT_PATH" "$BRANCH_NAME" "$BASE_REF" "$CANONICAL_ROOT"
