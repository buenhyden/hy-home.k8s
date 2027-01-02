#!/usr/bin/env python3
"""Run contract-approved repository-static validators for a NUL path set."""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import importlib.util
import json
import math
import os
import pwd
import re
import select
import selectors
import signal
import shutil
import stat
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, BinaryIO, IO, cast
from collections.abc import MutableMapping, Mapping, Sequence


LOCAL_LANES = ("affected", "staged")
TRUSTED_SEARCH_DIRECTORIES = (
    "/usr/local/sbin",
    "/usr/local/bin",
    "/usr/sbin",
    "/usr/bin",
    "/sbin",
    "/bin",
)
QUALITY_SUCCESS_MARKER = "[PASS] repository quality gates passed"
PLATFORM_REPORT_LIMIT_BYTES = 64 * 1024
PLATFORM_REPORT_MAX_ROWS = 256
PLATFORM_DEPTHS = frozenset(
    ("syntax", "render", "schema-policy", "product-semantic", "live-observation")
)
PLATFORM_FALLBACKS = frozenset(
    (
        "none",
        "external-crd-schema-unavailable",
        "no-pinned-schema",
        "operator-chart-render",
        "operator-live-check",
        "pre-commit-check-yaml",
        "separate-required-gate",
        "not-applicable",
    )
)
PLATFORM_BLOCKING_RESULTS = frozenset(("FAIL", "UNSUPPORTED"))
PLATFORM_APPLICATION_TARGET = re.compile(r"Application/[a-z0-9][a-z0-9.-]{0,252}")
GITLEAKS_EXECUTABLE_ENV = "HY_HOME_K8S_GITLEAKS_EXECUTABLE"
CONFTEST_EXECUTABLE_ENV = "HY_HOME_K8S_CONFTEST_EXECUTABLE"
VALIDATOR_TIMEOUT_SECONDS = 1_200.0
VALIDATOR_STDOUT_LIMIT_BYTES = 4 * 1024 * 1024
VALIDATOR_STDERR_LIMIT_BYTES = 1 * 1024 * 1024
VALIDATOR_CLEANUP_SECONDS = 2.0
VALIDATOR_ESCAPE_REPORT_LIMIT = 8
VALIDATOR_PIPE_POLL_SECONDS = 0.05
# A helper such as the multiprocessing resource tracker leaves just after its
# parent. Only a process that still holds a pipe after this time is a failure.
VALIDATOR_PIPE_SETTLE_SECONDS = 1.0
VALIDATOR_READ_CHUNK_BYTES = 64 * 1024
CHANGED_DOCUMENT_ARG_MAX_COUNT = 512
CHANGED_DOCUMENT_ARG_MAX_BYTES = 64 * 1024
CHANGED_DOCUMENT_SINGLE_ARG_MAX_BYTES = 16 * 1024
VALIDATOR_OWNED_PROCESS_POLL_SECONDS = 0.01
PR_GET_CHILD_SUBREAPER = 37
PR_SET_CHILD_SUBREAPER = 36
_INTERRUPT_SIGNALS = tuple(
    sig
    for sig in (
        getattr(signal, "SIGINT", None),
        getattr(signal, "SIGTERM", None),
        getattr(signal, "SIGHUP", None),
        getattr(signal, "SIGQUIT", None),
    )
    if sig is not None
)
_PROCESS_OWNERSHIP_LOCK = threading.Lock()


def system_tool_candidates(name: str) -> tuple[Path, ...]:
    """Return the fixed system locations one trusted tool may occupy."""

    return tuple(Path(directory) / name for directory in TRUSTED_SEARCH_DIRECTORIES)


@dataclass(frozen=True)
class StreamObservation:
    """Bounded internal bytes plus non-secret metadata for one child pipe."""

    observed_bytes: int
    sha256: str
    retained: bytes = field(repr=False)
    complete: bool = True


@dataclass(frozen=True)
class BoundedCommandResult:
    """Result of one finite, process-group-isolated validator execution."""

    status: str
    returncode: int | None
    stdout: StreamObservation
    stderr: StreamObservation
    cleanup_complete: bool
    # Identities of owned descendants that held a foreign process group when
    # the leader exited.  Empty for every other outcome, so a passing gate's
    # observation is unchanged.
    escaped_descendants: tuple[tuple[int, int, str, str], ...] = ()


class _StreamAccumulator:
    def __init__(self, limit_bytes: int):
        self.limit_bytes = limit_bytes
        self.observed_bytes = 0
        self.retained = bytearray()
        self.digest = hashlib.sha256()

    def add(self, payload: bytes) -> bool:
        """Add one bounded read and return whether the stream exceeded its limit."""

        self.observed_bytes += len(payload)
        self.digest.update(payload)
        remaining = max(0, self.limit_bytes - len(self.retained))
        if remaining:
            self.retained.extend(payload[:remaining])
        return self.observed_bytes > self.limit_bytes

    def result(self, *, complete: bool) -> StreamObservation:
        return StreamObservation(
            observed_bytes=self.observed_bytes,
            sha256=self.digest.hexdigest(),
            retained=bytes(self.retained),
            complete=complete,
        )


