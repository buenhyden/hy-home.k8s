#!/usr/bin/env python3
"""Validate the terminal provider-neutral agent registry.

Common role authority lives in ``.agents/roles/registry.json`` and its schema.
Provider binding tables own native values copied into runtime projections.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import stat
import sys
import tomllib

import yaml
import yaml.resolver
from pathlib import Path, PurePosixPath
from typing import Any, NoReturn
from collections.abc import Sequence

from frontmatter_yaml import FrontmatterError, load_frontmatter
from json_schema_validation import SchemaEvaluationError, schema_errors
from semver_grammar import is_numeric_version


REGISTRY_PATH = PurePosixPath(".agents/roles/registry.json")
REGISTRY_SCHEMA_PATH = PurePosixPath(".agents/roles/registry.schema.json")
REGISTRY_PROVIDER_IDS = ("claude", "codex", "antigravity")
# Claude and Codex share the `.{provider}/` native layout the generic checks
# read; Antigravity's adapters live under `.agents/` and have their own checks.
NATIVE_PROVIDER_IDS = ("claude", "codex")
# The exact Claude baseline. The root gateway already @-imports the lifecycle,
# provider note and RTK, so this names the other owners and when each applies;
# loading all of them in every session cost about 68 KB. A change is reviewed here.
CLAUDE_BASELINE = """\
Read `.agents/governance/agent-execution.md` before acting. Read the rest when it applies:
- `.agents/roles/registry.json`: your role's entry, when selecting or delegating a role
- `docs/00.workspace/04.quality/0002-approval-and-safety.md`: before a protected action, or when work nears credentials, secrets, transcripts, shell history or environment data
- `docs/00.workspace/04.quality/0001-quality.md`: the rules a check, review or handoff cites

Read the selected canonical role and every skill procedure it requires.
Tracked configuration does not establish native discovery or runtime enforcement.
"""
CODEX_CONFIG_PATH = ".codex/config.toml"
# The reviewed Codex execpolicy file. A digest keeps
# it exact the way the config and Claude permission lists are exact; a
# reviewed edit updates this value together with the file.
CODEX_RULES_PATH = ".codex/rules/default.rules"
CODEX_RULES_SHA256 = "4920e5c64fc2c98ae201483287e7b6de9486061c5bde8e6c04dfda8289ddc5f3"  # pragma: allowlist secret
CODEX_CONFIG = {
    "approval_policy": "on-request",
    "sandbox_mode": "workspace-write",
    "sandbox_workspace_write": {"network_access": False},
    "shell_environment_policy": {"inherit": "core", "ignore_default_excludes": False},
    "memories": {"generate_memories": False, "use_memories": False},
}
PROVIDER_HOOK_PATHS = {
    "claude": ".claude/settings.json",
    "codex": ".codex/hooks.json",
}
# A pre-action event is registered on both providers. A Stop, compaction, or
# session event that ran whole QA or called another agent would re-enter this
# repository's own validation, so every lifecycle event runs only the
# provider's capture adapter, which records one row and returns (W08-CAPTURE).
# Claude's SessionStart on compact|resume|fork may also print the folder AGENTS.md
# reading instruction, and SessionStart may print the template feedback notice.
LIFECYCLE_HOOK_EVENTS = frozenset(
    {"SessionStart", "Stop", "PreCompact", "SubagentStop", "SessionEnd"}
)
# SubagentStart capture is registered for Claude only, although Codex also
# documents the event.
PROVIDER_LIFECYCLE_HOOK_EVENTS = {
    "claude": LIFECYCLE_HOOK_EVENTS | {"SubagentStart"},
    "codex": LIFECYCLE_HOOK_EVENTS,
}
# UserPromptSubmit runs only the request intake adapter, which binds the
# request for the brief the write guard admits.
INTAKE_HOOK_EVENT = "UserPromptSubmit"
# PostToolUse runs only the edit feedback adapter: linters over the files the
# call changed, never whole QA and never a refusal.
FEEDBACK_HOOK_EVENT = "PostToolUse"
PROVIDER_HOOK_EVENTS = {
    provider: frozenset({"PreToolUse", INTAKE_HOOK_EVENT, FEEDBACK_HOOK_EVENT}) | events
    for provider, events in PROVIDER_LIFECYCLE_HOOK_EVENTS.items()
}
INTAKE_HOOK_COMMANDS = {
    "claude": 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/request-intake.sh"',
    "codex": (
        'hook="$(git rev-parse --show-toplevel 2>/dev/null)'
        '/.codex/hooks/request-intake.sh" ; [ -f "$hook" ] || exit 0 ;'
        ' exec bash "$hook"'
    ),
}
FEEDBACK_HOOK_COMMANDS = {
    provider: command.replace("request-intake.sh", "edit-feedback.sh")
    for provider, command in INTAKE_HOOK_COMMANDS.items()
}
# Each lifecycle handler is exactly one of these commands, so nothing can be
# chained after the adapter.
CAPTURE_HOOK_COMMANDS = {
    "claude": 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/session-capture.sh"',
    "codex": (
        'hook="$(git rev-parse --show-toplevel 2>/dev/null)'
        '/.codex/hooks/session-capture.sh" ; [ -f "$hook" ] || exit 0 ;'
        ' exec bash "$hook"'
    ),
}
# SessionStart may also print the one weekly line of the Skill template-feedback.
NOTICE_HOOK_COMMANDS = {
    provider: command.replace("session-capture.sh", "template-feedback.sh")
    for provider, command in CAPTURE_HOOK_COMMANDS.items()
}
SESSION_START_MATCHER = "compact|resume|fork"
# The guidance handler; it prints the reading instruction and runs no QA or agent.
SESSION_START_SCRIPT = ".claude/hooks/session-start.sh"
SESSION_START_COMMAND = 'bash "$CLAUDE_PROJECT_DIR/' + SESSION_START_SCRIPT + '"'
PROVIDER_HOOK_ROOTS = (".claude/hooks/", ".codex/hooks/")
PROVIDER_HOOK_TIMEOUT_RANGE = range(1, 61)
REGISTRY_PROJECTION_ROOTS = {
    "neutral": PurePosixPath(".agents/roles"),
    "claude": PurePosixPath(".claude/agents"),
    "codex": PurePosixPath(".codex/agents"),
}
REGISTRY_PROJECTION_SUFFIXES = {
    "neutral": ".md",
    "claude": ".md",
    "codex": ".toml",
}
# Antigravity reads `.agents/agents/<name>.md`. Its binding sits beside its
# provider note because the registry's provider set stays Claude and Codex.
ANTIGRAVITY_PROJECTION_ROOT = ".agents/agents"
ANTIGRAVITY_BINDINGS_PATH = ".agents/providers/antigravity/bindings.json"
ANTIGRAVITY_PROVIDER_NOTE = ".agents/providers/antigravity/provider.md"


def role_projections(role_id: str) -> dict[str, str]:
    """Return a role's neutral and provider projection paths, derived from its ID."""

    return {
        surface: (root / f"{role_id}{REGISTRY_PROJECTION_SUFFIXES[surface]}").as_posix()
        for surface, root in REGISTRY_PROJECTION_ROOTS.items()
    }


