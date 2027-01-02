#!/usr/bin/env bash
# sandbox-run.sh — On-demand 4-layer AI Agent Sandbox-as-a-Tool (Linux bwrap)
# Usage: bash scripts/sandbox-run.sh [--rw <path>] [--allow-net] [--allow-tmp <sid>] [--allow-sessions <sid>] -- <cmd> [args...]
#
# Enforces all 4 sandbox layers for hy-home.k8s on Linux:
#   1. Filesystem boundary: read-only root (/), scoped RW bind to active worktree only
#      (runtime zones, .worktrees/, .git/ re-mounted read-only when main checkout is RW)
#   2. Secret-Blind execution: masks .env* (except non-symlink .env.example), secrets/,
#      authoritative passwd-derived REAL_HOME + $HOME credential/history paths (including symlink targets),
#      and scrubs env with --clearenv + minimal allowlist
#   3. Network & process isolation: --unshare-net (default), --unshare-pid, --unshare-ipc,
#      --die-with-parent, --new-session, and Unix socket masking (/run/user, docker.sock)
#   4. On-demand tool invocation: zero persistent daemon overhead, fail-closed (exit 2)
set -eu

ALLOW_NET=0
RW_DIR=""
HAS_RW=0
TMP_SID=""
HAS_TMP=0
SESS_SID=""
HAS_SESS=0

usage() {
  cat <<'EOF'
Usage: bash scripts/sandbox-run.sh [options] -- <command> [args...]

Options:
  --rw <path>             Workspace-relative or absolute RW path inside the current worktree
                          (defaults to the current Git worktree root; cannot target .git,
                          .worktrees, .workspace-sessions, .workspace-tmp, or .workspace-memory)
  --allow-net             Disable --unshare-net (default: network egress blocked)
  --allow-tmp <sid>       Bind canonical .workspace-tmp/<sid> read-write
  --allow-sessions <sid>  Bind canonical .workspace-sessions/<sid> read-write
  -h, --help              Show this help
EOF
}

require_nonempty_value() {
  opt="$1"
  argc="$2"
  val="${3:-}"
  if [ "$argc" -lt 2 ] || [ -z "$val" ]; then
    printf 'ERR SANDBOX-ARG: option %s requires a non-empty value.\n' "$opt" >&2
    exit 2
  fi
}

validate_session_slug() {
  val="$1"
  if [[ -z "$val" || "$val" == *$'\n'* || ! "$val" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$ ]]; then
    printf 'ERR SANDBOX-SESSION-SLUG: invalid session identifier "%s".\n' "$val" >&2
    exit 2
  fi
  if [ "$val" = "locks" ]; then
    printf 'ERR SANDBOX-SESSION-SLUG: "locks" is a reserved runtime directory and cannot be mounted RW.\n' >&2
    exit 2
  fi
}

while [ "$#" -gt 0 ]; do
  case "$1" in
  --rw)
    require_nonempty_value "$1" "$#" "${2:-}"
    shift
    RW_DIR="$1"
    HAS_RW=1
    ;;
  --allow-net)
    ALLOW_NET=1
    ;;
  --allow-tmp)
    require_nonempty_value "$1" "$#" "${2:-}"
    shift
    TMP_SID="$1"
    HAS_TMP=1
    ;;
  --allow-sessions)
    require_nonempty_value "$1" "$#" "${2:-}"
    shift
    SESS_SID="$1"
    HAS_SESS=1
    ;;
  --)
    shift
    break
    ;;
  -h | --help)
    usage
    exit 0
    ;;
  *)
    printf 'ERR SANDBOX-ARG: unknown argument "%s"; separate command with --.\n' "$1" >&2
    exit 2
    ;;
  esac
  shift
done

if [ "$#" -eq 0 ]; then
  printf 'ERR SANDBOX-CMD: no command specified after --.\n' >&2
  usage >&2
  exit 2
fi

BWRAP_BIN="$(command -v bwrap 2>/dev/null || true)"
if [ -z "$BWRAP_BIN" ] || [ ! -x "$BWRAP_BIN" ]; then
  printf 'ERR SANDBOX-UNAVAILABLE: bubblewrap (bwrap) is required for fail-closed sandbox execution on Linux.\n' >&2
  exit 2
fi

