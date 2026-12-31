#!/usr/bin/env bash
# session-capture.sh — Codex adapter for local session capture (W08-CAPTURE).
# Registered for the session lifecycle events. It forwards the hook payload to
# scripts/session_capture.py, which stores structure plus selected, redacted,
# capped content that expires after 30 and 90 days; CTX-R022 in
# .agents/governance/context-and-memory.md owns what is kept. The program is
# resolved from this adapter's own checkout. Capture is advisory: it prints
# nothing on stdout, and any failure, including a timeout, exits 0 so capture
# never stops a session. A failed or timed-out run leaves one content-free
# record (provider, event name, exit status, UTC time) in
# .workspace-memory/spool/capture/ so the loss shows in `session_capture.py
# status`; duplicates of one provider, event and status within a minute collapse.
# Registration alone is not evidence that the installed client delivers these
# events; see .codex/provider.md.
ADAPTER_DIR="$(cd "${BASH_SOURCE[0]%/*}" && pwd)" || exit 0
CAPTURE="$ADAPTER_DIR/../../scripts/session_capture.py"
[[ -f "$CAPTURE" ]] || exit 0

# spool_failure PROVIDER STATUS PAYLOAD: best effort, bounded, silent. Each
# record is under 256 bytes and the spool holds at most 4096, so it stays
# within 1 MiB; a full spool drops the record and counts the drop.
spool_failure() {
  local provider="$1" status="$2" payload="$3" event=unknown common root dir name
  if [[ $payload =~ \"hook_event_name\"[[:space:]]*:[[:space:]]*\"([A-Za-z]+)\" ]]; then
    case "${BASH_REMATCH[1]}" in
    SessionStart | Stop | PreCompact | SubagentStop | SessionEnd) event="${BASH_REMATCH[1]}" ;;
    esac
  fi
  common="$(git -C "$ADAPTER_DIR" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || return 0
  [[ "${common##*/}" == .git ]] || return 0
  root="${common%/*}/.workspace-memory"
  [[ -d "$root" && ! -L "$root" ]] || return 0
  umask 077
  [[ ! -L "$root/spool" ]] || return 0
  [[ -d "$root/spool" ]] || mkdir -m 700 "$root/spool" 2>/dev/null || return 0
  dir="$root/spool/capture"
  [[ ! -L "$dir" ]] || return 0
  [[ -d "$dir" ]] || mkdir -m 700 "$dir" 2>/dev/null || return 0
  local files=()
  shopt -s nullglob
  files=("$dir"/*.json)
  if ((${#files[@]} >= 4096)); then
    # The counter never follows a link and saturates at 4096 drops.
    [[ -L "$dir/dropped" ]] && return 0
    [[ -f "$dir/dropped" ]] && (($(wc -c <"$dir/dropped") >= 4096)) && return 0
    printf x >>"$dir/dropped"
    return 0
  fi
  name="$dir/$(date -u +%Y%m%dT%H%M)-$provider-$event-$status.json"
  # noclobber makes the write exclusive, which is also the duplicate collapse.
  (
    set -o noclobber
    printf '{"provider":"%s","event":"%s","status":%d,"at":"%s"}\n' \
      "$provider" "$event" "$status" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$name"
  ) 2>/dev/null
}

# Without coreutils timeout (for example on macOS) the client's own hook
# timeout still bounds the run.
bound=()
read_bound=()
# Codex runs SessionEnd for at most 3 seconds (hooks.json), so the read and
# capture bounds end at 2.6 seconds and a failure is still spooled.
command -v timeout >/dev/null 2>&1 && bound=(timeout 2.2) && read_bound=(timeout 0.4)
# The payload read is bounded too, so an open stdin cannot hold the hook.
payload="$("${read_bound[@]}" head -c 1048576 2>/dev/null)"
"${bound[@]}" python3 -I "$CAPTURE" hook --provider codex >/dev/null 2>&1 <<<"$payload"
status=$?
((status == 0)) || spool_failure codex "$status" "$payload" >/dev/null 2>&1 || true
exit 0