REGISTRY_PERMISSION_BEHAVIOR = {
    "read-only-evidence": (False, False),
    "read-only-research": (False, False),
    "scoped-authoring": (True, False),
    "orchestration": (False, True),
}
CLAUDE_ALLOWED_PERMISSIONS = (
    "Bash(git status --short)",
    "Bash(git diff --check)",
    "Bash(git diff --cached --check)",
    "Bash(git diff --name-only)",
    "Bash(git diff --cached --name-only)",
    "Bash(git rev-parse HEAD)",
    "Bash(git ls-files)",
    "Bash(git log *)",
    "Bash(git show *)",
    "Bash(git fetch *)",
    "Bash(git ls-remote *)",
    "Bash(git merge *)",
    "Bash(gh pr view *)",
    "Bash(gh pr checks *)",
    "Bash(gh pr list *)",
    "Bash(gh pr diff *)",
    "Bash(gh pr create *)",
    "Bash(gh pr merge *)",
    "Bash(gh run view *)",
    "Bash(gh run list *)",
    "Bash(git commit *)",
    "Bash(git push *)",
    "Bash(git tag *)",
    "Bash(gh pr ready *)",
    "Bash(gh pr review --approve*)",
    "Bash(gh pr review * --approve*)",
    "Bash(gh release *)",
    "Bash(gh workflow *)",
    "Bash(python3 scripts/release.py *)",
)
# Commit, push, tag, pull request readiness and approval, Release
# and workflow commands and the release producer run without a native prompt
# on an operator request, which is their approval, as merges and pull requests
# already did. Forced merge, direct pushes to `main`,
# Release deletion, run cancellation and the matchable push force, delete,
# mirror and prune, tag force and delete, fetch-into-tag, amend, hook-bypass
# and executable-carrying option forms, including unique prefixes and
# two-letter clusters, stay denied below. Raw API calls and `git -C` keep a
# prompt because a prefix rule cannot see their effect.
CLAUDE_ASK_PERMISSIONS = (
    "Bash(gh api *)",
    "Bash(git -C *)",
)
CLAUDE_REQUIRED_DENY_PERMISSIONS = (
    # The committed `.env.example` stays readable to the file tools,
    # so the secret variants are named instead of a `.env.*` wildcard. The
    # shell keeps its wildcard denial below. A new variant name is residual.
    "Read(./.env)",
    "Read(./**/.env)",
    "Read(./.env.local*)",
    "Read(./**/.env.local*)",
    "Read(./.env.*.local)",
    "Read(./**/.env.*.local)",
    "Read(./.env.prod*)",
    "Read(./**/.env.prod*)",
    "Read(./.env.dev*)",
    "Read(./**/.env.dev*)",
    "Read(./.env.test*)",
    "Read(./**/.env.test*)",
    "Read(./.env.staging*)",
    "Read(./**/.env.staging*)",
    "Read(./.env.stage*)",
    "Read(./**/.env.stage*)",
    "Read(./.env.prd*)",
    "Read(./**/.env.prd*)",
    "Read(./.env.preprod*)",
    "Read(./**/.env.preprod*)",
    "Read(./.env.ci*)",
    "Read(./**/.env.ci*)",
    "Read(./.env.qa*)",
    "Read(./**/.env.qa*)",
    "Read(./.env.uat*)",
    "Read(./**/.env.uat*)",
    "Read(./.env.live*)",
    "Read(./**/.env.live*)",
    "Read(./.env.remote*)",
    "Read(./**/.env.remote*)",
    "Read(./.env.docker*)",
    "Read(./**/.env.docker*)",
    "Read(./.env.vault*)",
    "Read(./**/.env.vault*)",
    "Read(./.env.keys*)",
    "Read(./**/.env.keys*)",
    "Read(./.env.bak*)",
    "Read(./**/.env.bak*)",
    "Read(./.env.backup*)",
    "Read(./**/.env.backup*)",
    "Read(./.env.old*)",
    "Read(./**/.env.old*)",
    "Read(./.env.orig*)",
    "Read(./**/.env.orig*)",
    "Read(./.env.save*)",
    "Read(./**/.env.save*)",
    "Read(./.env.secret*)",
    "Read(./**/.env.secret*)",
    "Bash(cat .env:*)",
    "Bash(env:*)",
    "Bash(printenv:*)",
    "Bash(vault kv get:*)",
    "Bash(vault read:*)",
    "Bash(vault token lookup:*)",
    "Bash(kubectl get secret:*)",
    "Bash(kubectl get secrets:*)",
    "Bash(kubectl describe secret:*)",
    "Bash(kubectl describe secrets:*)",
    "Bash(kubectl delete:*)",
    "Bash(kubectl apply:*)",
    "Bash(kubectl create:*)",
    "Bash(kubectl replace:*)",
    "Bash(kubectl exec:*)",
    "Bash(kubectl patch:*)",
    "Bash(kubectl edit:*)",
    "Bash(kubectl label:*)",
    "Bash(kubectl annotate:*)",
    "Bash(kubectl set:*)",
    "Bash(kubectl scale:*)",
    "Bash(kubectl rollout restart:*)",
    "Bash(kubectl rollout undo:*)",
    "Bash(kubectl port-forward:*)",
    "Bash(kubectl drain:*)",
    "Bash(kubectl cordon:*)",
    "Bash(kubectl uncordon:*)",
    "Bash(kubectl taint:*)",
    "Bash(argocd app sync:*)",
    "Bash(argocd app set:*)",
    "Bash(argocd app patch:*)",
    "Bash(argocd app delete:*)",
    "Bash(argocd app create:*)",
    "Bash(argocd app unset:*)",
    "Bash(argocd app terminate-op:*)",
    "Bash(vault kv put:*)",
    "Bash(vault kv patch:*)",
    "Bash(vault write:*)",
    "Bash(git reset --hard:*)",
    "Bash(git checkout --:*)",
    "Bash(git restore:*)",
    "Bash(git clean:*)",
    "Bash(git rebase:*)",
    "Bash(git commit --amend:*)",
    "Bash(git branch -D:*)",
    "Bash(git push --force:*)",
    "Bash(git push -f:*)",
    "Bash(git push --delete:*)",
    "Bash(git push --mirror:*)",
    "Bash(rm -rf:*)",
    "Bash(k3d cluster delete:*)",
    "Read(./secrets/**)",
    "Read(~/.kube/**)",
    "Read(~/.ssh/**)",
    "Read(~/.vault-token)",
    "Read(~/.config/gh/**)",
    "Read(~/.claude/.credentials.json)",
    "Read(~/.codex/auth.json)",
    "Read(//proc/*/environ)",
    "Bash(gh auth token*)",
    "Bash(vault print token*)",
    "Bash(kubectl *--raw*)",
    "Bash(k3d kubeconfig *)",
    "Bash(kubectl * secret*)",
    "Bash(helm get values*)",
    "Bash(export -p*)",
    "Bash(declare -x*)",
    "Bash(declare -p*)",
    "Bash(* secrets/*)",
    "Bash(* ./secrets/*)",
    "Bash(* .env*)",
    "Bash(*/.env*)",
    "Bash(*/.kube/*)",
    "Bash(*/.ssh/*)",
    "Bash(*.vault-token*)",
    "Bash(*/.config/gh/*)",
    "Bash(*.credentials.json*)",
    "Bash(*/.codex/auth.json*)",
    "Bash(*/environ*)",
    "Bash(kubectl * delete *)",
    "Bash(kubectl * apply *)",
    "Bash(kubectl * create *)",
    "Bash(kubectl * replace *)",
    "Bash(kubectl * exec *)",
    "Bash(kubectl * patch *)",
    "Bash(kubectl * edit *)",
    "Bash(kubectl * label *)",
    "Bash(kubectl * annotate *)",
    "Bash(kubectl * set *)",
    "Bash(kubectl * scale *)",
    "Bash(kubectl * rollout restart *)",
    "Bash(kubectl * rollout undo *)",
    "Bash(kubectl * port-forward *)",
    "Bash(kubectl * drain *)",
    "Bash(kubectl * cordon *)",
    "Bash(kubectl * uncordon *)",
    "Bash(kubectl * taint *)",
    "Bash(kubectl * cp *)",
    "Bash(kubectl * debug *)",
    "Bash(kubectl * attach *)",
    "Bash(kubectl * run *)",
    "Bash(kubectl * proxy *)",
    "Bash(kubectl * proxy)",
    "Bash(kubectl cp *)",
    "Bash(kubectl debug *)",
    "Bash(kubectl attach *)",
    "Bash(kubectl run *)",
    "Bash(kubectl proxy *)",
    "Bash(helm install *)",
    "Bash(helm * install *)",
    "Bash(helm upgrade *)",
    "Bash(helm * upgrade *)",
    "Bash(helm uninstall *)",
    "Bash(helm * uninstall *)",
    "Bash(helm delete *)",
    "Bash(helm * delete *)",
    "Bash(helm rollback *)",
    "Bash(helm * rollback *)",
    "Bash(vault kv delete*)",
    "Bash(vault kv destroy*)",
    "Bash(vault kv metadata delete*)",
    "Bash(vault delete*)",
    "Bash(vault secrets disable*)",
    "Bash(vault policy write*)",
    "Bash(vault token create*)",
    "Bash(vault login*)",
    "Bash(argocd * app sync*)",
    "Bash(argocd * app delete*)",
    "Bash(argocd app rollback*)",
    "Bash(argocd * app rollback*)",
    "Bash(argocd account generate-token*)",
    "Bash(argocd cluster rm*)",
    "Bash(k3d * delete*)",
    "Bash(k3d cluster stop*)",
    "Bash(rm -r*)",
    "Bash(rm -R*)",
    "Bash(rm -f*)",
    "Bash(rm * -r*)",
    "Bash(rm * -R*)",
    "Bash(rm * -f*)",
    "Bash(rm --recursive*)",
    "Bash(rm * --recursive*)",
    "Bash(rm --force*)",
    "Bash(rm * --force*)",
    "Bash(sudo *)",
    "Bash(find * -delete*)",
    "Bash(git push * --force*)",
    "Bash(git push * -f*)",
    "Bash(git push * --delete*)",
    "Bash(git push * -d *)",
    "Bash(git push * --mirror*)",
    "Bash(git push * --prune*)",
    "Bash(git branch * --force*)",
    "Bash(git branch -d -f*)",
    "Bash(git branch -df*)",
    "Bash(git branch --force*)",
    "Bash(git branch -f*)",
    "Bash(git branch * -f*)",
    "Bash(git branch * -D*)",
    "Bash(git branch -D*)",
    "Bash(git branch -rD*)",
    "Bash(git branch * -rD*)",
    "Bash(git branch -qD*)",
    "Bash(git branch * -qD*)",
    "Bash(git branch -rdf*)",
    "Bash(git branch -qdf*)",
    "Bash(git branch *--forc*)",
    "Bash(git branch -M*)",
    "Bash(git branch * -M*)",
    "Bash(git branch -C*)",
    "Bash(git branch * -C*)",
    "Bash(git branch * -df*)",
    "Bash(git branch -mf*)",
    "Bash(git branch * -mf*)",
    "Bash(git branch -cf*)",
    "Bash(git branch * -cf*)",
    "Bash(git checkout -f*)",
    "Bash(git checkout --force*)",
    "Bash(git switch --discard-changes*)",
    "Bash(git switch * --discard-changes*)",
    "Bash(git switch -f*)",
    "Bash(git switch --force*)",
    "Bash(git stash drop*)",
    "Bash(git stash clear*)",
    "Bash(git filter-branch*)",
    "Bash(git filter-repo*)",
    "Bash(git update-ref -d*)",
    "Bash(git reflog expire*)",
    "Bash(git gc --prune*)",
    "Bash(git worktree remove --force*)",
    "Bash(git worktree remove -f*)",
    "Bash(git worktree remove * --force*)",
    "Bash(git config --global*)",
    "Bash(gh secret *)",
    "Bash(gh variable *)",
    "Bash(gh repo delete*)",
    "Bash(gh repo edit*)",
    "Bash(gh release delete*)",
    "Bash(gh run cancel*)",
    "Bash(gh pr merge * --admin*)",
    "Bash(git *--upload-pack*)",
    "Bash(git *--receive-pack*)",
    "Bash(git *--exec*)",
    "Bash(git *--output*)",
    "Bash(git ls-remote -u*)",
    "Bash(git ls-remote * -u*)",
    "Bash(git fetch -u*)",
    "Bash(git fetch * -u*)",
    "Bash(gh pr merge --admin*)",
    "Bash(git push --force-with-lease*)",
    "Bash(git push -d *)",
    "Bash(git push --prune*)",
    "Bash(git push * +*)",
    "Bash(git push *--for*)",
    "Bash(git push -f*)",
    "Bash(git push *-uf*)",
    "Bash(git push *-qf*)",
    "Bash(git push *-vf*)",
    "Bash(git push *-nf*)",
    "Bash(git push *-4f*)",
    "Bash(git push *-6f*)",
    "Bash(git push *--de*)",
    "Bash(git push -d*)",
    "Bash(git push * -d*)",
    "Bash(git push *-ud*)",
    "Bash(git push *-qd*)",
    "Bash(git push *-vd*)",
    "Bash(git push *-nd*)",
    "Bash(git push *-4d*)",
    "Bash(git push *-6d*)",
    "Bash(git push *--m*)",
    "Bash(git push *--pru*)",
    "Bash(git push * main)",
    "Bash(git push * main *)",
    "Bash(git push *:main)",
    "Bash(git push *:main *)",
    "Bash(git push *heads/main)",
    "Bash(git push *heads/main *)",
    "Bash(git push)",
    "Bash(git push origin)",
    "Bash(git push * origin)",
    "Bash(git push * HEAD)",
    "Bash(git push * HEAD *)",
    "Bash(git push * @)",
    "Bash(git push * @ *)",
    "Bash(git push *--al*)",
    "Bash(git push *--b*)",
    "Bash(git push -u)",
    "Bash(git push --set-upstream)",
    "Bash(git push --follow-tags)",
    "Bash(git push origin -u)",
    "Bash(git push origin --follow-tags)",
    "Bash(git commit *--am*)",
    "Bash(git *--no-veri*)",
    "Bash(git commit -n*)",
    "Bash(git tag -f*)",
    "Bash(git tag * -f*)",
    "Bash(git tag *--forc*)",
    "Bash(git tag *-af*)",
    "Bash(git tag *-ef*)",
    "Bash(git tag *-if*)",
    "Bash(git tag *-sf*)",
    "Bash(git tag -d*)",
    "Bash(git tag * -d*)",
    "Bash(git tag *--d*)",
    "Bash(git tag *-ed*)",
    "Bash(git tag *-id*)",
    "Bash(git fetch *:refs/tags/*)",
    "Bash(git fetch *--prune-*)",
    "Bash(git fetch -P*)",
    "Bash(git fetch * -P*)",
    "Bash(git fetch *:tags/*)",
    "Bash(git fetch *--stdin*)",
    "Bash(git fetch *--refm*)",
    "Bash(git *--rece*)",
    "Bash(git push *--e*)",
    "Bash(git *--upl*)",
    "Bash(git ls-remote *--u*)",
    "Bash(git ls-remote *--exe*)",
)


