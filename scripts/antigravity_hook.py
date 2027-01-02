#!/usr/bin/env python3
"""Antigravity adapter for the shared request intake and write boundary.

`.agents/hooks.json` runs `antigravity_hook.py pre-tool` on PreToolUse and
`antigravity_hook.py intake` on PreInvocation, with one JSON event on stdin.
The event kind comes from that argument, never from the payload.

`pre-tool` maps a `write_file`, `edit_file` or `run_command` call onto the
shared write guard (`scripts/provider_write_guard.py --provider antigravity`)
and answers `{"decision": "allow"}` only when the guard admits it. Before that
it compares the user input with the session's request: a different input
takes a new request, which the guard then refuses until its brief is shown
and recorded. Any refusal or failure inside this adapter answers
`{"decision": "deny"}` with exit status 0: Antigravity documents that a
workspace hook fails open on a nonzero exit, a timeout or invalid output. The
hook process working directory is undocumented.

`intake` takes a new request when the user input differs from the session's
current one and otherwise does nothing; it always answers `{}`.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUARD = HERE / "provider_write_guard.py"
PAYLOAD_LIMIT = 4 * 1024 * 1024
GUARD_TIMEOUT_SECONDS = 20
TOOL_FIELDS = {
    "write_file": ("Path", "file_path"),
    "edit_file": ("Path", "file_path"),
    "run_command": ("CommandLine", "command"),
}
# The documented arguments of each guarded tool; any other key is refused so a
# second path or working directory cannot reach the tool unseen by the guard.
ALLOWED_ARGS = {
    "write_file": {"Path", "Content", "Overwrite", "Append", "ArtifactMetadata"},
    "edit_file": {"Path", "Target", "Replacement", "Edits", "ArtifactMetadata"},
    "run_command": {
        "CommandLine",
        "Cwd",
        "WaitMsBeforeAsync",
        "IsDaemon",
        "BypassSandbox",
        "NotificationTimeoutSeconds",
        "toolSummary",
    },
}
request_brief = None


def _store():
    """Load the request store lazily, inside the caller's protected block."""
    global request_brief
    if request_brief is None:
        sys.path.append(str(HERE))  # last: it never hides a module of Python
        import request_brief as module  # noqa: PLC0415

        request_brief = module
    return request_brief


def _deny(reason: str) -> dict:
    return {"decision": "deny", "reason": reason}


def _project_dir(event: dict) -> str | None:
    paths = event.get("workspacePaths")
    if not isinstance(paths, list) or len(paths) != 1:
        return None
    candidate = paths[0]
    if not isinstance(candidate, str) or not Path(candidate).is_absolute():
        return None
    return str(Path(candidate).resolve()) if Path(candidate).is_dir() else None


def _current_request(event: dict, project: str) -> None:
    """Take a new request when the user input differs from the current one."""
    session = event["conversationId"]
    prompt = event.get("lastUserInput")
    if not isinstance(prompt, str):
        raise ValueError("the event carries no user input")
    store = _store()
    directory = store.state_dir(project)
    receipt = store._load(store._path(directory, "antigravity", session))
    digest = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
    if receipt is None or receipt.get("request_digest") != digest:
        store.intake({"session_id": session, "prompt": prompt}, "antigravity", project)


def _artifact_roots(session: str) -> list[Path]:
    """Return allowed Antigravity brain roots for this conversation session."""
    app_data = os.environ.get("ANTIGRAVITY_APP_DATA_DIR")
    if app_data:
        if not Path(app_data).is_absolute() or not Path(app_data).is_dir():
            return []
        return [Path(app_data).resolve() / "brain" / session]
    # Antigravity hook subprocesses may not export ANTIGRAVITY_APP_DATA_DIR.
    home = Path.home().resolve()
    roots: list[Path] = []
    for rel in (".gemini/antigravity-cli", ".gemini/antigravity"):
        candidate = home / rel
        if candidate.is_dir():
            roots.append(candidate / "brain" / session)
    return roots


def _artifact_target(name: str, args: dict, event: dict, session: str) -> str | None:
    """Allow Antigravity write_file/edit_file inside its own conversation brain dir."""
    if name not in ("write_file", "edit_file"):
        return None
    if (
        not session
        or "/" in session
        or "\\" in session
        or session in (".", "..")
        or "\0" in session
    ):
        return None
    env_session = os.environ.get("ANTIGRAVITY_CONVERSATION_ID")
    if env_session and env_session != session:
        return None
    roots = _artifact_roots(session)
    if not roots:
        return None
    source, _ = TOOL_FIELDS[name]
    value = args.get(source)
    if not isinstance(value, str) or not value or "\0" in value:
        return None
    path = Path(value)
    if not path.is_absolute():
        cwd = event.get("cwd")
        if not isinstance(cwd, str) or not Path(cwd).is_absolute():
            return None
        path = Path(cwd) / path
    if ".." in path.parts:
        return None
    for brain_root in roots:
        try:
            rel = path.relative_to(brain_root)
        except ValueError:
            try:
                resolved = path.resolve()
                rel = resolved.relative_to(brain_root)
            except ValueError:
                continue
        # Reject any symlink component inside the conversation artifact directory.
        cursor = brain_root
        if cursor.is_symlink():
            continue
        symlinked = False
        for part in rel.parts:
            cursor = cursor / part
            if cursor.is_symlink():
                symlinked = True
                break
        if symlinked:
            continue
        try:
            path.resolve().relative_to(brain_root)
        except ValueError:
            continue
        return str(path.resolve())
    return None