def load_contract_module():
    module_path = Path(__file__).with_name("validate-affected-surfaces.py")
    spec = importlib.util.spec_from_file_location(
        "affected_surface_contract", module_path
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load affected-surface contract from {module_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def encoded(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True)


def result_line(
    status: str,
    identifier: str,
    *,
    command: Sequence[str],
    tool: str,
    scope: str,
    limitation: str,
    evidence: str,
) -> str:
    return (
        f"[{status}] {identifier} command={encoded(list(command))} "
        f"tool={encoded(tool)} scope={encoded(scope)} "
        f"limitation={encoded(limitation)} evidence={encoded(evidence)}"
    )


def platform_result_line(
    row: Mapping[str, str], identifier: str, lane: str, scope: str, evidence: str
) -> str:
    """Expose only validated, non-secret metadata from an opted-in platform gate."""
    return (
        f"[{row['result']}] {identifier}-depth "
        f"target={encoded(row['target'])} depth={encoded(row['depth'])} "
        f"tool={encoded(row['tool'])} toolVersion={encoded(row['toolVersion'])} "
        f"fallback={encoded(row['fallback'])} lane={encoded(lane)} "
        f"scope={encoded(scope)} evidence={encoded(evidence)}"
    )


def _platform_scope(root: Path):
    source = root / "scripts/validation/platform/assurance.py"
    spec = importlib.util.spec_from_file_location("_scoped_platform_report", source)
    if spec is None or spec.loader is None:
        raise ValueError("platform scope reader unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def parse_platform_report(
    payload: bytes, root: Path, *, changed_paths: Sequence[str] | None = None
) -> list[dict[str, str]]:
    """Validate a bounded closed report before any child-supplied text is printed."""
    if not payload or len(payload) > PLATFORM_REPORT_LIMIT_BYTES:
        raise ValueError("platform report has invalid size")

    def unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("platform report has duplicate keys")
            result[key] = value
        return result

    try:
        report = json.loads(payload.decode("utf-8"), object_pairs_hook=unique_pairs)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("platform report is not UTF-8 JSON") from exc
    if (
        type(report) is not dict
        or set(report) != {"version", "results"}
        or type(report["version"]) is not int
        or report["version"] != 2
        or type(report["results"]) is not list
        or not (0 if changed_paths is not None else 1)
        <= len(report["results"])
        <= PLATFORM_REPORT_MAX_ROWS
    ):
        raise ValueError("platform report envelope is invalid")

    allowed_roots = {
        path.parent.relative_to(root).as_posix()
        for path in root.glob("gitops/**/kustomization.yaml")
        if path.is_file()
    }
    sample = root / "examples/sample-app/kustomization.yaml"
    if sample.is_file():
        allowed_roots.add("examples/sample-app")
    if changed_paths is not None:
        module = _platform_scope(root)
        allowed_roots = {
            path.as_posix() for path in module.affected_roots(root, list(changed_paths))
        }
    rows: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    base_results: dict[str, dict[str, str]] = {}
    schema_roots: set[str] = set()
    fields = {"target", "depth", "tool", "toolVersion", "fallback", "result"}
    for row in report["results"]:
        if (
            type(row) is not dict
            or set(row) != fields
            or any(type(value) is not str for value in row.values())
        ):
            raise ValueError("platform report row is invalid")
        target = row["target"]
        base, separator, gvk = target.partition("#")
        if (
            len(target) > 256
            or base not in allowed_roots
            or (
                separator
                and not (
                    re.fullmatch(
                        r"(?:[a-z0-9][a-z0-9.-]*/)?v[0-9][A-Za-z0-9]*:[A-Z][A-Za-z0-9]*",
                        gvk,
                    )
                    if row["depth"] == "schema-policy"
                    else row["depth"] == "render"
                    and PLATFORM_APPLICATION_TARGET.fullmatch(gvk)
                )
            )
            or row["depth"] not in PLATFORM_DEPTHS
            or not re.fullmatch(r"[A-Za-z][A-Za-z0-9._-]{0,63}", row["tool"])
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+_-]{0,63}", row["toolVersion"])
            or row["fallback"] not in PLATFORM_FALLBACKS
            or (row["fallback"] == "pre-commit-check-yaml" and row["depth"] != "syntax")
            or row["result"]
            not in {
                "PASS",
                "FAIL",
                "DEFER",
                "NOT_APPLICABLE",
                "SKIPPED",
                "UNSUPPORTED",
            }
            or (separator and row["depth"] not in {"schema-policy", "render"})
            or (
                separator
                and row["depth"] == "render"
                and (
                    row["result"] != "DEFER"
                    or row["tool"] != "none"
                    or row["toolVersion"] != "none"
                    or row["fallback"] != "operator-chart-render"
                )
            )
            or (
                row["fallback"] == "operator-chart-render"
                and not (separator and row["depth"] == "render")
            )
            or (
                row["result"] in {"SKIPPED", "UNSUPPORTED"}
                and (
                    row["depth"] != "schema-policy"
                    or row["tool"] != "none"
                    or row["toolVersion"] != "none"
                    or row["fallback"]
                    != (
                        "external-crd-schema-unavailable"
                        if row["result"] == "SKIPPED"
                        else "no-pinned-schema"
                    )
                )
            )
            or (
                row["fallback"] == "no-pinned-schema" and row["result"] != "UNSUPPORTED"
            )
            or (not separator and row["depth"] == "schema-policy")
            or (
                not separator
                and row["depth"] == "render"
                and row["result"] not in {"PASS", "FAIL"}
            )
            or (
                not separator
                and row["depth"] in {"syntax", "live-observation"}
                and (
                    row["result"] != "DEFER"
                    or row["tool"] != "none"
                    or row["toolVersion"] != "none"
                    or row["fallback"]
                    != (
                        "pre-commit-check-yaml"
                        if row["depth"] == "syntax"
                        else "operator-live-check"
                    )
                )
            )
            or (row["result"] == "PASS" and row["fallback"] != "none")
            or (row["result"] == "PASS" and "none" in (row["tool"], row["toolVersion"]))
            or (row["result"] == "DEFER" and row["fallback"] == "none")
            or (
                row["result"] == "NOT_APPLICABLE"
                and (
                    base != "examples/sample-app"
                    or separator
                    or row["depth"] != "product-semantic"
                    or row["tool"] != "none"
                    or row["toolVersion"] != "none"
                    or row["fallback"] != "not-applicable"
                )
            )
            or (target, row["depth"]) in seen
        ):
            raise ValueError("platform report row violates the closed contract")
        seen.add((target, row["depth"]))
        if separator:
            if row["depth"] == "schema-policy":
                schema_roots.add(base)
        else:
            base_results.setdefault(base, {})[row["depth"]] = row["result"]
        rows.append(row)
    if (not allowed_roots and changed_paths is None) or set(
        base_results
    ) != allowed_roots:
        raise ValueError("platform report omits a Kustomize root")
    for base, depths in base_results.items():
        if not {"syntax", "render", "live-observation"} <= depths.keys():
            raise ValueError("platform report omits a required depth")
        if depths["render"] == "PASS" and (
            "product-semantic" not in depths or base not in schema_roots
        ):
            raise ValueError("platform report omits post-render evidence")
    return rows


def bounded_metadata(label: str, value: str) -> str:
    payload = value.encode("utf-8", errors="replace")
    return (
        f"{label}_bytes={len(payload)};"
        f"{label}_sha256={hashlib.sha256(payload).hexdigest()}"
    )


def stream_metadata(label: str, stream: StreamObservation) -> str:
    return ";".join(
        (
            f"{label}_bytes={stream.observed_bytes}",
            f"{label}_sha256={stream.sha256}",
            f"{label}_complete={str(stream.complete).lower()}",
        )
    )


def _escape_report_token(name: str) -> str:
    """Keep a process name inside the delimited grammar it is reported in."""

    return (
        "".join(
            character if character.isalnum() or character in "._-" else "?"
            for character in name
        )
        or "unknown"
    )


def observation(completed: BoundedCommandResult) -> str:
    if completed.status == "completed":
        status = "completed" if completed.returncode == 0 else "failed"
    else:
        status = completed.status
    returncode = (
        "unknown" if completed.returncode is None else str(completed.returncode)
    )
    fields = [
        f"status={status}",
        f"rc={returncode}",
        stream_metadata("stdout", completed.stdout),
        stream_metadata("stderr", completed.stderr),
        f"cleanup_complete={str(completed.cleanup_complete).lower()}",
    ]
    if completed.escaped_descendants:
        fields.append(
            "escaped="
            + ",".join(
                f"{pid}:{group}:{_escape_report_token(name)}"
                f":{_escape_report_token(state)}"
                for pid, group, name, state in completed.escaped_descendants
            )
        )
    return ";".join(fields)


def trusted_search_path() -> str:
    """Build one fixed absolute PATH without caller-controlled search entries."""

    directories: list[str] = []
    for raw_path in TRUSTED_SEARCH_DIRECTORIES:
        try:
            resolved = Path(raw_path).resolve(strict=True)
        except OSError:
            continue
        value = resolved.as_posix()
        if resolved.is_dir() and value not in directories:
            directories.append(value)
    return os.pathsep.join(directories)


def validate_trusted_tool_candidate(
    candidate: Path,
    root: Path,
    *,
    owner_uid: int,
    required_chain: Sequence[Path],
    name: str = "gitleaks",
) -> bool:
    """Validate one exact non-search-path tool candidate without dereference."""

    candidate = Path(candidate)
    root = Path(root)
    if (
        not candidate.is_absolute()
        or candidate.name != name
        or not required_chain
        or candidate.parent != required_chain[-1]
        or candidate.is_relative_to(root)
        or candidate.is_relative_to(Path("/tmp"))
    ):
        return False

    try:
        effective_uid = os.geteuid()
        effective_groups = frozenset((*os.getgroups(), os.getegid()))
    except OSError:
        return False

    def can_execute(metadata: os.stat_result, *, directory: bool) -> bool:
        if effective_uid == 0:
            return directory or bool(metadata.st_mode & 0o111)
        if metadata.st_uid == effective_uid:
            execute_bit = stat.S_IXUSR
        elif metadata.st_gid in effective_groups:
            execute_bit = stat.S_IXGRP
        else:
            execute_bit = stat.S_IXOTH
        return bool(metadata.st_mode & execute_bit)

    for directory in required_chain:
        try:
            metadata = os.lstat(directory)
        except OSError:
            return False
        if (
            stat.S_ISLNK(metadata.st_mode)
            or not stat.S_ISDIR(metadata.st_mode)
            or metadata.st_uid != owner_uid
            or metadata.st_mode & 0o022
            or not can_execute(metadata, directory=True)
        ):
            return False

    try:
        metadata = os.lstat(candidate)
    except OSError:
        return False
    return (
        not stat.S_ISLNK(metadata.st_mode)
        and stat.S_ISREG(metadata.st_mode)
        and metadata.st_uid == owner_uid
        and not metadata.st_mode & 0o022
        and can_execute(metadata, directory=False)
    )


def secure_tool_executable(root: Path, name: str) -> str | None:
    """Return the first exact secure system or passwd-home candidate for a tool."""

    for candidate in system_tool_candidates(name):
        if validate_trusted_tool_candidate(
            candidate,
            root,
            owner_uid=0,
            required_chain=(candidate.parent,),
            name=name,
        ):
            return candidate.as_posix()

    try:
        account = pwd.getpwuid(os.geteuid())
    except KeyError, OSError:
        return None
    home = Path(account.pw_dir)
    candidate = home / ".local" / "bin" / name
    if validate_trusted_tool_candidate(
        candidate,
        root,
        owner_uid=account.pw_uid,
        required_chain=(home, home / ".local", home / ".local" / "bin"),
        name=name,
    ):
        return candidate.as_posix()
    return None


def secure_gitleaks_executable(root: Path) -> str | None:
    """Return the exact secure Gitleaks candidate, or None."""

    return secure_tool_executable(root, "gitleaks")


def secure_conftest_executable(root: Path) -> str | None:
    """Return the exact secure Conftest candidate, or None."""

    return secure_tool_executable(root, "conftest")


def pre_commit_toolchain_caches(pre_commit_home: Path) -> dict[str, str]:
    """Name each hook toolchain cache under the account-owned hook directory.

    Hook environments that build from source ask their toolchain for a cache
    below `HOME`, and `HOME` is deliberately unreachable here so no ambient
    startup state is read. A warm cache never reaches that code, so a cold one
    would otherwise fail the whole gate at `mkdir /nonexistent`. These stay
    inside the directory pre-commit already owns rather than reopening `HOME`.
    """

    toolchains = pre_commit_home / "toolchains"
    return {
        "CARGO_HOME": str(toolchains / "cargo"),
        "GOCACHE": str(toolchains / "go-build"),
        "GOPATH": str(toolchains / "go"),
        "XDG_CACHE_HOME": str(toolchains / "xdg"),
        "npm_config_cache": str(toolchains / "npm"),
    }


def closed_subprocess_environment() -> dict[str, str]:
    """Return the complete validator environment; ambient startup state is absent."""

    return {
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_TERMINAL_PROMPT": "0",
        "HOME": "/nonexistent",
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "NO_COLOR": "1",
        "PATH": trusted_search_path(),
        "PYTHONNOUSERSITE": "1",
        "TZ": "UTC",
    }


def resolve_tool(token: str, root: Path) -> str | None:
    """Preserve the invoking Python and ignore ambient PATH for other tools."""
    del root
    if token == "python3":
        return os.path.abspath(sys.executable)
    found = shutil.which(token, path=trusted_search_path())
    if found is not None:
        return os.path.abspath(found)
    return None


_UNITTEST_CASE = re.compile(
    r"^(?:FAIL|ERROR): "
    r"(?P<method>test_[A-Za-z0-9_]{1,95}) "
    r"\((?P<target>tests(?:\.[A-Za-z_][A-Za-z0-9_]{0,63})+\."
    r"[A-Za-z_][A-Za-z0-9_]{0,63})\.(?P=method)\)(?: .*)?$",
    re.ASCII,
)
_UNITTEST_FIXTURE = re.compile(
    r"^ERROR: (?P<fixture>setUpClass|tearDownClass|setUpModule|tearDownModule) "
    r"\((?P<target>tests(?:\.[A-Za-z_][A-Za-z0-9_]{0,63}){1,8})\)$",
    re.ASCII,
)
_UNITTEST_IMPORT = re.compile(
    r"^ERROR: (?P<name>[A-Za-z_][A-Za-z0-9_]{0,63}) "
    r"\(unittest\.loader\._FailedTest\.(?P=name)\)$",
    re.ASCII,
)
_UNITTEST_TERMINAL = re.compile(r"^FAILED \((?P<counts>[^)]{1,160})\)$", re.ASCII)
_UNITTEST_COUNT = re.compile(
    r"(?:failures|errors|skipped|expected failures|unexpected successes)=[0-9]{1,7}\Z",
    re.ASCII,
)


def _unittest_failure_identity(line: str) -> tuple[str, str] | None:
    case = _UNITTEST_CASE.fullmatch(line)
    if case is not None:
        module, class_name = case["target"].rsplit(".", 1)
        return module, f"{module}.{class_name}.{case['method']}"
    fixture = _UNITTEST_FIXTURE.fullmatch(line)
    if fixture is not None:
        target = fixture["target"]
        name = fixture["fixture"]
        if name.endswith("Class"):
            if target.count(".") < 2:
                return None
            module, _ = target.rsplit(".", 1)
        else:
            module = target
        return module, f"{target}.{name}"
    failed_import = _UNITTEST_IMPORT.fullmatch(line)
    if failed_import is not None:
        return "unittest.loader", f"unittest.loader._FailedTest.{failed_import['name']}"
    return None


def _unittest_failure_summary(payload: str) -> str | None:
    """Show bounded test identities and terminal counts, never assertion text."""

    groups: dict[str, int] = {}
    identifiers: list[str] = []
    terminal = ""
    for line in payload.splitlines():
        # A subtest's values can make the line long; only its name is read.
        line = line[:512]
        finished = _UNITTEST_TERMINAL.fullmatch(line)
        if finished:
            parts = finished["counts"].split(", ")
            if parts and all(_UNITTEST_COUNT.fullmatch(part) for part in parts):
                terminal = ",".join(parts)
            continue
        identity = _unittest_failure_identity(line)
        if identity is None:
            continue
        module, identifier = identity
        groups[module] = groups.get(module, 0) + 1
        identifiers.append(identifier)
    if not identifiers:
        return None
    # One name per test: its subtests would push the other tests out.
    identifiers = list(dict.fromkeys(identifiers))
    if not terminal:
        terminal = "terminal-counts-unavailable"
    module_rows = [f"{name}:{count}" for name, count in groups.items()]
    prefix = f"unittest FAILED ({terminal}); modules="
    kept_modules: list[str] = []
    for row in module_rows[:12]:
        if len(prefix) + len(",".join((*kept_modules, row))) + 24 > 1022:
            break
        kept_modules.append(row)
    summary = prefix + ",".join(kept_modules)
    if len(kept_modules) < len(module_rows):
        summary += f"; other_modules={len(module_rows) - len(kept_modules)}"
    summary += "; ids="
    kept_ids: list[str] = []
    for identifier in identifiers[:32]:
        candidate = ",".join((*kept_ids, identifier))
        if len(summary) + len(candidate) + 24 > 1022:
            break
        kept_ids.append(identifier)
    summary += ",".join(kept_ids)
    if len(kept_ids) < len(identifiers):
        summary += f"; omitted_ids={len(identifiers) - len(kept_ids)}"
    return summary[:1022]


PLATFORM_FINDING_LIMIT = 8
_PLATFORM_FINDING = re.compile(
    r"INGRESS(?:_[A-Z]{2,16}){1,3} (?:[a-z0-9-]{1,63}/)?[a-z0-9-]{1,63}"
    r"|PLATFORM_REFUSED [A-Za-z][A-Za-z ,/-]{2,80}(?:: gitops/[A-Za-z0-9._/-]{1,200})?",
    re.ASCII,
)


def platform_findings(stderr: StreamObservation) -> str:
    """Release only lines that are exactly a finding or a refusal cause."""
    found = dict.fromkeys(
        line
        for line in stderr.retained.decode("utf-8", errors="replace").splitlines()
        if _PLATFORM_FINDING.fullmatch(line)
    )
    if not found:
        return ""
    summary = ";findings=" + ",".join(list(found)[:PLATFORM_FINDING_LIMIT])
    omitted = len(found) - PLATFORM_FINDING_LIMIT
    return summary + (f";omitted_findings={omitted}" if omitted > 0 else "")


_TOKEN_SHAPE = re.compile(
    r"(?<![A-Za-z0-9])(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+|sk-[A-Za-z0-9_-]+)\b"
)


def failure_snippet(completed: BoundedCommandResult) -> str:
    """Escape bounded diagnostics and redact common secret-bearing fields."""
    payload = "\n".join(
        stream.retained.decode("utf-8", errors="replace")
        for stream in (completed.stderr, completed.stdout)
        if stream.retained
    )
    # Before redaction, which would cut a test name that ends in "token" or
    # "secret". The summary holds only test identities and counts.
    unittest_summary = _unittest_failure_summary(payload)
    if unittest_summary is not None:
        return encoded(_TOKEN_SHAPE.sub("[REDACTED]", unittest_summary))
    payload = re.sub(
        r"(?is)-----BEGIN [^-]*PRIVATE KEY-----.*?(?:-----END [^-]*PRIVATE KEY-----|$)",
        "[REDACTED KEY]",
        payload,
    )
    payload = re.sub(
        r"(?i)(authorization|password|passwd|token|secret|api[_-]?key)([\s\"']*[:=][\s\"']*|\s+)([^\s,;]+)",
        r"\1=[REDACTED]",
        payload,
    )
    payload = _TOKEN_SHAPE.sub("[REDACTED]", payload)
    hook_ids: list[str] = []
    exit_codes: list[str] = []
    rules: list[str] = []
    modified = False
    for line in payload.splitlines():
        # Only the fixed selected-style rule ID is released, never its message.
        rule = re.match(r"((?:NON)?STYLE(?:-[A-Z]{1,24}){1,3}): ", line, re.ASCII)
        if rule and rule[1] not in rules and len(rules) < 4:
            rules.append(rule[1])
        hook = re.fullmatch(r"- hook id: ([a-z][a-z0-9-]{0,63})", line, re.ASCII)
        if hook and hook[1] not in hook_ids and len(hook_ids) < 8:
            hook_ids.append(hook[1])
        exit_code = re.fullmatch(r"- exit code: ([0-9]{1,3})", line, re.ASCII)
        if exit_code and exit_code[1] not in exit_codes and len(exit_codes) < 8:
            exit_codes.append(exit_code[1])
        modified |= line == "- files were modified by this hook"
    if hook_ids or exit_codes or modified or rules:
        fields = [*(f"rule={value}" for value in rules)]
        fields.extend(f"- hook id: {value}" for value in hook_ids)
        fields.extend(f"- exit code: {value}" for value in exit_codes)
        if modified:
            fields.append("modified=true")
        return encoded(("pre-commit failed; " + "; ".join(fields))[:1022])
    return encoded("validation failed; details withheld")


def exact_success_marker_count(stdout: str | bytes, marker: str) -> int:
    """Count exact complete success-marker lines without exposing child output."""

    if isinstance(stdout, bytes):
        try:
            stdout = stdout.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            return 0
    return sum(line == marker for line in stdout.splitlines())


def _close_pipe(pipe: IO[bytes] | None) -> bool:
    """Close one pipe without letting an ordinary close failure escape."""

    if pipe is None:
        return True
    try:
        pipe.close()
    except Exception:
        return False
    return True


def _close_selector(
    selector: selectors.BaseSelector,
) -> tuple[bool, BaseException | None]:
    """Close a selector after child cleanup and defer asynchronous exceptions."""

    try:
        selector.close()
    except Exception:
        return False, None
    except BaseException as exc:
        return False, exc
    return True, None


def _leader_exited_without_reap(process: subprocess.Popen[bytes]) -> bool:
    """Observe direct-child exit while retaining its PID/process-group identity."""

    flags = os.WEXITED | os.WNOHANG | os.WNOWAIT
    return os.waitid(os.P_PID, process.pid, flags) is not None


def _recorded_returncode(process: subprocess.Popen[bytes]) -> int | None:
    """Read only Popen's recorded state; polling here would reap the leader."""

    return getattr(process, "returncode", None)


def _remaining_seconds(deadline: float) -> float:
    return max(0.0, deadline - time.monotonic())


def _task_children(pid: int) -> set[int] | None:
    """Read kernel-maintained direct children when CONFIG_PROC_CHILDREN is enabled."""
    if pid <= 0:
        return None
    task_dir = Path("/proc") / str(pid) / "task"
    children: set[int] = set()
    try:
        entries = os.scandir(task_dir)
    except OSError:
        return None
    found_any = False
    with entries:
        for entry in entries:
            if not entry.name.isdecimal():
                continue
            try:
                raw = (task_dir / entry.name / "children").read_bytes()
            except OSError:
                return None
            found_any = True
            for token in raw.split():
                if token.isdigit():
                    children.add(int(token))
    return children if found_any else None


def _status_ppid(pid: int) -> int | None:
    try:
        with open(f"/proc/{pid}/stat", "rb") as handle:
            data = handle.read(256)
        close_paren = data.rfind(b")")
        if close_paren > 0:
            fields = data[close_paren + 2 :].split(None, 2)
            if len(fields) >= 2:
                return int(fields[1])
    except (
        FileNotFoundError,
        ProcessLookupError,
        PermissionError,
        OSError,
        ValueError,
    ):
        return None
    return None


def _direct_child_pids() -> set[int]:
    parent_pid = os.getpid()
    direct = _task_children(parent_pid)
    if direct is not None:
        return direct
    children: set[int] = set()
    try:
        entries = os.scandir("/proc")
    except OSError:
        return children
    with entries:
        for entry in entries:
            if not entry.name.isdecimal():
                continue
            pid = int(entry.name)
            if _status_ppid(pid) == parent_pid:
                children.add(pid)
    return children


def _process_children_map() -> dict[int, set[int]]:
    children: dict[int, set[int]] = {}
    try:
        entries = os.scandir("/proc")
    except OSError:
        return children
    with entries:
        for entry in entries:
            if not entry.name.isdecimal():
                continue
            pid = int(entry.name)
            ppid = _status_ppid(pid)
            if ppid is not None:
                children.setdefault(ppid, set()).add(pid)
    return children


def _discover_owned_pids(
    leader_pid: int, baseline_direct_children: set[int]
) -> set[int]:
    """Find the leader, its descendants, and subreaper-adopted owned children."""

    direct = _task_children(os.getpid())
    if direct is not None:
        roots = ({leader_pid} if leader_pid > 0 else set()) | (
            direct - baseline_direct_children
        )
        owned: set[int] = set()
        stack = list(roots)
        fallback_needed = False
        while stack:
            pid = stack.pop()
            if pid <= 0 or pid in owned:
                continue
            if not os.path.exists(f"/proc/{pid}"):
                continue
            owned.add(pid)
            descendants = _task_children(pid)
            if descendants is None:
                if os.path.exists(f"/proc/{pid}"):
                    fallback_needed = True
                    break
                continue
            stack.extend(descendants)
        if not fallback_needed:
            return owned

    children = _process_children_map()
    roots = {leader_pid}
    roots.update(children.get(os.getpid(), set()) - baseline_direct_children)
    owned = set()
    stack = list(roots)
    while stack:
        pid = stack.pop()
        if pid <= 0 or pid in owned:
            continue
        if not os.path.exists(f"/proc/{pid}"):
            continue
        owned.add(pid)
        stack.extend(children.get(pid, ()))
    return owned


def _process_group_id(pid: int) -> int | None:
    try:
        return os.getpgid(pid)
    except ProcessLookupError, PermissionError, OSError:
        return None


def _process_group_absent(process_group_id: int) -> bool:
    """Observe group absence without signaling a possibly recycled identity."""

    try:
        entries = os.scandir("/proc")
    except OSError:
        return False
    with entries:
        for entry in entries:
            if not entry.name.isdecimal():
                continue
            if _process_group_id(int(entry.name)) == process_group_id:
                return False
    return True


# `Z` is an exited entry awaiting a reap and `X` is one already gone.
TERMINATED_PROCESS_STATES = frozenset({"Z", "X"})


def _process_state(pid: int) -> str:
    """Observe a bounded kernel state field without collecting process arguments."""

    try:
        with (Path("/proc") / str(pid) / "status").open("rb") as stream:
            raw = stream.read(4096)
    except OSError:
        return ""
    for line in raw.decode("utf-8", errors="replace").splitlines():
        if line.startswith("State:"):
            fields = line.split(":", 1)[1].split()
            state = fields[0] if fields else ""
            return (
                state
                if state in {"R", "S", "D", "T", "t", "X", "Z", "P", "I", "K", "W"}
                else ""
            )
    return ""


def _process_command_name(pid: int) -> str:
    """Read one process name without its arguments, so no argument can leak."""

    try:
        raw = (Path("/proc") / str(pid) / "comm").read_bytes()
    except OSError:
        return "unknown"
    name = raw.decode("utf-8", errors="replace").strip()
    return name or "unknown"


def _cross_session_owned_descendants(
    leader_pid: int, baseline_direct_children: set[int]
) -> tuple[tuple[int, int, str, str], ...]:
    """Identify owned descendants that left the leader's process group.

    An escape is work that can outlive the gate that owns it, so a process that
    has already exited is not one.  A terminated entry runs no code, holds
    nothing but its slot in the process table, and can never run again; it is
    waiting to be reaped, which the cleanup that follows does.  Counting it
    would fail a gate for work that does not exist.

    The caller only needs to know whether any exist, but a bare verdict cannot
    be diagnosed once it is the only thing a remote run reports.  The group id
    is read anyway, so recording the name and kernel state makes that
    observation diagnosable. Process arguments are never collected. Only a
    confirmed terminated state is excluded; unknown states still fail closed.
    """

    owned = _discover_owned_pids(leader_pid, baseline_direct_children)
    escaped: list[tuple[int, int, str, str]] = []
    for pid in sorted(owned - {leader_pid}):
        group = _process_group_id(pid)
        if group in (None, leader_pid):
            continue
        state = _process_state(pid)
        if state in TERMINATED_PROCESS_STATES:
            continue
        escaped.append((pid, group, _process_command_name(pid), state or "unknown"))
        if len(escaped) == VALIDATOR_ESCAPE_REPORT_LIMIT:
            break
    return tuple(escaped)


def _close_pidfds(pidfds: dict[int, int]) -> None:
    for fd in pidfds.values():
        try:
            os.close(fd)
        except OSError:
            pass
    pidfds.clear()


def _signal_pidfd(fd: int, sig: signal.Signals) -> bool:
    """Signal one stable process identity; numeric-PID fallback is forbidden."""

    sender = getattr(signal, "pidfd_send_signal", None)
    if sender is None:
        return False
    try:
        sender(fd, sig)
    except ProcessLookupError:
        return True
    except OSError:
        return False
    return True


def _pidfds_exited(pidfds: dict[int, int]) -> bool:
    if not pidfds:
        return True
    try:
        readable, _writable, _exceptional = select.select(
            list(pidfds.values()), (), (), 0.0
        )
    except OSError, ValueError:
        return False
    return len(readable) == len(pidfds)


def _reap_direct_children(candidate_pids: set[int]) -> bool:
    complete = True
    for pid in candidate_pids:
        try:
            while True:
                reaped, _status = os.waitpid(pid, os.WNOHANG)
                if reaped == 0:
                    break
                if reaped == pid:
                    break
        except ChildProcessError:
            continue
        except OSError:
            complete = False
    return complete


def _get_subreaper_state() -> int | None:
    try:
        state = ctypes.c_int()
        result = ctypes.CDLL(None, use_errno=True).prctl(
            PR_GET_CHILD_SUBREAPER, ctypes.byref(state), 0, 0, 0
        )
    except AttributeError, OSError:
        return None
    if result != 0:
        return None
    return int(state.value)


def _set_subreaper_state(enabled: int) -> bool:
    try:
        result = ctypes.CDLL(None, use_errno=True).prctl(
            PR_SET_CHILD_SUBREAPER, int(bool(enabled)), 0, 0, 0
        )
    except AttributeError, OSError:
        return False
    return result == 0


def _block_interrupt_signals() -> set[signal.Signals] | None:
    masker = getattr(signal, "pthread_sigmask", None)
    if masker is None or not _INTERRUPT_SIGNALS:
        return None
    return masker(signal.SIG_BLOCK, _INTERRUPT_SIGNALS)


def _restore_interrupt_signals(previous_mask: set[signal.Signals] | None) -> None:
    masker = getattr(signal, "pthread_sigmask", None)
    if masker is None or previous_mask is None:
        return
    masker(signal.SIG_SETMASK, previous_mask)


def _ownership_primitives_available() -> bool:
    return (
        sys.platform.startswith("linux")
        and Path("/proc/self/fd").is_dir()
        and callable(getattr(os, "pidfd_open", None))
        and callable(getattr(signal, "pidfd_send_signal", None))
        and callable(getattr(signal, "pthread_sigmask", None))
        and _get_subreaper_state() is not None
    )


def _close_fd(fd: int | None) -> bool:
    if fd is None:
        return True
    try:
        os.close(fd)
    except OSError:
        return False
    return True


def cleanup_process_group(
    process: subprocess.Popen[bytes],
    cleanup_seconds: float,
    *,
    deadline: float | None = None,
    baseline_direct_children: set[int] | None = None,
) -> bool:
    """Terminate and prove absence of one owned process tree.

    Retries reuse the caller-provided absolute deadline.  The original numeric
    process group is signaled only before direct-leader reap; descendants that
    escape the session are held by pidfds and reaped through the subreaper.
    """

    cleanup_complete = True
    deferred: BaseException | None = None
    baseline_direct_children = set(baseline_direct_children or ())
    if deadline is None:
        try:
            deadline = time.monotonic() + max(0.0, cleanup_seconds)
        except BaseException as exc:
            deadline = 0.0
            cleanup_complete = False
            deferred = exc

    previous_mask: set[signal.Signals] | None = None
    pidfds: dict[int, int] = {}
    leader_pidfd = getattr(process, "_validation_leader_pidfd", None)
    if isinstance(leader_pidfd, int):
        pidfds[process.pid] = leader_pidfd
        setattr(process, "_validation_leader_pidfd", None)
    try:
        try:
            previous_mask = _block_interrupt_signals()
        except BaseException as exc:
            cleanup_complete = False
            deferred = deferred or exc

        for pipe in (process.stdout, process.stderr):
            while pipe is not None and not getattr(pipe, "closed", False):
                try:
                    if not _close_pipe(pipe):
                        cleanup_complete = False
                    break
                except BaseException as exc:
                    cleanup_complete = False
                    deferred = deferred or exc
                    if _remaining_seconds(deadline) <= 0:
                        break

        group_signal_effective = False
        group_signal_failed = False
        while _remaining_seconds(deadline) > 0:
            leader_reaped = _recorded_returncode(process) is not None
            owned = _discover_owned_pids(
                0 if leader_reaped else process.pid,
                baseline_direct_children,
            )
            for pid in owned - set(pidfds):
                try:
                    pidfds[pid] = os.pidfd_open(pid, 0)
                except ProcessLookupError:
                    continue
                except AttributeError, OSError:
                    cleanup_complete = False
                except BaseException as exc:
                    cleanup_complete = False
                    deferred = deferred or exc
                    continue

            if not leader_reaped and not group_signal_effective:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                    group_signal_effective = True
                except ProcessLookupError:
                    group_signal_effective = _process_group_absent(process.pid)
                except Exception:
                    cleanup_complete = False
                    group_signal_failed = True
                except BaseException as exc:
                    cleanup_complete = False
                    deferred = deferred or exc
                    continue

            for pid, pidfd in tuple(pidfds.items()):
                if pid != process.pid and not _signal_pidfd(pidfd, signal.SIGKILL):
                    cleanup_complete = False

            if _recorded_returncode(process) is None and (
                group_signal_effective or group_signal_failed
            ):
                if group_signal_failed:
                    leader_pidfd = pidfds.get(process.pid)
                    if leader_pidfd is not None and not _signal_pidfd(
                        leader_pidfd, signal.SIGKILL
                    ):
                        cleanup_complete = False
                try:
                    process.wait(
                        timeout=min(
                            VALIDATOR_OWNED_PROCESS_POLL_SECONDS,
                            _remaining_seconds(deadline),
                        )
                    )
                except subprocess.TimeoutExpired:
                    pass
                except InterruptedError as exc:
                    cleanup_complete = False
                    deferred = deferred or exc
                    continue
                except Exception:
                    cleanup_complete = False
                except BaseException as exc:
                    cleanup_complete = False
                    deferred = deferred or exc
                    continue

            try:
                if not _reap_direct_children(set(pidfds) - {process.pid}):
                    cleanup_complete = False
            except BaseException as exc:
                cleanup_complete = False
                deferred = deferred or exc
                continue

            leader_reaped = _recorded_returncode(process) is not None
            owned = _discover_owned_pids(
                0 if leader_reaped else process.pid,
                baseline_direct_children,
            )
            if (
                leader_reaped
                and _process_group_absent(process.pid)
                and not owned
                and _pidfds_exited(pidfds)
            ):
                _close_pidfds(pidfds)
                if deferred is not None:
                    raise deferred
                return cleanup_complete and not group_signal_failed

            try:
                time.sleep(
                    min(
                        VALIDATOR_OWNED_PROCESS_POLL_SECONDS,
                        _remaining_seconds(deadline),
                    )
                )
            except InterruptedError as exc:
                cleanup_complete = False
                deferred = deferred or exc
            except BaseException as exc:
                cleanup_complete = False
                deferred = deferred or exc

        if _recorded_returncode(process) is None:
            try:
                process.wait(timeout=0)
            except Exception:
                cleanup_complete = False
            except BaseException as exc:
                cleanup_complete = False
                deferred = deferred or exc
        if deferred is not None:
            raise deferred
        return False
    finally:
        _close_pidfds(pidfds)
        _restore_interrupt_signals(previous_mask)


def cleanup_spawn_failure(
    *,
    deadline: float,
    baseline_direct_children: set[int],
) -> bool:
    """Kill and reap children created before a Popen handle was acquired."""

    cleanup_complete = True
    pidfds: dict[int, int] = {}
    try:
        while _remaining_seconds(deadline) > 0:
            owned = _discover_owned_pids(0, baseline_direct_children)
            for pid in owned - set(pidfds):
                try:
                    pidfds[pid] = os.pidfd_open(pid, 0)
                except ProcessLookupError:
                    continue
                except AttributeError, OSError:
                    cleanup_complete = False
                except BaseException:
                    cleanup_complete = False
                    continue
            for fd in tuple(pidfds.values()):
                if not _signal_pidfd(fd, signal.SIGKILL):
                    cleanup_complete = False
            try:
                if not _reap_direct_children(set(pidfds)):
                    cleanup_complete = False
            except BaseException:
                cleanup_complete = False
                continue
            owned = _discover_owned_pids(0, baseline_direct_children)
            if not owned and _pidfds_exited(pidfds):
                return cleanup_complete
            try:
                time.sleep(
                    min(
                        VALIDATOR_OWNED_PROCESS_POLL_SECONDS,
                        _remaining_seconds(deadline),
                    )
                )
            except BaseException:
                cleanup_complete = False
    finally:
        _close_pidfds(pidfds)
    return False


def _run_bounded_command_locked(
    argv: Sequence[str],
    *,
    cwd: Path,
    env: dict[str, str],
    timeout_seconds: float = VALIDATOR_TIMEOUT_SECONDS,
    stdout_limit_bytes: int = VALIDATOR_STDOUT_LIMIT_BYTES,
    stderr_limit_bytes: int = VALIDATOR_STDERR_LIMIT_BYTES,
    cleanup_seconds: float = VALIDATOR_CLEANUP_SECONDS,
) -> BoundedCommandResult:
    """Run one validator with finite execution, pipe, and cleanup resources."""

    if (
        not math.isfinite(timeout_seconds)
        or timeout_seconds <= 0
        or stdout_limit_bytes < 0
        or stderr_limit_bytes < 0
        or not math.isfinite(cleanup_seconds)
        or cleanup_seconds < 0
    ):
        raise ValueError("validator execution limits must be finite and non-negative")

    accumulators = {
        "stdout": _StreamAccumulator(stdout_limit_bytes),
        "stderr": _StreamAccumulator(stderr_limit_bytes),
    }
    stream_complete = {"stdout": False, "stderr": False}
    try:
        selector = selectors.DefaultSelector()
    except OSError:
        return BoundedCommandResult(
            status="pipe_failure",
            returncode=None,
            stdout=accumulators["stdout"].result(complete=False),
            stderr=accumulators["stderr"].result(complete=False),
            cleanup_complete=True,
        )
    if not _ownership_primitives_available():
        selector_ok, deferred = _close_selector(selector)
        if deferred is not None:
            raise deferred
        return BoundedCommandResult(
            status="ownership_unavailable",
            returncode=None,
            stdout=accumulators["stdout"].result(complete=False),
            stderr=accumulators["stderr"].result(complete=False),
            cleanup_complete=selector_ok,
        )

    process: subprocess.Popen[bytes] | None = None
    baseline_direct_children = _direct_child_pids()
    subreaper_previous = _get_subreaper_state()
    subreaper_enabled = bool(subreaper_previous is not None and _set_subreaper_state(1))
    stdout_read: BinaryIO | None = None
    stderr_read: BinaryIO | None = None
    stdout_read_fd: int | None = None
    stderr_read_fd: int | None = None
    stdout_write_fd: int | None = None
    stderr_write_fd: int | None = None
    cleanup_deadline: float | None = None
    previous_mask: set[signal.Signals] | None = None
    status = "start_failure"
    cleanup_complete = True
    try:
        if not subreaper_enabled:
            return BoundedCommandResult(
                status="ownership_unavailable",
                returncode=None,
                stdout=accumulators["stdout"].result(complete=False),
                stderr=accumulators["stderr"].result(complete=False),
                cleanup_complete=True,
            )

        spawn_exception: BaseException | None = None
        try:
            previous_mask = _block_interrupt_signals()
            stdout_read_fd, stdout_write_fd = os.pipe2(os.O_CLOEXEC)
            stdout_read = os.fdopen(stdout_read_fd, "rb", buffering=0)
            stdout_read_fd = None
            stderr_read_fd, stderr_write_fd = os.pipe2(os.O_CLOEXEC)
            stderr_read = os.fdopen(stderr_read_fd, "rb", buffering=0)
            stderr_read_fd = None
            process = subprocess.Popen(
                list(argv),
                cwd=cwd,
                stdin=subprocess.DEVNULL,
                stdout=stdout_write_fd,
                stderr=stderr_write_fd,
                shell=False,
                env=env,
                text=False,
                bufsize=0,
                close_fds=True,
                start_new_session=True,
            )
            _close_fd(stdout_write_fd)
            stdout_write_fd = None
            _close_fd(stderr_write_fd)
            stderr_write_fd = None
            process.stdout = stdout_read
            process.stderr = stderr_read
            # Pin the leader identity before unmasking.  Cleanup assumes
            # ownership of this descriptor and closes it exactly once.
            setattr(process, "_validation_leader_pidfd", os.pidfd_open(process.pid, 0))
        except BaseException as exc:
            spawn_exception = exc

        if spawn_exception is not None and process is None:
            _close_pipe(stdout_read)
            _close_pipe(stderr_read)
            _close_fd(stdout_read_fd)
            stdout_read_fd = None
            _close_fd(stderr_read_fd)
            stderr_read_fd = None
            _close_fd(stdout_write_fd)
            stdout_write_fd = None
            _close_fd(stderr_write_fd)
            stderr_write_fd = None
            cleanup_deadline = time.monotonic() + max(0.0, cleanup_seconds)
            spawn_cleanup = cleanup_spawn_failure(
                deadline=cleanup_deadline,
                baseline_direct_children=baseline_direct_children,
            )
            _restore_interrupt_signals(previous_mask)
            previous_mask = None
            selector_ok, deferred = _close_selector(selector)
            if deferred is not None:
                raise deferred
            if not isinstance(spawn_exception, OSError):
                raise spawn_exception
            return BoundedCommandResult(
                status="start_failure" if selector_ok else "pipe_failure",
                returncode=None,
                stdout=accumulators["stdout"].result(complete=False),
                stderr=accumulators["stderr"].result(complete=False),
                cleanup_complete=selector_ok and spawn_cleanup,
            )
        assert process is not None  # The branch above returned or raised.
        if spawn_exception is not None:
            if cleanup_deadline is None:
                cleanup_deadline = time.monotonic() + max(0.0, cleanup_seconds)
            cleanup_complete = cleanup_process_group(
                process,
                cleanup_seconds,
                deadline=cleanup_deadline,
                baseline_direct_children=baseline_direct_children,
            )
            try:
                _restore_interrupt_signals(previous_mask)
                previous_mask = None
            except BaseException as exc:
                spawn_exception = spawn_exception or exc
            selector_ok, deferred = _close_selector(selector)
            if not selector_ok:
                cleanup_complete = False
            if deferred is not None:
                raise deferred
            raise spawn_exception
        try:
            _restore_interrupt_signals(previous_mask)
            previous_mask = None
        except BaseException as exc:
            spawn_exception = spawn_exception or exc

        # The ownership bracket is already active before this first
        # interruptible post-spawn operation.
        execution_deadline = time.monotonic() + timeout_seconds
        settle_deadline: float | None = None
        status = "collecting"
        for name, pipe in (("stdout", process.stdout), ("stderr", process.stderr)):
            if pipe is None:
                status = "pipe_failure"
                break
            try:
                selector.register(pipe, selectors.EVENT_READ, name)
            except OSError, ValueError:
                status = "pipe_failure"
                break

        while status == "collecting":
            try:
                active_streams = bool(selector.get_map())
            except OSError, ValueError:
                status = "pipe_failure"
                break
            if not active_streams:
                break

            remaining = execution_deadline - time.monotonic()
            if remaining <= 0:
                status = "timeout"
                break
            try:
                events = selector.select(min(VALIDATOR_PIPE_POLL_SECONDS, remaining))
            except InterruptedError:
                status = "collection_interrupted"
                break
            except OSError, ValueError:
                status = "pipe_failure"
                break

            if not events:
                try:
                    leader_exited = _leader_exited_without_reap(process)
                except InterruptedError:
                    status = "collection_interrupted"
                    break
                except ChildProcessError, OSError, ValueError:
                    status = "pipe_failure"
                    break
                if leader_exited:
                    now = time.monotonic()
                    if settle_deadline is None:
                        settle_deadline = now + VALIDATOR_PIPE_SETTLE_SECONDS
                    elif now >= settle_deadline:
                        status = "descendant_pipe_hold"
                        break
                continue

            for key, _mask in events:
                name = key.data
                pipe = cast(IO[bytes], key.fileobj)
                accumulator = accumulators[name]
                unread_capacity = max(
                    1, accumulator.limit_bytes - accumulator.observed_bytes + 1
                )
                read_size = min(VALIDATOR_READ_CHUNK_BYTES, unread_capacity)
                try:
                    payload = os.read(pipe.fileno(), read_size)
                except BlockingIOError:
                    continue
                except InterruptedError:
                    status = "collection_interrupted"
                    break
                except OSError, ValueError:
                    status = "pipe_failure"
                    break

                if not payload:
                    try:
                        selector.unregister(pipe)
                    except KeyError, OSError, ValueError:
                        status = "pipe_failure"
                        break
                    if not _close_pipe(pipe):
                        status = "pipe_failure"
                        break
                    stream_complete[name] = True
                    continue

                if accumulator.add(payload):
                    status = f"{name}_overflow"
                    break

        if status == "collecting":
            while status == "collecting":
                remaining = execution_deadline - time.monotonic()
                if remaining <= 0:
                    status = "timeout"
                    break
                try:
                    leader_exited = _leader_exited_without_reap(process)
                except InterruptedError:
                    status = "collection_interrupted"
                    break
                except ChildProcessError, OSError, ValueError:
                    status = "pipe_failure"
                    break
                if leader_exited:
                    status = "ready_for_completion"
                    break
                try:
                    time.sleep(min(VALIDATOR_PIPE_POLL_SECONDS, remaining))
                except InterruptedError:
                    status = "collection_interrupted"
                    break

        # Every path, including normal leader exit, closes the owned process
        # group while the unreaped leader still pins its numeric identity.
        escaped_descendants = _cross_session_owned_descendants(
            process.pid, baseline_direct_children
        )
        cleanup_deadline = time.monotonic() + max(0.0, cleanup_seconds)
        cleanup_complete = cleanup_process_group(
            process,
            cleanup_seconds,
            deadline=cleanup_deadline,
            baseline_direct_children=baseline_direct_children,
        )
        if status == "ready_for_completion":
            if cleanup_complete and not escaped_descendants:
                status = "completed"
            elif cleanup_complete:
                status = "descendant_cleanup"
            else:
                status = "cleanup_failure"
        elif status == "descendant_pipe_hold":
            # A pipe holder can deliberately escape the owned group.  The
            # command is already failing, and cleanup completeness cannot be
            # promoted solely from the original-group kill.
            cleanup_complete = False

        selector_ok, deferred = _close_selector(selector)
        if not selector_ok:
            cleanup_complete = False
            status = "pipe_failure"
        if deferred is not None:
            raise deferred
    except BaseException:
        if process is not None:
            try:
                if cleanup_deadline is None:
                    cleanup_deadline = time.monotonic() + max(0.0, cleanup_seconds)
                cleanup_process_group(
                    process,
                    cleanup_seconds,
                    deadline=cleanup_deadline,
                    baseline_direct_children=baseline_direct_children,
                )
            except BaseException:
                pass
        _close_selector(selector)
        raise
    finally:
        _close_selector(selector)
        if process is not None:
            for pipe in (process.stdout, process.stderr):
                try:
                    _close_pipe(pipe)
                except BaseException:
                    pass
            leader_pidfd = getattr(process, "_validation_leader_pidfd", None)
            if isinstance(leader_pidfd, int):
                _close_fd(leader_pidfd)
                setattr(process, "_validation_leader_pidfd", None)
        _close_pipe(stdout_read)
        _close_pipe(stderr_read)
        _close_fd(stdout_read_fd)
        _close_fd(stderr_read_fd)
        _close_fd(stdout_write_fd)
        _close_fd(stderr_write_fd)
        try:
            _restore_interrupt_signals(previous_mask)
        finally:
            if subreaper_previous is not None and subreaper_enabled:
                if not _set_subreaper_state(subreaper_previous):
                    raise RuntimeError("validator subreaper state restoration failed")

    return BoundedCommandResult(
        status=status,
        returncode=process.returncode,
        stdout=accumulators["stdout"].result(complete=stream_complete["stdout"]),
        stderr=accumulators["stderr"].result(complete=stream_complete["stderr"]),
        cleanup_complete=cleanup_complete,
        escaped_descendants=escaped_descendants,
    )


def run_bounded_command(
    argv: Sequence[str],
    *,
    cwd: Path,
    env: dict[str, str],
    timeout_seconds: float = VALIDATOR_TIMEOUT_SECONDS,
    stdout_limit_bytes: int = VALIDATOR_STDOUT_LIMIT_BYTES,
    stderr_limit_bytes: int = VALIDATOR_STDERR_LIMIT_BYTES,
    cleanup_seconds: float = VALIDATOR_CLEANUP_SECONDS,
) -> BoundedCommandResult:
    """Serialize the process-wide subreaper ownership boundary."""

    with _PROCESS_OWNERSHIP_LOCK:
        return _run_bounded_command_locked(
            argv,
            cwd=cwd,
            env=env,
            timeout_seconds=timeout_seconds,
            stdout_limit_bytes=stdout_limit_bytes,
            stderr_limit_bytes=stderr_limit_bytes,
            cleanup_seconds=cleanup_seconds,
        )


def validator_argv(
    root: Path,
    lane: str,
    paths: Sequence[str],
    validator: dict[str, Any],
    contract: dict[str, Any],
    contract_module: Any,
    base_ref: str | None = None,
    scope_platform: bool = False,
) -> list[str]:
    argv = list(validator["argv"])
    if validator["id"] == "gitops-change-set" and base_ref is not None:
        argv[argv.index("--base-ref") + 1] = base_ref
    if scope_platform and validator["id"] in {
        "platform-assurance",
        "policy-gates",
    }:
        argv.extend("--changed-path=" + path for path in paths)
    if validator.get("pathInput") == "include-existing-files":
        if lane != "staged":
            raise ValueError("selected file input requires staged lane")
        for raw_path in paths:
            target = root.joinpath(*PurePosixPath(raw_path).parts)
            try:
                target.lstat()
            except FileNotFoundError:
                continue
            argv.append("--include-path=" + raw_path)
        return argv
    path_input = validator.get("pathInput")
    if path_input not in {
        "include-existing-markdown",
        "include-existing-markdown-and-changed",
    }:
        return argv
    if path_input == "include-existing-markdown-and-changed":
        for raw_path in paths:
            contract_module.normalize_path(raw_path)
    for raw_path in paths:
        if not raw_path.endswith(".md"):
            continue
        if PurePosixPath(raw_path).parts[:2] == (".claude", "skills"):
            continue
        target = root.joinpath(*PurePosixPath(raw_path).parts)
        if not target.exists() and not target.is_symlink():
            continue
        surface = contract_module.classify_path(contract, raw_path)
        if validator["id"] not in surface["validators"]:
            continue
        argv.extend(("--include-path", raw_path))
    if path_input == "include-existing-markdown-and-changed" and paths:
        changed_args = ["--changed-path=" + raw_path for raw_path in paths]
        try:
            sizes = [len(value.encode("utf-8")) + 1 for value in changed_args]
        except UnicodeError as exc:
            raise ValueError("changed document path is not UTF-8") from exc
        if (
            len(changed_args) <= CHANGED_DOCUMENT_ARG_MAX_COUNT
            and max(sizes) <= CHANGED_DOCUMENT_SINGLE_ARG_MAX_BYTES
            and sum(sizes) <= CHANGED_DOCUMENT_ARG_MAX_BYTES
        ):
            argv.extend(("--change-scope", *changed_args))
    return argv


def validation_environment(root: Path) -> dict[str, str]:
    """Return the exact shared environment passed to repository validators."""
    environment = closed_subprocess_environment()
    environment["HY_HOME_K8S_VALIDATION_PYTHON"] = os.path.abspath(sys.executable)
    gitleaks = secure_gitleaks_executable(root)
    if gitleaks is not None:
        environment[GITLEAKS_EXECUTABLE_ENV] = gitleaks
    conftest = secure_conftest_executable(root)
    if conftest is not None:
        environment[CONFTEST_EXECUTABLE_ENV] = conftest
    return environment


def _git_revision(root: Path, reference: str) -> str:
    result = run_bounded_command(
        ["git", "rev-parse", "--verify", "--end-of-options", reference + "^{commit}"],
        cwd=root,
        env=closed_subprocess_environment(),
        timeout_seconds=15,
    )
    value = result.stdout.retained.decode("ascii", errors="replace").strip()
    if (
        result.status != "completed"
        or result.returncode
        or not re.fullmatch(r"[0-9a-f]{40}", value)
    ):
        raise ValueError("PR comparison revision is unavailable")
    return value


# A hosted-only leaf: it needs the network, so it is no registry gate.
CHART_RENDER_PREFIXES = ("gitops/apps/root/", "scripts/validation/platform/")
CHART_RENDER_INPUTS = {
    ".github/workflows/ci.yml",
    "gitops/clusters/local/appproject-platform.yaml",
    "scripts/render-platform-chart-kinds.sh",
    "scripts/json_schema_validation.py",
}


def build_pr_plan(root, paths, contract, contract_module, base_ref):
    """Select the existing purpose gates once for the cumulative PR input."""
    base = _git_revision(root, base_ref)
    head = _git_revision(root, "HEAD")
    normalized = sorted({contract_module.normalize_path(path) for path in paths})
    selected = contract_module.select_paths(
        contract,
        normalized,
        "affected",
        root,
        collect_unmatched=True,
        tracked_at=base,
    )
    if selected["unmatchedPaths"]:
        raise ValueError(
            "PR paths have no validation owner: "
            + ", ".join(selected["unmatchedPaths"])
        )
    profile = set(contract_module.profile_gate_ids(contract, "pull-request"))
    selector_inputs = {
        "scripts/validation/registry.json",
        "scripts/validation/registry.schema.json",
        "scripts/run-validation-lane.py",
        "scripts/select-affected-surfaces.py",
        "scripts/validate-affected-surfaces.py",
    }
    selected_ids = set(selected["validators"])
    if selector_inputs.intersection(normalized):
        required = {"affected-surface-contract", "validation-routing-tests"}
        if not required <= profile:
            raise ValueError("PR selector cannot exclude its own required regressions")
        selected_ids |= required
    validators = sorted(selected_ids & profile)
    tools = {
        "kustomize": False,
        "conftest": False,
        # The chart render needs the network, so only the hosted check runs it.
        "helm": any(
            path in CHART_RENDER_INPUTS or path.startswith(CHART_RENDER_PREFIXES)
            for path in normalized
        ),
    }
    if {"platform-assurance", "policy-gates"}.intersection(validators):
        module = _platform_scope(root)
        if "platform-assurance" in validators:
            tools["kustomize"] = bool(module.affected_roots(root, normalized))
        if "policy-gates" in validators:
            tools["conftest"] = bool(module.manifest_paths(root, normalized))
    plan = {
        "schemaVersion": 1,
        "profile": "pull-request",
        "base": base,
        "head": head,
        "registryDigest": hashlib.sha256(
            contract_module.json_output(contract).encode()
        ).hexdigest(),
        "paths": normalized,
        "validators": validators,
        "tools": tools,
    }
    return {**plan, "planDigest": hashlib.sha256(encoded(plan).encode()).hexdigest()}


def read_pr_plan(root, path, contract, contract_module):
    """Consume an immutable invocation plan; never turn an invalid plan into N/A."""
    from validation.repository.bounded_io import read_bytes

    plan = json.loads(read_bytes(path, max_bytes=4 * 1024 * 1024))
    keys = {
        "schemaVersion",
        "profile",
        "base",
        "head",
        "registryDigest",
        "paths",
        "validators",
        "planDigest",
        "tools",
    }
    if (
        not isinstance(plan, dict)
        or set(plan) != keys
        or plan["schemaVersion"] != 1
        or plan["profile"] != "pull-request"
    ):
        raise ValueError("invalid PR plan shape")
    payload = {key: value for key, value in plan.items() if key != "planDigest"}
    if plan["planDigest"] != hashlib.sha256(encoded(payload).encode()).hexdigest():
        raise ValueError("PR plan changed after selection")
    expected = hashlib.sha256(
        contract_module.json_output(contract).encode()
    ).hexdigest()
    if (
        plan["registryDigest"] != expected
        or plan["head"] != _git_revision(root, "HEAD")
        or plan["base"] != _git_revision(root, plan["base"])
    ):
        raise ValueError("PR plan registry or candidate changed")
    for key in ("paths", "validators"):
        if (
            not isinstance(plan[key], list)
            or any(not isinstance(value, str) for value in plan[key])
            or sorted(set(plan[key])) != plan[key]
        ):
            raise ValueError("invalid PR plan entries")
    allowed = set(contract_module.profile_gate_ids(contract, "pull-request"))
    if (
        not isinstance(plan["tools"], dict)
        or set(plan["tools"]) != {"kustomize", "conftest", "helm"}
        or any(type(value) is not bool for value in plan["tools"].values())
    ):
        raise ValueError("invalid PR tool requirements")
    if set(plan["validators"]) - allowed or (not plan["paths"] and plan["validators"]):
        raise ValueError("PR plan selects an unregistered purpose gate")
    for path in plan["paths"]:
        contract_module.reject_symlink_traversal(root, path)
    return plan


def document_leaf_results(completed: BoundedCommandResult) -> dict[str, str]:
    names = {"links-and-owners", "markdown-profiles"}
    failed = dict.fromkeys(names, "FAIL")
    if (
        completed.status != "completed"
        or not completed.cleanup_complete
        or not completed.stdout.complete
        or completed.stdout.observed_bytes > 4096
    ):
        return failed

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate document report key")
            result[key] = value
        return result

    try:
        report = json.loads(completed.stdout.retained, object_pairs_hook=unique)
        if (
            not isinstance(report, dict)
            or set(report) != {"version", "results"}
            or type(report["version"]) is not int
            or report["version"] != 1
        ):
            return failed
        results = report["results"]
        if (
            not isinstance(results, dict)
            or set(results) != names
            or any(
                type(value) is not int or value not in (0, 1, 2)
                for value in results.values()
            )
            or completed.returncode != max(results.values())
        ):
            return failed
        return {
            name: "PASS" if value == 0 else "FAIL" for name, value in results.items()
        }
    except ValueError, UnicodeError:
        return failed


def run_selected(
    root: Path,
    lane: str,
    paths: Sequence[str],
    contract: dict[str, Any],
    contract_module: Any,
    *,
    validator_ids: Sequence[str] | None = None,
    base_ref: str | None = None,
    reuse_candidates: Mapping[str, dict[str, str]] | None = None,
    observed_results: MutableMapping[str, str] | None = None,
    combine_documents: bool = False,
    scope_platform: bool = False,
) -> int:
    if lane not in LOCAL_LANES:
        raise ValueError("unsupported local validation lane")
    scope = f"{lane}:paths={len(paths)}"
    if not paths and validator_ids is None:
        print(
            result_line(
                "NOT_APPLICABLE",
                "validation-lane",
                command=(),
                tool="none",
                scope=scope,
                limitation="no paths supplied",
                evidence="repo-static",
            )
        )
        return 0

    selected = (
        {"validators": list(validator_ids)}
        if validator_ids is not None
        else contract_module.select_paths(contract, paths, lane, root)
    )
    validators = {row["id"]: row for row in contract["validators"]}
    if not selected["validators"]:
        print(
            result_line(
                "NOT_APPLICABLE",
                "validation-lane",
                command=(),
                tool="none",
                scope=scope,
                limitation="matched surfaces select no local validators",
                evidence="repo-static",
            )
        )
        return 0

    failed = False
    subprocess_environment = validation_environment(root)
    document_pair = (
        combine_documents
        and {"links-and-owners", "markdown-profiles"} <= set(selected["validators"])
        and not (
            {"links-and-owners", "markdown-profiles"} & set(reuse_candidates or ())
        )
    )
    for identifier in selected["validators"]:
        if document_pair and identifier == "markdown-profiles":
            continue
        validator = validators[identifier]
        argv = validator_argv(
            root,
            lane,
            paths,
            validator,
            contract,
            contract_module,
            base_ref,
            scope_platform=scope_platform,
        )
        if document_pair and identifier == "links-and-owners":
            argv.extend(("--with-profiles", "--leaf-report"))
        tool_token = argv[0]
        evidence = validator["evidenceLane"]
        if evidence == "remote/live":
            if observed_results is not None:
                observed_results[identifier] = "DEFER"
            failed = failed or not validator["optional"]
            print(
                result_line(
                    "DEFER",
                    identifier,
                    command=argv,
                    tool=tool_token,
                    scope=scope,
                    limitation="remote/live commands are never executed by the local runner",
                    evidence=evidence,
                )
            )
            continue

        resolved_tool = resolve_tool(tool_token, root)
        if resolved_tool is None:
            fallback = validator["fallback"]
            if validator["optional"]:
                if observed_results is not None:
                    observed_results[identifier] = "DEFER"
                print(
                    result_line(
                        "DEFER",
                        identifier,
                        command=argv,
                        tool=tool_token,
                        scope=scope,
                        limitation=(
                            "optional tool unavailable;reason="
                            + fallback["reason"]
                            + ";next_owner="
                            + fallback["nextOwner"]
                        ),
                        evidence=evidence,
                    )
                )
                print(
                    result_line(
                        fallback["status"],
                        f"{identifier}-fallback",
                        command=(),
                        tool="none",
                        scope=scope,
                        limitation=fallback["reason"],
                        evidence=evidence,
                    )
                )
                continue
            print(
                result_line(
                    "FAIL",
                    identifier,
                    command=argv,
                    tool=tool_token,
                    scope=scope,
                    limitation=f"required tool unavailable; fallback: {fallback['reason']}",
                    evidence=evidence,
                )
            )
            failed = True
            if observed_results is not None:
                observed_results[identifier] = "FAIL"
            continue

        candidate = (reuse_candidates or {}).get(identifier)
        if (
            isinstance(validator.get("reuse"), dict)
            and validator["reuse"].get("mode") in ("same-lane", "change-scoped")
            and isinstance(candidate, dict)
            and set(candidate) == {"identity", "source"}
            and isinstance(candidate["identity"], str)
            and re.fullmatch(r"[0-9a-f]{64}", candidate["identity"])
            # Only the local caller currently authenticates candidate identities.
            # A provider-looking string is not a protected hosted source proof.
            and candidate["source"] == "local"
            and lane in ("affected", "staged")
        ):
            if observed_results is not None:
                observed_results[identifier] = "REUSED"
            print(
                result_line(
                    "REUSED",
                    identifier,
                    command=argv,
                    tool=argv[0],
                    scope=scope,
                    limitation="source="
                    + candidate["source"]
                    + ";identity="
                    + candidate["identity"],
                    evidence=validator["evidenceLane"],
                )
            )
            continue
        tool = os.path.abspath(resolved_tool)
        argv[0] = tool

        child_environment = dict(subprocess_environment)
        if identifier in ("selected-style", "selected-nonstyle"):
            # Use the account cache location, never ambient HOME or startup state.
            account_home = Path(pwd.getpwuid(os.geteuid()).pw_dir)
            pre_commit_home = account_home / ".cache/pre-commit"
            child_environment["PRE_COMMIT_HOME"] = str(pre_commit_home)
            child_environment.update(pre_commit_toolchain_caches(pre_commit_home))
        started = time.monotonic()
        completed = run_bounded_command(
            argv,
            cwd=root,
            env=child_environment,
            # A gate may declare a larger budget than the shared default.
            # Raising the default instead would weaken every other gate.
            timeout_seconds=float(
                validator.get("timeoutSeconds", VALIDATOR_TIMEOUT_SECONDS)
            ),
        )
        structured = validator.get("structuredResults") == "platform-depth-v2"
        platform_rows: list[dict[str, str]] = []
        report_error = False
        if structured:
            if (
                completed.status == "completed"
                and completed.returncode == 0
                and completed.cleanup_complete
                and completed.stdout.complete
                and completed.stdout.observed_bytes == len(completed.stdout.retained)
            ):
                try:
                    platform_rows = parse_platform_report(
                        completed.stdout.retained,
                        root,
                        changed_paths=paths if scope_platform else None,
                    )
                except ValueError:
                    report_error = True
            else:
                report_error = True
        marker = QUALITY_SUCCESS_MARKER if identifier == "repository-quality" else None
        marker_count = (
            exact_success_marker_count(completed.stdout.retained, marker)
            if marker is not None and completed.status == "completed"
            else None
        )
        passed = (
            completed.status == "completed"
            and completed.returncode == 0
            and completed.cleanup_complete
            and not report_error
            and not any(
                row["result"] in PLATFORM_BLOCKING_RESULTS for row in platform_rows
            )
            and (
                not structured
                or any(row["result"] == "PASS" for row in platform_rows)
                or (scope_platform and not platform_rows and not report_error)
            )
            and (marker_count == 1 if marker is not None else True)
        )
        style_not_applicable = (
            identifier in ("selected-style", "selected-nonstyle")
            and passed
            and completed.stdout.complete
            and completed.stdout.retained.strip()
            in (
                b"STYLE-NOT_APPLICABLE: no selected regular files",
                b"NONSTYLE-NOT_APPLICABLE: no selected index files",
            )
        )
        scoped_not_applicable = (
            scope_platform
            and passed
            and completed.stdout.retained.strip()
            == {
                "policy-gates": b"POLICY-NOT_APPLICABLE: no selected manifests",
            }.get(identifier, b"not-a-valid-result-marker")
        )
        status = (
            "NOT_APPLICABLE"
            if style_not_applicable
            or scoped_not_applicable
            or (structured and scope_platform and passed and not platform_rows)
            else ("PASS" if passed else "FAIL")
        )
        limitation = (
            observation(completed)
            + f";elapsed_seconds={time.monotonic() - started:.3f}"
        )
        leaf_results = None
        if document_pair and identifier == "links-and-owners":
            leaf_results = document_leaf_results(completed)
            status = leaf_results[identifier]
            passed = all(value == "PASS" for value in leaf_results.values())
            limitation += ";shared_document_process;leaf_result=" + status
        if structured:
            if report_error:
                limitation += ";structured_report=invalid"
                limitation += platform_findings(completed.stderr)
            elif any(
                row["result"] in PLATFORM_BLOCKING_RESULTS for row in platform_rows
            ):
                limitation += ";structured_report=failed-depth"
                limitation += platform_findings(completed.stderr)
            elif not any(row["result"] == "PASS" for row in platform_rows):
                limitation += ";structured_report=no-static-pass"
        elif not passed:
            limitation += ";diagnostic=" + failure_snippet(completed)
        if marker is not None:
            rendered_marker_count = (
                "unavailable" if marker_count is None else str(marker_count)
            )
            limitation += f";success_marker_count={rendered_marker_count}"
        print(
            result_line(
                status,
                identifier,
                command=argv,
                tool=tool,
                scope=scope,
                limitation=limitation,
                evidence=evidence,
            )
        )
        for row in platform_rows:
            print(platform_result_line(row, identifier, lane, scope, evidence))
        if observed_results is not None:
            observed_results[identifier] = status
        if document_pair and identifier == "links-and-owners":
            assert leaf_results is not None  # Read above for the document pair.
            print(
                result_line(
                    leaf_results["markdown-profiles"],
                    "markdown-profiles",
                    command=argv,
                    tool=tool,
                    scope=scope,
                    limitation="shared_document_invocation;leaf_result="
                    + leaf_results["markdown-profiles"]
                    + ";"
                    + observation(completed),
                    evidence=evidence,
                )
            )
            if observed_results is not None:
                observed_results["markdown-profiles"] = leaf_results[
                    "markdown-profiles"
                ]
        failed = failed or not passed
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--lane", choices=LOCAL_LANES, required=True)
    parser.add_argument("--paths-file", type=Path)
    parser.add_argument("--delimiter", choices=("nul",))
    parser.add_argument("--base-ref")
    parser.add_argument("--profile", choices=("pull-request",))
    parser.add_argument("--plan-output", type=Path)
    parser.add_argument("--plan-file", type=Path)
    parser.add_argument("--combine-documents", action="store_true")
    args = parser.parse_args()

    root = args.root.resolve()
    if args.plan_file is None and (args.paths_file is None or args.delimiter is None):
        parser.error("affected and staged lanes require --paths-file and --delimiter")
    if args.plan_output is not None and (
        args.profile != "pull-request" or not args.base_ref
    ):
        parser.error("PR plan output requires --profile pull-request and --base-ref")
    if args.plan_file is not None and (
        args.paths_file is not None or args.plan_output is not None
    ):
        parser.error("a saved PR plan cannot be combined with another input")
    if (args.profile or args.plan_file) and args.lane != "affected":
        parser.error("PR checks use the affected lane")

    contract_module = load_contract_module()
    scope = f"{args.lane}:paths=unknown"
    try:
        contract = contract_module.validate_contract(root)
        if args.plan_file is not None:
            plan = read_pr_plan(root, args.plan_file, contract, contract_module)
        else:
            paths = contract_module.read_nul_paths(args.paths_file)
            plan = None
            if args.profile:
                if not args.base_ref:
                    raise ValueError("PR selection requires a comparison base")
                plan = build_pr_plan(
                    root, paths, contract, contract_module, args.base_ref
                )
        if args.plan_output is not None:
            from validation.repository.bounded_io import open_parent

            with open_parent(args.plan_output) as (parent, name):
                descriptor = os.open(
                    name,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    0o600,
                    dir_fd=parent,
                )
                with os.fdopen(descriptor, "w", encoding="utf-8") as output:
                    output.write(encoded(plan) + "\n")
            print(encoded(plan))
            return 0
        if plan is not None:
            return run_selected(
                root,
                args.lane,
                plan["paths"],
                contract,
                contract_module,
                validator_ids=plan["validators"],
                base_ref=plan["base"],
                combine_documents=args.combine_documents,
                scope_platform=True,
            )
        return run_selected(
            root,
            args.lane,
            paths,
            contract,
            contract_module,
            base_ref=args.base_ref,
            combine_documents=args.combine_documents,
        )
    except (contract_module.ContractError, ValueError, OSError) as exc:
        detail_metadata = bounded_metadata("detail", str(exc))
        print(
            result_line(
                "FAIL",
                "validation-lane",
                command=(),
                tool="none",
                scope=scope,
                limitation=f"contract_error={getattr(exc, 'code', 'PR-PLAN')};{detail_metadata}",
                evidence="repo-static",
            ),
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