MAX_JSON_BYTES = 1_048_576
READ_CHUNK_BYTES = 65_536

REPOSITORY_STATIC_RUNTIME_CLAIMS = (
    re.compile(r"\bauthenticated\s+provider\s+execution\b", re.IGNORECASE),
    re.compile(r"\bprovider\s+(?:runtime\s+)?discovered\b", re.IGNORECASE),
    re.compile(
        r"\bhosted\s+ci\s+(?:passed|verified|authenticated)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:deployment|live\s+runtime)\s+(?:passed|verified|active)\b",
        re.IGNORECASE,
    ),
)
SENSITIVE_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{16,}", re.IGNORECASE),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,})"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{12,}", re.IGNORECASE),
    re.compile(
        r"\b(?:password|passwd|api[_-]?key|client[_-]?secret|"
        r"access[_-]?token|token|secret|aws[_-]?secret[_-]?access[_-]?key)"
        r"\s*[:=]\s*[\"']?[A-Za-z0-9._~+/=-]{12,}",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:raw|full)\s+(?:provider\s+)?(?:prompt|transcript)"
        r"\s*[:=]\s*\S+",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:observed\s+)?(?:"
        r"auth[_ -]?file(?:[_ -]?(?:content|path|payload))?|"
        r"shell[_ -]?history(?:[_ -]?(?:content|payload|entry))?|"
        r"private[_ -]?diagnostic(?:[_ -]?(?:content|payload|dump))?|"
        r"(?:environment|env)[_ -]?dump|"
        r"user[_ -]?(?:configuration|config)"
        r"(?:[_ -]?(?:content|payload|dump))?)"
        r"\s*[:=]\s*\S.{7,}",
        re.IGNORECASE,
    ),
)


class DuplicateKeyError(ValueError):
    """Raised when a JSON object repeats a key."""


class HarnessError(ValueError):
    """Stable registry validation failure."""

    def __init__(self, code: str, detail: str, *, exit_code: int = 1):
        self.code = code
        self.detail = detail
        self.exit_code = exit_code
        super().__init__(f"{code}: {detail}")


def fail(code: str, detail: str, *, exit_code: int = 1) -> NoReturn:
    safe_detail = (
        "input exceeds size limit"
        if "input exceeds" in detail
        else "agent registry validation failed"
    )
    raise HarnessError(code, safe_detail, exit_code=exit_code)


def _reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise DuplicateKeyError(f"duplicate JSON key {key!r}")
        value[key] = item
    return value


def decode_json_text(text: str, source: str = "<memory>") -> Any:
    """Decode JSON while rejecting duplicate object keys at every depth."""

    try:
        return json.loads(text, object_pairs_hook=_reject_duplicate_pairs)
    except DuplicateKeyError as exc:
        fail("AGENT-REGISTRY-INPUT", f"{source}: {exc}", exit_code=2)
    except json.JSONDecodeError as exc:
        fail("AGENT-REGISTRY-INPUT", f"{source}: {exc}", exit_code=2)


def _strict_root(root: Path, *, code: str = "AGENT-REGISTRY-INPUT") -> Path:
    try:
        absolute = root.absolute()
        metadata = os.lstat(absolute)
    except OSError as exc:
        fail(code, f"repository root is unavailable: {exc}", exit_code=2)
    if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
        fail(
            code,
            "repository root must be a real non-symlink directory",
            exit_code=2,
        )
    try:
        return absolute.resolve(strict=True)
    except OSError as exc:
        fail(code, f"repository root is unavailable: {exc}", exit_code=2)


def _normalized_relative(relative: PurePosixPath | str, *, code: str) -> PurePosixPath:
    raw = relative.as_posix() if isinstance(relative, PurePosixPath) else relative
    path = PurePosixPath(raw)
    if (
        not raw
        or "\x00" in raw
        or path.is_absolute()
        # PurePosixPath has already collapsed empty and dot components.
        or any(part in {"", ".", ".."} for part in raw.split("/"))
    ):
        fail(code, f"{raw!r} is not a normalized repository-relative path")
    return path


def _read_regular_file(
    root: Path,
    relative: PurePosixPath | str,
    *,
    code: str,
    max_bytes: int = MAX_JSON_BYTES,
) -> bytes:
    """Read a bounded regular file without following any path component."""

    strict_root = _strict_root(root, code=code)
    normalized = _normalized_relative(relative, code=code)
    descriptors: list[int] = []
    try:
        directory_flags = (
            os.O_RDONLY
            | getattr(os, "O_CLOEXEC", 0)
            | getattr(os, "O_DIRECTORY", 0)
            | getattr(os, "O_NOFOLLOW", 0)
        )
        parent = os.open(strict_root, directory_flags)
        descriptors.append(parent)
        for segment in normalized.parts[:-1]:
            parent = os.open(segment, directory_flags, dir_fd=parent)
            descriptors.append(parent)
            if not stat.S_ISDIR(os.fstat(parent).st_mode):
                fail(code, f"{normalized}: parent component is not a directory")

        flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
        if hasattr(os, "O_NONBLOCK"):
            flags |= os.O_NONBLOCK
        descriptor = os.open(normalized.parts[-1], flags, dir_fd=parent)
        descriptors.append(descriptor)
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            fail(code, f"{normalized}: expected a regular non-symlink file")
        if metadata.st_size > max_bytes:
            fail(code, f"{normalized}: input exceeds {max_bytes} bytes")

        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(
                descriptor,
                min(READ_CHUNK_BYTES, max_bytes + 1 - total),
            )
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                fail(code, f"{normalized}: input exceeds {max_bytes} bytes")
            chunks.append(chunk)
        return b"".join(chunks)
    except HarnessError:
        raise
    except OSError as exc:
        fail(code, f"{normalized}: {exc}")
    finally:
        for descriptor in reversed(descriptors):
            try:
                os.close(descriptor)
            except OSError:
                pass


def load_json(
    root: Path,
    relative: PurePosixPath | str,
    *,
    code: str = "AGENT-REGISTRY-INPUT",
) -> Any:
    try:
        text = _read_regular_file(root, relative, code=code).decode("utf-8")
    except UnicodeError as exc:
        fail(code, f"{relative}: input is not UTF-8: {exc}", exit_code=2)
    return decode_json_text(text, str(relative))


def _validate_registry_schema(root: Path, registry: Any) -> dict[str, Any]:
    if not isinstance(registry, dict):
        fail("AGENT-REGISTRY-SCHEMA", "registry root must be an object")
    schema = load_json(root, REGISTRY_SCHEMA_PATH)
    if not isinstance(schema, dict):
        fail("AGENT-REGISTRY-SCHEMA", "registry schema root must be an object")
    try:
        errors = schema_errors(schema, registry)
    except SchemaEvaluationError:
        fail("AGENT-REGISTRY-SCHEMA", "invalid registry schema")
    if errors:
        error = errors[0]
        location = "/".join(str(part) for part in error.absolute_path) or "<root>"
        fail("AGENT-REGISTRY-SCHEMA", f"{location}: {error.message}")
    return registry


def _identities(items: list[dict[str, Any]], collection: str) -> list[str]:
    values = [item["id"] for item in items]
    if len(values) != len(set(values)):
        fail(
            f"AGENT-REGISTRY-{collection}",
            f"{collection.lower()} identities must be unique",
        )
    return values


def _registry_strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [text for item in value for text in _registry_strings(item)]
    if isinstance(value, dict):
        return [text for item in value.values() for text in _registry_strings(item)]
    return []


def _projection_files(root: Path, relative: PurePosixPath, suffix: str) -> set[str]:
    strict_root = _strict_root(root, code="AGENT-REGISTRY-PROJECTION")
    normalized = _normalized_relative(relative, code="AGENT-REGISTRY-PROJECTION")
    directory = strict_root
    descriptors = []
    try:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        descriptor = os.open(strict_root, flags)
        descriptors.append(descriptor)
        for part in normalized.parts:
            descriptor = os.open(part, flags, dir_fd=descriptor)
            descriptors.append(descriptor)
        directory = descriptor
        metadata = os.fstat(descriptor)
        if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
            fail("AGENT-REGISTRY-PROJECTION", f"{relative}: invalid projection root")
        actual: set[str] = set()
        with os.scandir(directory) as entries:
            for entry in entries:
                if entry.is_symlink():
                    fail(
                        "AGENT-REGISTRY-PROJECTION",
                        f"{relative}/{entry.name}: symlink projection is forbidden",
                    )
                if entry.name.endswith(suffix) and not (
                    relative == REGISTRY_PROJECTION_ROOTS["neutral"]
                    and entry.name == "README.md"
                ):
                    if not entry.is_file(follow_symlinks=False):
                        fail(
                            "AGENT-REGISTRY-PROJECTION",
                            f"{relative}/{entry.name}: projection is not a regular file",
                        )
                    actual.add(f"{relative.as_posix()}/{entry.name}")
        return actual
    except HarnessError:
        raise
    except OSError as exc:
        fail("AGENT-REGISTRY-PROJECTION", f"{relative}: {exc}")
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def _require_regular_file(
    root: Path, relative: PurePosixPath | str, *, code: str
) -> None:
    _read_regular_file(root, relative, code=code)


