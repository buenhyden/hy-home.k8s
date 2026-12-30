#!/usr/bin/env python3
"""Offline static validation for executable cloud examples (REQ-0004-FR-0009).

Validates `examples/aws/terraform/*.tf` and `examples/azure/infrastructure/*.bicep`
without cloud credentials, network access, or apply/deploy:

1. Mandatory offline static syntax and contract validation (pure Python):
   - Regular-file, no-symlink, bounded-size checks and adjacent README guidance.
   - Terraform (HCL2): balanced delimiters, string/heredoc/comment lexical safety,
     top-level block declarations, duplicate resource/module/variable detection,
     `required_version` / `required_providers` checks, `var.*` and `module.*`
     reference integrity, and hardcoded credential pattern rejection.
   - Bicep: balanced delimiters, string/multiline/comment lexical safety
     (rejecting invalid `#` comments outside strings), top-level declaration and
     duplicate symbol checks, resource `<Provider>/<Type>@<YYYY-MM-DD[-preview]>`
     API version checks, local module path resolution without traversal/symlinks,
     caller-to-module `params` & `outputs` contract validation, and hardcoded
     credential pattern rejection.
2. Provider-native CLI auto-detection and digest-pinned container execution:
   - Terraform/OpenTofu: uses host `tofu`/`terraform` when available, otherwise
     runs the digest-pinned OpenTofu image (`--network none --read-only`) when
     cached locally (or when `--require-native` is requested).
   - Bicep: uses host `bicep` or `az bicep` when available, otherwise runs the
     digest-pinned Azure CLI image (`--network none --read-only`) when cached
     locally (or when `--require-native` is requested).
   - Always distinguishes depth, tool, mode, fallback, lane, and result per
     REQ-0004-FR-0008 without hiding environment limits.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from typing import Any

MAX_FILE_BYTES = 1_000_000
NATIVE_TIMEOUT_SECONDS = 90

OPENTOFU_IMAGE = (
    "ghcr.io/opentofu/opentofu:1.9.1"
    "@sha256:ea67f099effc220a2a2610dd4dd173154408b473bbebe109129f3800eedb19c6"
)
AZURE_CLI_IMAGE = (
    "mcr.microsoft.com/azure-cli:2.71.0"
    "@sha256:18ec5cf02ba6b46e9858ddff1125baaa1f14ba919f77ebc67c918c891f8df4a2"
)

AWS_TF_DIR = Path("examples/aws/terraform")
AZURE_BICEP_DIR = Path("examples/azure/infrastructure")
REQUIRED_GUIDANCE = (
    Path("examples/aws/README.md"),
    Path("examples/azure/README.md"),
    Path("examples/azure/infrastructure/README.md"),
)

_SECRET_PATTERNS = (
    ("hardcoded-aws-access-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    (
        "hardcoded-private-key-header",
        re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"),
    ),
    (
        "hardcoded-provider-credential-attr",
        re.compile(
            r"(?m)^\s*(?:access_key|secret_key|client_secret|subscription_id)\s*=\s*['\"][^'\"]+['\"]"
        ),
    ),
)

_TF_TOP_KEYWORDS = frozenset(
    {
        "terraform",
        "provider",
        "variable",
        "resource",
        "data",
        "module",
        "output",
        "locals",
        "moved",
        "import",
        "check",
    }
)
_TF_VAR_DECL = re.compile(r'(?m)^variable\s+"([A-Za-z_][A-Za-z0-9_-]*)"\s*\{')
_TF_MODULE_DECL = re.compile(r'(?m)^module\s+"([A-Za-z_][A-Za-z0-9_-]*)"\s*\{')
_TF_RESOURCE_DECL = re.compile(
    r'(?m)^resource\s+"([A-Za-z0-9_]+)"\s+"([A-Za-z_][A-Za-z0-9_-]*)"\s*\{'
)
_TF_DATA_DECL = re.compile(
    r'(?m)^data\s+"([A-Za-z0-9_]+)"\s+"([A-Za-z_][A-Za-z0-9_-]*)"\s*\{'
)
_TF_OUTPUT_DECL = re.compile(r'(?m)^output\s+"([A-Za-z_][A-Za-z0-9_-]*)"\s*\{')
_TF_VAR_REF = re.compile(r"\bvar\.([A-Za-z_][A-Za-z0-9_-]*)")
_TF_MODULE_REF = re.compile(r"\bmodule\.([A-Za-z_][A-Za-z0-9_-]*)")

_BICEP_API_VERSION = re.compile(
    r"^[A-Za-z0-9.]+(?:/[A-Za-z0-9]+)+@\d{4}-\d{2}-\d{2}(?:-[A-Za-z0-9]+)?$"
)
_BICEP_PARAM_DECL = re.compile(
    r"(?m)^param\s+([A-Za-z_][A-Za-z0-9_]*)\s+([A-Za-z0-9_<>|'\[\]]+)(?:\s*=\s*(.+))?$"
)
_BICEP_OUTPUT_DECL = re.compile(
    r"(?m)^output\s+([A-Za-z_][A-Za-z0-9_]*)\s+([A-Za-z0-9_<>|'\[\]]+)\s*="
)
_BICEP_VAR_DECL = re.compile(r"(?m)^var\s+([A-Za-z_][A-Za-z0-9_]*)\s*=")
_BICEP_RESOURCE_DECL = re.compile(
    r"(?m)^resource\s+([A-Za-z_][A-Za-z0-9_]*)\s+'([^']+)'\s*(?:existing\s*)?=\s*\{"
)
_BICEP_MODULE_DECL = re.compile(
    r"(?m)^module\s+([A-Za-z_][A-Za-z0-9_]*)\s+'([^']+)'\s*=\s*\{"
)
_BICEP_TARGET_SCOPE = re.compile(
    r"(?m)^targetScope\s*=\s*'(resourceGroup|subscription|managementGroup|tenant)'\s*$"
)


def _read_regular_utf8(root: Path, relative: Path) -> tuple[str | None, str | None]:
    current = root
    for index, part in enumerate(relative.parts):
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            return None, f"{relative.as_posix()}: file does not exist"
        except OSError as exc:
            return None, f"{relative.as_posix()}: unreadable path ({exc})"
        if stat.S_ISLNK(info.st_mode):
            return None, f"{relative.as_posix()}: symlinks are not allowed"
        if index < len(relative.parts) - 1 and not stat.S_ISDIR(info.st_mode):
            return None, f"{relative.as_posix()}: parent is not a directory"
    if not stat.S_ISREG(info.st_mode):
        return None, f"{relative.as_posix()}: must be a regular file"
    if info.st_size > MAX_FILE_BYTES:
        return None, f"{relative.as_posix()}: exceeds {MAX_FILE_BYTES} byte limit"
    try:
        return current.read_bytes().decode("utf-8", errors="strict"), None
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"{relative.as_posix()}: invalid UTF-8 ({exc})"


def _list_regular_files(
    root: Path, directory: Path, suffix: str
) -> tuple[list[Path], list[str]]:
    errors: list[str] = []
    full = root / directory
    try:
        info = full.lstat()
    except OSError:
        return [], [f"{directory.as_posix()}: directory missing or unreadable"]
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        return [], [f"{directory.as_posix()}: must be a real directory"]
    files: list[Path] = []
    for entry in sorted(os.scandir(full), key=lambda item: item.name):
        rel = directory / entry.name
        try:
            mode = entry.stat(follow_symlinks=False).st_mode
        except OSError as exc:
            errors.append(f"{rel.as_posix()}: stat failed ({exc})")
            continue
        if stat.S_ISLNK(mode):
            errors.append(f"{rel.as_posix()}: symlinks are not allowed")
            continue
        if stat.S_ISREG(mode) and entry.name.endswith(suffix):
            files.append(rel)
    if not files and not errors:
        errors.append(f"{directory.as_posix()}: no {suffix} files found")
    return files, errors


def _scan_hcl(text: str, rel: str) -> tuple[str, list[str]]:
    """Lex HCL2 text: verify balanced strings/heredocs/comments/delimiters.

    Returns code stripped of comments and string contents (preserving newlines)
    plus any syntax findings.
    """
    errors: list[str] = []
    out: list[str] = []
    stack: list[tuple[str, int]] = []
    pairs = {"{": "}", "[": "]", "(": ")"}
    closing = {v: k for k, v in pairs.items()}
    i = 0
    n = len(text)
    line = 1
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if ch == "\n":
            out.append("\n")
            line += 1
            i += 1
            continue
        if ch == "#" or (ch == "/" and nxt == "/"):
            while i < n and text[i] != "\n":
                i += 1
            continue
        if ch == "/" and nxt == "*":
            start_line = line
            i += 2
            closed = False
            while i < n:
                if text[i] == "\n":
                    out.append("\n")
                    line += 1
                    i += 1
                elif text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    i += 2
                    closed = True
                    break
                else:
                    i += 1
            if not closed:
                errors.append(f"{rel}:{start_line}: unterminated block comment")
            continue
        if ch == "<" and nxt == "<":
            match = re.match(r"<<-?([A-Za-z_][A-Za-z0-9_]*)\r?\n", text[i:])
            if match:
                marker = match.group(1)
                start_line = line
                i += match.end()
                out.append('""\n')
                line += 1
                found_end = False
                while i < n:
                    end_nl = text.find("\n", i)
                    seg = text[i:] if end_nl == -1 else text[i:end_nl]
                    if seg.strip() == marker:
                        found_end = True
                        i = n if end_nl == -1 else end_nl + 1
                        out.append("\n")
                        line += 1
                        break
                    out.append("\n")
                    line += 1
                    if end_nl == -1:
                        i = n
                        break
                    i = end_nl + 1
                if not found_end:
                    errors.append(
                        f"{rel}:{start_line}: unterminated heredoc <<{marker}"
                    )
                continue
        if ch == '"':
            start_line = line
            out.append('"')
            i += 1
            closed = False
            while i < n:
                c = text[i]
                if c == "\\" and i + 1 < n:
                    out.append(" ")
                    i += 2
                    continue
                if c == '"':
                    out.append('"')
                    i += 1
                    closed = True
                    break
                if c == "\n":
                    errors.append(
                        f"{rel}:{start_line}: unescaped newline in HCL string"
                    )
                    out.append("\n")
                    line += 1
                    i += 1
                    break
                # Keep simple interpolation references visible for var./module. checks
                out.append(c)
                i += 1
            if not closed:
                errors.append(f"{rel}:{start_line}: unterminated HCL string")
            continue
        if ch in pairs:
            stack.append((ch, line))
        elif ch in closing:
            if not stack or stack[-1][0] != closing[ch]:
                errors.append(f"{rel}:{line}: unexpected closing delimiter {ch!r}")
            else:
                stack.pop()
        out.append(ch)
        i += 1
    for opener, open_line in stack:
        errors.append(f"{rel}:{open_line}: unclosed delimiter {opener!r}")
    return "".join(out), errors


def _scan_bicep(text: str, rel: str) -> tuple[str, list[str]]:
    """Lex Bicep text: reject `#` comments outside strings, check strings/delimiters."""
    errors: list[str] = []
    out: list[str] = []
    stack: list[tuple[str, int]] = []
    pairs = {"{": "}", "[": "]", "(": ")"}
    closing = {v: k for k, v in pairs.items()}
    i = 0
    n = len(text)
    line = 1
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if ch == "\n":
            out.append("\n")
            line += 1
            i += 1
            continue
        if ch == "/" and nxt == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if ch == "/" and nxt == "*":
            start_line = line
            i += 2
            closed = False
            while i < n:
                if text[i] == "\n":
                    out.append("\n")
                    line += 1
                    i += 1
                elif text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    i += 2
                    closed = True
                    break
                else:
                    i += 1
            if not closed:
                errors.append(f"{rel}:{start_line}: unterminated block comment")
            continue
        if ch == "#":
            errors.append(
                f"{rel}:{line}: invalid '#' comment in Bicep (use '//' instead)"
            )
            while i < n and text[i] != "\n":
                i += 1
            continue
        if text[i : i + 3] == "'''":
            start_line = line
            out.append("'''")
            i += 3
            closed = False
            while i < n:
                if text[i : i + 3] == "'''":
                    out.append("'''")
                    i += 3
                    closed = True
                    break
                if text[i] == "\n":
                    out.append("\n")
                    line += 1
                else:
                    out.append(" ")
                i += 1
            if not closed:
                errors.append(f"{rel}:{start_line}: unterminated multiline string")
            continue
        if ch == "'":
            start_line = line
            out.append("'")
            i += 1
            closed = False
            while i < n:
                c = text[i]
                if c == "\\" and i + 1 < n:
                    out.append(" ")
                    i += 2
                    continue
                if c == "'":
                    out.append("'")
                    i += 1
                    closed = True
                    break
                if c == "\n":
                    errors.append(
                        f"{rel}:{start_line}: unescaped newline in Bicep string"
                    )
                    out.append("\n")
                    line += 1
                    i += 1
                    break
                out.append(c)
                i += 1
            if not closed:
                errors.append(f"{rel}:{start_line}: unterminated Bicep string")
            continue
        if ch in pairs:
            stack.append((ch, line))
        elif ch in closing:
            if not stack or stack[-1][0] != closing[ch]:
                errors.append(f"{rel}:{line}: unexpected closing delimiter {ch!r}")
            else:
                stack.pop()
        out.append(ch)
        i += 1
    for opener, open_line in stack:
        errors.append(f"{rel}:{open_line}: unclosed delimiter {opener!r}")
    return "".join(out), errors


def _extract_brace_block(text: str, open_brace_index: int) -> str | None:
    depth = 0
    for idx in range(open_brace_index, len(text)):
        if text[idx] == "{":
            depth += 1
        elif text[idx] == "}":
            depth -= 1
            if depth == 0:
                return text[open_brace_index + 1 : idx]
    return None


def _check_secrets(text: str, rel: str) -> list[str]:
    findings: list[str] = []
    for name, pattern in _SECRET_PATTERNS:
        if pattern.search(text):
            findings.append(f"{rel}: forbidden secret/credential pattern ({name})")
    return findings


def validate_terraform_offline(root: Path) -> tuple[list[str], int]:
    files, errors = _list_regular_files(root, AWS_TF_DIR, ".tf")
    if errors:
        return errors, 0

    declared_vars: set[str] = set()
    declared_modules: set[str] = set()
    declared_resources: set[tuple[str, str]] = set()
    declared_data: set[tuple[str, str]] = set()
    declared_outputs: set[str] = set()
    referenced_vars: list[tuple[str, str]] = []
    referenced_modules: list[tuple[str, str]] = []
    has_terraform_block = False
    has_required_providers = False

    for rel_path in files:
        rel = rel_path.as_posix()
        raw, read_err = _read_regular_utf8(root, rel_path)
        if read_err or raw is None:
            errors.append(read_err or f"{rel}: unreadable")
            continue
        errors.extend(_check_secrets(raw, rel))
        cleaned, lex_errors = _scan_hcl(raw, rel)
        errors.extend(lex_errors)
        if lex_errors:
            continue

        # Check top-level non-empty lines begin with a valid HCL block keyword or closing brace
        depth = 0
        for line_no, raw_line in enumerate(cleaned.splitlines(), start=1):
            stripped = raw_line.strip()
            if depth == 0 and stripped:
                token = stripped.split(None, 1)[0]
                if token not in _TF_TOP_KEYWORDS and not stripped.startswith("}"):
                    errors.append(
                        f"{rel}:{line_no}: unexpected top-level Terraform statement {token!r}"
                    )
            depth += raw_line.count("{") - raw_line.count("}")

        if re.search(r"(?m)^terraform\s*\{", cleaned):
            has_terraform_block = True
            if "required_providers" in cleaned:
                has_required_providers = True

        for name in _TF_VAR_DECL.findall(cleaned):
            if name in declared_vars:
                errors.append(f"{rel}: duplicate Terraform variable {name!r}")
            declared_vars.add(name)
        for name in _TF_MODULE_DECL.findall(cleaned):
            if name in declared_modules:
                errors.append(f"{rel}: duplicate Terraform module {name!r}")
            declared_modules.add(name)
        for rtype, rname in _TF_RESOURCE_DECL.findall(cleaned):
            key = (rtype, rname)
            if key in declared_resources:
                errors.append(f"{rel}: duplicate Terraform resource {rtype}.{rname}")
            declared_resources.add(key)
        for dtype, dname in _TF_DATA_DECL.findall(cleaned):
            key = (dtype, dname)
            if key in declared_data:
                errors.append(f"{rel}: duplicate Terraform data {dtype}.{dname}")
            declared_data.add(key)
        for name in _TF_OUTPUT_DECL.findall(cleaned):
            if name in declared_outputs:
                errors.append(f"{rel}: duplicate Terraform output {name!r}")
            declared_outputs.add(name)

        for name in _TF_VAR_REF.findall(cleaned):
            referenced_vars.append((rel, name))
        for name in _TF_MODULE_REF.findall(cleaned):
            referenced_modules.append((rel, name))

    if not has_terraform_block or not has_required_providers:
        errors.append(
            f"{AWS_TF_DIR.as_posix()}: missing terraform {{ required_providers {{ ... }} }} block"
        )
    for rel, var_name in referenced_vars:
        if var_name not in declared_vars:
            errors.append(f"{rel}: references undeclared variable var.{var_name}")
    for rel, mod_name in referenced_modules:
        if mod_name not in declared_modules:
            errors.append(f"{rel}: references undeclared module module.{mod_name}")

    return errors, len(files)


def _parse_bicep_interface(cleaned: str, rel: str) -> tuple[dict[str, Any], list[str]]:
    errors: list[str] = []
    symbols: set[str] = set()
    params: dict[str, bool] = {}  # name -> has_default
    outputs: set[str] = set()
    modules: list[dict[str, Any]] = []

    def _register(name: str, kind: str) -> None:
        if name in symbols:
            errors.append(f"{rel}: duplicate Bicep symbol {name!r} ({kind})")
        symbols.add(name)

    for match in _BICEP_PARAM_DECL.finditer(cleaned):
        name, _ptype, default = match.groups()
        _register(name, "param")
        params[name] = default is not None

    for match in _BICEP_VAR_DECL.finditer(cleaned):
        _register(match.group(1), "var")

    for match in _BICEP_OUTPUT_DECL.finditer(cleaned):
        name = match.group(1)
        if name in outputs:
            errors.append(f"{rel}: duplicate Bicep output {name!r}")
        outputs.add(name)

    for match in _BICEP_RESOURCE_DECL.finditer(cleaned):
        sym, type_and_ver = match.groups()
        _register(sym, "resource")
        if not _BICEP_API_VERSION.fullmatch(type_and_ver):
            errors.append(
                f"{rel}: invalid Bicep resource API version {type_and_ver!r} on {sym}"
            )

    for match in _BICEP_MODULE_DECL.finditer(cleaned):
        sym, target = match.groups()
        _register(sym, "module")
        block = _extract_brace_block(cleaned, match.end() - 1) or ""
        passed_params: set[str] = set()
        params_match = re.search(r"\bparams\s*:\s*\{", block)
        if params_match:
            params_body = _extract_brace_block(block, params_match.end() - 1) or ""
            for p_line in params_body.splitlines():
                key_match = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:", p_line)
                if key_match:
                    passed_params.add(key_match.group(1))
        modules.append(
            {"symbol": sym, "target": target, "passed_params": passed_params}
        )

    for line_no, raw_line in enumerate(cleaned.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("targetScope") and not _BICEP_TARGET_SCOPE.fullmatch(
            stripped
        ):
            errors.append(f"{rel}:{line_no}: invalid targetScope declaration")

    return {"params": params, "outputs": outputs, "modules": modules}, errors


def validate_bicep_offline(root: Path) -> tuple[list[str], int]:
    files, errors = _list_regular_files(root, AZURE_BICEP_DIR, ".bicep")
    if errors:
        return errors, 0

    cleaned_by_rel: dict[str, str] = {}
    interfaces: dict[str, dict[str, Any]] = {}

    for rel_path in files:
        rel = rel_path.as_posix()
        raw, read_err = _read_regular_utf8(root, rel_path)
        if read_err or raw is None:
            errors.append(read_err or f"{rel}: unreadable")
            continue
        errors.extend(_check_secrets(raw, rel))
        cleaned, lex_errors = _scan_bicep(raw, rel)
        errors.extend(lex_errors)
        if lex_errors:
            continue
        cleaned_by_rel[rel] = cleaned
        iface, iface_errors = _parse_bicep_interface(cleaned, rel)
        errors.extend(iface_errors)
        interfaces[rel] = iface

    # Validate module references, parameter contracts, and output references
    bicep_root_resolved = (root / AZURE_BICEP_DIR).resolve()
    for rel, iface in interfaces.items():
        cleaned = cleaned_by_rel[rel]
        parent_dir = (root / rel).parent
        for mod in iface["modules"]:
            target = mod["target"]
            sym = mod["symbol"]
            if target.startswith(("br:", "ts:")):
                continue
            if not target.endswith(".bicep"):
                errors.append(
                    f"{rel}: local Bicep module {sym!r} target {target!r} must end with .bicep"
                )
                continue
            resolved = (parent_dir / target).resolve()
            try:
                rel_target = resolved.relative_to(root.resolve()).as_posix()
                resolved.relative_to(bicep_root_resolved)
            except ValueError:
                errors.append(
                    f"{rel}: Bicep module {sym!r} escapes {AZURE_BICEP_DIR.as_posix()}"
                )
                continue
            if rel_target not in interfaces:
                errors.append(
                    f"{rel}: Bicep module {sym!r} target {target!r} not found"
                )
                continue
            child = interfaces[rel_target]
            for supplied in sorted(mod["passed_params"]):
                if supplied not in child["params"]:
                    errors.append(
                        f"{rel}: module {sym!r} passes undeclared param {supplied!r} to {rel_target}"
                    )
            for req_param, has_default in sorted(child["params"].items()):
                if not has_default and req_param not in mod["passed_params"]:
                    errors.append(
                        f"{rel}: module {sym!r} omits required param {req_param!r} for {rel_target}"
                    )
            for out_ref in re.findall(
                rf"\b{re.escape(sym)}\.outputs\.([A-Za-z_][A-Za-z0-9_]*)", cleaned
            ):
                if out_ref not in child["outputs"]:
                    errors.append(
                        f"{rel}: references undeclared output {sym}.outputs.{out_ref} (from {rel_target})"
                    )

    return errors, len(files)


def validate_guidance(root: Path) -> list[str]:
    errors: list[str] = []
    for rel_path in REQUIRED_GUIDANCE:
        text, err = _read_regular_utf8(root, rel_path)
        if err:
            errors.append(err)
        elif text is not None and not text.strip():
            errors.append(f"{rel_path.as_posix()}: adjacent guidance README is empty")
    return errors


def _docker_available() -> bool:
    docker = shutil.which("docker")
    if not docker:
        return False
    try:
        proc = subprocess.run(
            [docker, "info"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return proc.returncode == 0
    except OSError, subprocess.TimeoutExpired:
        return False


def _docker_image_cached(image: str) -> bool:
    docker = shutil.which("docker")
    if not docker:
        return False
    try:
        proc = subprocess.run(
            [docker, "image", "inspect", image],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return proc.returncode == 0
    except OSError, subprocess.TimeoutExpired:
        return False


def _native_subprocess_env(tmpdir: str) -> dict[str, str]:
    """Provide a writable scratch HOME so native CLIs work under HOME=/nonexistent."""
    return {
        **os.environ,
        "HOME": tmpdir,
        "XDG_CACHE_HOME": tmpdir,
        "XDG_CONFIG_HOME": tmpdir,
        "DOTNET_CLI_HOME": tmpdir,
        "DOTNET_BUNDLE_EXTRACT_BASE_DIR": tmpdir,
        "BICEP_CHECK_VERSION": "false",
        "AZURE_CORE_COLLECT_TELEMETRY": "false",
        "CHECKPOINT_DISABLE": "1",
        "TF_IN_AUTOMATION": "1",
    }


def _find_offline_bicep_binary() -> str | None:
    direct = shutil.which("bicep")
    if direct:
        return direct
    for base_env in ("AZURE_CONFIG_DIR", "HOME"):
        raw = os.environ.get(base_env)
        if not raw or raw == "/nonexistent":
            continue
        candidate = (
            Path(raw) / "bin" / "bicep"
            if base_env == "AZURE_CONFIG_DIR"
            else Path(raw) / ".azure" / "bin" / "bicep"
        )
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def _run_native_terraform(root: Path, *, require_native: bool) -> dict[str, Any]:
    for binary in ("tofu", "terraform"):
        found = shutil.which(binary)
        if found:
            cmd = [found, "fmt", "-check", "-diff", "-recursive", AWS_TF_DIR.as_posix()]
            try:
                with tempfile.TemporaryDirectory(prefix="cloud-tf-") as tmpdir:
                    proc = subprocess.run(
                        cmd,
                        cwd=root,
                        env=_native_subprocess_env(tmpdir),
                        capture_output=True,
                        text=True,
                        timeout=NATIVE_TIMEOUT_SECONDS,
                        check=False,
                    )
            except (OSError, subprocess.TimeoutExpired) as exc:
                return {
                    "target": AWS_TF_DIR.as_posix(),
                    "depth": "native-format",
                    "tool": binary,
                    "mode": "binary",
                    "fallback": "none",
                    "lane": "repo-static",
                    "result": "FAIL",
                    "detail": f"{binary} execution failed ({exc})",
                }
            return {
                "target": AWS_TF_DIR.as_posix(),
                "depth": "native-format",
                "tool": binary,
                "mode": "binary",
                "fallback": "none",
                "lane": "repo-static",
                "result": "PASS" if proc.returncode == 0 else "FAIL",
                "detail": (proc.stdout or proc.stderr).strip()[:400],
            }

    if _docker_available() and (require_native or _docker_image_cached(OPENTOFU_IMAGE)):
        cmd = [
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--read-only",
            "--tmpfs",
            "/tmp",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "-v",
            f"{root.resolve()}:/project:ro",
            "-w",
            "/project",
            OPENTOFU_IMAGE,
            "fmt",
            "-check",
            "-diff",
            "-recursive",
            AWS_TF_DIR.as_posix(),
        ]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=NATIVE_TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return {
                "target": AWS_TF_DIR.as_posix(),
                "depth": "native-format",
                "tool": OPENTOFU_IMAGE,
                "mode": "container",
                "fallback": "none",
                "lane": "repo-static",
                "result": "FAIL",
                "detail": f"container execution failed ({exc})",
            }
        return {
            "target": AWS_TF_DIR.as_posix(),
            "depth": "native-format",
            "tool": OPENTOFU_IMAGE,
            "mode": "container",
            "fallback": "none",
            "lane": "repo-static",
            "result": "PASS" if proc.returncode == 0 else "FAIL",
            "detail": (proc.stdout or proc.stderr).strip()[:400],
        }

    return {
        "target": AWS_TF_DIR.as_posix(),
        "depth": "native-format",
        "tool": "none",
        "mode": "unavailable",
        "fallback": "python-offline-static",
        "lane": "repo-static",
        "result": "FAIL" if require_native else "DEFER",
        "detail": (
            "host tofu/terraform unavailable and pinned OpenTofu image not cached locally; "
            "offline static HCL validation enforced"
        ),
    }


def _run_native_bicep(root: Path, *, require_native: bool) -> dict[str, Any]:
    main_bicep = (AZURE_BICEP_DIR / "main.bicep").as_posix()
    bicep = _find_offline_bicep_binary()
    if bicep:
        cmd = [bicep, "build", "--stdout", main_bicep]
        mode = "binary"
        tool = "bicep"
    elif _docker_available() and (
        require_native or _docker_image_cached(AZURE_CLI_IMAGE)
    ):
        cmd = [
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--read-only",
            "--tmpfs",
            "/tmp",
            "-e",
            "BICEP_CHECK_VERSION=false",
            "-v",
            f"{root.resolve()}:/project:ro",
            "-w",
            "/project",
            AZURE_CLI_IMAGE,
            "az",
            "bicep",
            "build",
            "--stdout",
            "--file",
            main_bicep,
        ]
        mode = "container"
        tool = AZURE_CLI_IMAGE
    else:
        return {
            "target": AZURE_BICEP_DIR.as_posix(),
            "depth": "native-build",
            "tool": "none",
            "mode": "unavailable",
            "fallback": "python-offline-static",
            "lane": "repo-static",
            "result": "FAIL" if require_native else "DEFER",
            "detail": (
                "host offline bicep binary unavailable and pinned Azure CLI image not cached locally; "
                "offline static Bicep validation enforced"
            ),
        }

    try:
        with tempfile.TemporaryDirectory(prefix="cloud-bicep-") as tmpdir:
            proc = subprocess.run(
                cmd,
                cwd=root,
                env=_native_subprocess_env(tmpdir),
                capture_output=True,
                text=True,
                timeout=NATIVE_TIMEOUT_SECONDS,
                check=False,
            )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {
            "target": AZURE_BICEP_DIR.as_posix(),
            "depth": "native-build",
            "tool": tool,
            "mode": mode,
            "fallback": "none",
            "lane": "repo-static",
            "result": "FAIL",
            "detail": f"{tool} execution failed ({exc})",
        }
    return {
        "target": AZURE_BICEP_DIR.as_posix(),
        "depth": "native-build",
        "tool": tool,
        "mode": mode,
        "fallback": "none",
        "lane": "repo-static",
        "result": "PASS" if proc.returncode == 0 else "FAIL",
        "detail": (proc.stderr or "").strip()[:400],
    }


def validate_all(
    root: Path, *, require_native: bool = False, skip_native: bool = False
) -> tuple[bool, dict[str, Any]]:
    guidance_errors = validate_guidance(root)
    tf_errors, tf_count = validate_terraform_offline(root)
    bicep_errors, bicep_count = validate_bicep_offline(root)

    rows: list[dict[str, Any]] = [
        {
            "target": "examples/cloud-guidance",
            "depth": "guidance-presence",
            "tool": "python3",
            "mode": "offline-static",
            "fallback": "none",
            "lane": "repo-static",
            "result": "PASS" if not guidance_errors else "FAIL",
            "files": len(REQUIRED_GUIDANCE),
            "errors": guidance_errors,
        },
        {
            "target": AWS_TF_DIR.as_posix(),
            "depth": "syntax-contract",
            "tool": "python3",
            "mode": "offline-static",
            "fallback": "none",
            "lane": "repo-static",
            "result": "PASS" if not tf_errors else "FAIL",
            "files": tf_count,
            "errors": tf_errors,
        },
        {
            "target": AZURE_BICEP_DIR.as_posix(),
            "depth": "syntax-contract",
            "tool": "python3",
            "mode": "offline-static",
            "fallback": "none",
            "lane": "repo-static",
            "result": "PASS" if not bicep_errors else "FAIL",
            "files": bicep_count,
            "errors": bicep_errors,
        },
    ]

    if not skip_native:
        rows.append(_run_native_terraform(root, require_native=require_native))
        rows.append(_run_native_bicep(root, require_native=require_native))

    passed = all(row["result"] != "FAIL" for row in rows)
    return passed, {"version": 1, "results": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repository root path")
    parser.add_argument(
        "--require-native",
        action="store_true",
        help="Fail if host CLI or pinned container native check cannot run",
    )
    parser.add_argument(
        "--skip-native",
        action="store_true",
        help="Run only the mandatory pure-Python offline static checks",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON evidence report",
    )
    args = parser.parse_args()
    passed, report = validate_all(
        Path(args.root).resolve(),
        require_native=args.require_native,
        skip_native=args.skip_native,
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for row in report["results"]:
            status = row["result"]
            print(
                f"[{status}] {row['target']} depth={row['depth']} "
                f"tool={row['tool']} mode={row['mode']} "
                f"fallback={row['fallback']} lane={row['lane']}"
            )
            for err in row.get("errors", []):
                print(f"  - {err}", file=sys.stderr)
            if status == "FAIL" and row.get("detail"):
                print(f"  - {row['detail']}", file=sys.stderr)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
