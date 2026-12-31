#!/usr/bin/env python3
"""Bind a provider request to a shown brief before its first change (D08).

`intake` runs on the Claude and Codex UserPromptSubmit hook and the Antigravity
PreInvocation hook. It keeps one receipt per provider session: a digest of the
prompt (never its text), a generation, the Codex turn, the workspace root, its
branch and a digest of the policy files.
It tells the model to show the user a brief and record it.

`record` is the model's call after it has shown the brief in its reply. It
binds the brief to the current request and refuses a superseded request, a
different workspace or a branch or policy that changed since the request.

`admit` is called by scripts/provider_write_guard.py for a call it sees as a
change. It refuses a missing, stale, unrecorded or other-workspace receipt,
shows the recorded brief to the user through the hook's systemMessage on the
first admitted change, and then lets later changes of the same request
through. Read-only work never reaches it.

A receipt is local state, not evidence that the user saw the brief; that is a
separate native observation.
"""

from __future__ import annotations

import argparse
import contextlib
import fnmatch
import hashlib
import importlib
import json
import os
import posixpath
import subprocess
import sys
import tempfile
import time
from datetime import datetime, UTC
from pathlib import Path
from typing import Any

try:  # POSIX lock; Windows uses msvcrt below. Neither changes the contract.
    import fcntl
except ImportError:  # pragma: no cover - exercised by the adapter test
    fcntl = None

PROVIDERS = ("claude", "codex", "antigravity")
STATE_ENV = "HYK8S_REQUEST_BRIEF_STATE_DIR"
STATE_NAME = "request-briefs"
GIT_TIMEOUT_SECONDS = 5
BYTE_LIMIT = 64 * 1024
LOCK_SECONDS = 10
LEDGER_LIMIT = 256 * 1024
MAX_LEGS = 16
MAX_AFFECTED = 32
MAX_BLOCKED = 32
MAX_PARENT_DEPTH = 8
MAX_RELEASES = 2
TASK_BRANCH_PREFIXES = ("claude/", "codex/", "antigravity/")
# The files whose change makes an earlier brief stale before its first change.
POLICY_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    ".agents/governance/agent-execution.md",
    ".agents/governance/approval-and-safety.md",
    ".agents/workflows/work-lifecycle.md",
    "docs/00.workspace/04.quality/0001-quality.md",
    ".claude/settings.json",
    ".codex/hooks.json",
    ".codex/config.toml",
    ".agents/hooks.json",
    "scripts/request_brief.py",
    ".agents/config/interaction-policy.json",
)
BRIEF_LISTS = ("scope", "keep", "change", "questions", "checks")
REQUIRED_LISTS = ("scope", "change", "checks")