def validate_registry(
    root: Path,
    registry: dict[str, Any] | None = None,
    *,
    check_files: bool = True,
) -> dict[str, int]:
    """Validate the sole Codex/Claude provider-neutral registry authority."""

    if registry is None:
        registry = load_json(root, REGISTRY_PATH)
    registry = _validate_registry_schema(root, registry)

    providers = registry["providers"]
    provider_ids = _identities(providers, "PROVIDER")
    if tuple(provider_ids) != REGISTRY_PROVIDER_IDS:
        fail(
            "AGENT-REGISTRY-PROVIDER",
            "supported providers must be exactly claude, codex and antigravity",
        )

    permission_classes = registry["permission_classes"]
    permission_ids = _identities(permission_classes, "PERMISSION")
    if set(permission_ids) != set(REGISTRY_PERMISSION_BEHAVIOR):
        fail(
            "AGENT-REGISTRY-PERMISSION",
            "permission classes differ from the closed authority set",
        )
    for item in permission_classes:
        observed = (item["allows_mutation"], item["allows_delegation"])
        if observed != REGISTRY_PERMISSION_BEHAVIOR[item["id"]]:
            fail(
                "AGENT-REGISTRY-PERMISSION",
                f"{item['id']} behavior differs from its authority boundary",
            )

    skills = registry["skills"]
    skill_ids = _identities(skills, "SKILL")
    roles = registry["roles"]
    role_ids = _identities(roles, "ROLE")
    role_set = set(role_ids)
    skill_set = set(skill_ids)
    declared: dict[str, set[str]] = {
        surface: set() for surface in REGISTRY_PROJECTION_ROOTS
    }
    handoff_count = 0
    projection_count = 0

    for role in roles:
        role_id = role["id"]
        if role["permission_class"] not in permission_ids:
            fail(
                "AGENT-REGISTRY-PERMISSION",
                f"{role_id} references an unknown permission class",
            )
        if not set(role["skill_refs"]).issubset(skill_set):
            fail("AGENT-REGISTRY-SKILL", f"{role_id} references an unknown skill")
        handoffs = role["handoff_to"]
        if role_id in handoffs or not set(handoffs).issubset(role_set):
            fail("AGENT-REGISTRY-HANDOFF", f"{role_id} has an invalid handoff edge")
        handoff_count += len(handoffs)

        for surface, path_text in role_projections(role_id).items():
            declared[surface].add(path_text)
            projection_count += 1

    registry_text = "\n".join(_registry_strings(registry))
    if any(
        pattern.search(registry_text) for pattern in REPOSITORY_STATIC_RUNTIME_CLAIMS
    ):
        fail(
            "AGENT-REGISTRY-EVIDENCE",
            "registry contains a provider-runtime or live-state claim",
        )
    if any(pattern.search(registry_text) for pattern in SENSITIVE_PATTERNS):
        fail("AGENT-REGISTRY-EVIDENCE", "registry contains secret-bearing evidence")

    for role in roles:
        policy, fragment = role["capability_tier_ref"].split("#", 1)
        text = _read_regular_file(root, policy, code="AGENT-REGISTRY-TIER").decode(
            "utf-8"
        )
        headings = {
            match.lower() for match in re.findall(r"(?m)^#{1,6} ([A-Za-z]+)\s*$", text)
        }
        if fragment not in headings:
            fail("AGENT-REGISTRY-TIER", "missing policy heading")
    if check_files:
        for skill in skills:
            _require_regular_file(
                root,
                skill["path"],
                code="AGENT-REGISTRY-SKILL",
            )
        validate_native_assets(root, registry)
        for surface, expected_paths in declared.items():
            actual_paths = _projection_files(
                root,
                REGISTRY_PROJECTION_ROOTS[surface],
                REGISTRY_PROJECTION_SUFFIXES[surface],
            )
            if actual_paths != expected_paths:
                fail(
                    "AGENT-REGISTRY-PROJECTION",
                    f"{surface} projection set differs: "
                    f"expected={sorted(expected_paths)!r} actual={sorted(actual_paths)!r}",
                )
        for provider in providers:
            _require_regular_file(
                root,
                PurePosixPath(provider["gateway"]),
                code="AGENT-REGISTRY-PROVIDER",
            )

    return {
        "providers": len(providers),
        "roles": len(roles),
        "permissionClasses": len(permission_classes),
        "skills": len(skills),
        "handoffs": handoff_count,
        "projections": projection_count,
    }


class UniqueMetadataLoader(yaml.SafeLoader):
    """Reject duplicate keys in the Codex skill policy file (agents/openai.yaml)."""


def _metadata_mapping(loader: UniqueMetadataLoader, node: yaml.MappingNode):
    pairs = [
        (loader.construct_object(key), loader.construct_object(value))
        for key, value in node.value
    ]
    return _reject_duplicate_pairs(pairs)


UniqueMetadataLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _metadata_mapping
)


def _read_text(root: Path, path: str, code: str) -> str:
    try:
        return _read_regular_file(root, path, code=code).decode("utf-8")
    except UnicodeError:
        fail(code, "input is not UTF-8")


def _frontmatter(text: str) -> tuple[dict[str, Any], str]:
    match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", text, re.DOTALL)
    if not match:
        fail("AGENT-NATIVE-METADATA", "missing native frontmatter")
    raw, body = match.groups()
    try:
        metadata = load_frontmatter(raw)
    except FrontmatterError:
        fail("AGENT-NATIVE-METADATA", "invalid native metadata")
    if not isinstance(metadata, dict):
        fail("AGENT-NATIVE-METADATA", "metadata must be an object")
    if "metadata" in metadata and (
        not isinstance(metadata["metadata"], dict)
        or tuple(metadata["metadata"])
        != ("title", "version", "type", "status", "owner", "updated")
    ):
        fail(
            "AGENT-NATIVE-METADATA",
            "Skill document metadata must contain the ordered common fields",
        )
    # Native metadata is canonical. Skills alone project document meaning in
    # one nested mapping; provider permission/model fields remain top-level.
    canonical: list[str] = []
    for key, value in metadata.items():
        if key == "metadata" and isinstance(value, dict):
            canonical.append("metadata:")
            canonical.extend(
                f"  {nested_key}: {json.dumps(nested_value, ensure_ascii=False)}"
                for nested_key, nested_value in value.items()
            )
        else:
            canonical.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
    if raw != "\n".join(canonical):
        fail("AGENT-NATIVE-METADATA", "noncanonical native metadata")
    return metadata, body


def _node_exists(root: Path, relative: str) -> bool:
    """Inspect a node without following any parent or leaf link."""
    descriptors: list[int] = []
    try:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        descriptor = os.open(root, flags)
        descriptors.append(descriptor)
        parts = PurePosixPath(relative).parts
        for part in parts[:-1]:
            descriptor = os.open(part, flags, dir_fd=descriptor)
            descriptors.append(descriptor)
        os.stat(parts[-1], dir_fd=descriptor, follow_symlinks=False)
        return True
    except FileNotFoundError:
        return False
    except OSError:
        fail(
            "AGENT-NATIVE-HOOK",
            "owner parent cannot be inspected safely",
        )
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def _validate_directory_entries(
    root: Path,
    relative: str,
    expected: dict[str, int],
    *,
    code: str,
    symlinks: dict[str, str] | None = None,
    optional: frozenset[str] = frozenset(),
) -> frozenset[str]:
    """Check one closed directory without following a parent or child link.

    `expected` names everything the directory may hold; `optional` names the
    subset that may be absent. The returned set is what was actually there, so
    a caller can go on to check the optional members it found without opening
    the directory a second time and racing its own check."""
    strict_root = _strict_root(root, code=code)
    normalized = _normalized_relative(relative, code=code)
    descriptors: list[int] = []
    try:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        descriptor = os.open(strict_root, flags)
        descriptors.append(descriptor)
        for part in normalized.parts:
            descriptor = os.open(part, flags, dir_fd=descriptor)
            descriptors.append(descriptor)
        observed: set[str] = set()
        with os.scandir(descriptor) as entries:
            for entry in entries:
                if entry.name not in expected:
                    fail(code, "unregistered native package entry")
                mode = entry.stat(follow_symlinks=False).st_mode
                if stat.S_IFMT(mode) != expected[entry.name]:
                    fail(code, "native package entry has an invalid type")
                if stat.S_ISLNK(mode) and (
                    symlinks is None
                    or os.readlink(entry.name, dir_fd=descriptor)
                    != symlinks.get(entry.name)
                ):
                    fail(code, "native package link differs")
                observed.add(entry.name)
        if not set(expected) - optional <= observed:
            fail(code, "native package entry set differs")
        return frozenset(observed)
    except OSError:
        fail(code, "native package directory is unavailable")
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)


# Resources stay owned by their package; the central registry alone selects gates.
SKILL_BUNDLE_SUFFIXES: dict[str, frozenset[str] | None] = {
    "references": frozenset({".md"}),
    "scripts": frozenset({".py", ".sh"}),
    "assets": None,
    "examples": frozenset({".md"}),
}


def _skill_bundle_files(descriptor: int, prefix: str, code: str) -> set[str]:
    """Walk bounded directories without following links, including directory links."""
    if len(PurePosixPath(prefix).parts) > 8:
        fail(code, "skill bundle exceeds directory depth limit")
    files: set[str] = set()
    names = []
    with os.scandir(descriptor) as entries:
        for entry in entries:
            names.append(entry)
            if len(names) > 256:
                fail(code, "skill bundle exceeds entry limit")
    if not names:
        fail(code, "skill bundle directory is empty")
    for entry in names:
        name = f"{prefix}/{entry.name}"
        mode = stat.S_IFMT(entry.stat(follow_symlinks=False).st_mode)
        if mode == stat.S_IFDIR:
            child = os.open(
                entry.name,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                dir_fd=descriptor,
            )
            try:
                files.update(_skill_bundle_files(child, name, code))
            finally:
                os.close(child)
        elif mode == stat.S_IFREG:
            files.add(name)
        else:
            fail(code, "skill bundle entry is not a regular file or directory")
        if len(files) > 256:
            fail(code, "skill bundle exceeds entry limit")
    return files


def _validate_skill_bundles(
    root: Path, package: str, directories: frozenset[str], body: str, code: str
) -> None:
    files: set[str] = set()
    descriptors: list[int] = []
    try:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        descriptor = os.open(_strict_root(root, code=code), flags)
        descriptors.append(descriptor)
        for part in _normalized_relative(package, code=code).parts:
            descriptor = os.open(part, flags, dir_fd=descriptor)
            descriptors.append(descriptor)
        for directory in sorted(directories):
            child = os.open(directory, flags, dir_fd=descriptor)
            try:
                files.update(_skill_bundle_files(child, directory, code))
            finally:
                os.close(child)
    except OSError:
        fail(code, "native package directory is unavailable")
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)
    if len(files) > 256:
        fail(code, "skill bundle exceeds entry limit")
    for name in files:
        allowed = SKILL_BUNDLE_SUFFIXES[name.split("/", 1)[0]]
        if allowed is not None and PurePosixPath(name).suffix not in allowed:
            fail(code, "skill bundle entry has an unregistered suffix")
    pending = [("SKILL.md", body)]
    reached: set[str] = set()
    # ponytail: at most 256 resources; use an index if larger packages are admitted.
    while pending:
        source, text = pending.pop()
        for target in sorted(files - reached):
            relative = posixpath.relpath(target, posixpath.dirname(source) or ".")
            candidates = (relative, f"./{relative}", f"{package}/{target}")
            if not any(
                re.search(r"(?<![\w./-])" + re.escape(value) + r"(?![\w./-])", text)
                for value in candidates
            ):
                continue
            reached.add(target)
            if PurePosixPath(target).suffix in {".md", ".py", ".sh"}:
                pending.append((target, _read_text(root, f"{package}/{target}", code)))
    if reached != files:
        fail(code, "skill bundle entry is unreachable from SKILL.md")


def _collect_mirror_files(root: Path, package: str, code: str) -> dict[str, bytes]:
    """Read every regular file inside a package without following symlinks."""
    files: dict[str, bytes] = {}
    descriptors: list[int] = []

    def walk(descriptor: int, prefix: str) -> None:
        if prefix and len(PurePosixPath(prefix).parts) > 8:
            fail(code, "skill mirror exceeds directory depth limit")
        with os.scandir(descriptor) as entries:
            items = list(entries)
        if len(items) > 256:
            fail(code, "skill mirror exceeds entry limit")
        for entry in items:
            rel = f"{prefix}/{entry.name}" if prefix else entry.name
            mode = stat.S_IFMT(entry.stat(follow_symlinks=False).st_mode)
            if mode == stat.S_IFDIR:
                child = os.open(
                    entry.name,
                    os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                    dir_fd=descriptor,
                )
                try:
                    walk(child, rel)
                finally:
                    os.close(child)
            elif mode == stat.S_IFREG:
                file_fd = os.open(
                    entry.name,
                    os.O_RDONLY | os.O_NOFOLLOW,
                    dir_fd=descriptor,
                )
                try:
                    with os.fdopen(file_fd, "rb") as handle:
                        files[rel] = handle.read()
                except Exception:
                    os.close(file_fd)
                    raise
            else:
                fail(code, "native package mirror must contain regular files only")
            if len(files) > 256:
                fail(code, "skill mirror exceeds entry limit")

    try:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        descriptor = os.open(_strict_root(root, code=code), flags)
        descriptors.append(descriptor)
        for part in _normalized_relative(package, code=code).parts:
            descriptor = os.open(part, flags, dir_fd=descriptor)
            descriptors.append(descriptor)
        walk(descriptor, "")
    except OSError:
        fail(code, "native package directory is unavailable")
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)
    return files


