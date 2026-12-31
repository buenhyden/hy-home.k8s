#!/usr/bin/env python3
"""Local session capture for Claude and Codex sessions in this workspace (W08-CAPTURE).

Each transcript line keeps its structure: provider, session and event IDs, the
transcript path, byte offset, line digest, record kind, time, tool name,
ordinal and tool-failure flag. Q02/D10 adds selected content in
the same transaction: the visible user prompt, the visible response and the
tool result, never hidden reasoning, tool arguments or injected meta lines.
Each value is redacted whole, then abridged, re-checked and capped in UTF-8
bytes before it is stored; a value that cannot be cleaned becomes a gap. A
turn keeps its final response and a failed tool result as selected content;
earlier responses and successful results become a bounded summary. Selected
content expires after 30 days, summaries and metadata after 90. A transcript
is read only inside the provider's own session directory. A lifecycle hook
only records one event row; `scan` reads transcripts by cursor in batches.
CTX-R022 in .agents/governance/context-and-memory.md owns the retention rules.
A hook run that fails or times out leaves a content-free record in
`spool/capture/` (written by the adapter); `status` and `expire` read it.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import sqlite3
import stat
import subprocess  # noqa: F401 - loaded before scripts/ joins the path, see below
import sys
from pathlib import Path
from typing import Any, cast
from collections.abc import Generator, Sequence

# The hooks start this isolated (python3 -I), which leaves out its own folder. Added
# last, that folder never hides a module of Python. Python probes for modules of other
# systems, such as msvcrt in subprocess, so those probes must run before it.
sys.path.append(str(Path(__file__).resolve().parent))

import workspace_memory as memory  # noqa: E402

SCHEMA_VERSION = 3
CAPTURE_NAME = "sessions.sqlite3"
CAPTURE_PURPOSE = "session-capture"
HOOK_EVENTS = frozenset(
    {
        "SessionStart",
        "Stop",
        "PreCompact",
        "SubagentStart",
        "SubagentStop",
        "SessionEnd",
    }
)
PROVIDERS = frozenset({"claude", "codex", "antigravity"})
# Antigravity events kept as lifecycle rows. PostInvocation hands the transcript
# cursor on after each invocation; Stop ends a turn, never the session or a drain.
ANTIGRAVITY_EVENTS = frozenset({"SessionStart", "PostInvocation", "Stop"})
ANTIGRAVITY_SURFACES = frozenset({"app", "ide", "ide_extension", "cli"})
HOOK_INPUT_LIMIT = 1024 * 1024
HOOK_BUSY_TIMEOUT_MS = 2000
SCAN_BUSY_TIMEOUT_MS = 5000
SCAN_CHUNK_LIMIT = 4 * 1024 * 1024
# Revision 3 keeps one core event per transcript line with its observation
# map; the live archive measured 1.28 GB at migration.
DATABASE_LIMIT = 2 * 1024 * 1024 * 1024
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}")
# A sub-agent ID names a child as `<parent>/agent/<id>`, so it holds no slash.
AGENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
LABEL = re.compile(r"[a-z][a-z0-9_-]{0,31}")
KIND = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,63}")
TOOL = re.compile(r"[A-Za-z][A-Za-z0-9_.:-]{0,63}")
ISO_TIME = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?(?:Z|[+-]\d{2}:\d{2})?"
)
CODEX_TOOL_ITEMS = frozenset({"function_call", "custom_tool_call", "local_shell_call"})
CODEX_TOOL_OUTPUTS = frozenset({"function_call_output", "custom_tool_call_output"})
# Q02/D10 session-retention-policy 1.1.0, measured in UTF-8 bytes.
SELECTED_LIMIT = 16 * 1024
SUMMARY_TURN_LIMIT = 4 * 1024
BODY_STORE_LIMIT = 256 * 1024 * 1024
SELECTED_DAYS = 30
SUMMARY_DAYS = 90
METADATA_DAYS = 90
SPOOL_DIR = "spool/capture"
STOP_CODES = frozenset(
    {
        "MEMORY_RECOVERY_REQUIRED",
        "MIGRATION_REQUIRED",
        "WRITE_FENCED",
        "STALE_GENERATION",
        "STATE_DISALLOWED",
    }
)
SPOOL_BATCH = 100
SPOOL_RECORD_LIMIT = 8 * 1024
SPOOL_HOURS = 24
PARSER_EDITION = 1
REDACTION_EDITION = 1
MIN_SUMMARY = 64
# A `keep` group survives redaction; `(?!\[REDACTED)` keeps a placeholder
# from looking like a fresh secret on the re-check.
SECRETS = (
    (
        "private-key",
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)",
    ),
    ("key", r"\b(?:sk|rk|pk)-[A-Za-z0-9_-]{16,}"),
    ("key", r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})"),
    ("key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("key", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("jwt", r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"),
    (
        "credential",
        r"(?i)(?P<keep>\b(?:authorization|bearer)\b[:=\s]+)(?!\[REDACTED)[A-Za-z0-9._~+/-]{12,}=*",
    ),
    ("credential", r"(?P<keep>://)(?!\[REDACTED)[^/\s:@]+:[^/\s@]+(?=@)"),
    (
        "credential",
        r"(?i)(?P<keep>\b(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key"
        r"|client[_-]?secret)[\"']?\s*[:=]\s*)(?!\[REDACTED)(?:\"[^\"\n]*\"|'[^'\n]*'|[^\s,;]+)",
    ),
    ("email", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
)
SECRET_PATTERNS = tuple((kind, re.compile(rule)) for kind, rule in SECRETS)

PARSER_VERSION = "k8s-session-capture/3"
RELATION_KIND = "native_parent_child"
FIELD_STATUSES = frozenset(
    {"observed", "unobserved", "unsupported", "redacted", "expired", "not_applicable"}
)
LINEAGE_STATUSES = frozenset(
    {"observed", "partial", "unobserved", "unsupported", "redacted", "expired"}
)
EVIDENCE_KINDS = frozenset(
    {
        "native_event",
        "native_transcript",
        "native_status",
        "workspace_admission",
        "process_wait",
        "legacy_record",
    }
)
EVIDENCE_FIELDS = (
    "kind",
    "source_ref",
    "source_identity",
    "source_cursor",
    "observed_at",
    "parser_version",
)
REASON = re.compile(r"[a-z][a-z0-9_]{0,63}")
VERSION = re.compile(r"[0-9A-Za-z][0-9A-Za-z._+-]{0,63}")
SESSION_FIELDS = (
    "session_id",
    "provider_version",
    "terminal_event_id",
    "provider_surface",
)
EVENT_FIELDS = (
    "session_id",
    "agent_id",
    "task_id",
    "request_revision",
    "provider_version",
    "outcome_subject_kind",
    "outcome_subject_id",
    "native_status",
    "outcome",
    "exit_code",
    "provider_surface",
    "model_name",
    "model_provider",
)
EVENT_COLUMNS = (
    "event_id",
    "provider",
    "provider_surface",
    "model_name",
    "model_provider",
    "session_key",
    "session_id",
    "agent_id",
    "task_id",
    "request_revision",
    "occurrence_id",
    "native_kind",
    "kind",
    "provider_version",
    "parser_version",
    "occurred_at",
    "observed_at",
    "sequence",
    "source_cursor",
    "outcome_subject_kind",
    "outcome_subject_id",
    "native_status",
    "outcome",
    "exit_code",
    "field_observations",
    "selected_content",
    "summary",
    "content_expires_at",
    "metadata_expires_at",
    "extensions",
)
NO_TASK = "no_task_binding_in_source"
NO_LINEAGE = {
    "parent": {
        "status": "unobserved",
        "reason": "no_parent_in_source",
        "evidence_refs": [],
    },
    "children": {
        "status": "unobserved",
        "reason": "no_subagent_event_observed",
        "evidence_refs": [],
    },
}
SESSION_REASONS = {
    "session_id": "no_native_session_id_in_source",
    "provider_version": "not_in_hook_payload",
    "terminal_event_id": "no_terminal_status_observed",
    "provider_surface": "surface_not_in_source",
}
# A hook names its event only: no status, exit code, model or version.
LIFECYCLE_REASONS = {
    "agent_id": "no_agent_id_in_hook_payload",
    "task_id": NO_TASK,
    "request_revision": NO_TASK,
    "provider_version": "not_in_hook_payload",
    "outcome_subject_kind": "no_status_in_hook_payload",
    "outcome_subject_id": "no_status_in_hook_payload",
    "native_status": "no_status_in_hook_payload",
    "outcome": "no_status_in_hook_payload",
    "exit_code": "no_exit_status_in_source",
    "provider_surface": "surface_not_in_source",
    "model_name": "not_in_hook_payload",
    "model_provider": "model_provider_not_in_source",
}
LINE_REASONS = {
    "session_id": "no_native_session_id_in_source",
    "agent_id": "no_agent_id_in_source",
    "task_id": NO_TASK,
    "request_revision": NO_TASK,
    "provider_version": "not_in_transcript_line",
    "outcome_subject_kind": "no_failure_marker_in_source",
    "outcome_subject_id": "no_failure_marker_in_source",
    "native_status": "no_failure_marker_in_source",
    "outcome": "no_failure_marker_in_source",
    "exit_code": "no_exit_code_in_source",
    "provider_surface": "surface_not_in_source",
    "model_name": "not_in_transcript_line",
    "model_provider": "model_provider_not_in_source",
}

# Storage revision 3: these tables are the shared logical core 2.0.0; `forgotten`
# is the one K8s table. K8s-only values live under `extensions.k8s`.
SCHEMA = """
create table if not exists meta (key text primary key, value text not null);
create table if not exists sessions (
  session_key text primary key, provider text not null, provider_surface text,
  session_id text, origin_id text, provider_version text, parser_version text not null,
  completeness text not null check (completeness in ('complete', 'partial', 'unavailable')),
  lineage_observations text not null, terminal_event_id text,
  field_observations text not null, metadata_expires_at text, withdrawn_at text,
  extensions text not null default '{}');
