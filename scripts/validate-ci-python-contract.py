#!/usr/bin/env python3
"""Validate local Python pins, pre-commit revisions, and scoped hosted CI."""

from __future__ import annotations

import argparse
import os
import re
import shlex
import stat
from pathlib import Path
from typing import Any, NoReturn

import yaml
import yaml.constructor
import yaml.resolver


DIRECT_REQUIREMENTS_PATH = Path(".github/requirements/ci-validation.in")
LOCK_PATH = Path(".github/requirements/ci-validation.txt")
WORKFLOW_PATH = Path(".github/workflows/ci.yml")
METADATA_WORKFLOW_PATH = Path(".github/workflows/pr-metadata.yml")
PRE_COMMIT_CONFIG_PATH = Path(".pre-commit-config.yaml")
PR_METADATA_SCRIPT_PATH = Path("scripts/validate-pr-metadata.py")
PR_TEMPLATE_PATH = Path(".github/PULL_REQUEST_TEMPLATE.md")
GIT_POLICY_PATH = Path("docs/00.workspace/03.process/0004-git.md")
BRANCH_REGEX_PATTERN = re.compile(r"allowed_branch_regex='\^\(([^)']*)\)/'")
BRANCH_TEMPLATE_PATTERN = re.compile(
    r"(?m)^- The source branch uses an approved prefix:([^\n]*)$"
)
BRANCH_POLICY_PATTERN = re.compile(r"head branch starts with one of ([^.]*)\.")
ACTION_REF_PATTERN = re.compile(r"^actions/(checkout|setup-python|cache)@[0-9a-f]{40}$")
PIN_PATTERN = re.compile(
    r"^(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)"
    r"==(?P<version>[A-Za-z0-9][A-Za-z0-9.+_-]*)$"
)
HASH_PATTERN = re.compile(r"^--hash=sha256:(?P<digest>[0-9a-f]{64})$")
FULL_COMMIT_PATTERN = re.compile(r"^[0-9a-f]{40}$")
MAX_SHELL_COMMAND_CHARS = 65536
MAX_SHELL_RECURSION = 6
SHELL_RESERVED_PREFIXES = frozenset(
    {
        "case",
        "do",
        "done",
        "elif",
        "else",
        "esac",
        "fi",
        "for",
        "if",
        "in",
        "select",
        "then",
        "until",
        "while",
        "{",
        "}",
    }
)
SHELL_WRAPPERS = frozenset(
    {"command", "env", "exec", "nohup", "sudo", "time", "nice", "setsid", "timeout"}
)
SHELL_INTERPRETERS = frozenset({"bash", "dash", "ksh", "sh", "zsh"})
SHELL_UNSUPPORTED_EXECUTABLES = frozenset(
    {".", "alias", "builtin", "coproc", "eval", "function", "source"}
)
SHELL_EXPLICIT_SAFE_COMMANDS = frozenset(
    {
        "[",
        "[[",
        "curl",
        "echo",
        "exit",
        "false",
        "grep",
        "install",
        "mypython",
        "pipx",
        "printf",
        "set",
        "sha256sum",
        "tar",
        "test",
        "true",
    }
)
TAR_EXECUTION_LONG_OPTIONS = frozenset(
    {
        "--checkpoint-action",
        "--compress-program",
        "--filter",
        "--info-script",
        "--new-volume-script",
        "--rmt-command",
        "--rsh-command",
        "--to-command",
        "--use-compress-program",
    }
)
# Read-only inspection plus the ref binding that names an exact-SHA checkout.
# An immutable checkout of one commit detaches HEAD, and archive retention is
# proved against a named ref, so the workflow must be able to name the commit
# it already checked out without moving it.
GIT_SAFE_SUBCOMMANDS = frozenset(
    {
        "cat-file",
        "diff",
        "ls-tree",
        "rev-parse",
        "switch",
        "symbolic-ref",
    }
)
GIT_EXECUTION_LONG_OPTIONS_BY_SUBCOMMAND = {
    "cat-file": {
        "--filters": "--fi",
        "--textconv": "--t",
    },
    "diff": {
        "--ext-diff": "--ext",
        "--textconv": "--textc",
    },
    # Submodule recursion reaches content outside the validated checkout.
    "switch": {
        "--recurse-submodules": "--r",
    },
}
GIT_EXACT_SAFE_LONG_OPTIONS_BY_SUBCOMMAND = {
    "diff": frozenset({"--text"}),
}
INSTALL_EXECUTION_LONG_OPTIONS = frozenset({"--strip", "--strip-program"})
PIP_GLOBAL_OPTIONS_WITH_VALUE = frozenset(
    {
        "--cache-dir",
        "--cert",
        "--client-cert",
        "--default-timeout",
        "--exists-action",
        "--keyring-provider",
        "--local-log",
        "--log",
        "--log-file",
        "--proxy",
        "--python",
        "--resume-retries",
        "--retries",
        "--timeout",
        "--trusted-host",
        "--use-deprecated",
        "--use-feature",
    }
)
PIP_GLOBAL_FLAG_OPTIONS = frozenset(
    {
        "--debug",
        "--disable-pip-version-check",
        "--help",
        "--isolated",
        "--no-cache-dir",
        "--no-color",
        "--no-input",
        "--no-python-version-warning",
        "--quiet",
        "--require-venv",
        "--require-virtualenv",
        "--verbose",
        "--version",
    }
)
PIP_GLOBAL_SHORT_FLAG_CHARACTERS = frozenset("hqvV")
WRAPPER_OPTIONS_WITH_VALUE = {
    "env": frozenset({"-C", "--chdir", "-u", "--unset"}),
    "exec": frozenset({"-a"}),
    "sudo": frozenset(
        {
            "-C",
            "-D",
            "-R",
            "-T",
            "-U",
            "-g",
            "-h",
            "-p",
            "-r",
            "-t",
            "-u",
            "--chdir",
            "--close-from",
            "--group",
            "--host",
            "--other-user",
            "--prompt",
            "--role",
            "--type",
            "--user",
        }
    ),
    "time": frozenset({"-f", "-o", "--format", "--output"}),
    "nice": frozenset({"-n", "--adjustment"}),
    "timeout": frozenset({"-k", "--kill-after"}),
}


class ContractError(ValueError):
    """A stable CI Python contract finding."""

    def __init__(self, rule_id: str, detail: str):
        self.rule_id = rule_id
        self.detail = detail
        super().__init__(f"{rule_id}: {detail}")


def fail(rule_id: str, detail: str) -> NoReturn:
    raise ContractError(rule_id, detail)


class ShellGuardError(ValueError):
    """A bounded shell command could not be classified safely."""


def _shell_guard_error() -> NoReturn:
    raise ShellGuardError("shell command is outside the bounded grammar")


def _is_shell_comment_start(text: str, index: int) -> bool:
    return index == 0 or text[index - 1].isspace() or text[index - 1] in ";&|()"


def _find_command_substitution_end(text: str, start: int) -> int:
    depth = 1
    quote: str | None = None
    index = start + 2
    while index < len(text):
        character = text[index]
        if quote == "'":
            if character == "'":
                quote = None
            index += 1
            continue
        if character == '"':
            quote = None if quote == '"' else '"'
            index += 1
            continue
        if character == "'" and quote is None:
            quote = "'"
            index += 1
            continue
        if character == "\\":
            index += 2
            continue
        if (
            quote is None
            and character == "#"
            and _is_shell_comment_start(
                text,
                index,
            )
        ):
            newline = text.find("\n", index)
            if newline < 0:
                _shell_guard_error()
            index = newline + 1
            continue
        if character == "$" and index + 1 < len(text) and text[index + 1] == "(":
            depth += 1
            index += 2
            continue
        if quote is None and character == "(":
            depth += 1
        elif quote is None and character == ")":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    _shell_guard_error()