def _validate_claude_skill_mirrors(root: Path, skills: dict[str, str]) -> None:
    code = "AGENT-NATIVE-REFERENCE"
    _validate_directory_entries(
        root,
        ".claude/skills",
        {name: stat.S_IFDIR for name in skills},
        code=code,
    )
    for skill_id in skills:
        canonical = _collect_mirror_files(root, f".agents/skills/{skill_id}", code)
        mirror = _collect_mirror_files(root, f".claude/skills/{skill_id}", code)
        if mirror != canonical:
            fail(
                code,
                f".claude/skills/{skill_id} mirror differs from .agents/skills/{skill_id}",
            )


def _validate_skill_packages(
    root: Path, skills: dict[str, str], native_policy: dict[str, bool]
) -> None:
    code = "AGENT-REGISTRY-SKILL"
    implicit = native_policy["allow_implicit_invocation"]
    expected = f"policy:\n  allow_implicit_invocation: {json.dumps(implicit)}\n"
    _validate_directory_entries(
        root, ".agents/skills", {name: stat.S_IFDIR for name in skills}, code=code
    )
    for skill_id in skills:
        package = f".agents/skills/{skill_id}"
        entries = _validate_directory_entries(
            root,
            package,
            {
                "SKILL.md": stat.S_IFREG,
                "agents": stat.S_IFDIR,
                **{name: stat.S_IFDIR for name in SKILL_BUNDLE_SUFFIXES},
            },
            code=code,
            optional=frozenset(SKILL_BUNDLE_SUFFIXES),
        )
        _validate_directory_entries(
            root, f"{package}/agents", {"openai.yaml": stat.S_IFREG}, code=code
        )
        bundles = entries & frozenset(SKILL_BUNDLE_SUFFIXES)
        if bundles:
            body = _read_text(root, f"{package}/SKILL.md", code)
            _validate_skill_bundles(root, package, bundles, body, code)
        text = _read_text(root, f"{package}/agents/openai.yaml", code)
        try:
            metadata = yaml.load(text, Loader=UniqueMetadataLoader)
        except ValueError, yaml.YAMLError:
            fail(code, "invalid Codex skill policy")
        if (
            not isinstance(metadata, dict)
            or set(metadata) != {"policy"}
            or not isinstance(metadata["policy"], dict)
            or set(metadata["policy"]) != {"allow_implicit_invocation"}
            or metadata["policy"]["allow_implicit_invocation"] is not implicit
            or text != expected
        ):
            fail(code, "Codex skill policy must permit explicit invocation only")


def validate_provider_hooks(root: Path, provider: str, hooks: Any) -> None:
    """Judge one provider's hook registration under the shared rule family.

    Both providers register the same guard through the same event, handler
    class, execution bound, and executable location. This checks those
    properties rather than one serialized form, so a supported native field
    can be added without editing a frozen literal.
    """

    if not isinstance(hooks, dict) or set(hooks) != PROVIDER_HOOK_EVENTS[provider]:
        fail("AGENT-NATIVE-HOOK", f"{provider}: unregistered hook event set")
    for event, commands in (
        (INTAKE_HOOK_EVENT, INTAKE_HOOK_COMMANDS),
        (FEEDBACK_HOOK_EVENT, FEEDBACK_HOOK_COMMANDS),
    ):
        for group in hooks.get(event) or []:
            handlers = group.get("hooks") if isinstance(group, dict) else None
            if not isinstance(handlers, list) or any(
                not isinstance(handler, dict)
                or handler.get("command") != commands[provider]
                for handler in handlers
            ):
                fail(
                    "AGENT-NATIVE-HOOK",
                    f"{provider}: {event} runs something other than "
                    f"{commands[provider]}",
                )
    for event in PROVIDER_LIFECYCLE_HOOK_EVENTS[provider]:
        capture = CAPTURE_HOOK_COMMANDS[provider]
        captured = False
        for group in hooks.get(event) or []:
            handlers = group.get("hooks") if isinstance(group, dict) else None
            guidance = (
                provider == "claude"
                and event == "SessionStart"
                and isinstance(group, dict)
                and group.get("matcher") == SESSION_START_MATCHER
            )
            allowed = [SESSION_START_COMMAND] if guidance else [capture]
            if event == "SessionStart" and not guidance:
                allowed.append(NOTICE_HOOK_COMMANDS[provider])
            if not isinstance(handlers, list) or any(
                not isinstance(handler, dict) or handler.get("command") not in allowed
                for handler in handlers
            ):
                fail(
                    "AGENT-NATIVE-HOOK",
                    f"{provider}: {event} runs something other than {allowed}",
                )
            captured |= any(handler["command"] == capture for handler in handlers)
        if not captured:
            fail("AGENT-NATIVE-HOOK", f"{provider}: {event} does not run {capture}")
    for event, groups in hooks.items():
        if not isinstance(groups, list) or not groups:
            fail("AGENT-NATIVE-HOOK", f"{provider}: empty hook event")
        for group in groups:
            if (
                not isinstance(group, dict)
                or not set(group) <= {"matcher", "hooks"}
                or not isinstance(group.get("matcher"), str)
                or not group["matcher"].strip()
                or not isinstance(group.get("hooks"), list)
                or not group["hooks"]
            ):
                fail("AGENT-NATIVE-HOOK", f"{provider}: invalid hook matcher group")
            for handler in group["hooks"]:
                _validate_hook_handler(root, provider, event, handler)


def _validate_hook_handler(root: Path, provider: str, event: str, handler: Any) -> None:
    """Check one handler's class, execution bound, and executable location."""

    fields = {"type", "command", "timeout", "statusMessage", "onFailure"}
    if (
        not isinstance(handler, dict)
        or not set(handler) <= fields
        or handler.get("type") != "command"
    ):
        fail("AGENT-NATIVE-HOOK", f"{provider}: handler is not a bounded command")
    if provider == "claude" and event == "PreToolUse":
        if handler.get("onFailure") != "block":
            fail("AGENT-NATIVE-HOOK", "claude: PreToolUse must block on hook failure")
    elif "onFailure" in handler:
        fail("AGENT-NATIVE-HOOK", f"{provider}: onFailure is not adopted for {event}")
    if handler.get("timeout") not in PROVIDER_HOOK_TIMEOUT_RANGE:
        fail("AGENT-NATIVE-HOOK", f"{provider}: handler execution is unbounded")
    command = handler.get("command")
    if not isinstance(command, str) or ".." in command:
        fail(
            "AGENT-NATIVE-HOOK", f"{provider}: handler command is not repository-local"
        )
    scripts = [
        token[token.index(prefix) :].rstrip('"')
        for token in command.split()
        for prefix in PROVIDER_HOOK_ROOTS
        if prefix in token
    ]
    if not scripts:
        fail("AGENT-NATIVE-HOOK", f"{provider}: handler runs an untracked executable")
    for script in scripts:
        _read_regular_file(root, script, code="AGENT-NATIVE-HOOK")


ANTIGRAVITY_HOOKS_PATH = ".agents/hooks.json"
_ANTIGRAVITY_GUARD = 'sh -c \'root="$(git rev-parse --show-toplevel 2>/dev/null)" && cd "$root" && python3 -I scripts/antigravity_hook.py pre-tool || printf "%s" "{\\"decision\\": \\"deny\\", \\"reason\\": \\"HOOK-ADAPTER: the adapter did not start in a checkout\\"}"\''
_ANTIGRAVITY_INTAKE = 'sh -c \'root="$(git rev-parse --show-toplevel 2>/dev/null)" && cd "$root" && python3 -I scripts/antigravity_hook.py intake || printf "{}"\''
_ANTIGRAVITY_CAPTURE = 'sh -c \'root="$(git rev-parse --show-toplevel 2>/dev/null)" && cd "$root" && python3 -I scripts/session_capture.py hook --provider antigravity >/dev/null 2>&1; printf "{}"; exit 0\''
# Each tracked Antigravity hook maps its events to the one exact command they
# run. The documented events are SessionStart, PreToolUse, PostToolUse,
# PreInvocation, PostInvocation and Stop; PostToolUse is left out because
# capture keeps nothing per tool call. Only the tool events carry a matcher.
# The guard and intake commands answer native JSON even outside a checkout,
# and capture sends its own output away and prints `{}`.
ANTIGRAVITY_HOOKS = {
    "k8s-write-guard": {"PreToolUse": _ANTIGRAVITY_GUARD},
    "k8s-request-intake": {"PreInvocation": _ANTIGRAVITY_INTAKE},
    "k8s-session-capture": {
        event: _ANTIGRAVITY_CAPTURE
        for event in ("SessionStart", "PostInvocation", "Stop")
    },
}
ANTIGRAVITY_HOOK_SCRIPTS = ("scripts/antigravity_hook.py", "scripts/session_capture.py")
ANTIGRAVITY_TOOL_EVENTS = {"PreToolUse", "PostToolUse"}
ANTIGRAVITY_GUARDED_MATCHER = "write_file|edit_file|run_command"
# Antigravity timeouts are whole seconds; its default and the ceiling here is 30.
ANTIGRAVITY_HOOK_TIMEOUT_RANGE = range(1, 31)


def validate_antigravity_hooks(root: Path) -> None:
    """Judge `.agents/hooks.json` against its native layout and exact commands."""

    code = "AGENT-NATIVE-HOOK"
    document = load_json(root, ANTIGRAVITY_HOOKS_PATH, code=code)
    if not isinstance(document, dict) or set(document) != set(ANTIGRAVITY_HOOKS):
        fail(code, "antigravity: unregistered hook set")
    for name, expected in ANTIGRAVITY_HOOKS.items():
        registration = document[name]
        if not isinstance(registration, dict) or set(registration) != set(expected):
            fail(code, f"antigravity: {name} registers an unexpected event set")
        for event, entries in registration.items():
            # One handler per event: a second registration would run twice.
            if not isinstance(entries, list) or len(entries) != 1:
                fail(code, f"antigravity: {name} {event} needs exactly one handler")
            handler = entries[0]
            if event in ANTIGRAVITY_TOOL_EVENTS:
                if (
                    not isinstance(handler, dict)
                    or set(handler) != {"matcher", "hooks"}
                    or handler["matcher"] != ANTIGRAVITY_GUARDED_MATCHER
                    or not isinstance(handler["hooks"], list)
                    or len(handler["hooks"]) != 1
                ):
                    fail(code, f"antigravity: {name} {event} matcher group differs")
                handler = handler["hooks"][0]
            if not isinstance(handler, dict):
                fail(code, f"antigravity: {name} {event} handler is not an object")
            timeout = handler.get("timeout")
            if (
                not set(handler) <= {"type", "command", "timeout"}
                or handler.get("type", "command") != "command"
                or type(timeout) is not int
                or timeout not in ANTIGRAVITY_HOOK_TIMEOUT_RANGE
            ):
                fail(code, f"antigravity: {name} {event} handler is not bounded")
            if handler.get("command") != expected[event]:
                fail(code, f"antigravity: {name} {event} runs another command")
    for script in ANTIGRAVITY_HOOK_SCRIPTS:
        _read_regular_file(root, script, code=code)