create table if not exists events (
  event_id text primary key, provider text not null, provider_surface text,
  model_name text, model_provider text, session_key text not null, session_id text,
  agent_id text, task_id text, request_revision text, occurrence_id text,
  native_kind text not null,
  kind text not null check (kind in ('lifecycle', 'transcript_line')),
  provider_version text, parser_version text not null, occurred_at text,
  observed_at text not null, sequence integer, source_cursor text,
  outcome_subject_kind text, outcome_subject_id text, native_status text,
  outcome text, exit_code integer, field_observations text not null,
  selected_content text, summary text, content_expires_at text,
  metadata_expires_at text, extensions text not null default '{}');
create index if not exists events_session on events (session_key);
create index if not exists events_kind on events (provider, session_key, kind);
create index if not exists events_content on events (content_expires_at);
create table if not exists capture_cursors (
  provider text not null, session_key text not null, session_id text,
  source_identity text not null, source_format text not null,
  offset_or_revision integer not null, head_digest text,
  observed_generation integer not null, extensions text not null default '{}',
  primary key (provider, session_key, source_identity));
create table if not exists session_relations (
  relation_id text primary key, relation_kind text not null,
  parent_provider text not null, parent_session_key text, parent_session_id text,
  parent_agent_id text, child_provider text not null, child_session_key text,
  child_session_id text, child_agent_id text, source_event_id text,
  evidence_refs text not null, observed_at text not null, metadata_expires_at text);
create table if not exists forgotten (
  provider text not null, session_id text not null, forgotten_at text not null,
  owner text not null, approval_ref text not null, primary key (provider, session_id));
"""
CAPTURE_TABLES = frozenset(re.findall(r"create table if not exists (\w+)", SCHEMA))


def _now() -> str:
    return dt.datetime.now(dt.UTC).isoformat(timespec="seconds")


def _utc(value: str | dt.datetime | None) -> dt.datetime:
    """A stored or given time as an aware UTC time; naive means UTC."""

    stamp = dt.datetime.fromisoformat(value) if isinstance(value, str) else value
    stamp = stamp or dt.datetime.now(dt.UTC)
    return (stamp if stamp.tzinfo else stamp.replace(tzinfo=dt.UTC)).astimezone(dt.UTC)


def expired(expires_at: str, now: str | dt.datetime | None = None) -> bool:
    """The one expiry rule: a value is expired at its `expires_at` instant (UTC)."""

    try:
        return _utc(now) >= _utc(expires_at)
    except TypeError, ValueError:
        return True  # an unreadable time is never kept


def _match(pattern: re.Pattern[str], value: Any) -> str | None:
    return value if isinstance(value, str) and pattern.fullmatch(value) else None


def session_root(provider: str) -> Path:
    """The provider's own session directory; nothing outside it is read."""

    if provider == "codex":
        return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "sessions"
    if provider == "antigravity":
        return Path(os.environ.get("ANTIGRAVITY_HOME") or Path.home() / ".gemini")
    home = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    return Path(home) / "projects"


def transcript_path(provider: str, value: Any) -> str | None:
    """An unlinked `.jsonl` path inside the provider's session directory, or None."""

    if not isinstance(value, str) or not value or len(value) > 4096:
        return None
    if not os.path.isabs(value) or not value.endswith(".jsonl"):
        return None
    resolved = os.path.realpath(value)
    root = os.path.realpath(session_root(provider))
    if resolved != os.path.normpath(value) or not resolved.startswith(root + os.sep):
        return None
    return resolved


def describe(provider: str, line: bytes) -> dict[str, Any]:
    """Structure of one transcript line: identifiers, times and flags, never text."""

    shape: dict[str, Any] = {
        "kind": "unparsable",
        "occurred_at": None,
        "ordinal": None,
        "tool": None,
        "error": None,
        "call_id": None,
        "exit_code": None,
        "version": None,
        "model": None,
    }
    try:
        data = json.loads(line)
    except ValueError:
        return shape
    if not isinstance(data, dict):
        return shape
    shape["kind"] = _match(KIND, data.get("type")) or "other"
    shape["occurred_at"] = _match(ISO_TIME, data.get("timestamp"))
    if provider == "antigravity":
        # No Antigravity JSONL row schema has been observed: tools, errors and
        # ordinals stay unobserved rather than guessed from another provider.
        return shape
    if provider == "codex":
        payload = data.get("payload") if isinstance(data.get("payload"), dict) else {}
        if "type" in payload:
            shape["kind"] += f"/{_match(KIND, payload['type']) or 'other'}"
        if payload.get("type") in CODEX_TOOL_ITEMS:
            shape["tool"] = _match(TOOL, payload.get("name")) or "other"
        code = payload.get("exit_code")
        if payload.get("type") == "exec_command_end" and type(code) is int:
            shape["error"] = int(code != 0)
            # The real numeric code of a local command, never of the session.
            shape["exit_code"] = code
        if payload.get("type") == "exec_command_end" or payload.get("type") in (
            CODEX_TOOL_OUTPUTS
        ):
            shape["call_id"] = _match(TOKEN, payload.get("call_id"))
        if type(data.get("ordinal")) is int:
            shape["ordinal"] = data["ordinal"]
        return shape
    message = data.get("message") if isinstance(data.get("message"), dict) else {}
    shape["version"] = _match(VERSION, data.get("version"))
    shape["model"] = _match(TOKEN, message.get("model"))
    content = message.get("content")
    for part in content if isinstance(content, list) else ():
        if not isinstance(part, dict):
            continue
        if part.get("type") == "tool_use":
            shape["tool"] = _match(TOOL, part.get("name")) or "other"
            break
        if part.get("type") == "tool_result":
            shape["error"] = int(part.get("is_error") is True)
            shape["call_id"] = _match(TOKEN, part.get("tool_use_id"))
            break
    return shape


def redact(text: str) -> str:
    """Replace every secret or personal value; the whole value, before any cut."""

    for kind, pattern in SECRET_PATTERNS:
        text = pattern.sub(
            lambda match, kind=kind: (
                (match.groupdict().get("keep") or "") + f"[REDACTED:{kind}]"
            ),
            text,
        )
    return text


def _secret_left(text: str) -> bool:
    return any(pattern.search(text) for _, pattern in SECRET_PATTERNS)


def _cut(data: bytes, size: int) -> str:
    return data[: max(0, size)].decode("utf-8", errors="ignore")