def _mask_and_check_command_substitutions(
    text: str,
    recursion: int,
) -> tuple[str, bool]:
    output: list[str] = []
    quote: str | None = None
    index = 0
    while index < len(text):
        character = text[index]
        if quote == "'":
            output.append(character)
            if character == "'":
                quote = None
            index += 1
            continue
        if character == "\\":
            output.append(character)
            if index + 1 < len(text):
                output.append(text[index + 1])
            index += 2
            continue
        if character == "'" and quote is None:
            quote = "'"
            output.append(character)
            index += 1
            continue
        if character == '"':
            quote = None if quote == '"' else '"'
            output.append(character)
            index += 1
            continue
        if (
            quote is None
            and character == "#"
            and _is_shell_comment_start(
                text,
                index,
            )
        ):
            newline = text.find("\n", index)
            if newline < 0:
                output.append(text[index:])
                break
            output.append(text[index:newline])
            output.append("\n")
            index = newline + 1
            continue
        if character == "$" and index + 1 < len(text) and text[index + 1] == "(":
            end = _find_command_substitution_end(text, index)
            payload = text[index + 2 : end]
            if _shell_contains_pip_install(payload, recursion + 1):
                return "", True
            output.append("__command_substitution__")
            index = end + 1
            continue
        if character == "`":
            end = index + 1
            while end < len(text):
                if text[end] == "\\":
                    end += 2
                    continue
                if text[end] == "`":
                    break
                end += 1
            if end >= len(text):
                _shell_guard_error()
            if _shell_contains_pip_install(text[index + 1 : end], recursion + 1):
                return "", True
            output.append("__command_substitution__")
            index = end + 1
            continue
        output.append(character)
        index += 1
    return "".join(output), False


def _is_shell_control_token(token: str) -> bool:
    return bool(token) and all(character in ";&|()!" for character in token)


def _mask_shell_quoted_text(text: str) -> str:
    output: list[str] = []
    quote: str | None = None
    index = 0
    while index < len(text):
        character = text[index]
        if character == "\\" and quote != "'":
            output.append(" ")
            if index + 1 < len(text):
                output.append(" ")
            index += 2
            continue
        if (
            quote is None
            and character == "#"
            and _is_shell_comment_start(
                text,
                index,
            )
        ):
            newline = text.find("\n", index)
            if newline < 0:
                output.extend(" " for _ in text[index:])
                return "".join(output)
            output.extend(" " for _ in text[index:newline])
            output.append("\n")
            index = newline + 1
            continue
        if character in {"'", '"'}:
            if quote == character:
                quote = None
            elif quote is None:
                quote = character
            output.append(" ")
        elif character == "\n" and quote is not None:
            _shell_guard_error()
        elif quote is None:
            output.append(character)
        else:
            output.append(" ")
        index += 1
    return "".join(output)


def _shell_simple_commands(text: str) -> list[list[str]]:
    unsupported = (
        r"(?:^|[;|&()\n])[ \t]*(?:function|coproc|alias|source|builtin|eval)[ \t]",
        r"(?:^|[;|&()\n])[ \t]*\.[ \t]",
        r"(?:^|[;|&()\n])[A-Za-z_][A-Za-z0-9_]*[ \t]*=\s*\(",
        r"(?:^|[;|&()\n])[A-Za-z_][A-Za-z0-9_]*\s*\(\)\s*\{",
        r"(?:<<|<\(|>\()",
        r"\|[ \t]*(?:sh|bash|dash|ksh|zsh)(?:[ \t]|$)",
    )
    syntax_text = _mask_shell_quoted_text(text)
    if any(re.search(pattern, syntax_text) for pattern in unsupported):
        _shell_guard_error()
    commands: list[list[str]] = []
    case_pattern_expected: list[bool] = []
    for line in text.splitlines() or [""]:
        stripped_line = line.strip()
        if re.fullmatch(r"case\b.*\bin", stripped_line):
            case_pattern_expected.append(True)
            continue
        if stripped_line == "esac":
            if not case_pattern_expected:
                _shell_guard_error()
            case_pattern_expected.pop()
            continue
        if case_pattern_expected and case_pattern_expected[-1]:
            if not re.fullmatch(
                r"[A-Za-z0-9_.*?:-]+(?:\|[A-Za-z0-9_.*?:-]+)*\)",
                stripped_line,
            ):
                _shell_guard_error()
            case_pattern_expected[-1] = False
            continue
        if case_pattern_expected and stripped_line == ";;":
            case_pattern_expected[-1] = True
            continue
        lexer = shlex.shlex(
            line,
            posix=True,
            punctuation_chars=";&|()",
        )
        lexer.commenters = "#"
        lexer.whitespace_split = True
        try:
            tokens = list(lexer)
        except ValueError:
            _shell_guard_error()
        current: list[str] = []
        case_header = False
        redirection_target = False
        for token in tokens:
            if redirection_target:
                current.append(token)
                redirection_target = False
                continue
            if token == "case" and not current:
                case_header = True
                continue
            if case_header:
                if token == "in":
                    case_header = False
                continue
            if _is_shell_control_token(token):
                if (
                    token == "&"
                    and current
                    and current[-1]
                    in {
                        "<",
                        "<<",
                        ">",
                        ">>",
                    }
                ):
                    current.append(token)
                    redirection_target = True
                    continue
                if current:
                    commands.append(current)
                    current = []
                continue
            if not current and token in SHELL_RESERVED_PREFIXES:
                continue
            current.append(token)
        if current:
            commands.append(current)
    if case_pattern_expected:
        _shell_guard_error()
    return commands


def _shell_basename(token: str) -> str:
    return token.rsplit("/", 1)[-1]


def _is_shell_assignment(token: str) -> bool:
    name, separator, _ = token.partition("=")
    return bool(
        separator
        and name
        and (name[0].isalpha() or name[0] == "_")
        and all(character.isalnum() or character == "_" for character in name)
    )


def _is_versioned_launcher(name: str, prefix: str) -> bool:
    if name == prefix:
        return True
    if not name.startswith(prefix):
        return False
    suffix = name[len(prefix) :]
    components = suffix.split(".")
    return (
        bool(suffix)
        and len(components) <= 2
        and all(component.isdecimal() and component for component in components)
    )


def _is_dynamic_shell_word(token: str) -> bool:
    return "$" in token or "`" in token or "__command_substitution__" in token


def _pip_subcommand(arguments: list[str]) -> str:
    """Return the bounded effective pip subcommand after supported globals."""
    index = 0
    while index < len(arguments):
        token = arguments[index]
        if _is_dynamic_shell_word(token):
            _shell_guard_error()
        if not token.startswith("-"):
            return token

        if token.startswith("--"):
            name, separator, inline_value = token.partition("=")
            if name in PIP_GLOBAL_OPTIONS_WITH_VALUE:
                if separator:
                    if not inline_value or _is_dynamic_shell_word(inline_value):
                        _shell_guard_error()
                    index += 1
                    continue
                if index + 1 >= len(arguments):
                    _shell_guard_error()
                value = arguments[index + 1]
                if not value or _is_dynamic_shell_word(value):
                    _shell_guard_error()
                index += 2
                continue
            if name in PIP_GLOBAL_FLAG_OPTIONS and not separator:
                index += 1
                continue
            _shell_guard_error()

        short_flags = token[1:]
        if not short_flags or any(
            flag not in PIP_GLOBAL_SHORT_FLAG_CHARACTERS for flag in short_flags
        ):
            _shell_guard_error()
        index += 1

    _shell_guard_error()


def _wrapper_target_index(
    words: list[str],
    start: int,
    wrapper: str,
    recursion: int,
) -> tuple[int, bool]:
    index = start + 1
    while index < len(words):
        token = words[index]
        option_name = token.split("=", 1)[0]
        if wrapper == "sudo" and (
            option_name in {"--login", "--shell"}
            or (
                token.startswith("-")
                and not token.startswith("--")
                and any(option in token[1:] for option in "is")
            )
        ):
            _shell_guard_error()
        if token == "--":
            return index + 1, False
        if wrapper == "command" and token in {"-v", "-V"}:
            return len(words), False
        if wrapper == "env" and token in {"-S", "--split-string"}:
            if index + 1 >= len(words):
                _shell_guard_error()
            return len(words), _shell_contains_pip_install(
                words[index + 1],
                recursion + 1,
            )
        if wrapper == "env" and token.startswith("--split-string="):
            return len(words), _shell_contains_pip_install(
                token.split("=", 1)[1],
                recursion + 1,
            )
        if _is_shell_assignment(token):
            index += 1
            continue
        if token.startswith("-") and token != "-":
            if (
                option_name
                in WRAPPER_OPTIONS_WITH_VALUE.get(
                    wrapper,
                    frozenset(),
                )
                and "=" not in token
            ):
                if index + 1 >= len(words):
                    _shell_guard_error()
                index += 2
            else:
                index += 1
            continue
        if wrapper == "timeout":
            if index + 1 >= len(words):
                _shell_guard_error()
            return index + 1, False
        return index, False
    return index, False