NATIVE_TOOL_CAPABILITIES = {
    # Bash remains advisory for a read-only role; this class check does not
    # claim that exposing a shell prevents writes or network operations.
    "claude": {
        "Read": "read",
        "Grep": "read",
        "Glob": "read",
        "Bash": "read",
        "Write": "mutation",
        "Edit": "mutation",
        "WebFetch": "research",
        "WebSearch": "research",
        "Task": "delegation",
        "Agent": "delegation",
    },
    # Documented Antigravity subagent and hook tools; any other name is refused
    # rather than guessed.
    "antigravity": {
        "read_file": "read",
        "run_command": "read",
        "search_web": "research",
        "write_file": "mutation",
        "edit_file": "mutation",
        "invoke_subagent": "delegation",
        "define_subagent": "delegation",
        "send_message": "delegation",
        "manage_subagents": "delegation",
    },
}
ANTIGRAVITY_COMMAND_POLICIES = frozenset({"off", "auto", "eager", "sandbox"})
ANTIGRAVITY_READ_ONLY_COMMAND_POLICIES = frozenset({"off", "sandbox"})


def _scope_within_class(provider: str, scope: Any, permission: dict[str, Any]) -> bool:
    """Check native capabilities against common meaning, not another copy."""
    if provider == "codex":
        return scope == "read-only" or (
            scope == "workspace-write" and permission["allows_mutation"]
        )
    capabilities = NATIVE_TOOL_CAPABILITIES[provider]
    allowed = {"read"}
    if permission["allows_mutation"]:
        allowed.add("mutation")
    if permission["allows_delegation"]:
        allowed.add("delegation")
    if permission["id"] == "read-only-research":
        allowed.add("research")
    return isinstance(scope, list) and all(
        capabilities.get(tool) in allowed for tool in scope
    )


def _scope_narrows(provider: str, scope: Any, granted: Any) -> bool:
    if provider == "codex":
        order = {"read-only": 0, "workspace-write": 1}
        return scope in order and granted in order and order[scope] <= order[granted]
    return set(scope).issubset(granted)


def load_provider_bindings(
    root: Path, registry: dict[str, Any]
) -> dict[str, dict[str, Any]]:
    """Read only the two provider-owned tables through the bounded JSON reader."""
    code = "AGENT-NATIVE-BINDING"
    schema = load_json(root, REGISTRY_SCHEMA_PATH)
    roles = {role["id"]: role for role in registry["roles"]}
    permissions = {item["id"]: item for item in registry["permission_classes"]}
    bindings = {}
    for entry in registry["providers"]:
        provider = entry["id"]
        if provider == "antigravity":
            # Read by validate_antigravity_projections, under its own schema.
            continue
        if (
            provider not in NATIVE_PROVIDER_IDS
            or provider in bindings
            or entry.get("bindings") != f".{provider}/bindings.json"
        ):
            fail(code, "provider binding path differs from its exact owner")
        data = load_json(root, entry["bindings"], code=code)
        try:
            native_schema = {
                "$schema": schema["$schema"],
                "$defs": schema["$defs"],
                "$ref": f"#/$defs/{provider}Bindings",
            }
            errors = schema_errors(native_schema, data)
        except SchemaEvaluationError, KeyError, TypeError:
            fail(code, "invalid provider binding schema")
        if errors:
            fail(code, "provider binding data differs from its schema")
        if set(data["role_overrides"]) - set(roles):
            fail(code, "provider binding names an unregistered role")
        for permission_id, scope in data["permission_scopes"].items():
            if not _scope_within_class(provider, scope, permissions[permission_id]):
                fail("AGENT-NATIVE-PERMISSION", "provider scope exceeds its class")
        for role_id, override in data["role_overrides"].items():
            role = roles[role_id]
            if "scope" not in override:
                continue
            permission = permissions[role["permission_class"]]
            scope = override["scope"]
            granted = data["permission_scopes"][permission["id"]]
            if not _scope_within_class(
                provider, scope, permission
            ) or not _scope_narrows(provider, scope, granted):
                fail("AGENT-NATIVE-PERMISSION", "role scope exceeds its class binding")
        bindings[provider] = data
    if set(bindings) != set(NATIVE_PROVIDER_IDS):
        fail(code, "provider binding set is incomplete")
    return bindings


def _canonical_reads(role: dict[str, Any], skills: dict[str, str]) -> set[str]:
    return {
        role_projections(role["id"])["neutral"],
        REGISTRY_PATH.as_posix(),
        ".agents/workflows/work-lifecycle.md",
        *(skills[skill] for skill in role["skill_refs"]),
    }


def _validate_canonical_reads(root: Path, body: Any, expected_refs: set[str]) -> None:
    """A projection body only lists the common files to read, never their prose."""
    if not isinstance(body, str):
        fail("AGENT-NATIVE-REFERENCE", "instructions must be text")
    lines = body.strip().splitlines()
    refs = []
    for line in lines[1:-2]:
        match = re.fullmatch(r"- `([^`]+)`", line)
        if not match:
            fail(
                "AGENT-NATIVE-REFERENCE",
                "unexpected shared prose or hidden instructions",
            )
        refs.append(match.group(1))
    if (
        not lines
        or lines[0] != "Read the following repository files before acting:"
        or lines[-2:]
        != [
            "",
            "Apply the role, permission, procedure, and handoff boundaries in those files.",
        ]
        or set(refs) != expected_refs
        or len(refs) != len(expected_refs)
    ):
        fail("AGENT-NATIVE-REFERENCE", "canonical reads differ")
    for ref in refs:
        _read_regular_file(root, ref, code="AGENT-NATIVE-REFERENCE")


def validate_antigravity_projections(
    root: Path, registry: dict[str, Any]
) -> dict[str, Any]:
    """One projection per role whose native fields are exactly the binding's.

    The binding may set only fields whose values are documented, so a model
    or any other key in a projection differs from it and is refused."""
    code = "AGENT-NATIVE-BINDING"
    data = load_json(root, ANTIGRAVITY_BINDINGS_PATH, code=code)
    permissions = {item["id"]: item for item in registry["permission_classes"]}
    if (
        not isinstance(data, dict)
        or set(data)
        != {
            "schema_version",
            "provider",
            "capability_models",
            "capability_reasoning",
            "agent_fields",
            "permission_scopes",
            "role_overrides",
        }
        or data["schema_version"] != 1
        or data["provider"] != "antigravity"
        or not isinstance(data["agent_fields"], dict)
        or set(data["agent_fields"]) != {"mainAgent"}
        or not all(isinstance(value, bool) for value in data["agent_fields"].values())
        or not isinstance(data["permission_scopes"], dict)
        or set(data["permission_scopes"]) != set(permissions)
        or not all(
            isinstance(data[key], dict)
            and set(data[key]) == {"top", "worker"}
            and all(isinstance(value, str) for value in data[key].values())
            for key in ("capability_models", "capability_reasoning")
        )
        or not isinstance(data["role_overrides"], dict)
        or not all(
            isinstance(override, dict)
            and override
            and set(override) <= {"model", "reasoning_effort"}
            and all(isinstance(value, str) for value in override.values())
            for override in data["role_overrides"].values()
        )
    ):
        fail(code, "provider binding data differs from its contract")
    note = _read_text(root, ANTIGRAVITY_PROVIDER_NOTE, code)
    sessions: dict[str, str] = {}
    rows = re.findall(r"^ *\|([^|\n]+)\| *`agy --model ([^`]+)` *\| *$", note, re.M)
    if len(rows) != len(re.findall(r"^ *\|.*`agy --model ", note, re.M)):
        fail(code, "a session row does not hold exactly its roles and its session")
    known = {*data["role_overrides"], "#top", "#worker"}
    known |= {role["id"] for role in registry["roles"]}
    for cell, session in rows:
        keys = re.findall(r"`([^`]+)`", cell)
        if not keys or not set(keys) <= known or set(keys) & set(sessions):
            fail(code, "a session row names an unknown role or one a row already names")
        sessions.update(dict.fromkeys(keys, session))
    for role in registry["roles"]:
        # A row that names the role wins over the row of its tier.
        tier = role["capability_tier_ref"].rsplit("#", 1)[-1]
        noted = sessions.get(role["id"], sessions.get(f"#{tier}"))
        # The native `model` field takes only tier aliases, so the binding names
        # the `agy --model` identifier a session must run on for the role.
        model = _bound_model({"antigravity": data}, role, "antigravity")
        effort = _bound_reasoning({"antigravity": data}, role, "antigravity")
        if (
            model in {"inherit", "flash", "pro"}
            or not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", model)
            or noted != f"{model}-{effort}"
        ):
            fail(
                code,
                "a bound model is an alias or the note names another session for the role",
            )
        if effort not in {"low", "medium", "high", "xhigh"}:
            fail(code, "a bound effort is not a documented thinking level")
    for permission_id, scope in data["permission_scopes"].items():
        if not isinstance(scope, dict) or not set(scope) <= {
            "tools",
            "commandExecutionPolicy",
        }:
            fail(code, "provider scope carries an unsupported field")
        policy = scope.get("commandExecutionPolicy")
        if "commandExecutionPolicy" in scope and (
            not isinstance(policy, str) or policy not in ANTIGRAVITY_COMMAND_POLICIES
        ):
            fail(
                code,
                "command execution policy must be one of off, auto, eager, sandbox",
            )
        if (
            "commandExecutionPolicy" in scope
            and not permissions[permission_id]["allows_mutation"]
            and policy not in ANTIGRAVITY_READ_ONLY_COMMAND_POLICIES
        ):
            fail(
                "AGENT-NATIVE-PERMISSION",
                "non-mutating command execution policy must stay off or sandbox",
            )
        if "tools" in scope and not _scope_within_class(
            "antigravity", scope["tools"], permissions[permission_id]
        ):
            fail("AGENT-NATIVE-PERMISSION", "provider scope exceeds its class")
    _validate_directory_entries(
        root,
        ANTIGRAVITY_PROJECTION_ROOT,
        {f"{role['id']}.md": stat.S_IFREG for role in registry["roles"]},
        code="AGENT-REGISTRY-PROJECTION",
    )
    skills = {skill["id"]: skill["path"] for skill in registry["skills"]}
    for role in registry["roles"]:
        text = _read_text(
            root,
            f"{ANTIGRAVITY_PROJECTION_ROOT}/{role['id']}.md",
            "AGENT-NATIVE-METADATA",
        )
        metadata, body = _frontmatter(text)
        scope = data["permission_scopes"][role["permission_class"]]
        if any(
            metadata.get(key) != scope.get(key)
            for key in ("tools", "commandExecutionPolicy")
        ):
            fail(
                "AGENT-NATIVE-PERMISSION",
                f"{role['id']}: tools and command policy must equal the native "
                f"scope for {role['permission_class']}",
            )
        role_skills = [skills[skill_id] for skill_id in role["skill_refs"]]
        # Antigravity gives a child its parent's tools, so a class that cannot
        # mutate is invocable only once its scope binds explicit tools.
        expected: dict[str, Any] = {
            "name": role["id"],
            "description": role["responsibility"],
            **data["agent_fields"],
            "subagent": bool(
                permissions[role["permission_class"]]["allows_mutation"]
                or "tools" in scope
            ),
            **scope,
        }
        if role_skills:
            expected["skills"] = role_skills
        # `==` treats 0 and 1 as False and True, so the flags also need a bool type.
        if metadata != expected or any(
            type(metadata.get(key)) is not bool for key in ("mainAgent", "subagent")
        ):
            fail("AGENT-NATIVE-METADATA", "native identity or keys differ")
        _validate_canonical_reads(root, body, _canonical_reads(role, skills))
    return data