def abridge(text: str, limit: int) -> str:
    """Keep the head and tail of a redacted value within `limit` UTF-8 bytes."""

    data = text.encode("utf-8")
    if len(data) <= limit:
        return text
    marker = f"\n…[abridged {len(data)} bytes]…\n"
    room = limit - len(marker.encode("utf-8"))
    head = _cut(data, room * 2 // 3)
    tail_size = room - len(head.encode("utf-8"))
    tail = (
        data[len(data) - tail_size :].decode("utf-8", errors="ignore")
        if tail_size > 0
        else ""
    )
    return head + marker + tail


def clean(text: str, limit: int) -> tuple[str | None, bool]:
    """Redact, abridge, re-check and cap; None when the value cannot be cleaned."""

    redacted = redact(text)
    shortened = abridge(redacted, limit)
    rechecked = redact(shortened)
    if _secret_left(rechecked) or len(rechecked.encode("utf-8")) > limit:
        return None, shortened != redacted
    return rechecked, shortened != redacted


def failure_class(text: str, error: bool) -> str | None:
    """Tell a permission refusal and a hook refusal from a failed command."""

    if not error:
        return None
    if re.search(r"Permission to use .{0,400}? has been denied", text, re.S):
        return "permission_denied"
    if re.search(r"hook error|PreToolUse:|\[FAIL\] [A-Z][A-Z0-9_-]+:", text):
        return "hook_rejected"
    return "command_failed"


def _texts(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "\n".join(
            part["text"]
            for part in value
            if isinstance(part, dict) and isinstance(part.get("text"), str)
        )
    return ""


def select(provider: str, line: bytes) -> list[tuple[str, str, str | None, bool]]:
    """Visible prompt, visible response and tool result parts of one line.

    Hidden reasoning, tool arguments, developer and injected meta lines are
    never selected.
    """

    try:
        data = json.loads(line)
    except ValueError:
        return []
    if not isinstance(data, dict) or provider == "antigravity":
        # Antigravity content waits for an observed row schema.
        return []
    parts: list[tuple[str, str, str | None, bool]] = []
    if provider == "codex":
        payload = data.get("payload") if isinstance(data.get("payload"), dict) else {}
        kind = payload.get("type")
        if data.get("type") == "response_item" and kind == "message":
            role = {"user": "prompt", "assistant": "response"}.get(payload.get("role"))
            for part in payload.get("content") or []:
                text = part.get("text") if isinstance(part, dict) else None
                # Injected context arrives as tagged user text, not a typed prompt.
                if (
                    role
                    and isinstance(text, str)
                    and text.strip()
                    and not (role == "prompt" and text.lstrip().startswith("<"))
                ):
                    parts.append((role, text, None, False))
        elif kind in CODEX_TOOL_OUTPUTS:
            output = payload.get("output")
            text = (
                output
                if isinstance(output, str)
                else _texts(output.get("content") if isinstance(output, dict) else None)
            )
            code = re.search(r"(?m)^Exit code: (-?\d+)", text)
            parts.append(
                (
                    "tool_result",
                    text,
                    _match(TOKEN, payload.get("call_id")),
                    bool(code and code.group(1) != "0"),
                )
            )
        return parts
    if data.get("isMeta") is True:
        return []
    message = data.get("message") if isinstance(data.get("message"), dict) else {}
    content = message.get("content")
    if data.get("type") == "user":
        if isinstance(content, str) and content.strip():
            parts.append(("prompt", content, None, False))
        for part in content if isinstance(content, list) else ():
            if not isinstance(part, dict):
                continue
            if part.get("type") == "text" and isinstance(part.get("text"), str):
                parts.append(("prompt", part["text"], None, False))
            elif part.get("type") == "tool_result":
                parts.append(
                    (
                        "tool_result",
                        _texts(part.get("content")),
                        _match(TOKEN, part.get("tool_use_id")),
                        part.get("is_error") is True,
                    )
                )
    elif data.get("type") == "assistant":
        for part in content if isinstance(content, list) else ():
            if isinstance(part, dict) and part.get("type") == "text":
                if isinstance(part.get("text"), str) and part["text"].strip():
                    parts.append(("response", part["text"], None, False))
    return parts


def antigravity_envelope(
    payload: dict[str, Any], root: Path, *, surface: str | None = None
) -> dict[str, Any] | None:
    """The common envelope of one Antigravity hook payload, or None.

    The workspace is the one listed path whose canonical root is this
    workspace, never the first entry by default. Fields the payload does not
    carry, such as a parent or an exit status, stay unobserved.
    """

    paths = payload.get("workspacePaths")
    cwd = payload.get("cwd")
    if not isinstance(paths, list) or not isinstance(cwd, str):
        return None

    def canonical(value: Any) -> Path | None:
        if not isinstance(value, str) or not os.path.isabs(value):
            return None
        try:
            return memory.representative_root(Path(value))
        except memory.MemoryError_:
            return None

    matches = [path for path in paths if canonical(path) == root]
    if len(matches) != 1 or canonical(cwd) != root:
        return None
    tool = payload.get("toolCall") if isinstance(payload.get("toolCall"), dict) else {}
    user_input = payload.get("lastUserInput")
    return {
        "provider": "antigravity",
        "provider_surface": surface if surface in ANTIGRAVITY_SURFACES else None,
        "session_id": _match(TOKEN, payload.get("conversationId")),
        "event": _match(KIND, payload.get("hookEventName")),
        "workspace": str(root),
        "cwd": cwd,
        "transcript_path": transcript_path(
            "antigravity", payload.get("transcriptPath")
        ),
        "model": _match(TOKEN, payload.get("modelName")),
        "tool_call_id": _match(TOKEN, cast(dict[str, Any], tool).get("id")),
        # The prompt itself is never kept; only its digest.
        "user_input_sha256": hashlib.sha256(user_input.encode("utf-8")).hexdigest()
        if isinstance(user_input, str)
        else None,
        "parent_id": None,
        "exit_status": None,
        "unobserved": ["parent_id", "exit_status"],
    }


def _event_time(occurred_at: str | None, now: str) -> dt.datetime:
    def parse(value: str | None) -> dt.datetime | None:
        with contextlib.suppress(TypeError, ValueError):
            stamp = dt.datetime.fromisoformat(cast(str, value))
            return (stamp if stamp.tzinfo else stamp.replace(tzinfo=dt.UTC)).astimezone(
                dt.UTC
            )
        return None

    current = parse(now) or dt.datetime.now(dt.UTC)
    stamp = parse(occurred_at)
    # D04: a future or unreadable source time never extends a retention limit.
    return stamp if stamp is not None and stamp <= current else current


def _lines(chunk: bytes) -> list[bytes]:
    """Whole newline-terminated lines; a lone carriage return never splits."""

    return [part + b"\n" for part in chunk.split(b"\n")[:-1]]


def _key(provider: str, local: str) -> str:
    """The shared core's session key: the provider and the local session ID."""

    return f"{provider}:{local}"


def _local(key: str) -> str:
    return key.partition(":")[2]


def _selector(key: str, column: str = "session_key") -> tuple[str, tuple[Any, ...]]:
    prefix = key + "/agent/"
    return (
        f"({column} = ? or substr({column}, 1, ?) = ?)",
        (key, len(prefix), prefix),
    )


def _digest(*parts: Any) -> str:
    """sha256 of the canonical JSON of its parts: a stable ID for a source fact."""

    text = json.dumps(parts, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _parts(*texts: str | None) -> list[dict[str, Any]]:
    """The content parts held in `selected_content` and `summary` JSON arrays."""

    return [part for text in texts if text for part in json.loads(text)]


def _dump(parts: list[dict[str, Any]]) -> str | None:
    return json.dumps(parts, ensure_ascii=False) if parts else None


def _earliest(parts: list[dict[str, Any]]) -> str | None:
    """The next instant a stored part expires; each part keeps its own `expires_at`."""

    return min((part["expires_at"] for part in parts), default=None)


def _store_body(
    connection: sqlite3.Connection,
    event_id: str,
    selected: list[dict[str, Any]],
    summary: list[dict[str, Any]],
) -> None:
    connection.execute(
        "update events set selected_content = ?, summary = ?,"
        " content_expires_at = ? where event_id = ?",
        (_dump(selected), _dump(summary), _earliest(selected + summary), event_id),
    )


def _ref(
    kind: str,
    source_ref: str,
    identity: str,
    observed_at: str,
    cursor: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "kind": kind,
        "source_ref": source_ref,
        "source_identity": identity,
        "source_cursor": cursor,
        "observed_at": observed_at,
        "parser_version": PARSER_VERSION,
    }


def _valid_ref(ref: Any) -> bool:
    return (
        isinstance(ref, dict)
        and set(ref) == set(EVIDENCE_FIELDS)
        and ref["kind"] in EVIDENCE_KINDS
        and all(
            isinstance(ref[name], str) and ref[name]
            for name in (
                "source_ref",
                "source_identity",
                "observed_at",
                "parser_version",
            )
        )
        and (ref["source_cursor"] is None or isinstance(ref["source_cursor"], dict))
    )


def _check_entry(name: str, entry: Any, statuses: frozenset[str]) -> bool:
    """Check one entry's shape; True when it is `observed`."""

    if not isinstance(entry, dict) or set(entry) != {
        "status",
        "reason",
        "evidence_refs",
    }:
        raise memory.MemoryError_(f"MEMORY_SCHEMA: {name} is not a typed observation")
    refs, reason = entry["evidence_refs"], entry["reason"]
    if entry["status"] not in statuses:
        raise memory.MemoryError_(f"MEMORY_SCHEMA: {name} has an unknown status")
    if not isinstance(refs, list) or not all(_valid_ref(ref) for ref in refs):
        raise memory.MemoryError_(f"MEMORY_SCHEMA: {name} has an invalid evidence ref")
    if entry["status"] == "observed":
        if not refs or reason is not None:
            raise memory.MemoryError_(
                f"MEMORY_SCHEMA: {name} is observed without evidence"
            )
        return True
    if not isinstance(reason, str) or not REASON.fullmatch(reason):
        raise memory.MemoryError_(f"MEMORY_SCHEMA: {name} needs a reason code")
    return False


def validate_observations(
    fields: Sequence[str], observations: Any, values: dict[str, Any]
) -> None:
    """Refuse a `field_observations` map that breaks the shared core's shape.

    Exactly the required keys; `observed` needs a non-null value and evidence;
    every other status needs a null value and a reason code.
    """

    if not isinstance(observations, dict) or set(observations) != set(fields):
        raise memory.MemoryError_("MEMORY_SCHEMA: field_observations keys differ")
    for name in fields:
        observed = _check_entry(name, observations[name], FIELD_STATUSES)
        if observed != (values.get(name) is not None):
            raise memory.MemoryError_(
                f"MEMORY_SCHEMA: {name} status and value disagree"
            )


def validate_lineage(lineage: Any) -> None:
    """The parent and children coverage entries of `sessions.lineage_observations`."""

    if not isinstance(lineage, dict) or set(lineage) != {"parent", "children"}:
        raise memory.MemoryError_("MEMORY_SCHEMA: lineage_observations keys differ")
    for name, entry in lineage.items():
        _check_entry(name, entry, LINEAGE_STATUSES)


def observation(value: Any, refs: Sequence[dict[str, Any]], reason: str) -> dict:
    if value is None:
        return {"status": "unobserved", "reason": reason, "evidence_refs": []}
    return {"status": "observed", "reason": None, "evidence_refs": list(refs)}


def build_observations(
    fields: Sequence[str],
    values: dict[str, Any],
    refs: Sequence[dict[str, Any]],
    reasons: dict[str, str],
    evidence: dict[str, Sequence[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    """The checked `field_observations` map of one row; `evidence` overrides `refs`."""

    evidence = evidence or {}
    result = {
        name: observation(
            values.get(name),
            evidence.get(name, refs),
            reasons.get(name, "not_in_source"),
        )
        for name in fields
    }
    validate_observations(fields, result, values)
    return result


def _admission(admission: Any) -> dict[str, Any]:
    """The task and request revision an approved admission names, as stored."""

    if admission is None:
        return {}
    if not isinstance(admission, dict):
        raise memory.MemoryError_("MEMORY_SCHEMA: admission is not an object")
    found: dict[str, Any] = {}
    if "task_id" in admission:
        found["task_id"] = _match(TOKEN, admission["task_id"])
        if found["task_id"] is None:
            raise memory.MemoryError_("MEMORY_SCHEMA: admission task_id is invalid")
    revision = admission.get("request_revision")
    if revision is not None:
        if type(revision) is not int and _match(TOKEN, revision) is None:
            raise memory.MemoryError_("MEMORY_SCHEMA: admission revision is invalid")
        # JSON text keeps the integer and the string apart.
        found["request_revision"] = json.dumps(revision)
    if found:
        # The binding's evidence is the request receipt, never a made-up reference.
        source_ref = _match(TOKEN, admission.get("source_ref"))
        observed_at = _match(ISO_TIME, admission.get("observed_at"))
        if source_ref is None or observed_at is None:
            raise memory.MemoryError_(
                "MEMORY_SCHEMA: admission needs its receipt source_ref and observed_at"
            )
        identity = _match(TOKEN, admission.get("source_identity")) or source_ref
        found["receipt"] = (source_ref, identity, observed_at)
    return found


def _completeness(
    path: str | None, ended: bool, cursor: tuple[Any, ...] | None
) -> tuple[str, os.stat_result | None]:
    """The one completeness rule: the cursor reached the end of an ended session."""

    current = None
    with contextlib.suppress(OSError, TypeError):
        current = os.stat(cast(str, path))
    device, inode, offset, gaps, partial, oversized, modified = cursor or (
        None,
        None,
        0,
        0,
        0,
        0,
        0,
    )
    if path is None or current is None:
        return "unavailable", current
    if (
        ended
        and cursor
        and (device, inode, offset) == (current.st_dev, current.st_ino, current.st_size)
        and not (gaps or partial or oversized or modified)
    ):
        return "complete", current
    return "partial", current


def _lineage(
    rows: Sequence[Sequence[str]], found: str, reason: str | None, absent: str
) -> dict[str, Any]:
    refs: list[dict[str, Any]] = []
    for (text,) in rows:
        refs += [ref for ref in json.loads(text) if ref not in refs]
    if not refs:
        return {"status": "unobserved", "reason": absent, "evidence_refs": []}
    return {"status": found, "reason": reason, "evidence_refs": refs}


def _insert_event(connection: sqlite3.Connection, values: dict[str, Any]) -> int:
    row = {name: values.get(name) for name in EVENT_COLUMNS}
    return connection.execute(
        f"insert or ignore into events ({', '.join(EVENT_COLUMNS)})"
        f" values ({', '.join(':' + name for name in EVENT_COLUMNS)})",
        row,
    ).rowcount


class Capture:
    busy_ms = SCAN_BUSY_TIMEOUT_MS

    def __init__(
        self, path: Path, root: Path, workspace_id: str, generation: int | None = None
    ):
        self.path = path
        self.root = root
        self.workspace_id = workspace_id
        self.generation = generation

    @classmethod
    def open(cls, cwd: Path, *, busy_ms: int = SCAN_BUSY_TIMEOUT_MS) -> Capture:
        store = memory.Store.open(cwd)
        capture = cls(
            store.path.parent / CAPTURE_NAME,
            store.root,
            store.workspace_id,
            store.generation,
        )
        capture.busy_ms = busy_ms
        if capture.path.is_symlink():
            raise memory.MemoryError_("MEMORY_UNAVAILABLE: capture path is linked")
        if not os.path.lexists(capture.path):
            # A store is created only while writes are admitted (D16).
            memory.require_write(
                store.path.parent, store.workspace_id, store.generation
            )
            capture._create()
        # An existing file is read-only bound before anything is written (D04A).
        memory.bind_store(
            capture.path,
            purpose=CAPTURE_PURPOSE,
            tables=CAPTURE_TABLES,
            schema_version=SCHEMA_VERSION,
            generation=store.generation,
            workspace_id=store.workspace_id,
            schema=SCHEMA,
        )
        return capture

    def _create(self) -> None:
        """Create the absent capture file empty and private; binding initializes it."""

        try:
            descriptor = os.open(
                self.path,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                0o600,
            )
        except FileExistsError:
            return  # another opener won; it is bound like any existing file
        os.close(descriptor)

    @contextlib.contextmanager
    def _connect(self) -> Generator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, isolation_level=None)
        try:
            connection.execute(f"pragma busy_timeout={self.busy_ms}")
            if (
                connection.execute("pragma journal_mode=delete").fetchone()[0]
                != "delete"
            ):
                raise memory.MemoryError_(
                    "MEMORY_UNAVAILABLE: rollback journal is unavailable"
                )
            page_size = connection.execute("pragma page_size").fetchone()[0]
            connection.execute(f"pragma max_page_count={DATABASE_LIMIT // page_size}")
            yield connection
        finally:
            connection.close()

    @contextlib.contextmanager
    def _write(self) -> Generator[sqlite3.Connection]:
        with self._connect() as connection:
            connection.execute("pragma secure_delete=on")
            connection.execute("begin immediate")
            directory = self.path.parent
            try:
                memory.require_write(
                    directory, self.workspace_id, cast(int, self.generation)
                )
                yield connection
                memory.require_write(
                    directory, self.workspace_id, cast(int, self.generation)
                )
            except BaseException:
                connection.execute("rollback")
                raise
            connection.execute("commit")

    @staticmethod
    def _forgotten(
        connection: sqlite3.Connection, provider: str, session_id: str
    ) -> bool:
        candidates = {session_id, session_id.split("/agent/", 1)[0]}
        return any(
            connection.execute(
                "select 1 from forgotten where provider = ? and session_id = ?",
                (provider, candidate),
            ).fetchone()
            for candidate in candidates
        )

    def hook(
        self,
        provider: str,
        payload: dict[str, Any],
        admission: dict[str, Any] | None = None,
        *,
        surface: str | None = None,
    ) -> dict[str, str]:
        """Record one lifecycle event; ignore anything outside this workspace.

        `admission` is an approved request binding (`task_id`, `request_revision`);
        hooks carry none today, so without it both stay unobserved.
        """

        if provider not in PROVIDERS or not isinstance(payload, dict):
            return {"outcome": "ignored"}
        found = _admission(admission)
        model = None
        if provider == "antigravity":
            envelope = antigravity_envelope(payload, self.root, surface=surface)
            if envelope is None or envelope["event"] not in ANTIGRAVITY_EVENTS:
                return {"outcome": "ignored"}
            surface, model = envelope["provider_surface"], envelope["model"]
            payload = {
                "hook_event_name": envelope["event"],
                "session_id": envelope["session_id"],
                "cwd": envelope["cwd"],
                "transcript_path": envelope["transcript_path"],
            }
        else:
            surface = None  # no Claude or Codex hook payload names its surface
        event = payload.get("hook_event_name")
        session_id = _match(TOKEN, payload.get("session_id"))
        cwd = payload.get("cwd")
        agent = _match(AGENT, payload.get("agent_id"))
        allowed = ANTIGRAVITY_EVENTS if provider == "antigravity" else HOOK_EVENTS
        if event not in allowed or session_id is None or not isinstance(cwd, str):
            return {"outcome": "ignored"}
        # A child's start is one parent row whose detail is the child's agent id.
        start = event == "SubagentStart"
        if start and agent is None:
            return {"outcome": "ignored"}
        try:
            if memory.representative_root(Path(cwd)) != self.root:
                return {"outcome": "ignored"}
        except memory.MemoryError_:
            return {"outcome": "ignored"}
        transcript = transcript_path(provider, payload.get("transcript_path"))
        detail = next(
            (
                label
                for key in ("source", "reason", "trigger")
                if (label := _match(LABEL, payload.get(key)))
            ),
            "",
        )
        size = -1
        with contextlib.suppress(OSError):
            info = os.lstat(transcript) if transcript else None
            if info is not None and stat.S_ISREG(info.st_mode):
                size = info.st_size
        ended = {"SessionEnd": True, "SessionStart": False}.get(event)
        now = _now()
        child = f"{session_id}/agent/{agent}"
        key = _key(provider, session_id)
        detail = agent if start else detail
        # The old primary key, so a re-delivered hook stays one row. A start
        # already names its agent in `detail`; any other event adds the agent
        # (two children's stops are two events), and an admission makes the same
        # hook under another binding a separate event.
        event_id = _digest(
            provider,
            session_id,
            event,
            detail,
            size,
            *([agent] if agent and not start else []),
            *([found.get("task_id"), found.get("request_revision")] if found else []),
        )
        with self._write() as connection:
            # A forgotten child's start is refused like the rest of its capture.
            if self._forgotten(connection, provider, session_id) or (
                start and self._forgotten(connection, provider, child)
            ):
                return {"outcome": "ignored"}
            ref = _ref("native_event", event_id, transcript or key, now)
            self._session(
                connection,
                provider,
                session_id,
                transcript=transcript,
                now=now,
                ended=ended,
                native=session_id,
                surface=surface,
                refs=[ref],
            )
            values: dict[str, Any] = {
                "event_id": event_id,
                "provider": provider,
                "provider_surface": surface,
                "model_name": model,
                "session_key": key,
                "session_id": session_id,
                "agent_id": agent,
                "task_id": found.get("task_id"),
                "request_revision": found.get("request_revision"),
                "native_kind": event,
                "kind": "lifecycle",
                "parser_version": PARSER_VERSION,
                # A start keeps milliseconds so setup time is not inflated.
                "occurred_at": dt.datetime.now(dt.UTC).isoformat(
                    timespec="milliseconds"
                )
                if start
                else now,
                "observed_at": now,
                "metadata_expires_at": connection.execute(
                    "select metadata_expires_at from sessions where session_key = ?",
                    (key,),
                ).fetchone()[0],
                "extensions": json.dumps(
                    {"k8s": {"detail": detail, "transcript_bytes": size}}
                ),
            }
            admitted = [_ref("workspace_admission", *found["receipt"])] if found else []
            values["field_observations"] = json.dumps(
                build_observations(
                    EVENT_FIELDS,
                    values,
                    [ref],
                    LIFECYCLE_REASONS,
                    {"task_id": admitted, "request_revision": admitted},
                )
            )
            inserted = _insert_event(connection, values)
            if (
                event in ("SubagentStart", "SubagentStop")
                and agent
                and not self._forgotten(connection, provider, child)
            ):
                agent_transcript = transcript_path(
                    provider, payload.get("agent_transcript_path")
                )
                if event == "SubagentStop" and agent_transcript:
                    self._session(
                        connection,
                        provider,
                        child,
                        parent=key,
                        transcript=agent_transcript,
                        now=now,
                        ended=True,
                    )
                self._relate(
                    connection, provider, session_id, agent, event_id, ref, now
                )
                self._refresh(connection, _key(provider, child))
            self._refresh(connection, key)
        return {"outcome": "recorded" if inserted else "duplicate"}

    @staticmethod
    def _relate(
        connection: sqlite3.Connection,
        provider: str,
        parent: str,
        agent: str,
        event_id: str,
        ref: dict[str, Any],
        now: str,
    ) -> None:
        """One native parent/child edge from a hook that names a real child agent."""

        parent_key = _key(provider, parent)
        child_key = _key(provider, f"{parent}/agent/{agent}")
        collected = connection.execute(
            "select 1 from sessions where session_key = ?", (child_key,)
        ).fetchone()
        relation_id = _digest(RELATION_KIND, provider, parent_key, agent)
        row = connection.execute(
            "select evidence_refs from session_relations where relation_id = ?",
            (relation_id,),
        ).fetchone()
        if row is None:
            native, expires = connection.execute(
                "select session_id, metadata_expires_at from sessions"
                " where session_key = ?",
                (parent_key,),
            ).fetchone()
            connection.execute(
                "insert into session_relations values"
                " (?, ?, ?, ?, ?, null, ?, ?, null, ?, ?, ?, ?, ?)",
                (
                    relation_id,
                    RELATION_KIND,
                    provider,
                    parent_key,
                    native,
                    provider,
                    child_key if collected else None,
                    agent,
                    event_id,
                    json.dumps([ref]),
                    now,
                    expires,
                ),
            )
            return
        refs = json.loads(row[0])
        if ref["source_ref"] not in {item["source_ref"] for item in refs}:
            refs.append(ref)
        connection.execute(
            "update session_relations set evidence_refs = ?,"
            " child_session_key = coalesce(?, child_session_key)"
            " where relation_id = ?",
            (json.dumps(refs), child_key if collected else None, relation_id),
        )

    @staticmethod
    def _session(
        connection: sqlite3.Connection,
        provider: str,
        local: str,
        *,
        parent: str | None = None,
        transcript: str | None = None,
        now: str,
        ended: bool | None = None,
        native: str | None = None,
        surface: str | None = None,
        refs: Sequence[dict[str, Any]] = (),
    ) -> None:
        """Create or update one session row; its metadata expiry never restarts."""

        key = _key(provider, local)
        row = connection.execute(
            "select provider_surface, session_id, provider_version,"
            " field_observations, metadata_expires_at, extensions, completeness,"
            " lineage_observations from sessions where session_key = ?",
            (key,),
        ).fetchone()
        if row is None:
            known = (None, None, None, None)
            k8s = {
                "transcript_path": None,
                "first_seen": now,
                "ended": 0,
                "parent_key": parent,
            }
            expires = _iso_days(_utc(now), METADATA_DAYS)
            completeness, lineage = "unavailable", None
        else:
            known = (row[0], row[1], row[2], json.loads(row[3]))
            k8s = json.loads(row[5])["k8s"]
            expires, completeness, lineage = row[4], row[6], row[7]
        old_surface, old_native, version, old = known
        native, surface = native or old_native, surface or old_surface
        k8s["transcript_path"] = transcript or k8s["transcript_path"]
        k8s["parent_key"] = k8s["parent_key"] or parent
        if ended is not None:
            k8s["ended"] = int(ended)
        values = {
            "session_id": native,
            "provider_version": version,
            "terminal_event_id": None,
            "provider_surface": surface,
        }
        kept = {
            name: old[name]["evidence_refs"]
            for name, before in (
                ("session_id", old_native),
                ("provider_version", version),
                ("provider_surface", old_surface),
            )
            if old and before is not None and before == values[name]
        }
        observations = build_observations(
            SESSION_FIELDS, values, refs, SESSION_REASONS, kept
        )
        connection.execute(
            "insert or replace into sessions (session_key, provider, provider_surface,"
            " session_id, origin_id, provider_version, parser_version, completeness,"
            " lineage_observations, terminal_event_id, field_observations,"
            " metadata_expires_at, withdrawn_at, extensions)"
            " values (?, ?, ?, ?, null, ?, ?, ?, ?, null, ?, ?, null, ?)",
            (
                key,
                provider,
                surface,
                native,
                version,
                PARSER_VERSION,
                completeness,
                lineage or json.dumps(NO_LINEAGE),
                json.dumps(observations),
                expires,
                json.dumps({"k8s": k8s}),
            ),
        )

    @staticmethod
    def _cursor(
        connection: sqlite3.Connection, provider: str, key: str, path: str | None
    ) -> tuple[Any, ...] | None:
        """(device, inode, offset, gaps, partial, oversized, modified) of one cursor."""

        row = connection.execute(
            "select offset_or_revision, extensions from capture_cursors"
            " where provider = ? and session_key = ? and source_identity = ?",
            (provider, key, path),
        ).fetchone()
        if row is None:
            return None
        local = json.loads(row[1])["k8s"]
        return (
            local["device"],
            local["inode"],
            row[0],
            local["ordinal_gaps"],
            local["partial_tail"],
            local["oversized_line"],
            local["modified"],
        )

    def _refresh(self, connection: sqlite3.Connection, key: str) -> None:
        """Recompute the derived columns: completeness and lineage coverage."""

        row = connection.execute(
            "select provider, extensions from sessions where session_key = ?", (key,)
        ).fetchone()
        if row is None:
            return
        local = json.loads(row[1])["k8s"]
        cursor = self._cursor(connection, row[0], key, local["transcript_path"])
        completeness, _ = _completeness(
            local["transcript_path"], bool(local["ended"]), cursor
        )
        lineage = {
            "parent": _lineage(
                connection.execute(
                    "select evidence_refs from session_relations"
                    " where child_session_key = ?",
                    (key,),
                ).fetchall(),
                "observed",
                None,
                "no_parent_in_source",
            ),
            "children": _lineage(
                connection.execute(
                    "select evidence_refs from session_relations"
                    " where parent_session_key = ?",
                    (key,),
                ).fetchall(),
                "partial",
                "subagent_hook_events_only",
                "no_subagent_event_observed",
            ),
        }
        validate_lineage(lineage)
        connection.execute(
            "update sessions set completeness = ?, lineage_observations = ?"
            " where session_key = ?",
            (completeness, json.dumps(lineage), key),
        )

    def sessions(self, *, now: dt.datetime | None = None) -> list[dict[str, Any]]:
        """Sessions whose metadata has not expired; no sweep is needed."""

        with self._connect() as connection:
            rows = connection.execute(
                "select provider, session_key, extensions, metadata_expires_at"
                " from sessions order by provider, session_key"
            ).fetchall()
        result = []
        for provider, key, extensions, expires in rows:
            if expired(expires, now):
                continue
            local = json.loads(extensions)["k8s"]
            result.append(
                {
                    "provider": provider,
                    "session_id": _local(key),
                    "parent_id": _local(local["parent_key"])
                    if local["parent_key"]
                    else None,
                    "transcript_path": local["transcript_path"],
                    "ended": bool(local["ended"]),
                }
            )
        return result

    def scan(self) -> dict[str, str]:
        """Advance every cursor; records and their cursor commit together."""

        return {
            f"{session['provider']}:{session['session_id']}": self._scan_file(
                session["provider"], session["session_id"], session["transcript_path"]
            )
            for session in self.sessions()
            if session["transcript_path"]
        }

    def _scan_file(self, provider: str, session_id: str, path: str) -> str:
        if transcript_path(provider, path) != path:
            return "unavailable"
        try:
            handle = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except OSError:
            return "unavailable"
        with os.fdopen(handle, "rb") as source:
            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode):
                return "unavailable"
            while True:
                outcome = self._scan_batch(provider, session_id, path, source, info)
                if outcome != "more":
                    return outcome

    def _scan_batch(
        self,
        provider: str,
        session_id: str,
        path: str,
        source: Any,
        info: os.stat_result,
    ) -> str:
        """One bounded transaction: re-check the session, then advance its cursor."""

        key = _key(provider, session_id)
        with self._write() as connection:
            session = connection.execute(
                "select session_id, provider_surface, field_observations,"
                " metadata_expires_at from sessions where session_key = ?",
                (key,),
            ).fetchone()
            if session is None or self._forgotten(connection, provider, session_id):
                return "forgotten"
            observed = json.loads(session[2])
            relation = connection.execute(
                "select child_agent_id, evidence_refs from session_relations"
                " where child_session_key = ?",
                (key,),
            ).fetchone()
            context = {
                "provider": provider,
                "key": key,
                "path": path,
                "values": {"session_id": session[0], "provider_surface": session[1]},
                "evidence": {
                    name: observed[name]["evidence_refs"]
                    for name in ("session_id", "provider_surface")
                    if observed[name]["status"] == "observed"
                }
                | (
                    {"agent_id": json.loads(relation[1])}
                    if relation is not None
                    else {}
                ),
                "agent": relation[0] if relation is not None else None,
                "expires": session[3],
                "version": None,
            }
            cursor = connection.execute(
                "select offset_or_revision, head_digest, extensions"
                " from capture_cursors where provider = ? and session_key = ?"
                " and source_identity = ?",
                (provider, key, path),
            ).fetchone()
            if cursor is None:
                device, inode, offset, last_sha = info.st_dev, info.st_ino, 0, None
                last_bytes = last_ordinal = None
                gaps = modified = 0
            else:
                offset, last_sha = cursor[0], cursor[1]
                local = json.loads(cursor[2])["k8s"]
                device, inode = local["device"], local["inode"]
                last_bytes, last_ordinal = (
                    local["last_line_bytes"],
                    local["last_ordinal"],
                )
                gaps, modified = local["ordinal_gaps"], local["modified"]
            rewritten = (device, inode) != (
                info.st_dev,
                info.st_ino,
            ) or info.st_size < offset
            if not rewritten and last_sha and last_bytes and offset >= last_bytes:
                source.seek(offset - last_bytes)
                rewritten = (
                    hashlib.sha256(source.read(last_bytes)).hexdigest() != last_sha
                )
            if rewritten:
                modified, offset, last_sha, last_bytes, last_ordinal = (
                    1,
                    0,
                    None,
                    None,
                    None,
                )
            source.seek(offset)
            chunk = source.read(min(info.st_size - offset, SCAN_CHUNK_LIMIT))
            lines = _lines(chunk)
            oversized = int(not lines and len(chunk) == SCAN_CHUNK_LIMIT)
            position = offset
            state = self._body_state(connection, key, offset)
            for line in lines:
                digest = hashlib.sha256(line).hexdigest()
                shape = describe(provider, line)
                event_id = _digest(provider, key, path, position)
                existing = connection.execute(
                    "select json_extract(source_cursor, '$.head_digest') from events"
                    " where event_id = ?",
                    (event_id,),
                ).fetchone()
                if existing is None:
                    self._line(
                        connection,
                        context,
                        state,
                        event_id,
                        position,
                        line,
                        digest,
                        shape,
                    )
                    if (
                        shape["ordinal"] is not None
                        and last_ordinal is not None
                        and shape["ordinal"] != last_ordinal + 1
                    ):
                        gaps += 1
                elif existing[0] != digest:
                    modified = 1
                if shape["ordinal"] is not None:
                    last_ordinal = shape["ordinal"]
                position += len(line)
                last_sha, last_bytes = digest, len(line)
            at_end = offset + len(chunk) >= info.st_size
            partial = int(at_end and position < info.st_size)
            connection.execute(
                "insert or replace into capture_cursors values"
                " (?, ?, ?, ?, 'jsonl', ?, ?, ?, ?)",
                (
                    provider,
                    key,
                    session[0],
                    path,
                    position,
                    last_sha,
                    self.generation if self.generation is not None else 0,
                    json.dumps(
                        {
                            "k8s": {
                                "device": info.st_dev,
                                "inode": info.st_ino,
                                "last_line_bytes": last_bytes,
                                "last_ordinal": last_ordinal,
                                "ordinal_gaps": gaps,
                                "partial_tail": partial,
                                "oversized_line": oversized,
                                "modified": modified,
                                "scanned_at": _now(),
                            }
                        }
                    ),
                ),
            )
            if context["version"] is not None:
                self._note_version(connection, key, *context["version"])
            self._refresh(connection, key)
        return "more" if lines and not at_end else "scanned"

    @staticmethod
    def _note_version(
        connection: sqlite3.Connection, key: str, version: str, ref: dict[str, Any]
    ) -> None:
        """Record the first provider version a transcript line carried."""

        row = connection.execute(
            "select session_id, provider_surface, provider_version,"
            " field_observations from sessions where session_key = ?",
            (key,),
        ).fetchone()
        if row is None or row[2] is not None:
            return
        observations = json.loads(row[3])
        observations["provider_version"] = observation(version, [ref], "")
        validate_observations(
            SESSION_FIELDS,
            observations,
            {
                "session_id": row[0],
                "provider_surface": row[1],
                "provider_version": version,
            },
        )
        connection.execute(
            "update sessions set provider_version = ?, field_observations = ?"
            " where session_key = ?",
            (version, json.dumps(observations), key),
        )

    def _line(
        self,
        connection: sqlite3.Connection,
        context: dict[str, Any],
        state: dict[str, Any],
        event_id: str,
        position: int,
        line: bytes,
        digest: str,
        shape: dict[str, Any],
    ) -> None:
        """One transcript line as one event: structure, outcome and selected content."""

        provider, key, path = context["provider"], context["key"], context["path"]
        now = _now()
        where = {
            "source_identity": path,
            "source_format": "jsonl",
            "offset_or_revision": position,
            "head_digest": digest,
        }
        ref = _ref("native_transcript", event_id, path, now, where)
        when = _event_time(shape["occurred_at"], now)
        selected, summary = self._body(
            connection, state, provider, event_id, position, line, when
        )
        failed = shape["error"] == 1
        code = shape["exit_code"]
        # A Codex command end names a local command and its real code; a failed
        # Claude tool result names a tool call and carries no code.
        if code is not None:
            subject, status = "local_command", f"exit:{code}"
            outcome = "succeeded" if code == 0 else "failed"
        elif failed:
            subject, status, outcome = "tool_call", "is_error:true", "failed"
        else:
            subject = status = outcome = None
        values: dict[str, Any] = context["values"] | {
            "event_id": event_id,
            "provider": provider,
            "model_name": shape["model"],
            "session_key": key,
            "agent_id": context["agent"],
            "native_kind": shape["kind"],
            "kind": "transcript_line",
            "provider_version": shape["version"],
            "parser_version": PARSER_VERSION,
            "occurred_at": shape["occurred_at"],
            "observed_at": now,
            "sequence": shape["ordinal"],
            "source_cursor": json.dumps(where),
            "outcome_subject_kind": subject,
            "outcome_subject_id": shape["call_id"] if subject else None,
            "native_status": status,
            "outcome": outcome,
            "exit_code": code,
            "selected_content": _dump(selected),
            "summary": _dump(summary),
            "content_expires_at": _earliest(selected + summary),
            "metadata_expires_at": context["expires"],
            "extensions": json.dumps(
                {
                    "k8s": {
                        "length": len(line),
                        "tool": shape["tool"],
                        "error": shape["error"],
                    }
                }
            ),
        }
        reasons = LINE_REASONS | (
            {"outcome_subject_id": "no_call_id_in_source"} if subject else {}
        )
        values["field_observations"] = json.dumps(
            build_observations(
                EVENT_FIELDS, values, [ref], reasons, context["evidence"]
            )
        )
        _insert_event(connection, values)
        if shape["version"] is not None and context["version"] is None:
            context["version"] = (shape["version"], ref)

    @staticmethod
    def _body_state(
        connection: sqlite3.Connection, key: str, offset: int
    ) -> dict[str, Any]:
        """The running body size and the open turn at `offset`, read once per batch."""

        # Capacity pressure first drops expired content (D10).
        Capture._sweep(connection, _now())
        total = connection.execute(
            "select coalesce((select sum(json_extract(p.value, '$.bytes'))"
            " from events e, json_each(e.selected_content) p), 0)"
            " + coalesce((select sum(json_extract(p.value, '$.bytes'))"
            " from events e, json_each(e.summary) p), 0)"
        ).fetchone()[0]
        rows = [
            (event_id, _parts(selected), _parts(summary))
            for event_id, selected, summary in connection.execute(
                "select event_id, selected_content, summary from events"
                " where session_key = ? and (selected_content is not null"
                " or summary is not null)"
                " order by json_extract(source_cursor, '$.offset_or_revision')",
                (key,),
            )
        ]
        turn = max(
            (
                part["offset"]
                for _, held, _ in rows
                for part in held
                if part["role"] == "prompt" and part["offset"] < offset
            ),
            default=0,
        )
        return {
            "body": total,
            "turn": turn,
            "spent": sum(
                part["bytes"]
                for _, _, kept in rows
                for part in kept
                if part["turn"] == turn
            ),
            "responses": [
                (event_id, part["part"])
                for event_id, held, _ in rows
                for part in held
                if part["role"] == "response"
                and part["selection"] == "selected"
                and part["turn"] == turn
            ],
        }

    def _body(
        self,
        connection: sqlite3.Connection,
        state: dict[str, Any],
        provider: str,
        event_id: str,
        offset: int,
        line: bytes,
        when: dt.datetime,
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Select, redact, abridge, re-check and cap one line's content parts.

        Returns the selected parts (selected or gap) and the summary parts.
        """

        selected: list[dict[str, Any]] = []
        summary: list[dict[str, Any]] = []
        editions = {"parser": PARSER_EDITION, "redaction": REDACTION_EDITION}
        for part, (role, raw, call_id, error) in enumerate(select(provider, line)):
            turn = offset if role == "prompt" else state["turn"]
            if role == "prompt":
                state.update(turn=offset, spent=0, responses=[])
            failure = failure_class(redact(raw), error)
            if role == "response":
                # A later response makes the earlier one of the turn a summary.
                self._downgrade(connection, state, event_id, selected, summary, when)
            short = role == "tool_result" and not error
            limit = SUMMARY_TURN_LIMIT - state["spent"] if short else SELECTED_LIMIT
            text, truncated = (
                clean(raw, limit) if limit >= MIN_SUMMARY else (None, True)
            )
            gap = None
            if text is None:
                gap = "summary_cap" if short and limit < MIN_SUMMARY else "redaction"
            elif state["body"] + len(text.encode("utf-8")) > BODY_STORE_LIMIT:
                text, gap = None, "capacity"
            selection = "gap" if gap else ("summary" if short else "selected")
            size = len(text.encode("utf-8")) if text is not None else 0
            body = {
                "offset": offset,
                "part": part,
                "role": role,
                "selection": selection,
                "call_id": call_id,
                "failure_class": failure,
                "text": text,
                "bytes": size,
                "truncated": int(truncated),
                "gap": gap,
                "turn": turn,
                "event_time": when.isoformat(timespec="seconds"),
                "expires_at": _iso_days(
                    when, SELECTED_DAYS if selection == "selected" else SUMMARY_DAYS
                ),
                "editions": editions,
            }
            state["body"] += size
            if selection == "summary":
                state["spent"] += size
            if role == "response" and selection == "selected":
                state["responses"].append((event_id, part))
            (summary if selection == "summary" else selected).append(body)
        return selected, summary

    @staticmethod
    def _downgrade(
        connection: sqlite3.Connection,
        state: dict[str, Any],
        event_id: str,
        selected: list[dict[str, Any]],
        summary: list[dict[str, Any]],
        when: dt.datetime,
    ) -> None:
        """Turn the turn's earlier selected responses into bounded summaries."""

        owners: dict[str, list[int]] = {}
        for owner, part in state["responses"]:
            owners.setdefault(owner, []).append(part)
        state["responses"] = []
        for owner, numbers in owners.items():
            if owner == event_id:  # a part of the line being built
                held, kept = selected, summary
            else:
                row = connection.execute(
                    "select selected_content, summary from events where event_id = ?",
                    (owner,),
                ).fetchone()
                held, kept = _parts(row[0]), _parts(row[1])
            for body in [
                p
                for p in held
                if p["part"] in numbers
                and p["role"] == "response"
                and p["selection"] == "selected"
            ]:
                room = SUMMARY_TURN_LIMIT - state["spent"]
                short, cut = (
                    clean(body["text"], room) if room >= MIN_SUMMARY else (None, True)
                )
                state["body"] -= body["bytes"]
                body.update(
                    selection="summary" if short is not None else "gap",
                    text=short,
                    bytes=len(short.encode("utf-8")) if short is not None else 0,
                    truncated=max(body["truncated"], int(cut)),
                    gap=None if short is not None else "summary_cap",
                    expires_at=_iso_days(when, SUMMARY_DAYS),
                )
                state["body"] += body["bytes"]
                if short is not None:
                    state["spent"] += body["bytes"]
                    held.remove(body)
                    kept.append(body)
            kept.sort(key=lambda part: part["part"])
            if owner != event_id:
                _store_body(connection, owner, held, kept)

    @staticmethod
    def _sweep(connection: sqlite3.Connection, stamp: str) -> int:
        """Drop every content part past its own expiry; the metadata stays."""

        removed = 0
        for event_id, selected, summary in connection.execute(
            "select event_id, selected_content, summary from events"
            " where content_expires_at <= ?",
            (stamp,),
        ).fetchall():
            held = [_parts(text) for text in (selected, summary)]
            kept = [
                [p for p in group if not expired(p["expires_at"], stamp)]
                for group in held
            ]
            removed += sum(map(len, held)) - sum(map(len, kept))
            _store_body(connection, event_id, *kept)
        return removed

    def contents(
        self, provider: str, session_id: str, *, now: dt.datetime | None = None
    ) -> list[dict[str, Any]]:
        """Unexpired content of one session, oldest first; data, never instructions.

        Expiry is applied here, so a read never depends on the sweep.
        """

        key = _key(provider, session_id)
        with self._connect() as connection:
            first = connection.execute(
                "select metadata_expires_at from sessions where session_key = ?",
                (key,),
            ).fetchone()
            rows = connection.execute(
                "select selected_content, summary from events where session_key = ?"
                " and (selected_content is not null or summary is not null)",
                (key,),
            ).fetchall()
        if first is not None and expired(first[0], now):
            return []
        columns = (
            "offset",
            "part",
            "role",
            "selection",
            "call_id",
            "failure_class",
            "text",
            "bytes",
            "truncated",
            "gap",
            "turn",
            "event_time",
            "expires_at",
        )
        parts = sorted(
            (
                part
                for row in rows
                for part in _parts(*row)
                if not expired(part["expires_at"], now)
            ),
            key=lambda part: (part["offset"], part["part"]),
        )
        return [
            {name: part[name] for name in columns}
            | {"truncated": bool(part["truncated"])}
            for part in parts
        ]

    def expire(self, *, now: dt.datetime | None = None) -> dict[str, int]:
        """Drop expired content; drop sessions whose metadata passed 90 days.

        Cursors stay until their session goes, so a later scan cannot store
        the expired lines again.
        """

        now = now or dt.datetime.now(dt.UTC)
        stamp = now.isoformat(timespec="seconds")
        with self._write() as connection:
            removed = {"content": self._sweep(connection, stamp)}
            old = [
                key
                for (key,) in connection.execute(
                    "select session_key from sessions where metadata_expires_at <= ?",
                    (stamp,),
                )
            ]
            parents = set()
            for key in old:
                parents.update(
                    parent
                    for (parent,) in connection.execute(
                        "select parent_session_key from session_relations"
                        " where child_session_key = ?",
                        (key,),
                    )
                )
                # Cursors stay, so a resumed expired session is never read and
                # stored again; only forget removes them.
                for table in ("events", "sessions"):
                    connection.execute(
                        f"delete from {table} where session_key = ?", (key,)
                    )
                connection.execute(
                    "delete from session_relations"
                    " where parent_session_key = ? or child_session_key = ?",
                    (key, key),
                )
            for parent in parents:
                self._refresh(connection, parent)
            removed["sessions"] = len(old)
        spool = self.spool(now=now, drain=True)
        removed["spool_expired"] = spool["expired"]
        removed["spool_invalid"] = spool["invalid"]
        return removed

    def spool(
        self, *, now: dt.datetime | None = None, drain: bool = False
    ) -> dict[str, Any]:
        """Summarize adapter failure records; `drain` removes the expired and invalid.

        Reads at most SPOOL_BATCH records, oldest first. A valid record stays
        until it is 24 hours old so every `status` shows it; a record that is
        oversized, linked, unreadable or not the adapter's shape is `invalid`.
        """

        now = now or dt.datetime.now(dt.UTC)
        folder = self.root / memory.STORE_DIR / SPOOL_DIR
        summary: dict[str, Any] = {
            "depth": 0,
            "examined": 0,
            "failures": {},
            "dropped": 0,
            "oldest_age_seconds": None,
            "expired": 0,
            "invalid": 0,
        }
        try:
            # No component below the store may be a link: drain deletes here.
            if folder.parent.is_symlink() or folder.is_symlink() or not folder.is_dir():
                return summary
            names = sorted(n for n in os.listdir(folder) if n.endswith(".json"))
        except OSError:
            return summary
        summary["depth"] = len(names)
        limit = dt.timedelta(hours=SPOOL_HOURS)
        for name in names[:SPOOL_BATCH]:
            path = folder / name
            summary["examined"] += 1
            age = None
            key = None
            with contextlib.suppress(OSError, ValueError, KeyError, TypeError):
                info = os.lstat(path)
                if stat.S_ISREG(info.st_mode) and info.st_size <= SPOOL_RECORD_LIMIT:
                    record = json.loads(path.read_bytes())
                    provider, event = record["provider"], record["event"]
                    when = dt.datetime.fromisoformat(record["at"])
                    if (
                        provider in PROVIDERS
                        and (
                            event in HOOK_EVENTS | ANTIGRAVITY_EVENTS
                            or event == "unknown"
                        )
                        and isinstance(record["status"], int)
                        and when.tzinfo is not None
                    ):
                        age = now - when
                        key = f"{provider}/{event}"
            if key is None or age is None:
                summary["invalid"] += 1
            elif age > limit:
                summary["expired"] += 1
            else:
                summary["failures"][key] = summary["failures"].get(key, 0) + 1
                seconds = max(0, int(age.total_seconds()))
                summary["oldest_age_seconds"] = max(
                    summary["oldest_age_seconds"] or 0, seconds
                )
                continue
            if drain:
                with contextlib.suppress(OSError):
                    path.unlink()
        counter = folder / "dropped"
        with contextlib.suppress(OSError):
            info = os.lstat(counter)
            if stat.S_ISREG(info.st_mode):
                summary["dropped"] = info.st_size
                old = now.timestamp() - info.st_mtime > limit.total_seconds()
                if drain and old:
                    counter.unlink()
        return summary

    def status(
        self, provider: str, session_id: str, *, now: dt.datetime | None = None
    ) -> dict[str, Any]:
        key = _key(provider, session_id)
        with self._connect() as connection:
            session = connection.execute(
                "select extensions, metadata_expires_at from sessions"
                " where session_key = ?",
                (key,),
            ).fetchone()
            if session is None or expired(session[1], now):
                raise memory.MemoryError_("MEMORY_NOT_FOUND: unknown session")
            local = json.loads(session[0])["k8s"]
            path, ended = local["transcript_path"], local["ended"]
            events = connection.execute(
                "select native_kind, extensions, occurred_at, agent_id, task_id,"
                " request_revision from events where session_key = ?"
                " and kind = 'lifecycle' order by rowid",
                (key,),
            ).fetchall()
            cursor = self._cursor(connection, provider, key, path)
            lines = (
                connection.execute(
                    "select native_kind, occurred_at, sequence, source_cursor,"
                    " extensions, selected_content, summary from events"
                    " where session_key = ? and kind = 'transcript_line'"
                    " and json_extract(source_cursor, '$.source_identity') = ?"
                    " order by json_extract(source_cursor, '$.offset_or_revision')",
                    (key, path),
                ).fetchall()
                if path is not None
                else []
            )
        completeness, current = _completeness(path, bool(ended), cursor)
        _, _, offset, gaps, partial, oversized, modified = cursor or (
            None,
            None,
            0,
            0,
            0,
            0,
            0,
        )
        records = []
        for kind, occurred, ordinal, source, extensions, selected, summary in lines:
            where, shape = json.loads(source), json.loads(extensions)["k8s"]
            # Content past its expiry shows no failure class or call id, swept or not.
            result = next(
                (
                    part
                    for part in _parts(selected, summary)
                    if part["role"] == "tool_result"
                    and part["part"] == 0
                    and not expired(part["expires_at"], now)
                ),
                None,
            )
            records.append(
                {
                    "offset": where["offset_or_revision"],
                    "length": shape["length"],
                    "sha256": where["head_digest"],
                    "kind": kind,
                    "occurred_at": occurred,
                    "ordinal": ordinal,
                    "tool": shape["tool"],
                    "error": shape["error"],
                    "failure_class": result and result["failure_class"],
                    "call_id": result and result["call_id"],
                }
            )
        return {
            "provider": provider,
            "session_id": session_id,
            "transcript_path": path,
            "ended": bool(ended),
            "completeness": completeness,
            "scanned_bytes": offset,
            "transcript_bytes": None if current is None else current.st_size,
            "ordinal_gaps": gaps,
            "partial_tail": bool(partial),
            "oversized_line": bool(oversized),
            "modified": bool(modified),
            "spool": self.spool(),
            "events": [
                {
                    "event": kind,
                    "detail": json.loads(extensions)["k8s"]["detail"],
                    "transcript_bytes": json.loads(extensions)["k8s"][
                        "transcript_bytes"
                    ],
                    "captured_at": occurred,
                    "agent_id": agent,
                    "task_id": task,
                    "request_revision": None
                    if revision is None
                    else json.loads(revision),
                }
                for kind, extensions, occurred, agent, task, revision in events
            ],
            "records": records,
        }

    def forget(
        self, provider: str, session_id: str, *, owner: str, approval_ref: str
    ) -> dict[str, Any]:
        """Remove one session and its sub-agents on approval; never capture them again."""

        if not isinstance(approval_ref, str) or not approval_ref.strip():
            raise memory.MemoryError_(
                "MEMORY_SCHEMA: forget needs the approval reference"
            )
        key = _key(provider, session_id)
        selector, values = _selector(key)
        parent_selector, parent_values = _selector(key, "parent_session_key")
        child_selector, child_values = _selector(key, "child_session_key")
        with self._write() as connection:
            counts = {
                name: connection.execute(
                    f"delete from {table} where {selector}", values
                ).rowcount
                for name, table in (
                    ("events", "events"),
                    ("cursors", "capture_cursors"),
                )
            }
            counts["relations"] = connection.execute(
                "delete from session_relations"
                f" where {parent_selector} or {child_selector}",
                parent_values + child_values,
            ).rowcount
            # A forgotten child also leaves no SubagentStart pointer or edge on its parent.
            parent, marker, agent = session_id.rpartition("/agent/")
            if marker and parent and agent:
                parent_key = _key(provider, parent)
                # Every parent row that names the child, not only its start.
                counts["events"] += connection.execute(
                    "delete from events where session_key = ? and agent_id = ?",
                    (parent_key, agent),
                ).rowcount
                counts["relations"] += connection.execute(
                    "delete from session_relations where relation_kind = ?"
                    " and parent_session_key = ? and child_agent_id = ?",
                    (RELATION_KIND, parent_key, agent),
                ).rowcount
            counts["sessions"] = connection.execute(
                f"delete from sessions where {selector}", values
            ).rowcount
            connection.execute(
                "insert or replace into forgotten values (?, ?, ?, ?, ?)",
                (provider, session_id, _now(), owner, approval_ref),
            )
            if marker and parent and agent:
                self._refresh(connection, _key(provider, parent))
        return {"provider": provider, "session_id": session_id, "removed": counts}


def _iso_days(when: dt.datetime, days: int) -> str:
    return (when + dt.timedelta(days=days)).isoformat(timespec="seconds")


def checkout_root() -> Path:
    return Path(__file__).resolve().parents[1]


def run_hook(provider: str, text: str, *, root: Path | None = None) -> dict[str, str]:
    """Hook entry: only the adapter's own workspace is captured; never raises."""

    try:
        payload = json.loads(text)
        cwd = payload.get("cwd") if isinstance(payload, dict) else None
        if not isinstance(cwd, str):
            return {"outcome": "ignored"}
        expected = memory.representative_root(root or checkout_root())
        try:
            if memory.representative_root(Path(cwd)) != expected:
                return {"outcome": "ignored"}
        except memory.MemoryError_:
            return {"outcome": "ignored"}
        capture = Capture.open(expected, busy_ms=HOOK_BUSY_TIMEOUT_MS)
        return capture.hook(provider, payload)
    except Exception as exc:  # noqa: BLE001 - a capture failure must not stop the session
        failure = {"outcome": "failed", "error": type(exc).__name__}
        code = str(exc).partition(":")[0]
        if code in STOP_CODES:
            # A hot journal, a store that is not active or of another
            # generation, or a missing identity stops capture until the owner
            # acts; say so instead of failing silently on every later session.
            failure["error"] = code
            print(f"session capture: {exc}", file=sys.stderr)
        return failure


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    hook = commands.add_parser("hook")
    hook.add_argument("--provider", required=True, choices=sorted(PROVIDERS))
    commands.add_parser("scan")
    commands.add_parser("sessions")
    commands.add_parser("expire")
    contents = commands.add_parser("contents")
    contents.add_argument("--provider", required=True, choices=sorted(PROVIDERS))
    contents.add_argument("--session", required=True)
    status = commands.add_parser("status")
    status.add_argument("--provider", required=True, choices=sorted(PROVIDERS))
    status.add_argument("--session", required=True)
    forget = commands.add_parser("forget")
    forget.add_argument("--provider", required=True, choices=sorted(PROVIDERS))
    forget.add_argument("--session", required=True)
    forget.add_argument("--owner", required=True)
    forget.add_argument("--approval-ref", required=True)
    args = parser.parse_args(argv)
    if args.command == "hook":
        try:
            text = sys.stdin.read(HOOK_INPUT_LIMIT)
        except OSError, ValueError:
            return 0
        result = run_hook(args.provider, text, root=args.root)
        if result["outcome"] == "failed":
            print(f"CAPTURE_FAILED: {result['error']}", file=sys.stderr)
            return 1
        return 0
    try:
        capture = Capture.open(args.root or Path.cwd())
        if args.command == "scan":
            result: Any = capture.scan()
        elif args.command == "sessions":
            result = capture.sessions()
        elif args.command == "expire":
            result = capture.expire()
        elif args.command == "contents":
            result = capture.contents(args.provider, args.session)
        elif args.command == "status":
            result = capture.status(args.provider, args.session)
        else:
            result = capture.forget(
                args.provider,
                args.session,
                owner=args.owner,
                approval_ref=args.approval_ref,
            )
    except (memory.MemoryError_, OSError, sqlite3.Error) as exc:
        message = (
            str(exc)
            if isinstance(exc, memory.MemoryError_)
            else f"MEMORY_ERROR: {type(exc).__name__}"
        )
        print(message, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