REAL_HOME="$(getent passwd "$(id -u)" 2>/dev/null | cut -d: -f6 || true)"
if [ -z "$REAL_HOME" ] || [ ! -d "$REAL_HOME" ]; then
  printf 'ERR SANDBOX-HOME: could not resolve authoritative home directory from passwd.\n' >&2
  exit 2
fi
REAL_HOME="$(CDPATH='' cd -- "$REAL_HOME" && pwd -P)"

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)"
WORKTREE_RAW="$(git rev-parse --show-toplevel 2>/dev/null || (CDPATH='' cd -- "$SCRIPT_DIR/.." && pwd -P))"
WORKTREE_ROOT="$(CDPATH='' cd -- "$WORKTREE_RAW" && pwd -P)"
CANONICAL_ROOT="$(bash "$SCRIPT_DIR/workspace-runtime.sh" canonical-root)"
CANONICAL_ROOT="$(CDPATH='' cd -- "$CANONICAL_ROOT" && pwd -P)"

if [ "$HAS_RW" -eq 0 ]; then
  RW_TARGET="$WORKTREE_ROOT"
else
  case "$RW_DIR" in
  /*) RW_CLEAN="$RW_DIR" ;;
  *) RW_CLEAN="$WORKTREE_ROOT/$RW_DIR" ;;
  esac
  # Strip trailing slashes (except root "/") before checking symlink status
  while [ "$RW_CLEAN" != "/" ] && [ "${RW_CLEAN%/}" != "$RW_CLEAN" ]; do
    RW_CLEAN="${RW_CLEAN%/}"
  done
  if [ -L "$RW_CLEAN" ] || [ ! -d "$RW_CLEAN" ]; then
    printf 'ERR SANDBOX-PATH: --rw target "%s" must be an existing non-symlink directory.\n' "$RW_CLEAN" >&2
    exit 2
  fi
  RW_TARGET="$(CDPATH='' cd -- "$RW_CLEAN" && pwd -P)"
  case "$RW_TARGET" in
  "$WORKTREE_ROOT" | "$WORKTREE_ROOT"/*) ;;
  *)
    printf 'ERR SANDBOX-BOUNDARY: --rw target "%s" escapes worktree root "%s".\n' "$RW_TARGET" "$WORKTREE_ROOT" >&2
    exit 2
    ;;
  esac
  for protected_zone in \
    "$CANONICAL_ROOT/.git" \
    "$CANONICAL_ROOT/.worktrees" \
    "$CANONICAL_ROOT/.workspace-sessions" \
    "$CANONICAL_ROOT/.workspace-tmp" \
    "$CANONICAL_ROOT/.workspace-memory"; do
    case "$RW_TARGET" in
    "$protected_zone" | "$protected_zone"/*)
      printf 'ERR SANDBOX-BOUNDARY: --rw target "%s" cannot enter protected runtime/git zone "%s".\n' "$RW_TARGET" "$protected_zone" >&2
      exit 2
      ;;
    esac
  done
fi

declare -a USER_CMD=("$@")
declare -a BWRAP_ARGS=(
  --ro-bind / /
  --dev /dev
  --proc /proc
  --tmpfs /tmp
  --unshare-pid
  --unshare-ipc
  --die-with-parent
  --new-session
)

if [ "$ALLOW_NET" -eq 0 ]; then
  BWRAP_ARGS+=(--unshare-net)
fi

# Mask host Unix sockets (agent sockets, Docker daemon socket) while keeping /run/systemd/resolve intact
if [ -d /run/user ] && [ ! -L /run/user ]; then
  BWRAP_ARGS+=(--tmpfs /run/user)
fi
if [ -S /run/docker.sock ] || [ -e /run/docker.sock ]; then
  if [ ! -L /run/docker.sock ]; then
    BWRAP_ARGS+=(--ro-bind /dev/null /run/docker.sock)
  fi
fi

# Bind scoped writable target inside the active worktree
BWRAP_ARGS+=(--bind "$RW_TARGET" "$RW_TARGET")

# If RW_TARGET is the canonical root, protect .git, .worktrees, and runtime zones read-only
# before applying any explicitly authorized --allow-tmp / --allow-sessions RW mount.
if [ "$RW_TARGET" = "$CANONICAL_ROOT" ]; then
  for ro_zone in \
    "$CANONICAL_ROOT/.git" \
    "$CANONICAL_ROOT/.workspace-sessions" \
    "$CANONICAL_ROOT/.workspace-tmp" \
    "$CANONICAL_ROOT/.workspace-memory"; do
    if [ -e "$ro_zone" ] && [ ! -L "$ro_zone" ]; then
      BWRAP_ARGS+=(--ro-bind "$ro_zone" "$ro_zone")
    fi
  done
  if [ -d "$CANONICAL_ROOT/.worktrees" ] && [ ! -L "$CANONICAL_ROOT/.worktrees" ]; then
    BWRAP_ARGS+=(--tmpfs "$CANONICAL_ROOT/.worktrees")
  fi
fi

# Bind canonical Git common dir read-only when running inside a linked worktree
if [ "$WORKTREE_ROOT" != "$CANONICAL_ROOT" ] && [ -d "$CANONICAL_ROOT/.git" ]; then
  BWRAP_ARGS+=(--ro-bind "$CANONICAL_ROOT/.git" "$CANONICAL_ROOT/.git")
fi

# Optional canonical .workspace-tmp/<sid> and .workspace-sessions/<sid> RW mounts (strictly validated)
if [ "$HAS_TMP" -eq 1 ]; then
  validate_session_slug "$TMP_SID"
  if [ -L "$CANONICAL_ROOT/.workspace-tmp" ]; then
    printf 'ERR SANDBOX-TMP: canonical .workspace-tmp is a symlink.\n' >&2
    exit 2
  fi
  TMP_PATH="$(bash "$SCRIPT_DIR/workspace-runtime.sh" tmp-dir "$TMP_SID")"
  if [ -L "$TMP_PATH" ] || [ ! -d "$TMP_PATH" ]; then
    printf 'ERR SANDBOX-TMP: invalid tmp path "%s".\n' "$TMP_PATH" >&2
    exit 2
  fi
  TMP_RESOLVED="$(CDPATH='' cd -- "$TMP_PATH" && pwd -P)"
  case "$TMP_RESOLVED" in
  "$CANONICAL_ROOT/.workspace-tmp/"*) ;;
  *)
    printf 'ERR SANDBOX-BOUNDARY: tmp path "%s" escapes canonical .workspace-tmp.\n' "$TMP_RESOLVED" >&2
    exit 2
    ;;
  esac
  BWRAP_ARGS+=(--bind "$TMP_RESOLVED" "$TMP_RESOLVED")
fi

if [ "$HAS_SESS" -eq 1 ]; then
  validate_session_slug "$SESS_SID"
  SESS_BASE="$CANONICAL_ROOT/.workspace-sessions"
  SESS_DIR="$SESS_BASE/$SESS_SID"
  if [ -L "$SESS_BASE" ] || [ -L "$SESS_DIR" ] || [ ! -d "$SESS_DIR" ]; then
    printf 'ERR SANDBOX-SESSION: session dir "%s" must be an initialized non-symlink directory.\n' "$SESS_DIR" >&2
    exit 2
  fi
  SESS_RESOLVED="$(CDPATH='' cd -- "$SESS_DIR" && pwd -P)"
  case "$SESS_RESOLVED" in
  "$SESS_BASE/"*) ;;
  *)
    printf 'ERR SANDBOX-BOUNDARY: session dir "%s" escapes canonical .workspace-sessions.\n' "$SESS_RESOLVED" >&2
    exit 2
    ;;
  esac
  BWRAP_ARGS+=(--bind "$SESS_RESOLVED" "$SESS_RESOLVED")
fi

# Layer 2: Secret-Blind filesystem masks (.env*, secrets/, host credentials & shell history)
for root_candidate in "$WORKTREE_ROOT" "$CANONICAL_ROOT"; do
  for env_file in "$root_candidate"/.env "$root_candidate"/.env.*; do
    [ -e "$env_file" ] || [ -L "$env_file" ] || continue
    if [ -L "$env_file" ]; then
      printf 'ERR SANDBOX-ENV-SYMLINK: symlinked env file "%s" is forbidden inside sandbox.\n' "$env_file" >&2
      exit 2
    fi
    base_env="$(basename -- "$env_file")"
    if [ "$base_env" = ".env.example" ]; then
      continue
    fi
    if [ -d "$env_file" ]; then
      BWRAP_ARGS+=(--tmpfs "$env_file")
    elif [ -f "$env_file" ]; then
      BWRAP_ARGS+=(--ro-bind /dev/null "$env_file")
    else
      printf 'ERR SANDBOX-ENV-TYPE: unsupported non-regular env path "%s".\n' "$env_file" >&2
      exit 2
    fi
  done
  if [ -L "$root_candidate/secrets" ]; then
    printf 'ERR SANDBOX-SECRETS-SYMLINK: symlinked secrets path "%s/secrets" is forbidden.\n' "$root_candidate" >&2
    exit 2
  fi
  if [ -d "$root_candidate/secrets" ]; then
    BWRAP_ARGS+=(--tmpfs "$root_candidate/secrets")
  elif [ -f "$root_candidate/secrets" ]; then
    BWRAP_ARGS+=(--ro-bind /dev/null "$root_candidate/secrets")
  fi
done

mask_host_secret_path() {
  kind="$1"
  candidate="$2"
  [ -e "$candidate" ] || [ -L "$candidate" ] || return 0
  if [ -L "$candidate" ]; then
    real_target="$(readlink -f -- "$candidate" 2>/dev/null || true)"
    if [ -z "$real_target" ] || [ "$real_target" = "/" ] || [ "$real_target" = "$REAL_HOME" ] || [ "$real_target" = "${HOME:-}" ] || [ "$real_target" = "$WORKTREE_ROOT" ] || [ "$real_target" = "$CANONICAL_ROOT" ]; then
      printf 'ERR SANDBOX-HOST-SYMLINK: cannot safely mask symlinked secret path "%s".\n' "$candidate" >&2
      exit 2
    fi
    if [ "$kind" = "dir" ] && [ -d "$real_target" ]; then
      BWRAP_ARGS+=(--tmpfs "$real_target")
    elif [ "$kind" = "file" ] && [ -f "$real_target" ]; then
      BWRAP_ARGS+=(--ro-bind /dev/null "$real_target")
    else
      printf 'ERR SANDBOX-HOST-SYMLINK: unexpected symlink target type for "%s".\n' "$candidate" >&2
      exit 2
    fi
    return 0
  fi
  if [ "$kind" = "dir" ] && [ -d "$candidate" ]; then
    BWRAP_ARGS+=(--tmpfs "$candidate")
  elif [ "$kind" = "file" ] && [ -f "$candidate" ]; then
    BWRAP_ARGS+=(--ro-bind /dev/null "$candidate")
  fi
}

declare -a HOME_CANDIDATES=("$REAL_HOME")
if [ -n "${HOME:-}" ] && [ -d "${HOME:-}" ]; then
  CALLER_HOME="$(CDPATH='' cd -- "$HOME" && pwd -P)"
  if [ "$CALLER_HOME" != "$REAL_HOME" ]; then
    HOME_CANDIDATES+=("$CALLER_HOME")
  fi
fi

for hdir in "${HOME_CANDIDATES[@]}"; do
  for rel_dir in .ssh .aws .kube .config/gh .gemini .gnupg .docker; do
    mask_host_secret_path dir "$hdir/$rel_dir"
  done
  for rel_file in .vault-token .claude/.credentials.json .codex/auth.json .git-credentials .netrc .bash_history .zsh_history .python_history; do
    mask_host_secret_path file "$hdir/$rel_file"
  done
done

# Layer 2: Secret-Blind environment scrub (allowlist only, using authoritative REAL_HOME)
SAFE_PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
if [ -d "$REAL_HOME/.local/bin" ]; then
  SAFE_PATH="$REAL_HOME/.local/bin:$SAFE_PATH"
fi
if [ -d "$REAL_HOME/go/bin" ]; then
  SAFE_PATH="$REAL_HOME/go/bin:$SAFE_PATH"
fi

BWRAP_ARGS+=(
  --clearenv
  --setenv PATH "$SAFE_PATH"
  --setenv HOME "$REAL_HOME"
  --setenv USER "${USER:-agent}"
  --setenv LANG "${LANG:-C.UTF-8}"
  --setenv LC_ALL "${LC_ALL:-C.UTF-8}"
  --setenv TERM "${TERM:-dumb}"
  --setenv TZ "${TZ:-UTC}"
  --setenv HYK8S_SANDBOX "1"
  --chdir "$WORKTREE_ROOT"
)

exec "$BWRAP_BIN" "${BWRAP_ARGS[@]}" -- "${USER_CMD[@]}"