def _validate_provider_parity(
    registry: dict[str, Any], bindings: dict[str, dict[str, Any]]
) -> None:
    """Hold every role to one grade and one effort on all providers.

    A grade is a tier, or the lead grade of a role whose model is overridden.
    Model names differ by provider, so only the grade structure is compared."""
    code = "AGENT-NATIVE-PARITY"
    for provider, binding in bindings.items():
        models = binding["capability_models"]
        if models["top"] == models["worker"]:
            fail(code, f"{provider}: both tiers name one model")
        leads = {
            override["model"]
            for override in binding["role_overrides"].values()
            if "model" in override
        }
        if len(leads) > 1:
            fail(code, f"{provider}: the lead roles name different models")
    for role in registry["roles"]:
        efforts = {_bound_reasoning(bindings, role, provider) for provider in bindings}
        lead = {
            "model" in binding["role_overrides"].get(role["id"], {})
            for binding in bindings.values()
        }
        if len(efforts) != 1 or len(lead) != 1:
            fail(code, f"{role['id']}: grade or effort differs between providers")
        for provider, binding in bindings.items():
            if True in lead and (
                _bound_model(bindings, role, provider)
                == binding["capability_models"]["worker"]
            ):
                fail(
                    code,
                    f"{role['id']}: {provider} binds a lead role to the worker model",
                )


def _bound_reasoning(
    bindings: dict[str, dict[str, Any]],
    role: dict[str, Any],
    provider: str = "codex",
) -> Any:
    binding = bindings[provider]
    override = binding["role_overrides"].get(role["id"], {})
    return override.get(
        "reasoning_effort",
        binding["capability_reasoning"][role["capability_tier_ref"].rsplit("#", 1)[-1]],
    )


def _bound_model(
    bindings: dict[str, dict[str, Any]], role: dict[str, Any], provider: str
) -> Any:
    binding = bindings[provider]
    override = binding["role_overrides"].get(role["id"], {})
    return override.get(
        "model",
        binding["capability_models"][role["capability_tier_ref"].rsplit("#", 1)[-1]],
    )


def _bound_scope(
    bindings: dict[str, dict[str, Any]], role: dict[str, Any], provider: str
) -> Any:
    binding = bindings[provider]
    override = binding["role_overrides"].get(role["id"], {})
    return override.get("scope", binding["permission_scopes"][role["permission_class"]])


# A thin gateway is bounded by its content, not its form
# headings: one H1, the four H2 and eight H3 of the agent-instructions core tree
# and the seven former form headings it keeps as H4.
GATEWAY_MAX_CONTENT_LINES = 30
GATEWAY_MAX_HEADING_LINES = 20
_GATEWAY_HEADING = re.compile(r"^ {0,3}#{1,6}(\s|$)")
_GATEWAY_FENCE = re.compile(r"^ {0,3}(```|~~~)")


def _gateway_line_counts(gateway: str) -> tuple[int, int]:
    """Count non-blank content lines and ATX heading lines outside code fences."""
    content = headings = 0
    fence = ""
    for line in gateway.splitlines():
        marker = _GATEWAY_FENCE.match(line)
        if marker and (not fence or marker.group(1) == fence):
            fence = "" if fence else marker.group(1)
            content += 1
        elif not line.strip():
            continue
        elif not fence and _GATEWAY_HEADING.match(line):
            headings += 1
        else:
            content += 1
    return content, headings


def _gateway_loader_refs(provider_id: str) -> set[str]:
    refs = {
        ".agents/workflows/work-lifecycle.md",
        f".{provider_id}/provider.md",
        "RTK.md",
    }
    if provider_id == "claude":
        refs.add(".claude/CLAUDE.md")
    return refs


