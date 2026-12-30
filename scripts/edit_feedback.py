#!/usr/bin/env python3
"""Tell an agent what the linters say about the files it has just edited.

The Claude and Codex PostToolUse adapters run this with the event on stdin. It
checks only the Python and shell files that the call changed, with the pinned
`ruff-check` and `shellcheck` hooks of .pre-commit-config.yaml and with
scripts/validate-python-types.py, and returns the findings as context for the
model. It never blocks, rewrites a file or runs a whole check: the commit hook
and hosted CI decide. Without a validation environment
(`hyhome.validationVenv`) or on any failure it says nothing and exits 0.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MAX_INPUT = 8 * 1024 * 1024
MAX_FILES = 20
MAX_OUTPUT = 4_000
PATCH_HEADERS = ("*** Add File:", "*** Update File:", "*** Move to:")


def edited_paths(event: dict[str, Any]) -> list[Path]:
    """The files one tool call names or reports as changed."""
    tool_input = event.get("tool_input")
    response = event.get("tool_response")
    named: list[Any] = []
    if isinstance(tool_input, dict):
        named.append(tool_input.get("file_path"))
        command = tool_input.get("command")
        if event.get("tool_name") == "apply_patch" and isinstance(command, str):
            named += [
                line.strip().removeprefix(header).strip()
                for line in command.splitlines()
                for header in PATCH_HEADERS
                if line.strip().startswith(header)
            ]
    if isinstance(response, dict) and isinstance(response.get("bashEditDiff"), dict):
        changed = response["bashEditDiff"].get("changedFiles")
        named += changed if isinstance(changed, list) else []
    base = Path(str(event.get("cwd") or "."))
    paths = [base / name for name in named if isinstance(name, str) and name]
    return list(dict.fromkeys(paths))


def _git(directory: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(directory), *arguments],
        capture_output=True,
        text=True,
        timeout=5,
    )
    return result.stdout if result.returncode == 0 else ""


def checkout_of(path: Path) -> Path | None:
    """The checkout of this repository that holds a regular, unignored file."""
    if path.is_symlink() or not path.is_file():
        return None
    common = ("rev-parse", "--path-format=absolute", "--git-common-dir")
    if _git(path.parent, *common) != _git(ROOT, *common):
        return None
    if not _git(
        path.parent,
        *("ls-files", "--cached", "--others", "--exclude-standard", "--"),
        f"./{path.name}",
    ):
        return None
    return Path(_git(path.parent, "rev-parse", "--show-toplevel").strip())


def findings(root: Path, files: list[str], venv: Path) -> list[str]:
    python = [name for name in files if name.endswith(".py")]
    shell = [name for name in files if not name.endswith(".py")]
    hook = [str(venv / "bin/pre-commit"), "run", "--hook-stage", "manual"]
    hook += ["--color", "never", "-c", str(ROOT / ".pre-commit-config.yaml")]
    types = [str(venv / "bin/python3"), str(ROOT / "scripts/validate-python-types.py")]
    commands = []
    if python:
        commands.append([*hook, "ruff-check", "--files", *python])
        commands.append([*types, "--root", str(root), "--", *python])
    if shell:
        commands.append([*hook, "shellcheck", "--files", *shell])
    environment = {
        "HOME": os.environ.get("HOME", ""),
        "PATH": os.pathsep.join((str(venv / "bin"), os.defpath)),
    }
    found = []
    for command in commands:
        result = subprocess.run(
            command,
            cwd=root,
            env=environment,
            capture_output=True,
            text=True,
            timeout=20,
        )
        if result.returncode:
            found.append((result.stdout + result.stderr).strip())
    return found


def feedback(event: dict[str, Any]) -> str:
    venv = Path(
        _git(ROOT, "config", "--path", "--get", "hyhome.validationVenv").strip()
    )
    if not venv.is_absolute():
        return ""
    checkouts: dict[Path, list[str]] = {}
    paths = [
        path
        for path in edited_paths(event)
        if path.suffix in (".py", ".sh") or path.parent.name == "githooks"
    ]
    for path in paths[:MAX_FILES]:
        if root := checkout_of(path):
            checkouts.setdefault(root, []).append(str(path.resolve()))
    found = [
        text
        for root, files in checkouts.items()
        for text in findings(root, files, venv)
    ]
    if not found:
        return ""
    return (
        "[edit-check] Findings in the files this call changed. Fix the ones your"
        " change caused; the commit hook runs the full checks.\n"
        + "\n\n".join(found)[:MAX_OUTPUT]
    )


def main() -> int:
    try:
        event = json.loads(sys.stdin.buffer.read(MAX_INPUT))
        text = feedback(event) if isinstance(event, dict) else ""
    except OSError, ValueError, subprocess.SubprocessError:
        return 0
    if text:
        output = {"hookEventName": "PostToolUse", "additionalContext": text}
        print(json.dumps({"hookSpecificOutput": output}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
