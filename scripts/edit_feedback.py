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
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MAX_INPUT = 8 * 1024 * 1024
MAX_FILES = 20
MAX_OUTPUT = 4_000
# What a tool prints when it found something; any other failure is its own.
LINT_MARK = re.compile(r"^- exit code: 1$", re.MULTILINE)
TYPE_MARK = re.compile(r": (?:error|warning)\[")
# pre-commit hands tools relative names, where "-x" is an option and "@x" a file
# of options.
PLAIN_NAME = re.compile(r"[A-Za-z0-9._]")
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
        ["git", "--literal-pathspecs", "-C", str(directory), *arguments],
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


def trusted_environment() -> Path | None:
    """The validation environment, under the conditions of the Git hook chain.

    scripts/githooks/chained-hook.sh owns them: outside every worktree, owned by
    this account or root, and not writable by group or other.
    """
    named = _git(ROOT, "config", "--path", "--get", "hyhome.validationVenv").strip()
    if not Path(named).is_absolute():
        return None
    venv = Path(named).resolve(strict=True)
    listing = _git(ROOT, "worktree", "list", "--porcelain", "-z").split("\0")
    trees = [
        Path(line.removeprefix("worktree ")).resolve()
        for line in listing
        if line.startswith("worktree ")
    ]
    if not trees or any(venv.is_relative_to(tree) for tree in trees):
        return None
    python = (venv / "bin/python3").resolve(strict=True)
    unsafe = ["!", "-type", "l", "(", "-perm", "/022", "-o"]
    unsafe += ["(", "!", "-uid", str(os.getuid()), "!", "-uid", "0", ")", ")"]
    result = subprocess.run(
        ["find", str(venv), str(python), *unsafe, "-print", "-quit"],
        capture_output=True,
        text=True,
        timeout=5,
    )
    return venv if result.returncode == 0 and not result.stdout else None


def findings(root: Path, files: list[str], venv: Path) -> list[str]:
    python = [name for name in files if name.endswith(".py")]
    shell = [name for name in files if not name.endswith(".py")]
    hook = [str(venv / "bin/pre-commit"), "run", "--hook-stage", "manual"]
    hook += ["--color", "never", "-c", str(ROOT / ".pre-commit-config.yaml")]
    # -I: a scripts/json.py must not replace the module of that name.
    types = [str(venv / "bin/python3"), "-I"]
    types.append(str(ROOT / "scripts/validate-python-types.py"))
    commands = []
    if python:
        commands.append((LINT_MARK, [*hook, "ruff-check", "--files", *python]))
        commands.append((TYPE_MARK, [*types, "--root", str(root), "--", *python]))
    if shell:
        commands.append((LINT_MARK, [*hook, "shellcheck", "--files", *shell]))
    environment = {
        "HOME": os.environ.get("HOME", ""),
        "PATH": os.pathsep.join((str(venv / "bin"), os.defpath)),
        # A tool that is not installed yet fails here instead of being fetched.
        "GIT_ALLOW_PROTOCOL": "none",
        "PIP_NO_INDEX": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "RUFF_NO_CACHE": "true",
    }
    for name in ("PRE_COMMIT_HOME", "XDG_CACHE_HOME"):
        if name in os.environ:
            environment[name] = os.environ[name]
    found = []
    for mark, command in commands:
        try:
            result = subprocess.run(
                command,
                cwd=root,
                env=environment,
                capture_output=True,
                text=True,
                timeout=10,
            )
        except OSError, subprocess.TimeoutExpired:
            continue
        output = (result.stdout + result.stderr).strip()
        # A finding names its file; a linter that cannot start does not.
        named = any(name.removeprefix(f"{root}/") in output for name in files)
        if result.returncode == 1 and named and mark.search(output):
            found.append(output)
    return found


def feedback(event: dict[str, Any]) -> str:
    paths = [
        path
        for path in edited_paths(event)
        if path.suffix in (".py", ".sh") or path.parent.name == "githooks"
    ]
    checkouts: dict[Path, list[str]] = {}
    for path in paths[:MAX_FILES]:
        root = checkout_of(path)
        if root and PLAIN_NAME.match(str(path.resolve().relative_to(root))):
            checkouts.setdefault(root, []).append(str(path.resolve()))
    venv = trusted_environment() if checkouts else None
    if venv is None:
        return ""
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
    except OSError, ValueError, RecursionError, subprocess.SubprocessError:
        return 0
    if text:
        output = {"hookEventName": "PostToolUse", "additionalContext": text}
        print(json.dumps({"hookSpecificOutput": output}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