def validate_native_assets(root: Path, registry: dict[str, Any]) -> None:
    """Validate direct canonical reads and native configuration, never discovery."""
    bindings = load_provider_bindings(root, registry)
    skills = {skill["id"]: skill["path"] for skill in registry["skills"]}
    _validate_directory_entries(
        root,
        ".agents",
        {
            "README.md": stat.S_IFREG,
            "agents": stat.S_IFDIR,
            "config": stat.S_IFDIR,
            "evaluations": stat.S_IFDIR,
            "hooks.json": stat.S_IFREG,
            "local": stat.S_IFDIR,
            "providers": stat.S_IFDIR,
            "governance": stat.S_IFDIR,
            "knowledge": stat.S_IFDIR,
            "prompts": stat.S_IFDIR,
            "roles": stat.S_IFDIR,
            "skills": stat.S_IFDIR,
            "workflows": stat.S_IFDIR,
        },
        optional=frozenset({"local"}),
        code="AGENT-GOVERNANCE-OWNER",
    )
    _validate_directory_entries(
        root,
        ".agents/providers",
        {"antigravity": stat.S_IFDIR},
        code="AGENT-GOVERNANCE-OWNER",
    )
    _validate_directory_entries(
        root,
        ".agents/providers/antigravity",
        {"bindings.json": stat.S_IFREG, "provider.md": stat.S_IFREG},
        code="AGENT-GOVERNANCE-OWNER",
    )
    _validate_directory_entries(
        root,
        ".agents/config",
        {
            "harness-routing.json": stat.S_IFREG,
            "interaction-policy.json": stat.S_IFREG,
            "interaction-policy.schema.json": stat.S_IFREG,
            "secret-scan-allowlist.json": stat.S_IFREG,
            "shared-memory-contract.json": stat.S_IFREG,
            "template-feedback.json": stat.S_IFREG,
            "template-manifest.json": stat.S_IFREG,
            "workspace-profile.yaml": stat.S_IFREG,
            "workspace-runtime-profile.json": stat.S_IFREG,
        },
        optional=frozenset(
            {
                "harness-routing.json",
                "secret-scan-allowlist.json",
                "template-feedback.json",
                "template-manifest.json",
                "workspace-profile.yaml",
            }
        ),
        code="AGENT-GOVERNANCE-OWNER",
    )
    if _node_exists(root, ".agents/config/template-manifest.json"):
        manifest = load_json(root, ".agents/config/template-manifest.json")
        if (
            not isinstance(manifest, dict)
            or not isinstance(manifest.get("schema_version"), str)
            or manifest.get("template_hub") != "Project-Template"
            or not isinstance(manifest.get("local_preserved_paths"), list)
            or not isinstance(manifest.get("tracked_common_assets"), list)
        ):
            fail("AGENT-GOVERNANCE-OWNER", "invalid template-manifest.json")
    if _node_exists(root, ".agents/local/contracts.json"):
        contracts = load_json(root, ".agents/local/contracts.json")
        if (
            not isinstance(contracts, dict)
            or contracts.get("repository") != "hy-home.k8s"
            or not isinstance(contracts.get("protected_public_contracts"), list)
            or not contracts["protected_public_contracts"]
        ):
            fail("AGENT-GOVERNANCE-OWNER", "invalid .agents/local/contracts.json")
    if _node_exists(root, ".agents/config/secret-scan-allowlist.json"):
        allowlist = load_json(root, ".agents/config/secret-scan-allowlist.json")
        if (
            not isinstance(allowlist, dict)
            or allowlist.get("schema_version") != "1.0.0"
            or allowlist.get("fail_closed_exit_code") != 2
            or not isinstance(allowlist.get("entries"), list)
        ):
            fail("AGENT-GOVERNANCE-OWNER", "invalid secret-scan-allowlist.json")
    if _node_exists(root, ".agents/config/harness-routing.json"):
        routing = load_json(root, ".agents/config/harness-routing.json")
        if (
            not isinstance(routing, dict)
            or routing.get("baseline_date") != "2027-01-01"
            or not isinstance(routing.get("tiers"), dict)
            or set(routing["tiers"])
            != {
                "tier_s_frontier_escalation",
                "tier_a_architect_evaluator",
                "tier_b_native_implementer",
                "tier_c_fast_explorer",
            }
        ):
            fail("AGENT-GOVERNANCE-OWNER", "invalid harness-routing.json")
    _validate_directory_entries(
        root,
        ".agents/workflows",
        {"work-lifecycle.md": stat.S_IFREG, "delegated-development.md": stat.S_IFREG},
        code="AGENT-GOVERNANCE-OWNER",
    )
    _validate_directory_entries(
        root,
        ".agents/evaluations",
        {
            "README.md": stat.S_IFREG,
            "harnesses": stat.S_IFDIR,
            "results.md": stat.S_IFREG,
            "templates": stat.S_IFDIR,
        },
        code="AGENT-EVALUATION-OWNER",
    )
    _validate_directory_entries(
        root,
        ".agents/evaluations/templates",
        {"README.md": stat.S_IFREG},
        code="AGENT-EVALUATION-OWNER",
    )
    harnesses = root / ".agents/evaluations/harnesses"
    names = {
        entry.name: stat.S_IFMT(entry.stat(follow_symlinks=False).st_mode)
        for entry in os.scandir(harnesses)
    }
    if names.get("README.md") != stat.S_IFREG:
        fail("AGENT-EVALUATION-OWNER", "evaluation harness router is missing")
    for name, mode in names.items():
        if name == "README.md":
            continue
        if (
            not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name)
            or mode != stat.S_IFDIR
        ):
            fail("AGENT-EVALUATION-OWNER", "evaluation cycle directory differs")
        _validate_directory_entries(
            root,
            f".agents/evaluations/harnesses/{name}",
            {
                filename: stat.S_IFREG
                for filename in ("task.md", "baseline.md", "with-skill.md", "score.md")
            },
            optional=frozenset({"baseline.md", "with-skill.md", "score.md"}),
            code="AGENT-EVALUATION-OWNER",
        )
    _validate_skill_packages(root, skills, bindings["codex"]["skill_policy"])
    for skill_id, path in skills.items():
        if path != f".agents/skills/{skill_id}/SKILL.md":
            fail("AGENT-REGISTRY-SKILL", "skill identity differs from package path")
        metadata, body = _frontmatter(_read_text(root, path, "AGENT-REGISTRY-SKILL"))
        document_metadata = metadata.get("metadata")
        if (
            set(metadata)
            != {"name", "description", "metadata", "disable-model-invocation"}
            or metadata.get("disable-model-invocation")
            is not bindings["claude"]["skill_policy"]["disable-model-invocation"]
            or metadata["name"] != skill_id
            or not isinstance(metadata["description"], str)
            or not metadata["description"].strip()
            or not isinstance(document_metadata, dict)
            or set(document_metadata)
            != {"title", "version", "type", "status", "owner", "updated"}
            or not isinstance(document_metadata.get("title"), str)
            or not document_metadata["title"].strip()
            or not is_numeric_version(document_metadata.get("version"))
            or document_metadata.get("type") != "governance/skill"
            or document_metadata.get("status")
            not in {
                "draft",
                "in-review",
                "active",
                "deprecated",
                "superseded",
                "retired",
            }
            or not isinstance(document_metadata.get("owner"), str)
            or not document_metadata["owner"].strip()
            or not isinstance(document_metadata.get("updated"), str)
            or re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", document_metadata["updated"])
            is None
            or not body.strip()
        ):
            fail("AGENT-REGISTRY-SKILL", "invalid skill identity or metadata")
    _validate_claude_skill_mirrors(root, skills)
    capability_models = {
        provider: binding["capability_models"] for provider, binding in bindings.items()
    }
    for role in registry["roles"]:
        canonical = role_projections(role["id"])["neutral"]
        capability_tier = role["capability_tier_ref"].rsplit("#", 1)[-1]
        _read_text(root, canonical, "AGENT-REGISTRY-PROJECTION")
        expected_refs = _canonical_reads(role, skills)
        for provider in NATIVE_PROVIDER_IDS:
            text = _read_text(
                root, role_projections(role["id"])[provider], "AGENT-NATIVE-METADATA"
            )
            if capability_models[provider].get(capability_tier) is None:
                fail(
                    "AGENT-NATIVE-METADATA",
                    f"{provider} declares no model for tier {capability_tier}",
                )
            bound_model = _bound_model(bindings, role, provider)
            bound_scope = _bound_scope(bindings, role, provider)
            if provider == "claude":
                metadata, body = _frontmatter(text)
                allowed = {"name", "description", "model", "effort", "tools"}
                bound_effort = _bound_reasoning(bindings, role, "claude")
                if metadata.get("effort") != bound_effort:
                    fail(
                        "AGENT-NATIVE-METADATA",
                        f"{role['id']}: effort must equal the native binding "
                        f"{bound_effort!r}",
                    )
                if metadata.get("model") != bound_model:
                    fail(
                        "AGENT-NATIVE-METADATA",
                        f"{role['id']}: model must equal the native binding "
                        f"{bound_model!r}",
                    )
                raw_tools = metadata.get("tools", "")
                observed = raw_tools.split(", ") if isinstance(raw_tools, str) else []
                if observed != list(bound_scope):
                    fail(
                        "AGENT-NATIVE-PERMISSION",
                        f"{role['id']}: tools must equal the native scope "
                        f"{list(bound_scope)!r} for {role['permission_class']}",
                    )
            else:
                try:
                    metadata = tomllib.loads(text)
                except ValueError:
                    fail("AGENT-NATIVE-METADATA", "invalid native TOML")
                allowed = {
                    "name",
                    "description",
                    "model",
                    "model_reasoning_effort",
                    "sandbox_mode",
                    "developer_instructions",
                }
                if metadata.get("sandbox_mode") != bound_scope:
                    fail(
                        "AGENT-NATIVE-PERMISSION",
                        f"{role['id']}: sandbox_mode must equal the native scope "
                        f"{bound_scope!r} for {role['permission_class']}",
                    )
                body = metadata.get("developer_instructions", "")
                if metadata.get("model") != bound_model:
                    fail(
                        "AGENT-NATIVE-METADATA",
                        f"{role['id']}: model must equal the native binding "
                        f"{bound_model!r}",
                    )
                bound_reasoning = _bound_reasoning(bindings, role)
                if metadata.get("model_reasoning_effort") != bound_reasoning:
                    fail(
                        "AGENT-NATIVE-METADATA",
                        f"{role['id']}: model_reasoning_effort must equal the "
                        f"native binding {bound_reasoning!r}",
                    )
                if (
                    not isinstance(metadata.get("model"), str)
                    or not re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,159}", metadata["model"])
                    or not isinstance(metadata.get("model_reasoning_effort"), str)
                    or metadata.get("model_reasoning_effort")
                    not in {"none", "minimal", "low", "medium", "high", "xhigh"}
                ):
                    fail(
                        "AGENT-NATIVE-METADATA", "invalid model or reasoning identifier"
                    )
                if text != "".join(
                    f"{key} = {json.dumps(value)}\n" for key, value in metadata.items()
                ):
                    fail("AGENT-NATIVE-METADATA", "noncanonical native metadata")
            if (
                set(metadata) != allowed
                or metadata.get("name") != role["id"]
                or metadata.get("description") != role["responsibility"]
            ):
                fail("AGENT-NATIVE-METADATA", "native identity or keys differ")
            _validate_canonical_reads(root, body, expected_refs)
    # After the role loop, which reads each neutral role under its own code.
    antigravity = validate_antigravity_projections(root, registry)
    _validate_provider_parity(registry, {**bindings, "antigravity": antigravity})
    for provider in NATIVE_PROVIDER_IDS:
        if provider == "claude":
            baseline = _read_text(root, ".claude/CLAUDE.md", "AGENT-NATIVE-REFERENCE")
            if baseline != CLAUDE_BASELINE:
                fail(
                    "AGENT-NATIVE-REFERENCE", "baseline differs from the reviewed text"
                )
            for ref in re.findall(r"`([^`]+)`", CLAUDE_BASELINE):
                _read_regular_file(root, ref, code="AGENT-NATIVE-REFERENCE")
            continue
        if _node_exists(root, ".codex/CODEX.md"):
            fail(
                "AGENT-NATIVE-REFERENCE",
                ".codex/CODEX.md is forbidden; Codex reads belong in AGENTS.md",
            )
    settings = load_json(root, ".claude/settings.json")
    if (
        not isinstance(settings, dict)
        or set(settings) != {"permissions", "hooks", "autoMemoryEnabled"}
        or settings["autoMemoryEnabled"] is not False
    ):
        fail("AGENT-NATIVE-METADATA", "unsupported native settings")
    # Both providers use the shared workspace memory store, so the
    # project disables native memory; the Codex config holds only that table.
    try:
        codex_config = tomllib.loads(
            _read_text(root, CODEX_CONFIG_PATH, "AGENT-NATIVE-CONFIG")
        )
    except tomllib.TOMLDecodeError:
        fail("AGENT-NATIVE-CONFIG", "project Codex config is not TOML")
    if codex_config != CODEX_CONFIG:
        fail(
            "AGENT-NATIVE-CONFIG",
            "project Codex config must equal the reviewed sandbox, environment "
            "and memory settings",
        )
    rules_text = _read_text(root, CODEX_RULES_PATH, "AGENT-NATIVE-CONFIG")
    if hashlib.sha256(rules_text.encode("utf-8")).hexdigest() != CODEX_RULES_SHA256:
        fail("AGENT-NATIVE-CONFIG", "project Codex rules differ from the reviewed file")
    # Exact equality is what bounds the allow list. A list of forbidden broad
    # grants would be weaker than this and would read as the real control, so
    # this comparison stays the only one. Ignored personal settings are outside
    # it: they are not tracked configuration and carry no shared authority.
    if settings["permissions"] != {
        "allow": list(CLAUDE_ALLOWED_PERMISSIONS),
        "ask": list(CLAUDE_ASK_PERMISSIONS),
        "deny": list(CLAUDE_REQUIRED_DENY_PERMISSIONS),
        "disableBypassPermissionsMode": "disable",
    }:
        fail("AGENT-NATIVE-PERMISSION", "permission settings widened or lost denial")
    validate_provider_hooks(root, "claude", settings.get("hooks"))
    codex_hooks = PROVIDER_HOOK_PATHS["codex"]
    if _node_exists(root, codex_hooks):
        document = load_json(root, codex_hooks)
        if not isinstance(document, dict) or not set(document) <= {
            "description",
            "hooks",
        }:
            fail("AGENT-NATIVE-HOOK", "unsupported native hook document")
        validate_provider_hooks(root, "codex", document.get("hooks"))
    validate_antigravity_hooks(root)
    for provider in registry["providers"]:
        if provider["id"] not in NATIVE_PROVIDER_IDS:
            # Antigravity shares the Codex gateway, checked as Codex's below.
            continue
        gateway = _read_text(root, provider["gateway"], "AGENT-NATIVE-REFERENCE")
        required = [
            REGISTRY_PATH.as_posix(),
            ".agents/workflows/work-lifecycle.md",
            f".{provider['id']}/provider.md",
            "RTK.md",
        ]
        if provider["id"] == "claude":
            required.append(".claude/CLAUDE.md")
        content_lines, heading_lines = _gateway_line_counts(gateway)
        if (
            content_lines > GATEWAY_MAX_CONTENT_LINES
            or heading_lines > GATEWAY_MAX_HEADING_LINES
            or any(ref not in gateway for ref in required)
            or any(
                heading in gateway
                for heading in ("Agent Catalog", "Role Separation", "Runtime Roster")
            )
        ):
            fail(
                "AGENT-NATIVE-REFERENCE",
                "root gateway must remain a thin current router",
            )
        loader_refs = _gateway_loader_refs(provider["id"])
        if provider["id"] == "codex":
            loads = re.findall(r"(?m)^Read `([^`]+)` before acting\.$", gateway)
            if re.search(r"(?m)^@", gateway):
                fail(
                    "AGENT-NATIVE-REFERENCE",
                    "Codex gateway must require explicit reads",
                )
        else:
            loads = re.findall(r"(?m)^@([^\n]+)$", gateway)
        if set(loads) != loader_refs or len(loads) != len(loader_refs):
            fail("AGENT-NATIVE-REFERENCE", "gateway loader references differ")


def _resolve_root(value: Path) -> Path:
    return _strict_root(value)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate the terminal provider-neutral agent registry."
    )
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    try:
        root = _resolve_root(args.root)
        counts = validate_registry(root)
        print(
            "[PASS] agent registry validation passed: "
            + " ".join(
                f"{key}={counts[key]}"
                for key in (
                    "providers",
                    "roles",
                    "permissionClasses",
                    "skills",
                    "handoffs",
                    "projections",
                )
            )
        )
        return 0
    except HarnessError as exc:
        print(f"ERR {exc.code} {exc.detail}", file=sys.stderr)
        return exc.exit_code
    except KeyError, TypeError, ValueError, OSError:
        print("ERR AGENT-REGISTRY-INPUT invalid input", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
