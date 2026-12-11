#!/usr/bin/env python3
"""Validate the `.workspace` boundary without reading its worktree children."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import NamedTuple


GIT_TIMEOUT_SECONDS = 10
MAX_ROOT_IGNORE_BYTES = 65_536
GIT_EXECUTABLE = "/usr/bin/git"
WORKSPACE_ROOT = ".workspace"
# The retired temporary root; nothing may stay tracked under it either.
LEGACY_ROOT = "_workspace"
# Nothing under the temporary area is tracked, a README included (D16).
WORKSPACE_PROBES = (
    ".workspace/probe.log",
    ".workspace/README.md",
    ".workspace/request-1/scratch/probe.log",
    ".workspace/request-2/README.md",
)
ROOT_IGNORE = ".gitignore"
INDEX_ARGUMENTS = ("ls-files", "--stage", "-z", "--", WORKSPACE_ROOT)
LEGACY_INDEX_ARGUMENTS = ("ls-files", "--stage", "-z", "--", LEGACY_ROOT)
ROOT_IGNORE_INDEX_ARGUMENTS = ("ls-files", "--stage", "-z", "--", ROOT_IGNORE)
ISOLATED_INIT_ARGUMENTS = ("init", "--quiet")
IGNORE_QUERY = ("check-ignore", "--no-index", "--quiet", "--")
IGNORE_ARGUMENTS = frozenset((*IGNORE_QUERY, path) for path in WORKSPACE_PROBES)
ALLOWED_GIT_ARGUMENTS = frozenset(
    (
        INDEX_ARGUMENTS,
        LEGACY_INDEX_ARGUMENTS,
        ROOT_IGNORE_INDEX_ARGUMENTS,
        ISOLATED_INIT_ARGUMENTS,
        *IGNORE_ARGUMENTS,
    )
)
CLOSED_GIT_ENVIRONMENT = {
    "GIT_CONFIG_COUNT": "2",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_KEY_0": "core.excludesFile",
    "GIT_CONFIG_KEY_1": "core.fsmonitor",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_CONFIG_VALUE_0": os.devnull,
    "GIT_CONFIG_VALUE_1": "false",
    "GIT_NO_LAZY_FETCH": "1",
    "GIT_NO_REPLACE_OBJECTS": "1",
    "GIT_OPTIONAL_LOCKS": "0",
    "GIT_PAGER": "cat",
    "GIT_TERMINAL_PROMPT": "0",
    "HOME": "/nonexistent",
    "LANG": "C",
    "LC_ALL": "C",
    "PAGER": "cat",
    "PATH": "/usr/bin:/bin",
}
LITERAL_INDEX_GIT_ENVIRONMENT = {
    **CLOSED_GIT_ENVIRONMENT,
    "GIT_LITERAL_PATHSPECS": "1",
}
_INDEX_HEADER = re.compile(
    rb"(?P<mode>[0-9]{6}) (?P<object>[0-9a-f]+) (?P<stage>[0-9])\Z"
)
_SAFE_WORKSPACE_PATH = re.compile(
    r"(?:\.workspace|_workspace)(?:/[A-Za-z0-9._@+-]+)+\Z"
)
_FULL_OBJECT_ID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")


class WorkspaceBoundaryError(ValueError):
    """One stable diagnostic containing only a code and repository path."""

    def __init__(self, code: str, path: str) -> None:
        super().__init__(code, path)
        self.code = code
        self.path = path

    def __str__(self) -> str:
        return f"{self.code} {self.path}"


GitRunner = Callable[[str, tuple[str, ...]], subprocess.CompletedProcess[bytes]]


class IndexEntry(NamedTuple):
    mode: str
    object_id: str
    stage: int
    path: str


def _query_path(arguments: tuple[str, ...]) -> str:
    if arguments in IGNORE_ARGUMENTS:
        return arguments[-1]
    if arguments == INDEX_ARGUMENTS:
        return WORKSPACE_ROOT
    if arguments == LEGACY_INDEX_ARGUMENTS:
        return LEGACY_ROOT
    if arguments == ISOLATED_INIT_ARGUMENTS:
        return ROOT_IGNORE
    if arguments == ROOT_IGNORE_INDEX_ARGUMENTS or (
        len(arguments) == 3
        and arguments[:2] in {("cat-file", "-s"), ("cat-file", "blob")}
    ):
        return ROOT_IGNORE
    return WORKSPACE_ROOT


def _git_arguments_allowed(arguments: tuple[str, ...]) -> bool:
    if arguments in ALLOWED_GIT_ARGUMENTS:
        return True
    return bool(
        len(arguments) == 3
        and arguments[:2] in {("cat-file", "-s"), ("cat-file", "blob")}
        and _FULL_OBJECT_ID.fullmatch(arguments[2])
    )


def _normalize_root(root: str | os.PathLike[str]) -> str:
    try:
        value = os.fspath(root)
    except TypeError as exc:
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-INVALID", ".") from exc
    if not isinstance(value, str) or not value or "\0" in value:
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-INVALID", ".")
    try:
        return os.path.abspath(value)
    except (OSError, ValueError) as exc:
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-INVALID", ".") from exc


def _run_git(
    root: str,
    arguments: tuple[str, ...],
) -> subprocess.CompletedProcess[bytes]:
    """Run one allow-listed, bounded, literal Git metadata query."""

    path = _query_path(arguments)
    if not _git_arguments_allowed(arguments):
        raise WorkspaceBoundaryError("WORKSPACE-GIT-QUERY", path)
    environment = (
        LITERAL_INDEX_GIT_ENVIRONMENT
        if arguments
        in {INDEX_ARGUMENTS, LEGACY_INDEX_ARGUMENTS, ROOT_IGNORE_INDEX_ARGUMENTS}
        else CLOSED_GIT_ENVIRONMENT
    )
    try:
        return subprocess.run(
            [GIT_EXECUTABLE, *arguments],
            cwd=root,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env=environment,
            timeout=GIT_TIMEOUT_SECONDS,
            shell=False,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise WorkspaceBoundaryError("WORKSPACE-GIT-TIMEOUT", path) from exc
    except OSError as exc:
        raise WorkspaceBoundaryError("WORKSPACE-GIT-STARTUP", path) from exc


def _safe_index_path(raw_path: bytes, *, error_path: str) -> str:
    try:
        path = raw_path.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise WorkspaceBoundaryError("WORKSPACE-INDEX-MALFORMED", error_path) from exc
    if path == ROOT_IGNORE:
        return path
    if (
        not _SAFE_WORKSPACE_PATH.fullmatch(path)
        or "//" in path
        or "/./" in path
        or "/../" in path
        or path.endswith(("/.", "/.."))
        or "\\" in path
        or any(ord(character) < 32 or ord(character) == 127 for character in path)
    ):
        raise WorkspaceBoundaryError("WORKSPACE-INDEX-MALFORMED", error_path)
    return path


def _parse_index(output: bytes, *, error_path: str) -> tuple[IndexEntry, ...]:
    if not isinstance(output, bytes):
        raise WorkspaceBoundaryError("WORKSPACE-INDEX-MALFORMED", error_path)
    if not output:
        return ()
    if not output.endswith(b"\0"):
        raise WorkspaceBoundaryError("WORKSPACE-INDEX-MALFORMED", error_path)

    records = output[:-1].split(b"\0")
    if any(not record for record in records):
        raise WorkspaceBoundaryError("WORKSPACE-INDEX-MALFORMED", error_path)

    entries: list[IndexEntry] = []
    for record in records:
        if record.count(b"\t") != 1:
            raise WorkspaceBoundaryError("WORKSPACE-INDEX-MALFORMED", error_path)
        header, raw_path = record.split(b"\t", 1)
        match = _INDEX_HEADER.fullmatch(header)
        if match is None:
            raise WorkspaceBoundaryError("WORKSPACE-INDEX-MALFORMED", error_path)
        object_id = match.group("object")
        if len(object_id) not in {40, 64} or not object_id.strip(b"0"):
            raise WorkspaceBoundaryError("WORKSPACE-INDEX-MALFORMED", error_path)
        stage = int(match.group("stage"))
        if stage not in {0, 1, 2, 3}:
            raise WorkspaceBoundaryError("WORKSPACE-INDEX-MALFORMED", error_path)
        mode = match.group("mode").decode("ascii")
        entries.append(
            IndexEntry(
                mode,
                object_id.decode("ascii"),
                stage,
                _safe_index_path(raw_path, error_path=error_path),
            )
        )
    return tuple(entries)


def _validate_index(output: bytes, root: str) -> None:
    entries = _parse_index(output, error_path=root)
    if entries:
        raise WorkspaceBoundaryError("WORKSPACE-TRACKED-EXTRA", entries[0].path)


def _require_git_success(
    result: subprocess.CompletedProcess[bytes],
    path: str,
) -> None:
    if not isinstance(result, subprocess.CompletedProcess) or result.returncode != 0:
        raise WorkspaceBoundaryError("WORKSPACE-GIT-FAILED", path)


def _load_root_ignore_blob(root: str, runner: GitRunner) -> bytes:
    index = runner(root, ROOT_IGNORE_INDEX_ARGUMENTS)
    _require_git_success(index, ROOT_IGNORE)
    entries = _parse_index(index.stdout, error_path=ROOT_IGNORE)
    if not entries:
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-IGNORE-MISSING", ROOT_IGNORE)
    if len(entries) != 1 or entries[0].path != ROOT_IGNORE:
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-IGNORE-CARDINALITY", ROOT_IGNORE)
    entry = entries[0]
    if entry.stage != 0:
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-IGNORE-CONFLICT", ROOT_IGNORE)
    if entry.mode not in {"100644", "100755"}:
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-IGNORE-NONREGULAR", ROOT_IGNORE)
    if entry.mode != "100644":
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-IGNORE-MODE", ROOT_IGNORE)

    size_result = runner(root, ("cat-file", "-s", entry.object_id))
    _require_git_success(size_result, ROOT_IGNORE)
    if not isinstance(size_result.stdout, bytes) or not re.fullmatch(
        rb"(?:0|[1-9][0-9]*)\n", size_result.stdout
    ):
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-IGNORE-SIZE", ROOT_IGNORE)
    size = int(size_result.stdout)
    if size > MAX_ROOT_IGNORE_BYTES:
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-IGNORE-SIZE", ROOT_IGNORE)

    blob_result = runner(root, ("cat-file", "blob", entry.object_id))
    _require_git_success(blob_result, ROOT_IGNORE)
    if not isinstance(blob_result.stdout, bytes) or len(blob_result.stdout) != size:
        raise WorkspaceBoundaryError("WORKSPACE-ROOT-IGNORE-BLOB", ROOT_IGNORE)
    return blob_result.stdout


def _validate_ignore_policy(blob: bytes, runner: GitRunner) -> None:
    try:
        with tempfile.TemporaryDirectory(
            prefix="workspace-ignore-policy-"
        ) as directory:
            isolated_root = os.path.abspath(directory)
            initialized = runner(isolated_root, ISOLATED_INIT_ARGUMENTS)
            _require_git_success(initialized, ROOT_IGNORE)
            (Path(isolated_root) / ROOT_IGNORE).write_bytes(blob)

            for probe_path in WORKSPACE_PROBES:
                probe = runner(isolated_root, (*IGNORE_QUERY, probe_path))
                if not isinstance(probe, subprocess.CompletedProcess):
                    raise WorkspaceBoundaryError("WORKSPACE-GIT-FAILED", probe_path)
                if probe.returncode == 1:
                    raise WorkspaceBoundaryError(
                        "WORKSPACE-SCRATCH-NOT-IGNORED", probe_path
                    )
                if probe.returncode != 0:
                    raise WorkspaceBoundaryError("WORKSPACE-GIT-FAILED", probe_path)
    except WorkspaceBoundaryError:
        raise
    except OSError as exc:
        raise WorkspaceBoundaryError("WORKSPACE-IGNORE-ISOLATION", ROOT_IGNORE) from exc


def validate_workspace_boundary(
    root: str | os.PathLike[str],
    runner: GitRunner = _run_git,
) -> None:
    """Validate index and ignore metadata without touching workspace children."""

    repository_root = _normalize_root(root)
    for arguments, path in (
        (INDEX_ARGUMENTS, WORKSPACE_ROOT),
        (LEGACY_INDEX_ARGUMENTS, LEGACY_ROOT),
    ):
        index = runner(repository_root, arguments)
        _require_git_success(index, path)
        _validate_index(index.stdout, path)
    root_ignore = _load_root_ignore_blob(repository_root, runner)
    _validate_ignore_policy(root_ignore, runner)


def _parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate the Git-metadata-only .workspace boundary."
    )
    parser.add_argument("--root", default=".")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parse_args(sys.argv[1:] if argv is None else argv)
    try:
        validate_workspace_boundary(arguments.root)
        print(
            f"[PASS] workspace boundary: nothing tracked, {len(WORKSPACE_PROBES)}"
            " probes ignored"
        )
    except WorkspaceBoundaryError as exc:
        print(f"ERR {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