class Refusal(Exception):
    """A change the current request has not been briefed for."""

    def __init__(self, code: str, detail: str):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _git(root: str, *arguments: str) -> str:
    result = subprocess.run(
        ["git", "-C", root, *arguments],
        capture_output=True,
        text=True,
        timeout=GIT_TIMEOUT_SECONDS,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def branch(root: str) -> str:
    name = _git(root, "symbolic-ref", "--short", "-q", "HEAD")
    return name or "detached:" + _git(root, "rev-parse", "HEAD")


def workspace(root: str) -> str:
    """The repository a root belongs to; its linked worktrees share it."""
    return _git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")


def policy_digest(root: str) -> str:
    digest = hashlib.sha256()
    for relative in POLICY_FILES:
        path = Path(root, relative)
        try:
            content = hashlib.sha256(path.read_bytes()).hexdigest()
        except FileNotFoundError:
            content = "absent"
        digest.update(f"{relative}\0{content}\n".encode())
    return digest.hexdigest()


def state_dir(root: str) -> Path:
    override = os.environ.get(STATE_ENV)
    if override:
        directory = Path(override)
    else:
        common = workspace(root)
        if not common:
            raise Refusal("BRIEF-STATE", "the workspace has no Git common directory")
        directory = Path(common) / STATE_NAME
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    status = os.lstat(directory)
    owner = os.geteuid() if hasattr(os, "geteuid") else status.st_uid
    if status.st_uid != owner or status.st_mode & 0o077:
        raise Refusal("BRIEF-STATE", "the receipt directory is not private")
    return directory


@contextlib.contextmanager
def _locked(directory: Path):
    # Parallel hook calls carry no order, so every read-modify-write holds it.
    with open(directory / ".lock", "a+b") as lock:
        if fcntl is not None:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield
            return
        # Only where fcntl is missing; the module does not exist elsewhere.
        msvcrt: Any = importlib.import_module("msvcrt")

        deadline = time.monotonic() + LOCK_SECONDS
        while True:
            lock.seek(0)
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise Refusal("BRIEF-STORE", "the receipt lock is busy") from None
                time.sleep(0.05)
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def _path(directory: Path, provider: str, session: str) -> Path:
    key = hashlib.sha256(
        f"{provider}\0{session}".encode("utf-8", "surrogatepass")
    ).hexdigest()[:32]
    return directory / f"{key}.json"


def _load(path: Path) -> dict | None:
    try:
        if path.stat().st_size > BYTE_LIMIT:
            return None
        value = json.loads(path.read_text(encoding="utf-8"))
    except OSError, ValueError:
        return None
    return value if isinstance(value, dict) else None


def _load_strict(path: Path, limit: int = BYTE_LIMIT) -> dict | None:
    """None only when absent; an unreadable existing file is a refusal."""
    if not path.exists():
        return None
    value = None
    try:
        if path.stat().st_size <= limit:
            value = json.loads(path.read_text(encoding="utf-8"))
    except OSError, ValueError:
        value = None
    if not isinstance(value, dict):
        raise Refusal("BRIEF-STORE", f"{path.name} is unreadable; it is never reset")
    return value


def _save(path: Path, receipt: dict) -> None:
    handle, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(handle, "w", encoding="utf-8") as stream:
        json.dump(receipt, stream, sort_keys=True)
    os.replace(temporary, path)


def _session(payload: dict) -> str:
    session = payload.get("session_id")
    if not isinstance(session, str) or not session.strip():
        raise Refusal("BRIEF-MISSING", "the hook payload names no session")
    return session


def intake(payload: dict, provider: str, root: str) -> dict:
    """Start a new request generation for this session; return the receipt."""
    session = _session(payload)
    prompt = payload.get("prompt")
    if not isinstance(prompt, str):
        raise Refusal("BRIEF-INTAKE", "the hook payload carries no prompt")
    directory = state_dir(root)
    path = _path(directory, provider, session)
    with _locked(directory):
        previous = _load_strict(path) or {}
        generation = int(previous.get("generation", 0)) + 1
        request_digest = hashlib.sha256(prompt.encode()).hexdigest()
        receipt = {
            "request_id": hashlib.sha256(
                f"{provider}\0{session}\0{generation}\0{request_digest}".encode()
            ).hexdigest()[:16],
            "request_digest": request_digest,
            # One session is one task: later prompts resume it and never
            # reset its question budget.
            "task_id": previous.get("task_id") or previous.get("request_id"),
            "provider": provider,
            "session": session,
            "turn": payload.get("turn_id"),
            "generation": generation,
            "root": root,
            "workspace": workspace(root),
            "branch": branch(root),
            "policy_digest": policy_digest(root),
            "received_at": _now(),
            "state": "received",
        }
        receipt["task_id"] = receipt["task_id"] or receipt["request_id"]
        _save(path, receipt)
    return receipt


def intake_context(receipt: dict) -> str:
    return (
        f"Request {receipt['request_id']} (generation {receipt['generation']}) "
        "is bound to this workspace. Read-only discovery needs nothing more. "
        "Before the first change, show the user a short brief in your reply "
        "(goal, scope, what you keep, what you change, open questions, checks), "
        "then record that same brief as JSON with keys goal, scope, keep, "
        "change, questions and checks: `python3 -I scripts/request_brief.py record "
        f"--request {receipt['request_id']}` with the JSON on stdin. The write "
        "guard refuses a change until then. Ask only about real conflicts."
    )


def _validate_brief(brief: object) -> dict:
    if not isinstance(brief, dict) or set(brief) != {"goal", *BRIEF_LISTS}:
        raise Refusal("BRIEF-SHAPE", "brief keys are goal, " + ", ".join(BRIEF_LISTS))
    if not isinstance(brief["goal"], str) or not brief["goal"].strip():
        raise Refusal("BRIEF-SHAPE", "the brief states no goal")
    for key in BRIEF_LISTS:
        items = brief[key]
        if not isinstance(items, list) or any(
            not isinstance(item, str) or not item.strip() for item in items
        ):
            raise Refusal("BRIEF-SHAPE", f"{key} is not a list of statements")
        if key in REQUIRED_LISTS and not items:
            raise Refusal("BRIEF-SHAPE", f"the brief states no {key}")
    return brief


def _same_workspace(receipt: dict, root: str) -> None:
    if receipt.get("workspace") != workspace(root):
        raise Refusal("BRIEF-WORKSPACE", "the request belongs to another workspace")


def _unchanged(receipt: dict) -> None:
    """Before the first change, the request's branch and policy still hold."""
    origin = receipt["root"]
    if receipt.get("branch") != branch(origin) or receipt.get(
        "policy_digest"
    ) != policy_digest(origin):
        raise Refusal(
            "BRIEF-STALE",
            "the branch or policy changed since the request; a new request is needed",
        )


def record(request_id: str, brief: object, root: str, nonce: str = "") -> dict:
    """Bind a brief the model has shown to the current request of its session."""
    brief = _validate_brief(brief)
    directory = state_dir(root)
    with _locked(directory):
        for path in sorted(directory.glob("*.json")):
            receipt = _load(path)
            if receipt and receipt.get("request_id") == request_id:
                break
        else:
            raise Refusal("BRIEF-STALE", "the request is unknown or superseded")
        _same_workspace(receipt, root)
        _unchanged(receipt)
        if receipt["state"] == "admitted":
            raise Refusal("BRIEF-STALE", "the request already made its first change")
        if receipt.get("handoff_nonce"):
            if Path(root).resolve() != Path(receipt["root"]):
                raise Refusal("BRIEF-WORKSPACE", "record the brief at the handoff root")
            if nonce != receipt["handoff_nonce"]:
                raise Refusal("BRIEF-HANDOFF", "the handoff nonce does not match")
        prior = receipt.get("prior_brief")
        if prior is not None and any(
            not set(brief[key]) <= set(prior[key])
            for key in ("scope", "change", "keep")
        ):
            raise Refusal(
                "BRIEF-SCOPE-WIDENED",
                "a handoff never widens scope, change or keep; that needs a new request",
            )
        encoded = json.dumps(brief, sort_keys=True, ensure_ascii=False)
        receipt.update(
            brief=brief,
            brief_digest=hashlib.sha256(encoded.encode()).hexdigest(),
            recorded_at=_now(),
            state="recorded",
            handoff_nonce=None,
        )
        _save(path, receipt)
    return receipt


def _current(directory: Path, request_id: str) -> tuple[Path, dict]:
    """The session receipt whose current request is `request_id`."""
    for path in sorted(directory.glob("*.json")):
        receipt = _load(path)
        if receipt and receipt.get("request_id") == request_id:
            return path, receipt
    raise Refusal("BRIEF-STALE", "the request is unknown or superseded")


def _git_checked(root: str, *arguments: str) -> tuple[int, str]:
    result = subprocess.run(
        ["git", "-C", root, *arguments],
        capture_output=True,
        text=True,
        timeout=GIT_TIMEOUT_SECONDS,
    )
    return result.returncode, result.stdout.strip()


def _owned_destination(root: str) -> str:
    """A task branch (claude/ or codex/) at a worktree root, never the trunk."""
    if _git(root, "rev-parse", "--show-toplevel") != root:
        raise Refusal("BRIEF-HANDOFF", "the destination is not a worktree root")
    name = _git(root, "symbolic-ref", "--short", "-q", "HEAD")
    if not name.startswith(TASK_BRANCH_PREFIXES):
        raise Refusal(
            "BRIEF-HANDOFF",
            f"{name or 'a detached HEAD'} is not a task branch "
            f"({', '.join(TASK_BRANCH_PREFIXES)})",
        )
    code, upstream = _git_checked(
        root, "for-each-ref", "--format=%(upstream:short)", f"refs/heads/{name}"
    )
    trunk = _git(root, "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD")
    trunk_upstream = trunk or "origin/main"
    if code != 0 or upstream not in ("", f"origin/{name}", trunk_upstream):
        raise Refusal("BRIEF-HANDOFF", f"{name} does not track its own branch")
    code, listing = _git_checked(root, "worktree", "list", "--porcelain")
    owners = [
        block.splitlines()[0].removeprefix("worktree ")
        for block in listing.split("\n\n")
        if f"branch refs/heads/{name}" in block.splitlines()
    ]
    if code != 0 or owners != [root]:
        raise Refusal("BRIEF-HANDOFF", f"{name} is checked out elsewhere")
    return name


def handoff(request_id: str, destination: str, origin: str) -> dict:
    """Move the current, not yet admitted request from the root that holds it
    to an owned task worktree of the same workspace. The request and its
    authority stay; the destination snapshot and a one-time nonce are bound,
    and the brief is recorded again there, never wider than before."""
    destination = str(Path(destination).resolve())
    origin = str(Path(origin).resolve())
    directory = state_dir(origin)
    with _locked(directory):
        path, receipt = _current(directory, request_id)
        if receipt.get("root") != origin:
            raise Refusal("BRIEF-WORKSPACE", "hand the request off from its own root")
        if destination == origin:
            raise Refusal("BRIEF-HANDOFF", "the destination is the current root")
        if receipt.get("state") == "admitted":
            raise Refusal("BRIEF-STALE", "the request already made its first change")
        if len(receipt.get("legs", [])) >= MAX_LEGS:
            raise Refusal("BRIEF-HANDOFF", "the request has moved too often")
        _same_workspace(receipt, destination)
        _unchanged(receipt)
        name = _owned_destination(destination)
        snapshot = {
            "root": destination,
            "branch": name,
            "head": _git(destination, "rev-parse", "HEAD"),
            "policy_digest": policy_digest(destination),
        }
        origin_snapshot = {
            key: receipt.get(key) for key in ("root", "branch", "head", "policy_digest")
        }
        receipt.setdefault("legs", []).append(
            {"from": origin_snapshot, "to": snapshot, "at": _now()}
        )
        prior = receipt.get("brief") or receipt.get("prior_brief")
        for key in ("brief", "brief_digest", "recorded_at", "admitted_at"):
            receipt.pop(key, None)
        receipt.update(
            snapshot,
            handoff_nonce=os.urandom(16).hex(),
            prior_brief=prior,
            state="received",
        )
        _save(path, receipt)
    return receipt


POLICY_SCOPE = ["workspace_id", "generation", "task_id"]


def _interaction_policy(root: str) -> int:
    """The per-task question ceiling of policy 2.0.0; anything else is an error."""
    path = Path(root, ".agents/config/interaction-policy.json")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        rule = value["clarification"]
        ceiling = rule["max_questions_per_task"]
        valid = (
            value["schema_version"] == "2.0.0"
            and rule["budget_scope"] == "task"
            and rule["on_exhausted"] == "block_affected_mutations"
            and rule["include_delegated_questions"] is True
            and rule["do_not_repeat_answered"] is True
            and rule["count_question_items_not_tool_calls"] is True
            and rule["atomic_reservation_required"] is True
            and rule["plain_text_bypass"] is False
            and rule["ledger_scope"] == POLICY_SCOPE
            and type(ceiling) is int
            and ceiling >= 0
        )
    except OSError, ValueError, KeyError, TypeError:
        valid = False
    if not valid:
        raise Refusal("BRIEF-POLICY", f"{path.name} is missing or malformed")
    return ceiling


def _ledger_path(directory: Path, task: str) -> Path:
    key = hashlib.sha256(task.encode("utf-8", "surrogatepass")).hexdigest()[:32]
    folder = directory / "tasks"
    folder.mkdir(mode=0o700, exist_ok=True)
    return folder / f"{key}.json"


def _ledger(directory: Path, task: str) -> dict:
    return _load_strict(_ledger_path(directory, task), LEDGER_LIMIT) or {
        "task_id": task
    }


def _budget_owner(
    directory: Path, task: str, parent: str | None, persist: bool = True
) -> dict:
    """The ledger whose budget a task spends; parent links are write-once."""
    own = _ledger(directory, task)
    linked = False
    if parent and parent != task and own.get("parent") != parent:
        # A task that already spent questions or holds blocks keeps its ledger.
        if own.get("parent") or own.get("questions") or own.get("blocked"):
            raise Refusal(
                "BRIEF-QUESTION-PARENT",
                f"{task} already has a parent or spent questions",
            )
        own["parent"] = parent
        linked = True
    chain = [task]
    current = own
    while current.get("parent"):
        if current["parent"] in chain or len(chain) > MAX_PARENT_DEPTH:
            raise Refusal("BRIEF-QUESTION-PARENT", "the parent links form a cycle")
        chain.append(current["parent"])
        current = _ledger(directory, current["parent"])
    if linked and persist:
        _save(_ledger_path(directory, task), own)
    current["_link"] = (task, own) if linked else None
    current.setdefault("questions", {})
    current.setdefault("blocked", [])
    return current


def _task_of(directory: Path, request_id: str, root: str) -> tuple[str, dict]:
    """A request's task, asked from the request's own root only."""
    _, receipt = _current(directory, request_id)
    _same_workspace(receipt, root)
    if Path(root).resolve() != Path(receipt["root"]):
        raise Refusal("BRIEF-WORKSPACE", "ask questions from the request's root only")
    return receipt.get("task_id") or receipt["request_id"], receipt


def _items(keys: list[str]) -> list[str]:
    if (
        not keys
        or len(set(keys)) != len(keys)
        or any(not 0 < len(key) <= 256 for key in keys)
    ):
        raise Refusal("BRIEF-QUESTION-SHAPE", "name each question item once")
    return keys


def question_reserve(
    root: str,
    request_id: str,
    keys: list[str],
    affected: list[str],
    parent: str | None = None,
) -> dict:
    """Reserve every item of one question emission, all or none.

    Each item counts on its own, whether or not one tool call carries it. A
    reserved item counts until it is issued, answered or released as never
    asked; a reservation whose emission was lost stays counted (unknown).
    """
    keys = _items(keys)
    if len(affected) > MAX_AFFECTED or any(len(item) > 256 for item in affected):
        raise Refusal("BRIEF-QUESTION-SHAPE", "the affected list is too long")
    affected = _affected_paths(root, affected)
    directory = state_dir(root)
    with _locked(directory):
        task, receipt = _task_of(directory, request_id, root)
        current = _interaction_policy(root)
        if policy_digest(root) != receipt.get("policy_digest"):
            raise Refusal(
                "BRIEF-POLICY",
                "the policy changed after the request; questions need a new request",
            )
        ledger = _budget_owner(directory, task, parent, persist=False)
        link = ledger.pop("_link", None)
        here = workspace(root)
        if ledger.setdefault("workspace_id", here) != here:
            raise Refusal("BRIEF-WORKSPACE", "the ledger belongs to another workspace")
        ceiling = min(current, ledger.setdefault("ceiling", current))
        ledger["ceiling"] = ceiling
        entries = [f"{task}\0{key}" for key in keys]
        known = [ledger["questions"].get(entry) for entry in entries]
        answered = [
            k for k, item in zip(keys, known) if item and item["state"] == "answered"
        ]
        if answered:
            raise Refusal(
                "BRIEF-QUESTION-ANSWERED", f"{', '.join(answered)} already answered"
            )
        fresh = [entry for entry, item in zip(entries, known) if item is None]
        if len(ledger["questions"]) + len(fresh) > ceiling:
            # A refused question without named paths blocks the whole
            # workspace, and the child's link is kept so its gate finds it.
            if link:
                _save(_ledger_path(directory, link[0]), link[1])
            entry = [keys, affected or ["."], task]
            if entry not in ledger["blocked"]:
                if len(ledger["blocked"]) >= MAX_BLOCKED - 1:
                    # A full list never drops a block: the last slot covers
                    # the whole workspace until this question is asked.
                    del ledger["blocked"][MAX_BLOCKED - 1 :]
                    entry = [keys, ["."], task]
                ledger["blocked"].append(entry)
                _save(_ledger_path(directory, ledger["task_id"]), ledger)
            raise Refusal(
                "BRIEF-QUESTIONS-EXHAUSTED",
                f"the task has {ceiling - len(ledger['questions'])} of {ceiling} "
                f"questions left and this emission needs {len(fresh)}; the "
                "changes that depend on it stay blocked",
            )
        if link:
            _save(_ledger_path(directory, link[0]), link[1])
        for entry, key in zip(entries, keys):
            ledger["questions"].setdefault(
                entry,
                {
                    "task": task,
                    "key": key,
                    "state": "reserved",
                    "affected": affected,
                    "reserved_at": _now(),
                },
            )
        _save(_ledger_path(directory, ledger["task_id"]), ledger)
    return {"task": ledger["task_id"], "counted": len(ledger["questions"])}


def _transition(
    root: str, request_id: str, keys: list[str], allowed: set[str], change: dict | None
) -> dict:
    keys = _items(keys)
    directory = state_dir(root)
    with _locked(directory):
        task, _ = _task_of(directory, request_id, root)
        ledger = _budget_owner(directory, task, None)
        ledger.pop("_link", None)
        if change is None:
            used = ledger.get("released", 0) + len(keys)
            if used > MAX_RELEASES:
                raise Refusal(
                    "BRIEF-QUESTION-STATE",
                    f"a task may release at most {MAX_RELEASES} unshown items",
                )
        entries = [f"{task}\0{key}" for key in keys]
        for entry, key in zip(entries, keys):
            item = ledger["questions"].get(entry)
            if item is None or item["state"] not in allowed:
                raise Refusal(
                    "BRIEF-QUESTION-STATE",
                    f"{key} is {item['state'] if item else 'unknown to the ledger'}",
                )
        if change is None:
            ledger["released"] = used
        for entry in entries:
            if change is None:
                del ledger["questions"][entry]
            else:
                ledger["questions"][entry].update(change, updated_at=_now())
        _save(_ledger_path(directory, ledger["task_id"]), ledger)
    return ledger


def question_emit(root: str, request_id: str, keys: list[str]) -> dict:
    """The items were shown to the user; a retry changes nothing."""
    return _transition(
        root, request_id, keys, {"reserved", "issued"}, {"state": "issued"}
    )


def question_answer(root: str, request_id: str, key: str, source: str) -> dict:
    if not 0 < len(source) <= 64:
        raise Refusal("BRIEF-QUESTION-SHAPE", "the source is too long")
    return _transition(
        root,
        request_id,
        [key],
        {"reserved", "issued"},
        {"state": "answered", "answer_source": source},
    )


def question_release(root: str, request_id: str, keys: list[str]) -> dict:
    """Return only reservations confirmed never shown to the user."""
    return _transition(root, request_id, keys, {"reserved"}, None)


def question_status(root: str, request_id: str) -> dict:
    directory = state_dir(root)
    with _locked(directory):
        ledger = _budget_owner(
            directory, _task_of(directory, request_id, root)[0], None
        )
        ledger.pop("_link", None)
        return ledger


def display(receipt: dict) -> str:
    brief = receipt["brief"]
    lines = [
        f"Brief for request {receipt['request_id']} "
        f"(generation {receipt['generation']}, {receipt['provider']}): "
        f"{brief['goal']}"
    ]
    for key in BRIEF_LISTS:
        if brief[key]:
            lines.append(f"{key.capitalize()}: " + "; ".join(brief[key]))
    return "\n".join(lines)


def _workspace_path(item: str) -> str | None:
    """A root-relative POSIX path; `.` is the whole workspace, `..` is outside."""
    name = posixpath.normpath(item.strip().replace("\\", "/")).strip("/")
    if name in ("", "."):
        return "."
    return None if name == ".." or name.startswith("../") else name


def _affected_paths(root: str, affected: list[str]) -> list[str]:
    """Affected paths as root-relative POSIX names, decided at reservation."""
    base = Path(root).resolve()
    names = []
    for item in affected:
        if not isinstance(item, str) or not item.strip():
            raise Refusal("BRIEF-QUESTION-SHAPE", "an affected path is empty")
        text = item.strip()
        if text.strip("/") == "":
            text = "."  # `/` names the whole workspace, never the file system root
        elif Path(text).is_absolute():
            try:
                text = Path(text).resolve().relative_to(base).as_posix()
            except ValueError:
                raise Refusal(
                    "BRIEF-QUESTION-SHAPE", f"{item} is outside the workspace"
                ) from None
        name = _workspace_path(text)
        if name is None:
            raise Refusal("BRIEF-QUESTION-SHAPE", f"{item} is outside the workspace")
        names.append(name)
    return names


def _blocked_by_question(
    directory: Path, receipt: dict, root: str, targets: list[str]
) -> None:
    """Refuse a target that waits on a question the task had no budget to ask.

    An exhausted reservation records its affected paths in the task ledger; a
    change under one of them stays refused until each of its questions is
    later reserved (asked) within the budget. `.` or `/` covers the whole
    workspace and a glob matches by pattern. An unreadable ledger is a refusal.
    """
    if not targets:
        return
    task = receipt.get("task_id") or receipt["request_id"]
    ledger = _budget_owner(directory, task, None, persist=False)
    # Only a question actually shown (issued or answered) lifts its block; a
    # reservation alone or the same key in another task does not.
    asked = {
        entry
        for entry, item in ledger["questions"].items()
        if isinstance(item, dict) and item.get("state") in ("issued", "answered")
    }
    base = Path(root).resolve()
    names = []
    for target in targets:
        # Resolve through symlinks, so an alias inside the workspace cannot
        # reach a blocked path; a target that lands outside is no workspace file.
        path = Path(target)
        try:
            path = (path if path.is_absolute() else base / path).resolve()
            path = path.relative_to(base)
        except OSError, ValueError:
            continue
        name = _workspace_path(path.as_posix())
        if name is not None:
            names.append(name)
    for keys, affected, owner in ledger["blocked"]:
        if {f"{owner}\0{key}" for key in keys} <= asked:
            continue
        for item in affected:
            if not isinstance(item, str) or not item.strip():
                continue
            prefix = _workspace_path(item)
            for name in names:
                if prefix is None:
                    continue
                if (
                    prefix == "."
                    or name == prefix
                    or name.startswith(prefix + "/")
                    or (
                        any(mark in prefix for mark in "*?[")
                        and (
                            fnmatch.fnmatchcase(name, prefix)
                            or fnmatch.fnmatchcase(name, prefix + "/*")
                        )
                    )
                ):
                    raise Refusal(
                        "BRIEF-QUESTIONS-BLOCKED",
                        f"{name} waits on {', '.join(keys)}, which the task "
                        "had no question budget left to ask",
                    )


def admit(
    payload: dict, provider: str, root: str, targets: list[str] | None = None
) -> str | None:
    """Admit a change; return the brief to show on the first admitted change."""
    session = _session(payload)
    directory = state_dir(root)
    path = _path(directory, provider, session)
    with _locked(directory):
        receipt = _load(path)
        if receipt is None:
            raise Refusal("BRIEF-MISSING", "no request was received for this session")
        _same_workspace(receipt, root)
        turn = payload.get("turn_id")
        if turn is not None and turn != receipt.get("turn"):
            raise Refusal("BRIEF-STALE", "the change belongs to another turn")
        if Path(root).resolve() != Path(receipt["root"]):
            raise Refusal(
                "BRIEF-WORKSPACE",
                "the change is outside the request's root; hand the request off first",
            )
        _blocked_by_question(directory, receipt, root, list(targets or ()))
        state = receipt.get("state")
        if state == "admitted":
            return None
        if state != "recorded":
            raise Refusal(
                "BRIEF-NOT-SHOWN",
                f"show the user a brief and record it for request "
                f"{receipt.get('request_id')} before the first change",
            )
        _unchanged(receipt)
        receipt.update(admitted_at=_now(), state="admitted")
        _save(path, receipt)
    return display(receipt)


def project_root(provider: str) -> str:
    directory = os.environ.get("CLAUDE_PROJECT_DIR", "") if provider == "claude" else ""
    if not directory:
        directory = _git(os.getcwd(), "rev-parse", "--show-toplevel") or os.getcwd()
    return str(Path(directory).resolve())


def _read_stdin() -> object:
    raw = sys.stdin.buffer.read(BYTE_LIMIT + 1)
    if len(raw) > BYTE_LIMIT:
        raise Refusal("BRIEF-SHAPE", "input is too large")
    return json.loads(raw.decode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    hook = commands.add_parser("intake")
    hook.add_argument("--provider", required=True, choices=PROVIDERS)
    recorder = commands.add_parser("record")
    recorder.add_argument("--request", required=True)
    recorder.add_argument("--root", default="")
    recorder.add_argument("--nonce", default="")
    mover = commands.add_parser("handoff")
    mover.add_argument("--request", required=True)
    mover.add_argument("--to", required=True)
    asker = commands.add_parser("question")
    asker.add_argument(
        "action", choices=("reserve", "emit", "answer", "release", "status")
    )
    asker.add_argument("--request", required=True)
    asker.add_argument("--key", action="append", default=[])
    asker.add_argument("--parent", default=None)
    asker.add_argument("--affected", action="append", default=[])
    asker.add_argument("--source", default="user")
    arguments = parser.parse_args(argv)

    if arguments.command == "intake":
        # Intake never blocks a prompt: without a receipt the guard refuses
        # the first change instead, and read-only work goes on.
        try:
            payload = _read_stdin()
            if not isinstance(payload, dict):
                return 0
            receipt = intake(
                payload, arguments.provider, project_root(arguments.provider)
            )
        except Exception:  # noqa: BLE001 - see above
            return 0
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "UserPromptSubmit",
                        "additionalContext": intake_context(receipt),
                    }
                }
            )
        )
        return 0

    if arguments.command in ("handoff", "question"):
        root = project_root("claude")
        try:
            if arguments.command == "handoff":
                moved = handoff(arguments.request, arguments.to, root)
                print(
                    f"PASS BRIEF-HANDOFF: {moved['request_id']} -> {moved['branch']}; "
                    "show the brief again and record it there with "
                    f"--root {moved['root']} --nonce {moved['handoff_nonce']}"
                )
                return 0
            action, request, keys = arguments.action, arguments.request, arguments.key
            if action == "reserve":
                result = question_reserve(
                    root, request, keys, arguments.affected, parent=arguments.parent
                )
            elif action == "emit":
                result = question_emit(root, request, keys)
            elif action == "answer":
                if len(keys) != 1:
                    raise Refusal("BRIEF-QUESTION-SHAPE", "answer one item at a time")
                result = question_answer(root, request, keys[0], arguments.source)
            elif action == "release":
                result = question_release(root, request, keys)
            else:
                result = question_status(root, request)
        except Refusal as refusal:
            print(f"[FAIL] {refusal}", file=sys.stderr)
            return 1
        print(json.dumps(result, sort_keys=True))
        return 0

    root = str(Path(arguments.root or project_root("codex")).resolve())
    try:
        receipt = record(arguments.request, _read_stdin(), root, arguments.nonce)
    except Refusal as refusal:
        print(f"[FAIL] {refusal}", file=sys.stderr)
        return 1
    except ValueError:
        print("[FAIL] BRIEF-SHAPE: the brief is not valid JSON", file=sys.stderr)
        return 1
    except OSError as error:
        # A Codex workspace-write sandbox leaves the store under .git
        # read-only; name the storage failure instead of blaming the JSON.
        reason = error.strerror or type(error).__name__
        print(
            f"[FAIL] BRIEF-STORE: the receipt store cannot be written ({reason})",
            file=sys.stderr,
        )
        return 1
    print(f"PASS BRIEF-RECORDED: {receipt['request_id']}; shown on the first change")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