def _target(name: str, args: dict, event: dict, project: str) -> str | None:
    source, _ = TOOL_FIELDS[name]
    value = args.get(source)
    if not isinstance(value, str) or not value:
        return None
    if name == "run_command":
        # The guard reads a command's relative write targets against the
        # workspace root, so the command must run there.
        cwd = args.get("Cwd", event.get("cwd"))
        if not isinstance(cwd, str) or not Path(cwd).is_absolute():
            return None
        if Path(cwd).resolve() != Path(project):
            return None
        return value
    path = Path(value)
    if not path.is_absolute():
        cwd = event.get("cwd")
        if not isinstance(cwd, str) or not Path(cwd).is_absolute():
            return None
        path = Path(cwd) / path
    resolved = Path(str(path))
    try:
        resolved.resolve().relative_to(Path(project))
    except ValueError:
        return None
    return str(resolved)


def pre_tool(event: dict) -> dict:
    call = event.get("toolCall")
    if not isinstance(call, dict) or not isinstance(call.get("name"), str):
        return _deny("HOOK-PAYLOAD-SHAPE: no tool call")
    name = call["name"]
    if name not in TOOL_FIELDS:
        return _deny(f"HOOK-PAYLOAD-SHAPE: {name} is not a guarded tool")
    args = call.get("args")
    if not isinstance(args, dict):
        return _deny(f"HOOK-PAYLOAD-SHAPE: {name} has no arguments")
    source, field = TOOL_FIELDS[name]
    extra = sorted(key for key in args if key not in ALLOWED_ARGS[name])
    if extra:
        return _deny(f"HOOK-PAYLOAD-SHAPE: {name} carries {', '.join(extra)}")
    if args.get("BypassSandbox") not in (None, False):
        return _deny("HOOK-SANDBOX: run_command may not bypass the sandbox")
    session = event.get("conversationId")
    if not isinstance(session, str) or not session:
        return _deny("HOOK-PAYLOAD-SHAPE: no conversationId")
    project = _project_dir(event)
    if project is None:
        return _deny("HOOK-PATH-ROOT: expected exactly one workspace path")
    if _artifact_target(name, args, event, session) is not None:
        return {"decision": "allow"}
    value = _target(name, args, event, project)
    if value is None:
        return _deny(f"HOOK-PATH-ROOT: {name} {source} is outside the workspace")
    try:
        _current_request(event, project)
    except Exception:  # noqa: BLE001 - an unreadable request is a refusal
        return _deny("BRIEF-STORE: the current request could not be taken")
    payload = {"session_id": session, "tool_name": name, "tool_input": {field: value}}
    try:
        completed = subprocess.run(
            [
                sys.executable,
                "-I",
                str(GUARD),
                "--provider",
                "antigravity",
                "--project-dir",
                project,
            ],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=GUARD_TIMEOUT_SECONDS,
            cwd=project,
        )
    except OSError, subprocess.TimeoutExpired:
        return _deny("HOOK-ADAPTER: the write guard did not finish")
    if completed.returncode != 0:
        return _deny(completed.stderr.strip()[-2000:] or "HOOK-ADAPTER: refused")
    result = {"decision": "allow"}
    try:
        message = json.loads(completed.stdout or "{}").get("systemMessage")
    except ValueError:
        message = None
    if isinstance(message, str) and message:
        result["reason"] = message[-4000:]
    return result


def intake(event: dict) -> dict:
    session = event.get("conversationId")
    project = _project_dir(event)
    if isinstance(session, str) and session and project:
        try:
            _current_request(event, project)
        except Exception:  # noqa: BLE001 - intake never blocks; pre-tool refuses
            pass
    return {}


def main(argv: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    mode = arguments[0] if arguments else ""
    raw = sys.stdin.buffer.read(PAYLOAD_LIMIT + 1)
    try:
        if len(raw) > PAYLOAD_LIMIT:
            raise ValueError("payload too large")
        event = json.loads(raw.decode("utf-8"))
        if not isinstance(event, dict):
            raise ValueError("payload is not an object")
        if mode == "pre-tool":
            result = pre_tool(event)
        elif mode == "intake":
            result = intake(event)
        else:
            result = _deny(f"HOOK-ADAPTER: unknown event {mode or '(none)'}")
    except Exception:  # noqa: BLE001 - a broken event is a refusal, never a pass
        # Intake only observes, so it answers its own valid output instead.
        result = (
            {}
            if mode == "intake"
            else _deny("HOOK-PAYLOAD-JSON: the event could not be read")
        )
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
