#!/usr/bin/env python3
"""Shared pre-action write boundary for every supported provider.

One implementation serves every provider. Each provider directory holds only a
thin adapter that names its provider and forwards the payload, so no provider
directory owns a control every provider depends on.

Accept boundary: any path inside this repository, including any of its linked
worktrees. Everything outside this repository is rejected. A worktree path is
resolved against its own worktree root, never against the project directory.

Trust boundary: every program this guard runs comes from the project directory.
A root derived from tool input selects data only; it never selects an
executable.

Invalid path transport fails closed.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import re
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any, NoReturn

# The hooks start this isolated (python3 -I), which leaves out its own folder. Added
# last, that folder never hides a module of Python.
sys.path.append(str(Path(__file__).resolve().parent))

from semver_grammar import NUMERIC_VERSION_PATTERN  # noqa: E402

PROVIDERS = ("claude", "codex", "antigravity")
PATCH_BEGIN = "*** Begin Patch"
PATCH_END = "*** End Patch"
# A move carries its destination on its own header line, so both the source
# Update header and the Move header contribute a path.
PATCH_HEADERS = (
    "*** Add File:",
    "*** Update File:",
    "*** Delete File:",
    "*** Move to:",
)
GIT_TIMEOUT_SECONDS = 5
# The guard runs inside a pre-action hook whose registration allows thirty
# seconds, which covers this bound plus the four Git probe sites. A bound
# above that window is never reached: the runtime kills the hook first, a
# killed hook does not block, and the guard loses the controlled rejection this
# constant exists to produce. The
# selector reads the routing registry and classifies the edited paths, which
# stays far below this bound even when handed the whole tracked tree.
SELECTOR_TIMEOUT_SECONDS = 5
# The whole guard must finish before the thirty-second hook registration;
# repository_relative may run two Git probes per distinct directory, so the
# sum of per-call bounds is not a ceiling and this deadline is.
GUARD_DEADLINE_SECONDS = 25
SELECTOR_RELATIVE_PATH = "scripts/select-affected-surfaces.py"
# Largest hook payload read. A Write carries the whole file, JSON-escaped: the
# largest tracked text file is about 0.5 MB, so 4 MiB leaves eight times that
# headroom and matches REGISTRY_MAX_BYTES in scripts/document_authority.py,
# while an unbounded read could exhaust memory inside the 25 s deadline.
PAYLOAD_MAX_BYTES = 4 * 1024 * 1024

# The one MAJOR number of the Registry Schema Version this guard
# accepts. Keep it equal to REGISTRY_MAJOR in scripts/document_authority.py; the
# guard runs from the trusted checkout with a standard-library dependency only.
DOC_REGISTRY_MAJOR = 22
_REGISTRY_RELEASE = re.compile(NUMERIC_VERSION_PATTERN)


def registry_version_major(value: object) -> int | None:
    """Return the MAJOR number of a release string, or None for any other value.

    A MAJOR with more digits than the accepted one is no match, so a huge digit
    string is never converted (Python limits int conversion to 4300 digits)."""
    if type(value) is not str:
        return None
    match = _REGISTRY_RELEASE.fullmatch(value)
    if match is None or len(match.group(1)) > len(str(DOC_REGISTRY_MAJOR)):
        return None
    return int(match.group(1))


project_dir: str = ""
paths: list[str] = []
absolute_roots: set[str] = set()
_git_cache: dict[tuple[str, ...], str] = {}


def reject(code: str) -> None:
    print(f"[FAIL] {code}", file=sys.stderr)
    raise SystemExit(2)


def reject_with_detail(code: str, detail: str) -> NoReturn:
    print(f"[FAIL] {code}: {detail}", file=sys.stderr)
    raise SystemExit(2)


def git_value(directory: str, *arguments: str) -> str:
    """Return one trimmed `git rev-parse` value, or an empty string.

    Every query is bounded and memoized, so one directory costs at most one git
    process per query no matter how many edited paths share it."""
    key = (directory, *arguments)
    if key in _git_cache:
        return _git_cache[key]
    try:
        completed = subprocess.run(
            ("git", "-C", directory, "rev-parse", *arguments),
            capture_output=True,
            text=True,
            check=True,
            timeout=GIT_TIMEOUT_SECONDS,
        )
    except OSError, subprocess.SubprocessError:
        # subprocess.TimeoutExpired is a SubprocessError, so a hung or missing
        # git degrades to the same fail-closed path as any other failure.
        _git_cache[key] = ""
        return ""
    value = completed.stdout.strip()
    _git_cache[key] = value
    return value


def repository_identity(directory: str) -> str:
    """Return the shared common git directory identifying one repository."""
    value = git_value(directory, "--path-format=absolute", "--git-common-dir")
    return os.path.realpath(value) if value else ""


def nearest_existing_directory(path: str) -> str:
    """Return the closest existing ancestor directory of a possibly new file."""
    cursor = os.path.dirname(path)
    while cursor and not os.path.isdir(cursor):
        parent = os.path.dirname(cursor)
        if parent == cursor:
            return ""
        cursor = parent
    return cursor


def shell_target_root(target: str) -> str:
    """The worktree a shell target sits in, or "" when unknown.

    `note_shell_target` keeps targets relative to the project directory, so a
    target in a linked worktree below it arrives as `.worktrees/<name>/...`.
    """
    if not project_dir:
        return ""
    target = os.path.join(project_dir, target)
    directory = nearest_existing_directory(target)
    if not directory or repository_identity(directory) != repository_identity(
        project_dir
    ):
        return ""
    root = git_value(directory, "--show-toplevel").rstrip("/")
    return root if root and target.startswith(root + "/") else ""


def repository_relative(path: str) -> str:
    """Accept an absolute path only inside the project directory or a linked
    worktree of the same repository, and return it relative to its own worktree
    root.

    Worktree resolution is tried first, because a linked worktree may live under
    the project directory and a plain prefix strip would then yield a path that
    is relative to the wrong tree."""
    if not project_dir:
        reject("HOOK-PATH-ROOT")
    directory = nearest_existing_directory(path)
    worktree_root = ""
    if (
        directory
        and repository_identity(directory) == repository_identity(project_dir) != ""
    ):
        worktree_root = git_value(directory, "--show-toplevel").rstrip("/")
    if worktree_root and path.startswith(worktree_root + "/"):
        absolute_roots.add(worktree_root)
        return path[len(worktree_root) + 1 :]
    if path.startswith(project_dir + "/"):
        absolute_roots.add(project_dir)
        return path[len(project_dir) + 1 :]
    reject("HOOK-PATH-ROOT")
    raise SystemExit(2)


def add_path(value) -> None:
    if not isinstance(value, str) or not value:
        reject("HOOK-PATH-TYPE")
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        reject("HOOK-PATH-CONTROL")
    if value[0].isspace() or value[-1].isspace():
        reject("HOOK-PATH-WHITESPACE")

    path = value
    if path.startswith("/"):
        path = repository_relative(path)
    posix = PurePosixPath(path)
    if (
        not path
        or path.startswith("./")
        or path.endswith("/")
        or "//" in path
        or "\\" in path
        or posix.is_absolute()
        or "." in posix.parts
        or ".." in posix.parts
        or posix.as_posix() != path
    ):
        reject("HOOK-PATH-NORMALIZATION")

    if path not in paths:
        paths.append(path)


def consume_scalar_alias(mapping) -> int:
    present = [key for key in ("file_path", "path", "notebook_path") if key in mapping]
    for key in present:
        if not isinstance(mapping[key], str) or not mapping[key]:
            reject("HOOK-PATH-TYPE")
    if len(present) > 1:
        reject("HOOK-PATH-ALIAS")
    if present:
        add_path(mapping[present[0]])
    return len(present)


def collect_structured_paths(tool_input: dict) -> None:
    """Read every structured file-tool path shape into the path pipeline."""
    scalar_count = consume_scalar_alias(tool_input)
    collection_aliases = [key for key in ("files", "paths") if key in tool_input]
    for key in collection_aliases:
        value = tool_input[key]
        if not isinstance(value, list):
            reject("HOOK-PATH-LIST")
        if any(not isinstance(item, str) or not item for item in value):
            reject("HOOK-PATH-TYPE")
    if len(collection_aliases) > 1 or (scalar_count and collection_aliases):
        reject("HOOK-PATH-ALIAS")
    for key in collection_aliases:
        for item in tool_input[key]:
            add_path(item)

    if "edits" in tool_input:
        edits = tool_input["edits"]
        if not isinstance(edits, list):
            reject("HOOK-PATH-LIST")
        for edit in edits:
            if not isinstance(edit, dict):
                reject("HOOK-PATH-TYPE")
            consume_scalar_alias(edit)


def _patch_segments(command: object) -> list[str]:
    """Return the string parts of a command in either payload form."""
    if isinstance(command, str):
        return [command]
    if isinstance(command, list):
        return [item for item in command if isinstance(item, str)]
    return []


def is_patch_envelope(tool_name: object, command: object) -> bool:
    """Decide by tool name, or by a line that is exactly the envelope marker.

    Matching a marker anywhere inside a line would misread an ordinary shell
    command that merely mentions one, so only a marker standing on its own line
    counts. That line form also catches a patch carried through a shell
    heredoc, which a leading-marker test missed."""
    if tool_name == "apply_patch":
        return True
    return any(
        line.strip() == PATCH_BEGIN
        for segment in _patch_segments(command)
        for line in segment.splitlines()
    )


def collect_patch_targets(command: object) -> bool:
    """Read a patch envelope's file headers into the path pipeline.

    The envelope is data. Its headers name the files the patch would write, and
    those paths receive the same manifest, secret-adjacency and document-route
    evaluation a structured write receives. The body is never interpreted: a
    line that resembles a shell command is inert text here.

    Returns True when an envelope was found, so a payload that names the patch
    tool but carries something else still reaches the shell observer."""
    segments = [
        segment
        for segment in _patch_segments(command)
        if PATCH_BEGIN in segment or any(header in segment for header in PATCH_HEADERS)
    ]
    if not segments:
        return False
    for segment in segments:
        if PATCH_BEGIN in segment and PATCH_END not in segment:
            reject("HOOK-PATCH-ENVELOPE")
        for line in segment.splitlines():
            stripped = line.strip()
            for header in PATCH_HEADERS:
                if stripped.startswith(header):
                    target = stripped[len(header) :].strip()
                    if not target:
                        reject("HOOK-PATCH-PATH")
                    add_path(target)
                    break
    return True


def note_shell_target(shell_targets: list[str], value: str) -> None:
    if not isinstance(value, str) or not value or value.startswith("-"):
        return
    if value.startswith("/"):
        if not project_dir or not value.startswith(project_dir + "/"):
            return
        value = value[len(project_dir) + 1 :]
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        return
    candidate = PurePosixPath(value)
    if (
        value.startswith("./")
        or value.endswith("/")
        or "//" in value
        or candidate.is_absolute()
        or "." in candidate.parts
        or ".." in candidate.parts
        or candidate.as_posix() != value
    ):
        return
    if value not in shell_targets:
        shell_targets.append(value)


# Text where a separator may be data, or where shlex and a shell split lines
# differently: a substitution, a line continuation, a quoted separator, or an
# escaped one that starts a word. `a\|b` inside a pattern stays one plain word.
_AMBIGUOUS_SHELL = re.compile(
    r"""\$[({]|`|[<>=]\(|\\\n|(?:^|[\s'"])\\[;|&]|(['"])[;|&\n]+\1""",
)


def _shell_tokens(command: str) -> list[str]:
    """Split a command, with each `;`, `|` and newline as its own token."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";|\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    return list(lexer)


def _ends_command(token: str) -> bool:
    return token == "&&" or (token != "" and not set(token) - set(";|\n"))


def collect_shell_targets(command: object) -> list[str]:
    """Read a shell command's obvious write targets.

    A shell command can create or modify a tracked file without ever reaching a
    structured file tool. Read its obvious write targets so the guard can still
    report the surface, but keep them out of the path pipeline: an unparsed
    guess must never reach the affected-surface selector, whose failure is a
    hard block. This observation is advisory and detects no interpreter-mediated
    or otherwise indirect write."""
    shell_targets: list[str] = []
    if not isinstance(command, str) or not command:
        return shell_targets
    ambiguous = _AMBIGUOUS_SHELL.search(command) is not None
    readings = [lambda: _shell_tokens(command.replace(">|", ">"))]
    if ambiguous:
        # A harmless extra target is safer than a missed write, so also read the
        # words alone and with the lines joined, and let no separator end them.
        readings += [
            lambda: shlex.split(command, comments=True),
            lambda: _shell_tokens(command.replace("\\\n", " ").replace(">|", ">")),
        ]
    for reading in readings:
        try:
            tokens = reading()
        except ValueError:
            continue
        edits = [
            index
            for index, token in enumerate(tokens)
            if token.startswith(("-i", "--in-place"))
        ]
        noted_rest = False
        for index, token in enumerate(tokens):
            if token in (">", ">>"):
                if index + 1 < len(tokens):
                    note_shell_target(shell_targets, tokens[index + 1])
            elif token.startswith(">") and not token.startswith(">&"):
                note_shell_target(shell_targets, token.lstrip(">"))
            # `(sed` and `true&&sed` start a command inside a word.
            program = token.replace("(", "&").rpartition("&")[2]
            if program not in ("tee", "/usr/bin/tee", "sed", "/usr/bin/sed", "perl"):
                continue
            if ambiguous:
                # The first writer notes every later word, so the rest add none.
                if noted_rest or not (
                    program.endswith("tee") or (edits and edits[-1] > index)
                ):
                    continue
                noted_rest = True
                arguments = tokens[index + 1 :]
            else:
                arguments = list(
                    itertools.takewhile(
                        lambda word: not _ends_command(word),
                        itertools.islice(tokens, index + 1, None),
                    )
                )
                if not program.endswith("tee") and not any(
                    word.startswith(("-i", "--in-place")) for word in arguments
                ):
                    continue
            for argument in arguments:
                note_shell_target(shell_targets, argument)
    return shell_targets


def safe_registry_file(root: str, relative: PurePosixPath, code: str) -> Path:
    root_path = Path(root)
    try:
        root_mode = os.lstat(root_path).st_mode
    except OSError as exc:
        reject_with_detail(code, str(exc))
    if stat.S_ISLNK(root_mode) or not stat.S_ISDIR(root_mode):
        reject_with_detail(code, "resolved repository root must be a real directory")
    cursor = root_path
    for index, part in enumerate(relative.parts):
        cursor /= part
        try:
            mode = os.lstat(cursor).st_mode
        except OSError as exc:
            reject_with_detail(code, f"{relative.as_posix()}: {exc}")
        if stat.S_ISLNK(mode):
            reject_with_detail(
                code, f"{relative.as_posix()}: symlink component {part!r} is forbidden"
            )
        final = index == len(relative.parts) - 1
        if not final and not stat.S_ISDIR(mode):
            reject_with_detail(
                code, f"{relative.as_posix()}: parent {part!r} is not a directory"
            )
        if final and not stat.S_ISREG(mode):
            reject_with_detail(code, f"{relative.as_posix()}: not a regular file")
    try:
        cursor.resolve(strict=True).relative_to(root_path.resolve(strict=True))
    except (OSError, ValueError) as exc:
        reject_with_detail(
            code, f"{relative.as_posix()}: escapes repository root: {exc}"
        )
    return cursor


def load_document_routes(root: str) -> tuple[dict[str, Any], ...]:
    registry_relative = PurePosixPath("docs/99.templates/registry.json")
    try:
        registry_path = safe_registry_file(root, registry_relative, "HOOK-DOC-REGISTRY")
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        reject_with_detail("HOOK-DOC-REGISTRY", str(exc))
    generation = registry.get("schema_version") if isinstance(registry, dict) else None
    if registry_version_major(generation) != DOC_REGISTRY_MAJOR:
        reject_with_detail(
            "HOOK-DOC-REGISTRY",
            f"schema_version must be a SemVer string of major {DOC_REGISTRY_MAJOR}",
        )
    profiles = registry.get("profiles") if isinstance(registry, dict) else None
    if not isinstance(profiles, list) or not profiles:
        reject_with_detail("HOOK-DOC-REGISTRY", "profiles must be a non-empty list")
    routes: list[dict[str, Any]] = []
    for profile in profiles:
        if not isinstance(profile, dict):
            reject_with_detail("HOOK-DOC-REGISTRY", "profile must be an object")
        profile_id = profile.get("id")
        pattern = profile.get("path_pattern")
        template = profile.get("template_source")
        if not isinstance(profile_id, str) or not isinstance(pattern, str):
            reject_with_detail(
                "HOOK-DOC-REGISTRY", "profile id and path_pattern must be strings"
            )
        if template is not None and not isinstance(template, str):
            reject_with_detail("HOOK-DOC-REGISTRY", "template_source must be a string")
        try:
            compiled = re.compile(pattern)
        except re.error as exc:
            reject_with_detail("HOOK-DOC-REGISTRY", f"{profile_id}: {exc}")
        routes.append({"id": profile_id, "pattern": compiled, "template": template})
    return tuple(routes)


_DOC_ROUTE_ROOT = re.compile(
    r"^docs/(01\.requirements|02\.architecture|03\.specs|05\.operations|"
    r"90\.references)(/|$)"
)


def needs_document_route(path: str) -> bool:
    """True only for a path authored_doc_route can resolve against the registry."""
    return (
        path.endswith(".md")
        and not path.startswith((".agents/", "docs/99.templates/"))
        and _DOC_ROUTE_ROOT.match(path) is not None
    )


def authored_doc_route(
    path: str, resolved_root: str, document_routes: tuple[dict[str, Any], ...]
) -> tuple[str, str] | None:
    if not needs_document_route(path):
        return None
    matches = [route for route in document_routes if route["pattern"].fullmatch(path)]
    if len(matches) != 1:
        reject_with_detail(
            "HOOK-DOC-ROUTE",
            f"{path} must resolve to exactly one profile in docs/99.templates/registry.json",
        )
    route = matches[0]
    profile_id = str(route["id"])
    template = route["template"]
    if template is None:
        return (profile_id, "no copyable template; consult docs/99.templates/README.md")
    template_path = PurePosixPath(str(template))
    if (
        template_path.is_absolute()
        or template_path.parts[:3] != ("docs", "99.templates", "02.templates")
        or any(part in {"", ".", ".."} for part in template_path.parts)
    ):
        reject_with_detail(
            "HOOK-DOC-TEMPLATE", f"{profile_id} has an unsafe template path"
        )
    safe_registry_file(resolved_root, template_path, "HOOK-DOC-TEMPLATE")
    return (profile_id, template_path.as_posix())


def build_messages(resolved_root: str, shell_targets: list[str]) -> list[str]:
    manifest_re = re.compile(
        r"(gitops/.*\.ya?ml|infrastructure/.*\.ya?ml|examples/sample-app/.*\.ya?ml|"
        r"examples/.*/gitops/.*\.ya?ml|examples/.*/kubernetes/.*\.ya?ml)$"
    )
    secret_re = re.compile(r"(secret|credential|password|token)", re.IGNORECASE)
    # K32-02: the registry is parsed only when some path can use the route.
    document_routes = (
        load_document_routes(resolved_root)
        if any(needs_document_route(path) for path in paths)
        else ()
    )

    messages: list[str] = []
    for path in paths:
        if manifest_re.search(path):
            messages.append(
                "\n".join(
                    [
                        f"Editing Kubernetes manifest `{path}`.",
                        "- Keep the change GitOps-first: repository review -> ArgoCD reconciliation.",
                        "- Do not introduce plaintext Kubernetes secrets.",
                        "- Run explicit repository QA for manifest and secret-handling validation.",
                    ]
                )
            )
        if secret_re.search(path):
            messages.append(
                "\n".join(
                    [
                        f"File name is secret-adjacent: `{path}`.",
                        "- Never write plaintext secret values.",
                        "- Use ExternalSecret or SealedSecret-style patterns only.",
                    ]
                )
            )
        route = authored_doc_route(path, resolved_root, document_routes)
        if route:
            profile_id, template = route
            route_line = (
                f"- Required template: `{template}`."
                if template.startswith("docs/99.templates/02.templates/")
                else f"- Route note: `{template}`."
            )
            messages.append(
                "\n".join(
                    [
                        f"Editing authored documentation `{path}`.",
                        "- Template-First is mandatory: resolve the route in `docs/99.templates/registry.json`; use `docs/99.templates/README.md` for author guidance.",
                        f"- Registry profile: `{profile_id}`.",
                        route_line,
                        "- New authored docs must use the selected profile's registry-permitted initial status, required template headings, and relationship section.",
                        "- Folder-level adds, moves, or removals require the owning `README.md` to be updated in the same change.",
                        "- Run explicit repository QA for documentation template enforcement.",
                    ]
                )
            )

    for target in shell_targets:
        if (
            manifest_re.search(target)
            or secret_re.search(target)
            or target.endswith(".md")
        ):
            messages.append(
                "\n".join(
                    [
                        f"Shell command writes `{target}`.",
                        "- The structured-tool guard did not see this write; the same"
                        " manifest, secret, and template rules still apply.",
                        "- Prefer a file tool so the route and template check runs, or"
                        " run explicit repository QA after the change.",
                    ]
                )
            )
    return messages


AGENTS_FILE = "AGENTS.md"
# Folder rules supplied to the model per call; a file past this bound is
# named instead, so one write never floods the context.
AGENTS_CONTEXT_MAX_BYTES = 32 * 1024
AGENTS_STATE_DIRECTORY = "hy-home-k8s-agents-md"
AGENTS_STATE_MAX_BYTES = 256 * 1024


def _read_agents_file(root: str, relative: PurePosixPath) -> str | None:
    """Read one folder rule file without following a symlink; None if unsafe."""
    cursor = Path(root)
    try:
        for part in relative.parts[:-1]:
            cursor /= part
            if stat.S_ISLNK(os.lstat(cursor).st_mode):
                return None
        descriptor = os.open(cursor / relative.name, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(descriptor, "rb") as handle:
            status = os.fstat(handle.fileno())
            if not stat.S_ISREG(status.st_mode):
                return None
            data = handle.read(AGENTS_CONTEXT_MAX_BYTES + 1)
        if len(data) > AGENTS_CONTEXT_MAX_BYTES:
            return None
        return data.decode("utf-8")
    except OSError, UnicodeError:
        return None


def _agents_state_path(root: str, session: str) -> Path:
    key = hashlib.sha256(f"{session}\0{root}".encode()).hexdigest()
    return Path(tempfile.gettempdir()) / AGENTS_STATE_DIRECTORY / f"{key}.json"


def _private_directory(directory: Path) -> bool:
    status = os.lstat(directory)
    return (
        stat.S_ISDIR(status.st_mode)
        and status.st_uid == os.geteuid()
        and not stat.S_IMODE(status.st_mode) & 0o077
    )


def _load_agents_state(state: Path) -> dict[str, str]:
    try:
        if not _private_directory(state.parent):
            return {}
        if os.path.getsize(state) > AGENTS_STATE_MAX_BYTES:
            return {}
        supplied = json.loads(state.read_text(encoding="utf-8")).get("supplied", {})
    except TimeoutError:
        raise  # keep the guard deadline
    except Exception:  # noqa: BLE001 - a corrupt state only re-supplies the rules
        return {}
    if not isinstance(supplied, dict):
        return {}
    return {k: v for k, v in supplied.items() if isinstance(v, str)}


def _save_agents_state(state: Path, supplied: dict[str, str]) -> None:
    # Deduplication is a convenience: a state failure never blocks a write.
    try:
        state.parent.mkdir(mode=0o700, exist_ok=True)
        if not _private_directory(state.parent):
            return
        state.write_text(json.dumps({"supplied": supplied}), encoding="utf-8")
    except OSError:
        return


def folder_agents_paths(root: str, targets: list[str]) -> str:
    """Name each target's folder AGENTS.md chain on every write, so a compacted
    session is pointed back to the files even when their text is not resent."""
    lines = []
    for target in targets:
        folders = PurePosixPath(target).parts[:-1]
        chain = [
            (PurePosixPath(*folders[:depth]) / AGENTS_FILE).as_posix()
            for depth in range(1, len(folders) + 1)
        ]
        present = [path for path in chain if os.path.lexists(Path(root) / path)]
        if present:
            lines.append(
                f"Folder agent rules for `{target}`: "
                + ", ".join(f"`{path}`" for path in present)
            )
    return "\n".join(lines)


def folder_agents_context(
    root: str, targets: list[str], session: object
) -> tuple[str, Path | None, dict[str, str]]:
    """Return the folder AGENTS.md text the model has not yet seen this session.

    The root AGENTS.md is the Codex gateway and is excluded: Claude gets the
    common core through CLAUDE.md and Codex loads the root natively."""
    chain: list[PurePosixPath] = []
    for target in targets:
        folders = PurePosixPath(target).parts[:-1]
        for depth in range(1, len(folders) + 1):
            candidate = PurePosixPath(*folders[:depth]) / AGENTS_FILE
            if candidate not in chain:
                chain.append(candidate)
    if not chain:
        return "", None, {}
    session_key = (
        session if isinstance(session, str) and 0 < len(session) <= 256 else ""
    )
    state = _agents_state_path(root, session_key) if session_key else None
    supplied = _load_agents_state(state) if state else {}
    blocks: list[str] = []
    unread: list[str] = []
    used = 0
    changed = False
    for relative in chain:
        if not os.path.lexists(Path(root) / relative):
            continue
        text = _read_agents_file(root, relative)
        if text is None:
            unread.append(relative.as_posix())
            continue
        digest = hashlib.sha256(text.encode()).hexdigest()
        if supplied.get(relative.as_posix()) == digest:
            continue
        block = (
            f"Folder agent rules from `{relative.as_posix()}`; they apply to every "
            f"file below `{relative.parent.as_posix()}/`:\n\n{text.strip()}"
        )
        size = len(block.encode())
        if used + size > AGENTS_CONTEXT_MAX_BYTES:
            unread.append(relative.as_posix())
            continue
        blocks.append(block)
        used += size
        supplied[relative.as_posix()] = digest
        changed = True
    if unread:
        blocks.append(
            "Read these folder agent rules explicitly before this change: "
            + ", ".join(f"`{path}`" for path in unread)
        )
    return "\n\n".join(blocks), (state if changed else None), supplied


def run_surface_selector(resolved_root: str) -> str | None:
    """Run the affected-surface selector over the collected paths.

    The program always comes from the project directory. The resolved root is
    derived from tool input, so it may select data only; letting it select the
    executable would make this guard run code from the tree it is guarding."""
    handle, paths_file = tempfile.mkstemp(suffix=".nul")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(b"".join(path.encode("utf-8") + b"\0" for path in paths))
        completed = subprocess.run(
            (
                "python3",
                "-I",
                os.path.join(project_dir, SELECTOR_RELATIVE_PATH),
                "--root",
                resolved_root,
                "--lane",
                "affected",
                "--paths-file",
                paths_file,
                "--delimiter",
                "nul",
                "--format",
                "json",
            ),
            capture_output=True,
            text=True,
            timeout=SELECTOR_TIMEOUT_SECONDS,
        )
    except subprocess.SubprocessError:
        # A hung or unlaunchable selector is a failure, never a silent pass.
        return "HOOK-SURFACE-SELECTION"
    finally:
        try:
            os.unlink(paths_file)
        except OSError:
            pass
    if completed.returncode == 0:
        return None
    failure = re.search(r"(?m)^\[FAIL\] (SURFACE-[A-Z0-9-]+):", completed.stderr)
    return failure.group(1) if failure else "HOOK-SURFACE-SELECTION"


def read_payload(provider: str) -> str:
    data = sys.stdin.buffer.read(PAYLOAD_MAX_BYTES + 1)
    if len(data) > PAYLOAD_MAX_BYTES:
        # The diagnostic names the limit only; payload text is never echoed.
        reject_with_detail(
            "HOOK-PAYLOAD-LIMIT", f"input exceeds {PAYLOAD_MAX_BYTES} bytes"
        )
    raw = data.decode("utf-8")
    if not raw and provider == "claude":
        # Only the Claude runtime sets this variable. Reading it under another
        # provider would let an unrelated exported value reach the evaluated
        # payload, so the fallback stays bound to the adapter that names it.
        raw = os.environ.get("CLAUDE_TOOL_INPUT", "")
    return raw


def main(argv: list[str] | None = None) -> int:
    global project_dir

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", required=True, choices=PROVIDERS)
    parser.add_argument("--project-dir", default="")
    arguments = parser.parse_args(argv)

    claude = arguments.provider == "claude"
    project_dir = (
        arguments.project_dir
        or (os.environ.get("CLAUDE_PROJECT_DIR", "") if claude else "")
    ).rstrip("/")
    if not project_dir:
        project_dir = (
            git_value(os.getcwd(), "--show-toplevel").rstrip("/") or os.getcwd()
        )

    raw = read_payload(arguments.provider)
    try:
        data = json.loads(raw) if raw else {}
    except TypeError, json.JSONDecodeError:
        reject("HOOK-PAYLOAD-JSON")
    if not isinstance(data, dict):
        reject("HOOK-PAYLOAD-SHAPE")

    if "tool_input" in data and not isinstance(data["tool_input"], dict):
        reject("HOOK-PAYLOAD-SHAPE")
    tool_input = data.get("tool_input", {})

    collect_structured_paths(tool_input)
    command = tool_input.get("command")
    patched = (
        collect_patch_targets(command)
        if is_patch_envelope(data.get("tool_name"), command)
        else False
    )
    shell_targets = [] if patched else collect_shell_targets(command)

    environment_path = (
        os.environ.get("CLAUDE_TOOL_INPUT_FILE_PATH", "") if claude else ""
    )
    if environment_path:
        add_path(environment_path)
    if len(absolute_roots) > 1:
        reject("HOOK-PATH-ROOT")
    if not absolute_roots and shell_targets:
        # A shell write names its own worktree only through absolute targets;
        # when they all sit in one worktree of this repository, admission is
        # judged there, so a request handed off to that worktree is admitted.
        roots = {shell_target_root(target) for target in shell_targets}
        if len(roots) == 1 and "" not in roots:
            absolute_roots.update(roots)
    resolved_root = next(iter(absolute_roots), project_dir)

    for candidate in paths:
        cursor = Path(resolved_root)
        for part in PurePosixPath(candidate).parts:
            cursor /= part
            if cursor.is_symlink():
                reject("HOOK-PATH-SYMLINK")

    # A change the guard sees needs the current request's recorded
    # brief; the first admitted change shows that brief to the user.
    brief = None
    if paths or shell_targets:
        import request_brief

        try:
            brief = request_brief.admit(
                data,
                arguments.provider,
                str(Path(resolved_root).resolve()),
                [*paths, *shell_targets],
            )
        except request_brief.Refusal as refusal:
            reject_with_detail(refusal.code, refusal.detail)

    messages = build_messages(resolved_root, shell_targets)
    if brief:
        messages.insert(0, brief)
    # systemMessage reaches the user only; additionalContext reaches the model.
    try:
        # Claude loads folder AGENTS.md text natively through each folder's
        # CLAUDE.md import; Codex gets it here once per session.
        folder_rules, state, supplied = (
            folder_agents_context(
                resolved_root, [*paths, *shell_targets], data.get("session_id")
            )
            if not claude
            else ("", None, {})
        )
        folder_rules = "\n\n".join(
            part
            for part in (
                folder_agents_paths(resolved_root, [*paths, *shell_targets]),
                folder_rules,
            )
            if part
        )
    except TimeoutError:
        raise  # keep the guard deadline
    except Exception:  # noqa: BLE001 - folder rules must never block a write
        folder_rules, state, supplied = "", None, {}
    model_context = "\n\n".join(part for part in (*messages, folder_rules) if part)
    output: dict[str, object] = {}
    if messages:
        output["systemMessage"] = "\n\n".join(messages)
    if model_context:
        output["hookSpecificOutput"] = {
            "hookEventName": "PreToolUse",
            "additionalContext": model_context,
        }
    if output:
        print(json.dumps(output))

    failure = run_surface_selector(resolved_root) if paths else None
    if failure:
        # A blocking exit shows the model stderr only, so the reason goes there.
        reject_with_detail(
            "HOOK-SURFACE-SELECTION",
            f"{failure}: affected-surface contract rejected a structured edit; "
            "inspect the registered route or profile before editing",
        )
    # Record delivery only for a write the guard let through.
    if state is not None:
        try:
            _save_agents_state(state, supplied)
        except TimeoutError:
            raise  # keep the guard deadline
        except Exception:  # noqa: BLE001 - a state failure never blocks
            pass
    return 0


def guarded_main(argv: list[str] | None = None) -> int:
    """Run the guard so that any unexpected failure blocks with a reason.

    Both runtimes treat only exit 2 as blocking; an uncaught exception would
    exit 1 and let the call through, and a hook the runtime kills at its
    registered timeout does not block either. A deadline below that timeout
    therefore turns a hung probe into a controlled rejection."""

    def expire(signum, frame):
        raise TimeoutError

    previous = signal.signal(signal.SIGALRM, expire)
    signal.alarm(GUARD_DEADLINE_SECONDS)
    try:
        code = main(argv)
    except SystemExit as stop:
        code = stop.code if isinstance(stop.code, int) else 2
    except TimeoutError:
        print(
            "[FAIL] HOOK-TIMEOUT: the write guard exceeded its deadline",
            file=sys.stderr,
        )
        return 2
    except Exception as error:  # noqa: BLE001 - every failure must block
        print(f"[FAIL] HOOK-INTERNAL: {type(error).__name__}", file=sys.stderr)
        return 2
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
    return 0 if code == 0 else 2


if __name__ == "__main__":
    raise SystemExit(guarded_main())
