"""Current executable-reference ownership; historical records are not checked."""

from __future__ import annotations

import json
import re
import stat
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .repository.bounded_io import read_text


_SEGMENT = r"[A-Za-z0-9_](?:[A-Za-z0-9_.-]*[A-Za-z0-9_])?"
_SCRIPT_REFERENCE = re.compile(
    rf"(?<![A-Za-z0-9_./-])(?:\./)?"
    rf"(?P<path>(?:(?:\.agents/skills/{_SEGMENT}/)?scripts/|\.agents/evaluations/)(?:{_SEGMENT}/)*{_SEGMENT})"
    rf"(?![A-Za-z0-9_./-])"
)
_DOCUMENT_REGISTRY = (
    Path(__file__).resolve().parents[2] / "docs/99.templates/registry.json"
)
_DOCUMENT_REGISTRY_MAX_BYTES = 8 * 1024 * 1024


def terminal_statuses_from_registry(registry: Mapping[str, object]) -> frozenset[str]:
    """Every state a document registry lifecycle domain marks terminal."""

    domains = registry.get("lifecycle_domains")
    if not isinstance(domains, list) or not domains:
        raise ValueError("document registry has no lifecycle domains")
    return frozenset(
        state
        for domain in domains
        for state, kind in domain["states"].items()
        if kind == "terminal"
    )


# A document in a terminal state records history, so its script references are
# not checked: the repository keeps no history to recover a retired script from.
# An accepted ADR stays current in its domain but is kept here deliberately: its
# decision is a past record.
_TERMINAL_STATUSES = terminal_statuses_from_registry(
    json.loads(read_text(_DOCUMENT_REGISTRY, max_bytes=_DOCUMENT_REGISTRY_MAX_BYTES))
) | {"accepted"}


@dataclass(frozen=True, order=True)
class ExecutableReferenceDiagnostic:
    """One path-only executable-reference failure."""

    code: str
    source: PurePosixPath
    target: PurePosixPath

    def __str__(self) -> str:
        return f"{self.code} source={self.source} target={self.target}"


def executable_suffixes_from_registry(registry: object) -> frozenset[str]:
    """Derive executable suffixes from the current routing graph's argv paths."""

    if not isinstance(registry, Mapping):
        raise ValueError("validation registry must be an object")
    validators = registry.get("validators")
    if not isinstance(validators, list):
        raise ValueError("validation registry validators must be a list")

    suffixes: set[str] = set()
    for validator in validators:
        if not isinstance(validator, Mapping):
            raise ValueError("validation registry validator must be an object")
        argv = validator.get("argv")
        if not isinstance(argv, list) or not all(
            isinstance(item, str) for item in argv
        ):
            raise ValueError("validation registry argv must be a string list")
        for token in argv:
            if not token.startswith("scripts/"):
                continue
            path = PurePosixPath(token)
            if path.suffix:
                suffixes.add(path.suffix)
    if not suffixes:
        raise ValueError("validation registry has no script executable suffixes")
    return frozenset(suffixes)


def _frontmatter_status(text: str) -> str:
    if not text.startswith("---\n"):
        return ""
    closing = text.find("\n---\n", 4)
    if closing < 0:
        return ""
    for line in text[4:closing].splitlines():
        match = re.fullmatch(r"status:\s*['\"]?([a-z][a-z0-9-]*)['\"]?\s*", line)
        if match is not None:
            return match.group(1)
    return ""


def _source_kind(path: PurePosixPath, text: str) -> str:
    if (
        path == PurePosixPath("docs/98.archive")
        or PurePosixPath("docs/98.archive") in path.parents
    ):
        return "sealed"
    if (
        path == PurePosixPath("docs/90.references")
        or PurePosixPath("docs/90.references") in path.parents
    ):
        return "historical"
    if path == PurePosixPath("CHANGELOG.md"):
        # Release notes record history; their commands may be retired since.
        return "historical"
    status = _frontmatter_status(text)
    if (
        path == PurePosixPath("docs/03.specs")
        or PurePosixPath("docs/03.specs") in path.parents
    ):
        return "historical" if status in _TERMINAL_STATUSES else "proposal"
    return "historical" if status in _TERMINAL_STATUSES else "current"


def _reference_targets(
    text: str, executable_suffixes: frozenset[str], source: PurePosixPath
) -> tuple[PurePosixPath, ...]:
    targets = set()
    for match in _SCRIPT_REFERENCE.finditer(text):
        target = PurePosixPath(match.group("path"))
        if target.suffix not in executable_suffixes:
            continue
        if (
            source.parts[:2] in {(".agents", "skills"), (".claude", "skills")}
            and text[max(0, match.start() - 2) : match.start()] == "]("
            and target.parts[0] == "scripts"
        ):
            target = source.parent / target
        targets.add(target)
    return tuple(sorted(targets, key=PurePosixPath.as_posix))


def _tracked_regular_file(
    root: Path,
    target: PurePosixPath,
    tracked_paths: frozenset[PurePosixPath],
) -> bool:
    if target not in tracked_paths:
        return False
    try:
        return stat.S_ISREG((root / target).lstat().st_mode)
    except OSError:
        return False


def validate_current_executable_references(
    root: Path,
    *,
    tracked_paths: frozenset[PurePosixPath],
    source_texts: Mapping[PurePosixPath, str],
    executable_suffixes: frozenset[str],
) -> tuple[ExecutableReferenceDiagnostic, ...]:
    """Validate the script references of current sources; history is not checked."""

    if not executable_suffixes or any(
        not suffix.startswith(".") for suffix in executable_suffixes
    ):
        raise ValueError("executable suffixes must be non-empty dotted values")

    diagnostics: list[ExecutableReferenceDiagnostic] = []
    for source in sorted(source_texts, key=PurePosixPath.as_posix):
        text = source_texts[source]
        kind = _source_kind(source, text)
        if kind in {"proposal", "sealed", "data", "historical"}:
            continue
        for target in _reference_targets(text, executable_suffixes, source):
            if _tracked_regular_file(root, target, tracked_paths):
                continue
            diagnostics.append(
                ExecutableReferenceDiagnostic("EXECUTABLE-CURRENT", source, target)
            )
    return tuple(sorted(diagnostics))