def _tar_has_execution_option(arguments: list[str]) -> bool:
    for argument in arguments:
        option_name = argument.split("=", 1)[0]
        if any(
            dangerous.startswith(option_name)
            for dangerous in TAR_EXECUTION_LONG_OPTIONS
            if len(option_name) > 3
        ):
            return True
        if argument.startswith("-") and not argument.startswith("--"):
            if "I" in argument[1:] or "F" in argument[1:]:
                return True
    if arguments and re.fullmatch(r"[A-Za-z]+", arguments[0]):
        if "I" in arguments[0] or "F" in arguments[0]:
            return True
    return False


def _arguments_have_long_option(
    arguments: list[str],
    forbidden: frozenset[str],
) -> bool:
    return any(argument.split("=", 1)[0] in forbidden for argument in arguments)


def _git_has_execution_option(
    subcommand: str,
    arguments: list[str],
) -> bool:
    forbidden = GIT_EXECUTION_LONG_OPTIONS_BY_SUBCOMMAND.get(
        subcommand,
        {},
    )
    exact_safe = GIT_EXACT_SAFE_LONG_OPTIONS_BY_SUBCOMMAND.get(
        subcommand,
        frozenset(),
    )
    for argument in arguments:
        if argument == "--":
            break
        option_name = argument.split("=", 1)[0]
        if option_name in exact_safe:
            continue
        if any(
            len(option_name) >= len(minimum_prefix)
            and dangerous.startswith(option_name)
            for dangerous, minimum_prefix in forbidden.items()
        ):
            return True
    return False


def _simple_command_is_allowed(executable: str, arguments: list[str]) -> bool:
    if executable not in SHELL_EXPLICIT_SAFE_COMMANDS:
        return False
    if executable == "tar" and _tar_has_execution_option(arguments):
        _shell_guard_error()
    if executable == "install" and (
        _arguments_have_long_option(arguments, INSTALL_EXECUTION_LONG_OPTIONS)
        or any(
            argument.startswith("-")
            and not argument.startswith("--")
            and "s" in argument[1:]
            for argument in arguments
        )
    ):
        _shell_guard_error()
    if executable == "set" and arguments != ["-euo", "pipefail"]:
        _shell_guard_error()
    if executable == "exit" and (len(arguments) != 1 or not arguments[0].isdecimal()):
        _shell_guard_error()
    return True


def _simple_command_contains_pip_install(
    words: list[str],
    recursion: int,
) -> bool:
    index = 0
    while index < len(words) and _is_shell_assignment(words[index]):
        index += 1

    wrapper_count = 0
    while index < len(words):
        executable = _shell_basename(words[index])
        if executable not in SHELL_WRAPPERS:
            break
        wrapper_count += 1
        if wrapper_count > len(words):
            _shell_guard_error()
        index, nested_install = _wrapper_target_index(
            words,
            index,
            executable,
            recursion,
        )
        if nested_install:
            return True
        while index < len(words) and _is_shell_assignment(words[index]):
            index += 1

    if index >= len(words):
        return False

    executable = _shell_basename(words[index])
    arguments = words[index + 1 :]
    if executable in SHELL_UNSUPPORTED_EXECUTABLES:
        _shell_guard_error()
    if executable in SHELL_INTERPRETERS:
        for option_index, option in enumerate(arguments):
            has_command_payload = option in {"-c", "--command"} or (
                option.startswith("-")
                and not option.startswith("--")
                and "c" in option[1:]
            )
            if not has_command_payload:
                continue
            if option_index + 1 >= len(arguments):
                _shell_guard_error()
            if _is_dynamic_shell_word(arguments[option_index + 1]):
                _shell_guard_error()
            return _shell_contains_pip_install(
                arguments[option_index + 1],
                recursion + 1,
            )
        if not arguments:
            _shell_guard_error()
        script_index = 1 if arguments[0] == "--" else 0
        if script_index >= len(arguments):
            _shell_guard_error()
        script = arguments[script_index]
        if (
            script == "-"
            or script.startswith("-")
            or script.startswith("<")
            or _is_dynamic_shell_word(script)
        ):
            _shell_guard_error()
        return False

    if _is_dynamic_shell_word(words[index]):
        _shell_guard_error()

    if _is_versioned_launcher(executable, "pip"):
        return _pip_subcommand(arguments) == "install"

    if not _is_versioned_launcher(executable, "python"):
        if _simple_command_is_allowed(executable, arguments):
            return False
        if executable == "git" and arguments and arguments[0] in GIT_SAFE_SUBCOMMANDS:
            if _git_has_execution_option(arguments[0], arguments[1:]):
                _shell_guard_error()
            return False
        _shell_guard_error()
    if any(
        argument in {"-c", "--command"}
        or (
            argument.startswith("-")
            and not argument.startswith("--")
            and "c" in argument[1:]
        )
        for argument in arguments
    ):
        _shell_guard_error()
    for module_index, argument in enumerate(arguments):
        if argument != "-m" or module_index + 1 >= len(arguments):
            continue
        module = arguments[module_index + 1]
        remaining = arguments[module_index + 2 :]
        if _is_dynamic_shell_word(module):
            _shell_guard_error()
        if module == "pip" or module.startswith("pip."):
            return _pip_subcommand(remaining) == "install"
        return False
    if not arguments:
        _shell_guard_error()
    if _is_dynamic_shell_word(arguments[0]) or arguments[0] == "-":
        _shell_guard_error()
    return False


def _shell_contains_pip_install(text: str, recursion: int = 0) -> bool:
    if recursion > MAX_SHELL_RECURSION:
        _shell_guard_error()
    if len(text) > MAX_SHELL_COMMAND_CHARS or "\0" in text:
        _shell_guard_error()
    normalized = text.replace("\\\r\n", "").replace("\\\n", "")
    masked, nested_install = _mask_and_check_command_substitutions(
        normalized,
        recursion,
    )
    if nested_install:
        return True
    return any(
        _simple_command_contains_pip_install(command, recursion)
        for command in _shell_simple_commands(masked)
    )


def shell_contains_pip_install(text: str) -> bool:
    """Return whether a bounded shell command owns a Python package install."""

    return _shell_contains_pip_install(text)


def _guarded_pip_install(command: str) -> bool:
    try:
        return shell_contains_pip_install(command)
    except ShellGuardError:
        fail(
            "CI-PYTHON-WORKFLOW",
            "workflow shell command is outside the bounded install grammar",
        )


def canonical_package_name(value: str) -> str:
    return re.sub(r"[-_.]+", "-", value).lower()


class DuplicateKeyLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects every duplicate mapping key."""


def _construct_mapping_without_duplicates(
    loader: DuplicateKeyLoader,
    node: yaml.MappingNode,
    deep: bool = False,
) -> dict[Any, Any]:
    seen: set[Any] = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in seen
        except TypeError as exc:
            raise yaml.constructor.ConstructorError(
                None,
                None,
                "unhashable YAML mapping key",
                key_node.start_mark,
            ) from exc
        if duplicate:
            raise yaml.constructor.ConstructorError(
                None,
                None,
                f"duplicate YAML mapping key: {key!r}",
                key_node.start_mark,
            )
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


DuplicateKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_mapping_without_duplicates,
)


DIRECTORY_OPEN_FLAGS = (
    os.O_RDONLY
    | getattr(os, "O_CLOEXEC", 0)
    | getattr(os, "O_DIRECTORY", 0)
    | getattr(os, "O_NOFOLLOW", 0)
)
REGULAR_FILE_OPEN_FLAGS = (
    os.O_RDONLY
    | getattr(os, "O_CLOEXEC", 0)
    | getattr(os, "O_NOFOLLOW", 0)
    | getattr(os, "O_NONBLOCK", 0)
)


def _close_descriptor(descriptor: int) -> None:
    if descriptor < 0:
        return
    try:
        os.close(descriptor)
    except OSError:
        pass


def _same_identity(checked: os.stat_result, opened: os.stat_result) -> bool:
    return (checked.st_dev, checked.st_ino) == (
        opened.st_dev,
        opened.st_ino,
    )


def _open_repository_root(root: Path) -> tuple[Path, int]:
    raw_root = Path(root)
    if any(part == ".." for part in raw_root.parts):
        fail("CI-PYTHON-INPUT", "repository root is invalid")
    try:
        absolute_root = Path(os.path.abspath(os.fspath(raw_root)))
    except OSError, TypeError, ValueError:
        fail("CI-PYTHON-INPUT", "repository root is unavailable")

    root_descriptor = -1
    next_descriptor = -1
    try:
        anchor = Path(absolute_root.anchor)
        try:
            checked = os.lstat(anchor)
        except OSError:
            fail("CI-PYTHON-INPUT", "repository root is unavailable")
        if stat.S_ISLNK(checked.st_mode) or not stat.S_ISDIR(checked.st_mode):
            fail("CI-PYTHON-INPUT", "repository root is not a real directory")
        try:
            root_descriptor = os.open(anchor, DIRECTORY_OPEN_FLAGS)
            opened = os.fstat(root_descriptor)
        except OSError:
            fail("CI-PYTHON-INPUT", "repository root is unavailable")
        if not stat.S_ISDIR(opened.st_mode) or not _same_identity(
            checked,
            opened,
        ):
            fail("CI-PYTHON-INPUT", "repository root identity changed")

        for part in absolute_root.parts[1:]:
            try:
                checked = os.lstat(part, dir_fd=root_descriptor)
            except OSError:
                fail("CI-PYTHON-INPUT", "repository root is unavailable")
            if stat.S_ISLNK(checked.st_mode):
                fail(
                    "CI-PYTHON-INPUT",
                    "repository root path contains a symlink",
                )
            if not stat.S_ISDIR(checked.st_mode):
                fail(
                    "CI-PYTHON-INPUT",
                    "repository root is not a real directory",
                )
            try:
                next_descriptor = os.open(
                    part,
                    DIRECTORY_OPEN_FLAGS,
                    dir_fd=root_descriptor,
                )
                opened = os.fstat(next_descriptor)
            except OSError:
                fail("CI-PYTHON-INPUT", "repository root is unavailable")
            if not stat.S_ISDIR(opened.st_mode) or not _same_identity(
                checked,
                opened,
            ):
                fail("CI-PYTHON-INPUT", "repository root identity changed")
            _close_descriptor(root_descriptor)
            root_descriptor = next_descriptor
            next_descriptor = -1

        try:
            real_root = Path(os.path.realpath(absolute_root, strict=True))
        except OSError, TypeError, ValueError:
            fail("CI-PYTHON-INPUT", "repository root is unavailable")
        if real_root != absolute_root:
            fail("CI-PYTHON-INPUT", "repository root path is not real")
        result_descriptor = root_descriptor
        root_descriptor = -1
        return absolute_root, result_descriptor
    finally:
        _close_descriptor(next_descriptor)
        _close_descriptor(root_descriptor)


def _resolve_repository_root(root: Path) -> Path:
    absolute_root, descriptor = _open_repository_root(root)
    _close_descriptor(descriptor)
    return absolute_root


def _canonical_relative_path(relative: Path, rule_id: str) -> Path:
    raw = os.fspath(relative)
    normalized = Path(raw)
    if (
        not raw
        or normalized.is_absolute()
        or raw != normalized.as_posix()
        or "\\" in raw
        or not normalized.parts
        or any(part in {"", ".", ".."} for part in normalized.parts)
    ):
        fail(rule_id, "governed input path is invalid")
    return normalized


def _open_regular_file(root: Path, relative: Path, rule_id: str) -> int:
    canonical = _canonical_relative_path(relative, rule_id)
    _, parent_descriptor = _open_repository_root(root)
    next_descriptor = -1
    final_descriptor = -1
    try:
        for index, part in enumerate(canonical.parts):
            final_component = index == len(canonical.parts) - 1
            try:
                checked = os.lstat(part, dir_fd=parent_descriptor)
            except OSError:
                fail(rule_id, "governed input is unavailable")
            if not final_component:
                if stat.S_ISLNK(checked.st_mode) or not stat.S_ISDIR(checked.st_mode):
                    fail(
                        rule_id,
                        "governed input parent is not a real directory",
                    )
                try:
                    next_descriptor = os.open(
                        part,
                        DIRECTORY_OPEN_FLAGS,
                        dir_fd=parent_descriptor,
                    )
                    opened = os.fstat(next_descriptor)
                except OSError:
                    fail(rule_id, "governed input is unavailable")
                if not stat.S_ISDIR(opened.st_mode) or not _same_identity(
                    checked,
                    opened,
                ):
                    fail(rule_id, "governed input parent identity changed")
                _close_descriptor(parent_descriptor)
                parent_descriptor = next_descriptor
                next_descriptor = -1
                continue
            if stat.S_ISLNK(checked.st_mode) or not stat.S_ISREG(checked.st_mode):
                fail(
                    rule_id,
                    "governed input must be a regular non-symlink file",
                )
            try:
                final_descriptor = os.open(
                    part,
                    REGULAR_FILE_OPEN_FLAGS,
                    dir_fd=parent_descriptor,
                )
                opened = os.fstat(final_descriptor)
            except OSError:
                fail(rule_id, "governed input is unavailable")
            if not stat.S_ISREG(opened.st_mode) or not _same_identity(
                checked,
                opened,
            ):
                fail(rule_id, "governed input final identity changed")
            result_descriptor = final_descriptor
            final_descriptor = -1
            return result_descriptor
    finally:
        _close_descriptor(final_descriptor)
        _close_descriptor(next_descriptor)
        _close_descriptor(parent_descriptor)
    fail(rule_id, "governed input path is invalid")


def _read_regular_text(root: Path, relative: Path, rule_id: str) -> str:
    descriptor = _open_regular_file(root, relative, rule_id)
    try:
        with os.fdopen(descriptor, "r", encoding="utf-8") as stream:
            descriptor = -1
            return stream.read()
    except ContractError:
        raise
    except OSError, UnicodeError:
        fail(rule_id, "governed input cannot be read as UTF-8")
    finally:
        _close_descriptor(descriptor)


def _load_yaml(text: str, rule_id: str, source: Path) -> dict[str, Any]:
    try:
        value = yaml.load(text, Loader=DuplicateKeyLoader)
    except yaml.YAMLError as exc:
        fail(rule_id, f"{source.as_posix()} YAML is invalid: {exc}")
    if not isinstance(value, dict):
        fail(rule_id, f"{source.as_posix()} YAML root must be a mapping")
    return value


BINARY_DIRECTIVE = "--only-binary :all:"
HELM_ARCHIVE_SHA256 = "1e4ab49e429626cf6c6958d914248b78c9730803c2751b87627e171dc800e7bb"


def _validate_direct_requirements(text: str, locked: dict[str, str]) -> None:
    # pip-compile copies the input's format-control option into the lock, so a
    # regeneration with other arguments, such as Dependabot's, keeps it.
    lines = text.splitlines()
    if not lines or lines[0] != BINARY_DIRECTIVE:
        fail(
            "CI-PYTHON-PIN",
            f"direct requirements must start with exactly one {BINARY_DIRECTIVE}",
        )
    observed: dict[str, str] = {}
    for line in lines[1:]:
        match = PIN_PATTERN.fullmatch(line)
        if match is None:
            fail("CI-PYTHON-PIN", "every dependency must use one exact == pin")
        package = canonical_package_name(match.group("name"))
        if package in observed:
            fail("CI-PYTHON-PIN", f"duplicate dependency name: {package}")
        observed[package] = match.group("version")
    if not observed:
        fail("CI-PYTHON-PIN", "direct requirements must name a dependency")
    if any(locked.get(package) != version for package, version in observed.items()):
        fail(
            "CI-PYTHON-LOCK", "direct pins must appear in the lock at the same version"
        )


def _lock_entries(text: str) -> tuple[dict[str, str], int]:
    entries: list[str] = []
    current: list[str] = []
    binary_directive_count = 0
    expecting_hash = False
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped == "--only-binary :all:":
            if current:
                fail(
                    "CI-PYTHON-LOCK",
                    "binary-only directive must precede every requirement",
                )
            binary_directive_count += 1
            continue
        if stripped.startswith("--") and not raw_line[:1].isspace():
            fail("CI-PYTHON-LOCK", "unexpected global lock directive")
        if raw_line[:1].isspace():
            if not current or not expecting_hash:
                fail("CI-PYTHON-LOCK", "orphaned lock continuation")
            has_continuation = stripped.endswith("\\")
            current.append(stripped[:-1].rstrip() if has_continuation else stripped)
            expecting_hash = has_continuation
            continue
        elif current:
            if expecting_hash:
                fail("CI-PYTHON-LOCK", "locked requirement has a dangling continuation")
            entries.append(" ".join(current))
            current = []
        if not raw_line.rstrip().endswith(" " + "\\"):
            fail("CI-PYTHON-LOCK", "locked requirement must continue to its hash")
        current.append(stripped[:-1].rstrip())
        expecting_hash = True
    if current:
        if expecting_hash:
            fail("CI-PYTHON-LOCK", "locked requirement has a dangling continuation")
        entries.append(" ".join(current))

    if binary_directive_count != 1:
        fail(
            "CI-PYTHON-LOCK",
            "lock must contain exactly one --only-binary :all: directive",
        )

    observed: dict[str, str] = {}
    for entry in entries:
        parts = entry.split()
        if len(parts) < 2:
            fail(
                "CI-PYTHON-LOCK",
                "every locked dependency must carry a SHA-256 hash",
            )
        pin = PIN_PATTERN.fullmatch(parts[0])
        if pin is None:
            fail("CI-PYTHON-LOCK", "every locked dependency must use one exact == pin")
        package = canonical_package_name(pin.group("name"))
        if package in observed:
            fail("CI-PYTHON-LOCK", f"duplicate locked dependency name: {package}")
        hashes = parts[1:]
        if any(HASH_PATTERN.fullmatch(value) is None for value in hashes):
            fail(
                "CI-PYTHON-LOCK",
                "every lock hash must be an exact lowercase SHA-256 digest",
            )
        if len(hashes) != len(set(hashes)):
            fail("CI-PYTHON-LOCK", "duplicate hashes are not allowed")
        observed[package] = pin.group("version")

    return observed, binary_directive_count


def _validate_lock(text: str) -> dict[str, str]:
    resolved, _ = _lock_entries(text)
    return resolved


def _validate_pre_commit_revisions(
    text: str,
    config: dict[str, Any],
) -> None:
    repositories = config.get("repos")
    if not isinstance(repositories, list) or any(
        not isinstance(repository, dict) for repository in repositories
    ):
        fail("CI-PRECOMMIT-REV", "pre-commit repos must be a mapping list")

    observed: dict[str, str] = {}
    local_count = 0
    for repository in repositories:
        repo = repository.get("repo")
        if not isinstance(repo, str):
            fail("CI-PRECOMMIT-REV", "every pre-commit repository needs a string repo")
        if repo == "local":
            local_count += 1
            if "rev" in repository:
                fail(
                    "CI-PRECOMMIT-REV", "local pre-commit repository must not have rev"
                )
            continue
        if repo in observed:
            fail("CI-PRECOMMIT-REV", f"duplicate pre-commit repository: {repo}")
        revision = repository.get("rev")
        if (
            not isinstance(revision, str)
            or FULL_COMMIT_PATTERN.fullmatch(revision) is None
        ):
            fail(
                "CI-PRECOMMIT-REV",
                "every non-local pre-commit rev must be a full lowercase commit",
            )
        observed[repo] = revision

    if local_count > 1:
        fail(
            "CI-PRECOMMIT-REV",
            "pre-commit config must not duplicate the local repository",
        )
    try:
        root_node = yaml.compose(text, Loader=DuplicateKeyLoader)
    except yaml.YAMLError:
        fail("CI-PRECOMMIT-REV", "pre-commit provenance source is invalid")
    if not isinstance(root_node, yaml.MappingNode):
        fail("CI-PRECOMMIT-REV", "pre-commit provenance source must be a mapping")
    repo_nodes: dict[str, yaml.ScalarNode] = {}
    for key, value in root_node.value:
        if not isinstance(key, yaml.ScalarNode) or key.value != "repos":
            continue
        if not isinstance(value, yaml.SequenceNode):
            fail("CI-PRECOMMIT-REV", "pre-commit repos provenance must be a sequence")
        for item in value.value:
            if not isinstance(item, yaml.MappingNode):
                continue
            fields = {
                pair_key.value: pair_value
                for pair_key, pair_value in item.value
                if isinstance(pair_key, yaml.ScalarNode)
            }
            repo_node, rev_node = fields.get("repo"), fields.get("rev")
            if isinstance(repo_node, yaml.ScalarNode) and isinstance(
                rev_node, yaml.ScalarNode
            ):
                repo_nodes[repo_node.value] = rev_node
    lines = text.splitlines()
    for repo, revision in observed.items():
        rev_node = repo_nodes.get(repo)
        mark = rev_node.start_mark if rev_node is not None else None
        if mark is None or mark.line >= len(lines):
            fail(
                "CI-PRECOMMIT-REV",
                "every pre-commit repository must retain its semantic rev node",
            )
        if not re.fullmatch(rf"    rev: {revision} # frozen: \S+", lines[mark.line]):
            fail(
                "CI-PRECOMMIT-REV",
                "every pre-commit rev node must retain a frozen source-tag comment",
            )


def _steps_for_job(workflow: dict[str, Any], job_id: str) -> list[dict[str, Any]]:
    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict):
        fail("CI-PYTHON-WORKFLOW", "workflow jobs must be a mapping")
    job = jobs.get(job_id)
    if not isinstance(job, dict):
        fail("CI-PYTHON-WORKFLOW", f"validation job is missing: {job_id}")
    steps = job.get("steps")
    if not isinstance(steps, list) or any(not isinstance(step, dict) for step in steps):
        fail("CI-PYTHON-WORKFLOW", f"{job_id} steps must be a mapping list")
    return steps


def _run_text(step: dict[str, Any]) -> str:
    value = step.get("run")
    return value.strip() if isinstance(value, str) else ""


def _workflow_action_refs(
    workflow: dict[str, Any],
) -> tuple[str | None, str | None, str | None]:
    """Return the workflow's own checkout, setup-python and cache refs.

    Each ref must be a full commit and identical across its uses. Other action
    refs are owned by validate-github-actions-security.py.
    """

    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict):
        fail("CI-PYTHON-WORKFLOW", "workflow jobs must be a mapping")
    found: dict[str, list[str]] = {"checkout": [], "setup-python": [], "cache": []}
    for job in jobs.values():
        steps = job.get("steps") if isinstance(job, dict) else None
        for step in steps if isinstance(steps, list) else ():
            uses = step.get("uses") if isinstance(step, dict) else None
            for name, refs in found.items():
                if isinstance(uses, str) and uses.startswith(f"actions/{name}@"):
                    refs.append(uses)
    for refs in found.values():
        if len(set(refs)) > 1 or any(not ACTION_REF_PATTERN.fullmatch(r) for r in refs):
            fail(
                "CI-PYTHON-WORKFLOW",
                "checkout, setup-python and cache must use one identical full-commit ref",
            )
    return (
        found["checkout"][0] if found["checkout"] else None,
        found["setup-python"][0] if found["setup-python"] else None,
        found["cache"][0] if found["cache"] else None,
    )


def _validate_style_pr_job(
    job: dict[str, Any], actions: tuple[str | None, str | None, str | None]
) -> None:
    """Bind the stable PR check to read-only candidate bytes and reviewed base tooling."""

    checkout_action, setup_python_action, cache_action = actions

    # GitHub reports a job skipped by its condition as Success, so this required
    # check admits no `if`: an event either starts the job or leaves it alone.
    required = {
        "runs-on": "ubuntu-latest",
        "timeout-minutes": 30,
        "permissions": {"contents": "read"},
    }
    if set(job) != {*required, "steps"} or any(
        job.get(key) != value for key, value in required.items()
    ):
        fail(
            "CI-STYLE-TOPOLOGY", "PR affected job has an unreviewed execution boundary"
        )
    expected = (
        {
            "uses": checkout_action,
            "with": {
                "ref": "${{ github.event.pull_request.base.sha }}",
                "path": "trusted-base",
                "persist-credentials": False,
            },
        },
        {
            "uses": checkout_action,
            "with": {
                "ref": "${{ github.sha }}",
                "path": "candidate",
                "fetch-depth": 2147483647,
                "persist-credentials": False,
            },
        },
        {
            "id": "python",
            "uses": setup_python_action,
            "with": {
                "python-version": "3.14",
                "cache": "pip",
                "cache-dependency-path": "trusted-base/.github/requirements/ci-validation.txt",
            },
        },
        {
            "run": "python -I -m pip install --disable-pip-version-check --only-binary=:all: "
            "--require-hashes -r trusted-base/.github/requirements/ci-validation.txt"
        },
        {
            "id": "plan",
            "working-directory": "candidate",
            "env": {
                "BASE_SHA": "${{ github.event.pull_request.base.sha }}",
                "HEAD_SHA": "${{ github.event.pull_request.head.sha }}",
                "MERGE_SHA": "${{ github.sha }}",
            },
            "run": "set -euo pipefail\n"
            "umask 077\n"
            'test "$(git -C ../trusted-base rev-parse HEAD)" = "$BASE_SHA"\n'
            'test "$(git rev-list --parents -n 1 HEAD)" = "$MERGE_SHA $BASE_SHA '
            '$HEAD_SHA"\n'
            'test "$(git rev-parse --is-shallow-repository)" = false\n'
            "git diff --no-ext-diff --no-textconv --no-renames --name-status -z "
            '"$BASE_SHA" HEAD > "$RUNNER_TEMP/pr-changes.z"\n'
            ': > "$RUNNER_TEMP/pr-purpose-paths.z"\n'
            "while IFS= read -r -d '' status; do\n"
            "  IFS= read -r -d '' path\n"
            '  printf \'%s\\0\' "$path" >> "$RUNNER_TEMP/pr-purpose-paths.z"\n'
            '  case "$status" in\n'
            "    A|M|T) printf '%s\\0' \"$path\" ;;\n"
            "    D) ;;\n"
            "    *) exit 1 ;;\n"
            "  esac\n"
            'done < "$RUNNER_TEMP/pr-changes.z" > "$RUNNER_TEMP/pr-style-paths.z"\n'
            "style=false\n"
            'if [ -s "$RUNNER_TEMP/pr-style-paths.z" ]; then style=true; fi\n'
            'export STYLE_REQUIRED="$style"\n'
            "python3 -I scripts/run-validation-lane.py --root . --lane affected --profile "
            'pull-request --paths-file "$RUNNER_TEMP/pr-purpose-paths.z" --delimiter nul '
            '--base-ref "$BASE_SHA" --plan-output "$RUNNER_TEMP/pr-plan.json"\n'
            "python3 -I - <<'PY'\n"
            "import json\n"
            "import os\n"
            "from pathlib import Path\n"
            "\n"
            'plan = json.loads((Path(os.environ["RUNNER_TEMP"]) / '
            '"pr-plan.json").read_text())\n'
            'selected = set(plan["validators"])\n'
            'output = Path(os.environ["GITHUB_OUTPUT"])\n'
            'with output.open("a", encoding="utf-8") as stream:\n'
            "    for name, enabled in (\n"
            '        ("style", os.environ["STYLE_REQUIRED"] == "true"),\n'
            '        ("purpose", bool(selected)),\n'
            '        ("kustomize", plan["tools"]["kustomize"]),\n'
            '        ("conftest", plan["tools"]["conftest"]),\n'
            '        ("helm", plan["tools"]["helm"]),\n'
            "    ):\n"
            "        stream.write(f\"{name}={'true' if enabled else 'false'}\\n\")\n"
            "PY",
        },
        {
            "if": "steps.plan.outputs.style == 'true'",
            "uses": cache_action,
            "with": {
                "path": "${{ runner.temp }}/pre-commit-cache",
                "key": "pre-commit-${{ runner.os }}-py${{ steps.python.outputs.python-version }}-${{ hashFiles('trusted-base/.pre-commit-config.yaml', 'trusted-base/.github/requirements/ci-validation.txt') }}",
            },
        },
        {
            "id": "style",
            "if": "steps.plan.outputs.style == 'true'",
            "working-directory": "candidate",
            "env": {
                "BASE_SHA": "${{ github.event.pull_request.base.sha }}",
                "PRE_COMMIT_HOME": "${{ runner.temp }}/pre-commit-cache",
            },
            "run": "python -I ../trusted-base/scripts/validate-selected-style.py --root . "
            "--config ../trusted-base/.pre-commit-config.yaml --markdown-config "
            "../trusted-base/.markdownlint-cli2.yaml --ruff-config "
            '../trusted-base/.ruff.toml --paths-file "$RUNNER_TEMP/pr-style-paths.z" '
            '--delimiter nul --expected-base-sha "$BASE_SHA"',
        },
        {
            "id": "nonstyle",
            "if": "steps.plan.outputs.style == 'true'",
            "working-directory": "candidate",
            "env": {
                "BASE_SHA": "${{ github.event.pull_request.base.sha }}",
                "PRE_COMMIT_HOME": "${{ runner.temp }}/pre-commit-cache",
            },
            "run": "python -I ../trusted-base/scripts/validate-selected-nonstyle.py --root . "
            "--config ../trusted-base/.pre-commit-config.yaml "
            '--paths-file "$RUNNER_TEMP/pr-style-paths.z" '
            '--delimiter nul --expected-base-sha "$BASE_SHA"',
        },
        {
            "if": "steps.plan.outputs.kustomize == 'true'",
            "uses": cache_action,
            "with": {
                "path": "${{ runner.temp }}/kustomize-cache",
                "key": "kustomize-${{ runner.os }}-v5.8.1-f7b1605aa5143e0dcbd754a4d43c47ad7a560c540b1356b064d69fe236164494",
            },
        },
        {
            "if": "steps.plan.outputs.kustomize == 'true'",
            "run": "set -euo pipefail\n"
            'cache_dir="$RUNNER_TEMP/kustomize-cache"\n'
            'mkdir -p "$cache_dir"\n'
            "if ! printf '%s  %s\\n' "
            "'f7b1605aa5143e0dcbd754a4d43c47ad7a560c540b1356b064d69fe236164494' "
            '"$cache_dir/kustomize" | sha256sum --check --status 2>/dev/null; then\n'
            '  tool_dir=$(mktemp -d "$RUNNER_TEMP/kustomize.XXXXXX")\n'
            '  trap \'rm -f "$tool_dir/kustomize.tar.gz" "$tool_dir/kustomize"; rmdir '
            '"$tool_dir"\' EXIT\n'
            "  curl --fail --location --show-error --silent --max-time 90 \\\n"
            "    "
            "'https://github.com/kubernetes-sigs/kustomize/releases/download/kustomize%2Fv5.8.1/kustomize_v5.8.1_linux_amd64.tar.gz' "
            "\\\n"
            '    --output "$tool_dir/kustomize.tar.gz"\n'
            '  tar -xzf "$tool_dir/kustomize.tar.gz" -C "$tool_dir" kustomize\n'
            "  printf '%s  %s\\n' "
            "'f7b1605aa5143e0dcbd754a4d43c47ad7a560c540b1356b064d69fe236164494' "
            '"$tool_dir/kustomize" | sha256sum --check --status\n'
            '  install -m 0755 "$tool_dir/kustomize" "$cache_dir/kustomize"\n'
            "fi\n"
            "printf '%s  %s\\n' "
            "'f7b1605aa5143e0dcbd754a4d43c47ad7a560c540b1356b064d69fe236164494' "
            '"$cache_dir/kustomize" | sha256sum --check --status\n'
            'sudo install -m 0755 "$cache_dir/kustomize" /usr/local/bin/kustomize',
        },
        {
            "if": "steps.plan.outputs.conftest == 'true'",
            "run": "docker pull "
            "'openpolicyagent/conftest:v0.69.0@sha256:a38ba21668929a00dce2fe6ee43d1312228340bce5fd243f47dd0ce90516e558'",
        },
        {
            "id": "purpose",
            "if": "steps.plan.outputs.purpose == 'true'",
            "working-directory": "candidate",
            "run": "python3 -I scripts/run-validation-lane.py --root . --lane affected "
            '--plan-file "$RUNNER_TEMP/pr-plan.json" --combine-documents',
        },
        {
            "if": "steps.plan.outputs.helm == 'true'",
            "run": "set -euo pipefail\n"
            'tool_dir=$(mktemp -d "$RUNNER_TEMP/helm.XXXXXX")\n'
            "curl --fail --location --show-error --silent --max-time 90 --retry 1 \\\n"
            "  'https://get.helm.sh/helm-v3.22.0-linux-amd64.tar.gz' \\\n"
            '  --output "$tool_dir/helm.tar.gz"\n'
            f"printf '%s  %s\\n' '{HELM_ARCHIVE_SHA256}' "
            '"$tool_dir/helm.tar.gz" | sha256sum --check --status\n'
            'tar -xzf "$tool_dir/helm.tar.gz" -C "$tool_dir" linux-amd64/helm\n'
            'sudo install -m 0755 "$tool_dir/linux-amd64/helm" /usr/local/bin/helm',
        },
        {
            "id": "charts",
            "if": "steps.plan.outputs.helm == 'true'",
            "working-directory": "candidate",
            "run": "bash scripts/render-platform-chart-kinds.sh .",
        },
        {
            "if": "always()",
            "env": {
                "PLAN_OUTCOME": "${{ steps.plan.outcome }}",
                "STYLE_REQUIRED": "${{ steps.plan.outputs.style }}",
                "STYLE_OUTCOME": "${{ steps.style.outcome }}",
                "NONSTYLE_OUTCOME": "${{ steps.nonstyle.outcome }}",
                "CHARTS_REQUIRED": "${{ steps.plan.outputs.helm }}",
                "CHARTS_OUTCOME": "${{ steps.charts.outcome }}",
                "PURPOSE_REQUIRED": "${{ steps.plan.outputs.purpose }}",
                "PURPOSE_OUTCOME": "${{ steps.purpose.outcome }}",
            },
            "run": "set -euo pipefail\n"
            'test "$PLAN_OUTCOME" = success\n'
            "check() {\n"
            '  case "$2:$3" in\n'
            "    true:success) printf '%s PASS\\n' \"$1\" ;;\n"
            "    false:skipped) printf '%s NOT_APPLICABLE\\n' \"$1\" ;;\n"
            "    *) printf '%s missing or invalid outcome\\n' \"$1\" >&2; return 1 ;;\n"
            "  esac\n"
            "}\n"
            'check style "$STYLE_REQUIRED" "$STYLE_OUTCOME"\n'
            'check nonstyle "$STYLE_REQUIRED" "$NONSTYLE_OUTCOME"\n'
            'check charts "$CHARTS_REQUIRED" "$CHARTS_OUTCOME"\n'
            'check purpose "$PURPOSE_REQUIRED" "$PURPOSE_OUTCOME"',
        },
    )
    steps = job.get("steps")
    if (
        not isinstance(steps, list)
        or len(steps) != len(expected)
        or any(not isinstance(step, dict) for step in steps)
    ):
        fail("CI-STYLE-TOPOLOGY", "PR affected job must have the reviewed steps")
    for index, (step, reviewed) in enumerate(zip(steps, expected, strict=True)):
        actual = {
            key: (_run_text(step) if key == "run" else value)
            for key, value in step.items()
            if key != "name"
        }
        if actual != reviewed:
            fail("CI-STYLE-TOPOLOGY", f"PR affected step {index + 1} changed")


def _validate_no_outside_python_validation(workflow: dict[str, Any]) -> None:
    actions = _workflow_action_refs(workflow)
    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict):
        fail("CI-PYTHON-WORKFLOW", "workflow jobs must be a mapping")
    for job_id, job in jobs.items():
        if not isinstance(job, dict):
            continue
        if job_id == "style-pr":
            _validate_style_pr_job(job, actions)
            continue
        steps = job.get("steps")
        if not isinstance(steps, list):
            continue
        for step in steps:
            if not isinstance(step, dict):
                continue
            uses = step.get("uses")
            if (
                isinstance(uses, str)
                and uses.startswith("actions/setup-python@")
                and not (job_id == "ci-summary" and uses == actions[1])
            ):
                fail(
                    "CI-PYTHON-WORKFLOW",
                    f"non-style job must not own setup-python: {job_id}",
                )
            if _guarded_pip_install(_run_text(step)):
                fail(
                    "CI-PYTHON-WORKFLOW",
                    f"non-style job must not own a pip install: {job_id}",
                )


def _validate_shell_boundaries(workflow: dict[str, Any]) -> None:
    """Admit only the reviewed default Actions shell for every run step."""

    defaults = workflow.get("defaults")
    if isinstance(defaults, dict) and "run" in defaults:
        fail(
            "CI-PYTHON-WORKFLOW",
            "workflow defaults.run shell overrides are unsupported",
        )
    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict):
        fail("CI-PYTHON-WORKFLOW", "workflow jobs must be a mapping")
    for job_id, job in jobs.items():
        if not isinstance(job, dict):
            continue
        job_defaults = job.get("defaults")
        if isinstance(job_defaults, dict) and "run" in job_defaults:
            fail(
                "CI-PYTHON-WORKFLOW",
                f"job defaults.run shell overrides are unsupported: {job_id}",
            )
        steps = job.get("steps")
        if not isinstance(steps, list):
            continue
        for step in steps:
            if isinstance(step, dict) and "run" in step and "shell" in step:
                fail("CI-PYTHON-WORKFLOW", "step shell overrides are unsupported")


def _validate_qa_execution(workflow: dict[str, Any]) -> None:
    commands = [
        _run_text(step)
        for job in workflow["jobs"].values()
        if isinstance(job, dict)
        for step in job.get("steps", [])
        if isinstance(step, dict)
    ]
    if any(
        "scripts/qa.py" in command
        or "pre-commit run" in command
        or "unittest discover" in command
        for command in commands
    ):
        fail("CI-QA-EXECUTION", "hosted full QA and nested QA gates are retired")


def _validate_gitleaks_tool(workflow: dict[str, Any]) -> None:
    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict):
        fail("CI-GITLEAKS-TOOL", "workflow jobs must be a mapping")
    for job_id, job in jobs.items():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps")
        if not isinstance(steps, list):
            continue
        if any(
            "gitleaks/releases/download" in _run_text(step)
            or "/usr/local/bin/gitleaks" in _run_text(step)
            for step in steps
            if isinstance(step, dict)
        ):
            fail(
                "CI-GITLEAKS-TOOL",
                f"non-owning job must not install Gitleaks: {job_id}",
            )


def validate_dependencies(root: Path) -> int:
    root = _resolve_repository_root(root)
    direct_requirements_text = _read_regular_text(
        root,
        DIRECT_REQUIREMENTS_PATH,
        "CI-PYTHON-PIN",
    )
    lock_text = _read_regular_text(
        root,
        LOCK_PATH,
        "CI-PYTHON-LOCK",
    )
    workflow_texts = {
        path: _read_regular_text(root, path, "CI-PYTHON-WORKFLOW")
        for path in (WORKFLOW_PATH, METADATA_WORKFLOW_PATH)
    }
    pre_commit_text = _read_regular_text(
        root,
        PRE_COMMIT_CONFIG_PATH,
        "CI-PRECOMMIT-REV",
    )

    _validate_direct_requirements(direct_requirements_text, _validate_lock(lock_text))
    workflows = [
        _load_yaml(text, "CI-PYTHON-WORKFLOW", path)
        for path, text in workflow_texts.items()
    ]
    pre_commit = _load_yaml(
        pre_commit_text,
        "CI-PRECOMMIT-REV",
        PRE_COMMIT_CONFIG_PATH,
    )
    _validate_pre_commit_revisions(pre_commit_text, pre_commit)

    if any("pre-commit/action" in text.lower() for text in workflow_texts.values()):
        fail(
            "CI-PRECOMMIT-ACTION",
            "pre-commit/action must be absent from the workflow",
        )

    # The job and action rules hold over both required workflows together, so a
    # job cannot escape them, or repeat a required name, in the other file.
    jobs: dict[str, Any] = {}
    for workflow in workflows:
        own = workflow.get("jobs")
        if not isinstance(own, dict):
            fail("CI-PYTHON-WORKFLOW", "workflow jobs must be a mapping")
        for job_id in own:
            _steps_for_job(workflow, job_id)
        _validate_shell_boundaries(workflow)
        if jobs.keys() & own.keys():
            fail("CI-PYTHON-WORKFLOW", "a job name may appear in one workflow only")
        jobs.update(own)
    combined = {"jobs": jobs}
    _validate_qa_execution(combined)
    _validate_gitleaks_tool(combined)
    _validate_no_outside_python_validation(combined)
    return int("style-pr" in jobs)


def _validate_required_workflow(
    workflow: dict[str, Any], job_id: str, group: str, types: list[str]
) -> dict[str, Any]:
    """Bind one required check to its own workflow, trigger and permissions."""
    if "env" in workflow:
        fail("CI-TOPOLOGY", "workflow-level env can alter reviewed job execution")
    if workflow.get("on", workflow.get(True)) != {
        "pull_request": {"branches": ["main"], "types": types}
    }:
        fail(
            "CI-TOPOLOGY",
            f"{job_id} must run on pull requests to main only, for: "
            + ", ".join(types),
        )
    # A shared group would let an edit cancel the running content check.
    if workflow.get("concurrency") != {
        "group": f"{group}-${{{{ github.ref }}}}",
        "cancel-in-progress": True,
    }:
        fail("CI-TOPOLOGY", f"{job_id} must cancel only its own earlier runs")
    if workflow.get("permissions") != {"contents": "read"}:
        fail("CI-TOPOLOGY", "CI permissions must remain contents: read")
    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict) or set(jobs) != {job_id}:
        fail("CI-TOPOLOGY", f"{job_id} must be the only job of its workflow")
    job = jobs[job_id]
    if not isinstance(job, dict):
        fail("CI-TOPOLOGY", f"{job_id} must be a mapping")
    return job


def validate_workflow(workflow: dict[str, Any]) -> None:
    """Own the content check: an edit of the title or body never repeats it."""
    style = _validate_required_workflow(
        workflow, "style-pr", "ci", ["opened", "synchronize", "reopened"]
    )
    _validate_style_pr_job(style, _workflow_action_refs(workflow))
    _validate_qa_execution(workflow)


# GIT-R017: the admitted prefixes change here, in the workflow, in the pull
# request template and in GIT-R009 together.
BRANCH_PREFIXES = "feat|fix|docs|refactor|test|chore|ci|release|hotfix|codex|claude|antigravity|dependabot"
BRANCH_POLICY_SCRIPT = (
    "set -euo pipefail\n"
    f"allowed_branch_regex='^({BRANCH_PREFIXES})/'\n"
    'if [ "${BASE_REF-}" != main ]; then\n'
    "  echo 'PR base branch must be main'\n"
    "  exit 1\n"
    "fi\n"
    'if ! [[ "${HEAD_REF-}" =~ $allowed_branch_regex ]]; then\n'
    "  echo 'PR source branch must start with one of: "
    + BRANCH_PREFIXES.replace("|", "/, ")
    + "/'\n"
    "  exit 1\n"
    "fi\n"
    "echo 'branch-policy verdict=PASS'"
)


def validate_metadata_workflow(
    workflow: dict[str, Any], root: Path | None = None
) -> None:
    """Own the branch, title and commit metadata check, edits included."""
    root = Path(__file__).resolve().parents[1] if root is None else root
    summary = _validate_required_workflow(
        workflow,
        "ci-summary",
        "pr-metadata",
        ["opened", "synchronize", "reopened", "edited"],
    )
    checkout_action, setup_python_action, _ = _workflow_action_refs(workflow)
    if set(summary) != {"runs-on", "timeout-minutes", "steps"} or (
        summary["runs-on"],
        summary["timeout-minutes"],
    ) != ("ubuntu-latest", 5):
        fail("CI-TOPOLOGY", "ci-summary requires the bounded reviewed runner")
    steps = summary.get("steps")
    if (
        not isinstance(steps, list)
        or len(steps) != 5
        or any(not isinstance(step, dict) for step in steps)
    ):
        fail("CI-TOPOLOGY", "ci-summary requires branch and PR title metadata steps")
    step = steps[0]
    if (
        set(step) != {"name", "env", "run"}
        or step["env"]
        != {"BASE_REF": "${{ github.base_ref }}", "HEAD_REF": "${{ github.head_ref }}"}
        or _run_text(step) != BRANCH_POLICY_SCRIPT
    ):
        fail("CI-TOPOLOGY", "ci-summary must fail closed on the actual branch names")
    _read_regular_text(root, PR_METADATA_SCRIPT_PATH, "CI-TOPOLOGY")
    expected_pr_steps = (
        {
            "uses": checkout_action,
            "with": {
                "ref": "${{ github.event.pull_request.base.sha }}",
                "path": "trusted-base",
                "sparse-checkout": f"/.cz.toml\n/{PR_METADATA_SCRIPT_PATH}\n",
                "sparse-checkout-cone-mode": False,
                "persist-credentials": False,
            },
        },
        {
            "uses": checkout_action,
            "with": {
                "ref": "${{ github.sha }}",
                "path": "candidate-commits",
                "fetch-depth": 2147483647,
                "fetch-tags": False,
                "sparse-checkout": "!/*",
                "sparse-checkout-cone-mode": False,
                "persist-credentials": False,
            },
        },
        {
            "uses": setup_python_action,
            "with": {"python-version": "3.14"},
        },
        {
            "env": {
                "PR_TITLE": "${{ github.event.pull_request.title }}",
                "BASE_SHA": "${{ github.event.pull_request.base.sha }}",
                "HEAD_SHA": "${{ github.event.pull_request.head.sha }}",
                "MERGE_SHA": "${{ github.sha }}",
            },
            "run": f"python3 -I trusted-base/{PR_METADATA_SCRIPT_PATH}",
        },
    )
    for index, (actual, reviewed) in enumerate(
        zip(steps[1:], expected_pr_steps, strict=True), start=2
    ):
        normalized = {
            key: (_run_text(actual) if key == "run" else value)
            for key, value in actual.items()
            if key != "name"
        }
        if normalized != reviewed:
            fail("CI-TOPOLOGY", f"PR metadata step {index} changed")
    _validate_qa_execution(workflow)


def validate_branch_prefixes(root: Path, workflow_text: str) -> None:
    """Require one ordered branch-prefix set in every consumer of the regex."""
    match = BRANCH_REGEX_PATTERN.search(workflow_text)
    if match is None:
        fail(
            "CI-BRANCH-PREFIX",
            "pr-metadata.yml allowed_branch_regex literal is missing",
        )
    expected = [f"{prefix}/" for prefix in match.group(1).split("|")]
    consumers = (
        (
            f"{PR_TEMPLATE_PATH.as_posix()}",
            _read_regular_text(root, PR_TEMPLATE_PATH, "CI-BRANCH-PREFIX"),
            BRANCH_TEMPLATE_PATTERN,
        ),
        (
            f"{GIT_POLICY_PATH.as_posix()} GIT-R009",
            _read_regular_text(root, GIT_POLICY_PATH, "CI-BRANCH-PREFIX"),
            BRANCH_POLICY_PATTERN,
        ),
    )
    for name, text, pattern in consumers:
        found = pattern.search(text)
        # Prefixes are slash-terminated tokens; this ignores the prose around them.
        actual = re.findall(r"[a-z]+/", found.group(1)) if found else None
        if actual != expected:
            fail(
                "CI-BRANCH-PREFIX",
                f"{name} must list the pr-metadata.yml branch prefixes in order: "
                + ", ".join(expected),
            )


def validate_repository(root: Path) -> int:
    count = validate_dependencies(root)
    text = _read_regular_text(root, WORKFLOW_PATH, "CI-PYTHON-WORKFLOW")
    validate_workflow(_load_yaml(text, "CI-PYTHON-WORKFLOW", WORKFLOW_PATH))
    text = _read_regular_text(root, METADATA_WORKFLOW_PATH, "CI-PYTHON-WORKFLOW")
    validate_metadata_workflow(
        _load_yaml(text, "CI-PYTHON-WORKFLOW", METADATA_WORKFLOW_PATH), root
    )
    validate_branch_prefixes(root, text)
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        job_count = validate_repository(args.root)
        print(
            "[PASS] local Python dependency and scoped CI contract passed: "
            f"hosted-installs={job_count}"
        )
        return 0
    except ContractError as exc:
        print(f"[FAIL] {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
