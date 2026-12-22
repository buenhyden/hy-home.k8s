#!/usr/bin/env python3
"""Shared workspace memory store for Claude and Codex sessions.

One SQLite file at the representative worktree root keeps every memory
revision and conflict. Memory is decision context, never Task status,
evidence, approval or acceptance. Only an approved itemized erase removes a
memory body.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import stat
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from typing import Any, Iterator, Sequence

SCHEMA_VERSION = 3
STORE_DIR = ".workspace-memory"
STORE_NAME = "memory.sqlite3"
BACKUP_NAME = "memory.backup.sqlite3"
PRE_RESTORE_NAME = "memory.pre-restore.sqlite3"
# D04A: each store file names its purpose; a file is written only after its
# purpose, schema and workspace are read back read-only.
STORE_PURPOSE = "workspace-memory"
# D16 layout: identity.json names the workspace, its current generation and
# state; every store's meta carries the same workspace and generation.
IDENTITY_NAME = "identity.json"
IDENTITY_LIMIT = 4096
IDENTITY_KEYS = frozenset(
    {"workspace_id", "generation", "contract_version", "state", "started_at"}
)
CONTRACT_VERSION = "2.0.0"
RUNTIME_DIR = "runtime"
MIB = 1024 * 1024
# Initial accepted limits; logical bytes count every revision
# and conflict. The 4 GiB store area is observed only (no filesystem quota).
TIER_LIMITS = {"short-term": 64 * MIB, "long-term": 128 * MIB, "domain": 256 * MIB}
DOMAIN_LIMIT = 64 * MIB
REVISION_LIMIT = 256 * 1024
DATABASE_LIMIT = 1024 * MIB
AREA_OBSERVED_LIMIT = 4096 * MIB
RUNTIME_FILE_LIMIT = 8
BUSY_TIMEOUT_MS = 5000
GIT_TIMEOUT_SECONDS = 10

REQUIRED_BODY = {
    "short-term": ("context", "narrative"),
    "long-term": ("claim", "reason", "applicability"),
    "domain": ("symptom", "cause", "resolution"),
}
# Task execution state has one owner; memory must not copy it.
FORBIDDEN_BODY = frozenset({"status", "result", "acceptance", "approval", "evidence"})
ELIGIBILITY = ("candidate", "current", "needs-review", "superseded", "withdrawn")
# D09 common state for each local eligibility; open conflicts override it.
COMMON_STATE = {
    "candidate": "candidate",
    "current": "active",
    "needs-review": "candidate",
    "superseded": "retracted",
    "withdrawn": "retracted",
}
# Age, session end and compaction never delete a memory (CTX-R012).
RETENTION = "until-approved-erase"
SENSITIVITY = ("public", "internal")
IDENTIFIER = re.compile(r"[a-z][a-z0-9-]{0,63}")
SOURCE_KIND = "repository_file"

# Storage revision 3: these tables are the shared logical core 2.0.0 for the
# memory store; `idempotency`, `review` and `erasure` are K8s extension tables.
# K8s-only values live under `extensions.k8s`. `memory_usage` is a read-only view
# of the logical bytes the tier limits count: every revision and every conflict.
SCHEMA = """
create table if not exists meta (key text primary key, value text not null);
create table if not exists memory_records (
  id text primary key, tier text not null, kind text, domain_id text,
  current_revision integer not null, lifecycle text not null,
  source_refs text not null, valid_from text not null, expires_at text,
  extensions text not null default '{}');
create table if not exists memory_revisions (
  memory_id text not null references memory_records(id), revision integer not null,
  envelope text not null, payload_bytes integer not null, idempotency_key text,
  created_at text not null, extensions text not null default '{}',
  primary key (memory_id, revision));
create table if not exists memory_conflicts (
  id integer primary key, memory_id text not null references memory_records(id),
  expected_revision integer not null, actual_revision integer not null,
  candidate_envelope text not null, created_at text not null,
  extensions text not null default '{}');
create table if not exists memory_sources (
  memory_id text not null, revision integer not null, owner_path text not null,
  content_digest text not null, source_kind text not null,
  primary key (memory_id, revision, owner_path));
create view if not exists memory_usage as
  with bytes (tier, size) as (
    select m.tier, r.payload_bytes from memory_revisions r
      join memory_records m on m.id = r.memory_id
    union all
    select m.tier, length(cast(c.candidate_envelope as blob))
      from memory_conflicts c join memory_records m on m.id = c.memory_id)
  select tiers.scope, coalesce(sum(bytes.size), 0) as bytes
    from (select 'short-term' as scope union all select 'long-term'
          union all select 'domain') tiers
    left join bytes on bytes.tier = tiers.scope group by tiers.scope
  union all select 'total', coalesce(sum(size), 0) from bytes;
create table if not exists idempotency (
  key text primary key, result text not null, request_hash text not null);
create table if not exists review (
  memory_id text not null references memory_records(id), revision integer not null,
  from_eligibility text not null, to_eligibility text not null,
  owner text not null, created_at text not null);
create table if not exists erasure (
  memory_id text primary key, erased_at text not null, owner text not null,
  approval_ref text not null, revisions integer not null, conflicts integer not null);
"""


class MemoryError_(Exception):
    """A stable store diagnostic: CODE: detail."""


MEMORY_TABLES = frozenset(
    {
        "meta",
        "memory_records",
        "memory_revisions",
        "memory_conflicts",
        "memory_sources",
        "idempotency",
        "review",
        "erasure",
    }
)


def _read_identity(path: Path, tables: frozenset[str]) -> dict[str, str]:
    """A store's table names and meta, read without writing anything.

    A hot journal left by an interrupted write cannot be rolled back
    read-only. The store and its journal are then left untouched and the read
    is refused as needing explicit recovery: no reader reopens a file
    read-write before its purpose and workspace are known.
    """

    if path.parent.is_symlink() or path.is_symlink():
        raise MemoryError_("MEMORY_UNAVAILABLE: store path is linked")
    try:
        if not stat.S_ISREG(os.lstat(path).st_mode):
            raise MemoryError_("MEMORY_UNAVAILABLE: store is not a regular file")
    except FileNotFoundError as exc:
        raise MemoryError_(
            "MEMORY_UNAVAILABLE: run init at the workspace root"
        ) from exc
    try:
        with contextlib.closing(
            sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, isolation_level=None)
        ) as connection:
            connection.execute(f"pragma busy_timeout={BUSY_TIMEOUT_MS}")
            names = {
                row[0]
                for row in connection.execute(
                    "select name from sqlite_master where type = 'table'"
                    " and name not like 'sqlite_%'"
                )
            }
            if names != tables:
                raise MemoryError_("MEMORY_UNAVAILABLE: store purpose differs")
            return dict(connection.execute("select key, value from meta"))
    except sqlite3.OperationalError as exc:
        if getattr(exc, "sqlite_errorname", "") == "SQLITE_READONLY_ROLLBACK":
            raise MemoryError_(
                "MEMORY_RECOVERY_REQUIRED: an interrupted write left a hot journal;"
                f" with no writer running, run `workspace_memory.py recover"
                f" --file {path.name} --purpose <purpose>`"
            ) from exc
        raise MemoryError_(f"MEMORY_UNAVAILABLE: {exc}") from exc
    except sqlite3.DatabaseError as exc:
        raise MemoryError_("MEMORY_UNAVAILABLE: store purpose differs") from exc


def verify_store(
    path: Path,
    *,
    purpose: str,
    tables: frozenset[str],
    schema_version: int,
    workspace_id: str | None = None,
    generation: int | None = None,
) -> dict[str, str]:
    """Prove read-only that a store is exactly this purpose and workspace.

    Readers call this before any query. Nothing is migrated or written; a
    store without its purpose and workspace recorded is refused, not adopted.
    """

    meta = _read_identity(path, tables)
    if meta.get("store_purpose") != purpose:
        raise MemoryError_("MEMORY_UNAVAILABLE: store purpose differs")
    if meta.get("schema_version") != str(schema_version):
        raise MemoryError_("MEMORY_UNAVAILABLE: store schema differs")
    found = meta.get("workspace_id")
    if not found or (workspace_id is not None and found != workspace_id):
        raise MemoryError_("MEMORY_UNAVAILABLE: store workspace differs")
    if generation is not None and meta.get("generation") != str(generation):
        raise MemoryError_("STALE_GENERATION: store generation is not current")
    return meta


def recover_store(
    path: Path,
    *,
    purpose: str,
    tables: frozenset[str],
    schema_version: int,
    workspace_id: str | None,
    generation: int | None = None,
) -> dict[str, str]:
    """Roll back a hot journal of an owned store, then prove its identity.

    Only an explicit operator call reaches this, with no writer running; the
    rollback is one read-write read with no DDL or pragma write.
    """

    if path.parent.is_symlink() or path.is_symlink():
        raise MemoryError_("MEMORY_UNAVAILABLE: store path is linked")
    if not stat.S_ISREG(os.lstat(path).st_mode):
        raise MemoryError_("MEMORY_UNAVAILABLE: store is not a regular file")
    with contextlib.closing(
        sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)
    ) as recovery:
        recovery.execute(f"pragma busy_timeout={BUSY_TIMEOUT_MS}")
        recovery.execute("select count(*) from sqlite_master").fetchone()
    return verify_store(
        path,
        purpose=purpose,
        tables=tables,
        schema_version=schema_version,
        workspace_id=workspace_id,
        generation=generation,
    )


# D16 store state. The five lowercase values are the only serialized states;
# the transition owner writes them, and a state alone grants nothing.
STATES = ("uninitialized", "maintenance", "fenced", "verify_only", "active")
TRANSITIONS = frozenset(
    {
        ("uninitialized", "maintenance"),
        ("maintenance", "fenced"),
        ("fenced", "verify_only"),
        ("verify_only", "active"),
        ("active", "maintenance"),
        ("verify_only", "fenced"),
        ("fenced", "maintenance"),
    }
)
# Work each state admits; owner work also needs the transition owner.
ADMITTED = {
    "uninitialized": frozenset({"initialize"}),
    "maintenance": frozenset({"drain", "control"}),
    "fenced": frozenset({"control", "purpose-check"}),
    "verify_only": frozenset({"verify"}),
    "active": frozenset({"write"}),
}
OWNER_WORK = frozenset({"initialize", "drain", "control"})


def _generation(value: Any) -> int | None:
    """A generation is a non-negative int; a bool, float or text is none."""

    return value if type(value) is int and value >= 0 else None


VERIFY_LIFETIME = dt.timedelta(hours=24)


def admit(
    identity: dict[str, Any],
    *,
    workspace_id: str,
    generation: Any,
    work: str = "write",
    owner: bool = False,
    token: dict[str, str] | None = None,
    operation: str | None = None,
    now: dt.datetime | None = None,
) -> dict[str, str]:
    """Admit one unit of work against the store identity, or refuse it.

    A writer calls this again just before its commit. It returns the
    verification binding (run ID and token fingerprint) for `verify` work and
    an empty binding otherwise; it never returns the token itself.
    """

    state = identity.get("state")
    known = {w for v in ADMITTED.values() for w in v}
    if (
        not isinstance(state, str)
        or state not in STATES
        or not isinstance(work, str)
        or work not in known
    ):
        raise MemoryError_(f"STATE_DISALLOWED: {work!r} in state {state!r}")
    store = identity.get("workspace_id")
    if not isinstance(store, str) or not store or store != workspace_id:
        raise MemoryError_("STATE_DISALLOWED: store workspace differs")
    current = _generation(identity.get("generation"))
    if current is None or _generation(generation) != current:
        raise MemoryError_("STALE_GENERATION: admission generation is not current")
    if work not in ADMITTED[state]:
        if work == "write" and state != "uninitialized":
            raise MemoryError_(f"WRITE_FENCED: writers wait while the store is {state}")
        raise MemoryError_(f"STATE_DISALLOWED: {work} in state {state}")
    if work in OWNER_WORK and owner is not True:
        raise MemoryError_(f"STATE_DISALLOWED: {work} needs the transition owner")
    if work != "verify":
        return {}
    grant = identity.get("verification")
    secret = token.get("secret") if isinstance(token, dict) else None
    if not isinstance(grant, dict) or not isinstance(secret, str) or not secret:
        raise MemoryError_("VERIFY_TOKEN_INVALID: no verification grant")
    fingerprint = hashlib.sha256(secret.encode("utf-8")).hexdigest()
    expected = grant.get("fingerprint")
    operations = grant.get("operations")
    run_id = grant.get("run_id")
    moment = now or dt.datetime.now(dt.timezone.utc)
    try:
        expires = dt.datetime.fromisoformat(str(grant.get("expires_at")))
        # An unlimited token is refused: at most one day from now.
        fresh = moment < expires <= moment + VERIFY_LIFETIME
    except (TypeError, ValueError):
        fresh = False
    if (
        not isinstance(expected, str)
        or not hmac.compare_digest(fingerprint.encode(), expected.encode("utf-8"))
        or _generation(grant.get("generation")) != current
        or not isinstance(operations, list)
        or not all(isinstance(item, str) for item in operations)
        or not isinstance(operation, str)
        or operation not in operations
        or not isinstance(run_id, str)
        or not run_id
        or not fresh
    ):
        raise MemoryError_("VERIFY_TOKEN_INVALID: token does not grant this operation")
    return {"verification_run_id": run_id, "fingerprint": fingerprint}


def transition(identity: dict[str, Any], state: str, *, owner: bool) -> dict[str, Any]:
    """The identity in its next state; only the owner moves along a D16 edge.

    Any verification grant is dropped; the owner installs a fresh one.
    """

    edge = (identity.get("state"), state)
    if owner is not True or not isinstance(state, str) or edge not in TRANSITIONS:
        raise MemoryError_(f"STATE_DISALLOWED: {edge[0]!r} to {state!r}")
    moved = dict(identity, state=state)
    moved.pop("verification", None)
    return moved


def load_identity(store_dir: Path) -> dict[str, Any]:
    """The workspace identity, read without creating or changing anything."""

    path = store_dir / IDENTITY_NAME
    if store_dir.is_symlink():
        raise MemoryError_("MEMORY_UNAVAILABLE: identity path is linked")
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    except FileNotFoundError as exc:
        raise MemoryError_(
            "MIGRATION_REQUIRED: the workspace has no identity.json"
        ) from exc
    except OSError as exc:
        raise MemoryError_("MEMORY_UNAVAILABLE: identity path is linked") from exc
    with os.fdopen(descriptor, "rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise MemoryError_("MEMORY_UNAVAILABLE: identity is not a file")
        raw = handle.read(IDENTITY_LIMIT + 1)
    if len(raw) > IDENTITY_LIMIT:
        raise MemoryError_("MEMORY_UNAVAILABLE: identity is not a small file")
    try:
        identity = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError) as exc:
        raise MemoryError_("MEMORY_UNAVAILABLE: identity is unreadable") from exc
    _check_identity(identity)
    return identity


def _check_identity(identity: Any) -> None:
    keys = set(identity) if isinstance(identity, dict) else set()
    if (
        not IDENTITY_KEYS <= keys
        or not keys <= IDENTITY_KEYS | {"verification"}
        or not isinstance(identity.get("workspace_id"), str)
        or not identity["workspace_id"]
        or _generation(identity.get("generation")) is None
        or identity.get("state") not in STATES
        or identity.get("contract_version") != CONTRACT_VERSION
        or not _timestamp(identity.get("started_at"))
    ):
        raise MemoryError_("MEMORY_UNAVAILABLE: identity is not the D16 shape")


def _timestamp(value: Any) -> bool:
    try:
        return dt.datetime.fromisoformat(value).utcoffset() is not None
    except (TypeError, ValueError):
        return False


def write_identity(store_dir: Path, identity: dict[str, Any]) -> None:
    """Replace identity.json atomically; only the transition owner calls this."""

    _check_identity(identity)
    if store_dir.is_symlink() or (store_dir / IDENTITY_NAME).is_symlink():
        raise MemoryError_("MEMORY_UNAVAILABLE: identity path is linked")
    temporary = store_dir / f".{IDENTITY_NAME}.{uuid.uuid4().hex}"
    descriptor = os.open(
        temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(identity, handle, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, store_dir / IDENTITY_NAME)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)
        raise
    directory = os.open(store_dir, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def require_write(store_dir: Path, workspace_id: str, generation: int) -> None:
    """Admit a normal write now; writers call it after `begin immediate` and
    again just before commit, so a state change in between is seen."""

    admit(
        load_identity(store_dir),
        workspace_id=workspace_id,
        generation=generation,
        work="write",
    )


# The forecast store is retired, not rotated: a new generation starts it empty.
ROTATED_STORES = ("memory.sqlite3", "sessions.sqlite3", "analysis.sqlite3")


def rotate_generation(store_dir: Path) -> dict[str, Any]:
    """Move every owned store and then the identity to the next generation.

    Only a fenced identity rotates, so no normal writer runs. Each existing
    store must name this workspace at the current generation or already at the
    next one, so a rotation stopped after some stores committed, or before the
    identity was written, finishes when it is run again. A store with a leftover
    journal needs `recover` first. The identity is written last and stays
    fenced for verification. A write or a late event still carrying the old
    generation is refused afterwards (STALE_GENERATION).
    """

    identity = load_identity(store_dir)
    if identity.get("state") != "fenced":
        raise MemoryError_("STATE_DISALLOWED: rotate needs a fenced identity")
    # A backup kept across a rotation could no longer be refreshed by an
    # erase, so an erased body would survive in it; retire it first.
    copies = sorted(
        path.name
        for path in store_dir.iterdir()
        if path.name == BACKUP_NAME or path.name.startswith(PRE_RESTORE_NAME)
    )
    if copies:
        raise MemoryError_(
            "MEMORY_BACKUP_STALE: move " + ", ".join(copies) + " to the recovery "
            "location before rotating"
        )
    old = _generation(identity.get("generation"))
    if old is None:
        raise MemoryError_("MEMORY_UNAVAILABLE: the identity has no generation")
    connections: list[sqlite3.Connection] = []
    try:
        for name in ROTATED_STORES:
            path = store_dir / name
            if path.is_symlink():
                raise MemoryError_(f"MEMORY_UNAVAILABLE: {name} is linked")
            if not path.exists():
                continue
            if Path(f"{path}-journal").exists():
                raise MemoryError_(f"MEMORY_RECOVERY_REQUIRED: {name} has a journal")
            connection = sqlite3.connect(path, isolation_level=None)
            connections.append(connection)
            connection.execute("begin exclusive")
            meta = dict(connection.execute("select key, value from meta").fetchall())
            if meta.get("workspace_id") != identity["workspace_id"] or meta.get(
                "generation"
            ) not in (str(old), str(old + 1)):
                raise MemoryError_(
                    f"STALE_GENERATION: {name} is not this workspace at {old}"
                )
            connection.execute(
                "update meta set value = ? where key = 'generation'", (str(old + 1),)
            )
        for connection in connections:
            connection.execute("commit")
    except BaseException:
        for connection in connections:
            with contextlib.suppress(sqlite3.Error):
                connection.execute("rollback")
        raise
    finally:
        for connection in connections:
            connection.close()
    rotated = dict(identity, generation=old + 1)
    rotated.pop("verification", None)
    write_identity(store_dir, rotated)
    return rotated


def move_state(store_dir: Path, state: str) -> dict[str, Any]:
    """The transition owner moves identity.json along one D16 edge."""

    moved = transition(load_identity(store_dir), state, owner=True)
    write_identity(store_dir, moved)
    return moved


# What a verification token may do in verify_only: `probe` proves every owned
# store is this workspace at the current generation, lockable and intact.
VERIFY_OPERATIONS = ("probe",)


def grant_verification(
    store_dir: Path,
    operations: Sequence[str],
    hours: float,
    *,
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    """The transition owner installs a fresh verification grant.

    Only a verify_only identity takes one. identity.json keeps the run ID, the
    token's SHA-256 fingerprint, the generation, the operations and an expiry of
    at most one day; the token itself is returned once and never stored. A later
    state change drops the grant.
    """

    identity = load_identity(store_dir)
    if identity.get("state") != "verify_only":
        raise MemoryError_(
            "STATE_DISALLOWED: a verification grant needs a verify_only identity"
        )
    chosen = sorted(set(operations))
    if not chosen or any(item not in VERIFY_OPERATIONS for item in chosen):
        raise MemoryError_(
            "VERIFY_TOKEN_INVALID: operations must be among "
            + ", ".join(VERIFY_OPERATIONS)
        )
    lifetime = dt.timedelta(hours=hours)
    if not dt.timedelta(0) < lifetime <= VERIFY_LIFETIME:
        raise MemoryError_(
            "VERIFY_TOKEN_INVALID: the lifetime must be above zero and at most 24 hours"
        )
    moment = now or dt.datetime.now(dt.timezone.utc)
    token = secrets.token_urlsafe(32)
    grant = {
        "run_id": uuid.uuid4().hex,
        "fingerprint": hashlib.sha256(token.encode("utf-8")).hexdigest(),
        "generation": identity["generation"],
        "operations": chosen,
        "expires_at": (moment + lifetime).isoformat(),
    }
    write_identity(store_dir, dict(identity, verification=grant))
    return {
        "run_id": grant["run_id"],
        "operations": chosen,
        "expires_at": grant["expires_at"],
        "token": token,
    }


def verify_probe(
    store_dir: Path,
    token: str,
    operation: str,
    *,
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    """Run one admitted verification operation; nothing is changed.

    The token is admitted as `verify` work. Each owned store that exists is
    locked with `begin immediate`, its meta must name this workspace at the
    current generation and `pragma quick_check` must be `ok`; the transaction is
    always rolled back. A store with a leftover journal needs `recover` first.
    """

    identity = load_identity(store_dir)
    binding = admit(
        identity,
        workspace_id=identity["workspace_id"],
        generation=identity["generation"],
        work="verify",
        token={"secret": token},
        operation=operation,
        now=now,
    )
    stores: dict[str, str] = {}
    for name in ROTATED_STORES:
        path = store_dir / name
        if path.is_symlink():
            raise MemoryError_(f"MEMORY_UNAVAILABLE: {name} is linked")
        if not path.exists():
            stores[name] = "absent"
            continue
        if Path(f"{path}-journal").exists():
            raise MemoryError_(f"MEMORY_RECOVERY_REQUIRED: {name} has a journal")
        with contextlib.closing(
            sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, isolation_level=None)
        ) as connection:
            connection.execute(f"pragma busy_timeout={BUSY_TIMEOUT_MS}")
            connection.execute("begin immediate")
            try:
                meta = dict(
                    connection.execute("select key, value from meta").fetchall()
                )
                if meta.get("workspace_id") != identity["workspace_id"] or meta.get(
                    "generation"
                ) != str(identity["generation"]):
                    raise MemoryError_(
                        f"STALE_GENERATION: {name} is not this workspace at "
                        f"{identity['generation']}"
                    )
                if connection.execute("pragma quick_check").fetchall() != [("ok",)]:
                    raise MemoryError_(f"MEMORY_UNAVAILABLE: {name} fails quick_check")
            finally:
                connection.execute("rollback")
        stores[name] = "ok"
    return {
        "verification_run_id": binding["verification_run_id"],
        "operation": operation,
        "stores": stores,
    }


def _initialize_empty(
    path: Path,
    schema: str,
    purpose: str,
    schema_version: int,
    workspace_id: str,
    generation: int,
) -> None:
    if path.parent.is_symlink() or path.is_symlink():
        raise MemoryError_("MEMORY_UNAVAILABLE: store path is linked")
    try:
        status = os.lstat(path)
    except FileNotFoundError:
        return
    if not stat.S_ISREG(status.st_mode) or status.st_size:
        return
    with contextlib.closing(
        sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, isolation_level=None)
    ) as connection:
        connection.execute(f"pragma busy_timeout={BUSY_TIMEOUT_MS}")
        connection.execute("pragma journal_mode=delete")
        connection.execute("begin immediate")
        try:
            if connection.execute("select count(*) from sqlite_master").fetchone()[0]:
                connection.execute("rollback")
                return
            # Initializing is a write: admitted only while the store is active.
            require_write(path.parent, workspace_id, generation)
            for statement in schema.split(";"):
                if statement.strip():
                    connection.execute(statement)
            connection.executemany(
                "insert into meta values (?, ?)",
                [
                    ("schema_version", str(schema_version)),
                    ("store_purpose", purpose),
                    ("workspace_id", workspace_id),
                    ("generation", str(generation)),
                ],
            )
            require_write(path.parent, workspace_id, generation)
        except BaseException:
            connection.execute("rollback")
            raise
        connection.execute("commit")


def bind_store(
    path: Path,
    *,
    purpose: str,
    tables: frozenset[str],
    schema_version: int,
    generation: int,
    workspace_id: str | None = None,
    schema: str | None = None,
) -> dict[str, str]:
    """Bind an existing store file to its purpose, workspace and generation.

    The file is read read-only and nothing is written: anything that is not
    exactly this purpose's tables, schema, workspace and generation is refused
    with the file unchanged. Returns the bound meta.

    With `schema` and `workspace_id`, an empty regular file, which a creator
    killed before its first commit leaves behind and which holds nothing, is
    first given the schema and identity inside one write transaction that
    reads the table list again, so a concurrent creator waits and then binds.
    """

    if schema is not None and workspace_id is not None:
        _initialize_empty(
            path, schema, purpose, schema_version, workspace_id, generation
        )
    meta = _read_identity(path, tables)
    if meta.get("store_purpose") != purpose:
        raise MemoryError_("MEMORY_UNAVAILABLE: store purpose differs")
    known = workspace_id or meta.get("workspace_id")
    if not known or meta.get("workspace_id") != known:
        raise MemoryError_("MEMORY_UNAVAILABLE: store workspace differs")
    if meta.get("schema_version") != str(schema_version):
        raise MemoryError_("MEMORY_UNAVAILABLE: store schema differs")
    if meta.get("generation") != str(generation):
        raise MemoryError_("STALE_GENERATION: store generation is not current")
    expected = {
        "schema_version": str(schema_version),
        "store_purpose": purpose,
        "workspace_id": known,
        "generation": str(generation),
    }
    if meta != expected:
        raise MemoryError_("MEMORY_UNAVAILABLE: store identity differs")
    return meta


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def _kind(body: dict[str, Any]) -> str | None:
    """The body's own kind when it carries one; never invented."""

    kind = body.get("kind")
    return kind if isinstance(kind, str) and kind.strip() else None


def _canonical(value: Any) -> str:
    # Typed: true, 1 and 1.0 and null and a missing key stay distinct; a
    # non-finite number has no canonical form and is refused (D09).
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
    except ValueError as exc:
        raise MemoryError_("MEMORY_SCHEMA: a number is not finite") from exc


def _squash(text: str) -> str:
    return re.sub(r"\s+", "", text.casefold())


def representative_root(cwd: Path) -> Path:
    """The main worktree owning the Git common directory, never a linked one."""

    try:
        common = subprocess.run(
            [
                "git",
                "-C",
                str(cwd),
                "rev-parse",
                "--path-format=absolute",
                "--git-common-dir",
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=GIT_TIMEOUT_SECONDS,
        ).stdout.strip()
    except subprocess.TimeoutExpired as exc:
        raise MemoryError_("MEMORY_UNAVAILABLE: Git did not answer in time") from exc
    except (OSError, subprocess.CalledProcessError) as exc:
        raise MemoryError_("MEMORY_UNAVAILABLE: not inside a Git worktree") from exc
    common_path = Path(common)
    if common_path.name != ".git":
        raise MemoryError_("MEMORY_UNAVAILABLE: no representative worktree root")
    return common_path.parent


def caller_root(cwd: Path) -> Path:
    try:
        return Path(
            subprocess.run(
                ["git", "-C", str(cwd), "rev-parse", "--show-toplevel"],
                check=True,
                capture_output=True,
                text=True,
                timeout=GIT_TIMEOUT_SECONDS,
            ).stdout.strip()
        )
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise MemoryError_(
            "MEMORY_UNAVAILABLE: caller worktree is unavailable"
        ) from exc


class Store:
    def __init__(self, path: Path, root: Path, source_root: Path):
        self.path = path
        self.root = root
        self.source_root = source_root
        identity = load_identity(path.parent)
        self.generation = identity["generation"]
        self.workspace_id = bind_store(
            path,
            purpose=STORE_PURPOSE,
            tables=MEMORY_TABLES,
            schema_version=SCHEMA_VERSION,
            generation=self.generation,
            workspace_id=identity["workspace_id"],
        )["workspace_id"]

    @classmethod
    def init(cls, cwd: Path) -> "Store":
        root = representative_root(cwd)
        source_root = caller_root(cwd)
        path = root / STORE_DIR / STORE_NAME
        if path.parent.is_symlink() or path.is_symlink():
            raise MemoryError_("MEMORY_UNAVAILABLE: store path is linked")
        if path.exists() or (path.parent / IDENTITY_NAME).exists():
            raise MemoryError_("MEMORY_EXISTS: the workspace store already exists")
        path.parent.mkdir(mode=0o700, exist_ok=True)
        workspace_id = str(uuid.uuid4())
        connection = sqlite3.connect(path)
        try:
            page_size = connection.execute("pragma page_size").fetchone()[0]
            connection.execute("pragma journal_mode=delete")
            connection.execute(f"pragma max_page_count={DATABASE_LIMIT // page_size}")
            connection.executescript(SCHEMA)
            connection.executemany(
                "insert into meta values (?, ?)",
                [
                    ("schema_version", str(SCHEMA_VERSION)),
                    ("store_purpose", STORE_PURPOSE),
                    ("workspace_id", workspace_id),
                    ("generation", "1"),
                ],
            )
            connection.commit()
        finally:
            connection.close()
        # Explicit initialization by the operator: the first generation starts
        # active (D16 owner initialization of an empty workspace).
        write_identity(
            path.parent,
            {
                "workspace_id": workspace_id,
                "generation": 1,
                "contract_version": CONTRACT_VERSION,
                "state": "active",
                "started_at": _now(),
            },
        )
        return cls(path, root, source_root)

    @classmethod
    def open(cls, cwd: Path) -> "Store":
        root = representative_root(cwd)
        path = root / STORE_DIR / STORE_NAME
        if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
            raise MemoryError_("MEMORY_UNAVAILABLE: run init at the workspace root")
        return cls(path, root, caller_root(cwd))

    @contextlib.contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        if self.path.parent.is_symlink() or self.path.is_symlink():
            raise MemoryError_("MEMORY_UNAVAILABLE: store path is linked")
        connection = sqlite3.connect(
            self.path.as_uri() + "?mode=rw", uri=True, isolation_level=None
        )
        try:
            connection.execute(f"pragma busy_timeout={BUSY_TIMEOUT_MS}")
            # The linked SQLite may predate the WAL-reset fix; refuse WAL.
            try:
                mode = connection.execute("pragma journal_mode=delete").fetchone()[0]
            except sqlite3.OperationalError as exc:
                raise MemoryError_(
                    "MEMORY_UNAVAILABLE: rollback journal is unavailable"
                ) from exc
            if mode != "delete":
                raise MemoryError_(
                    "MEMORY_UNAVAILABLE: rollback journal is unavailable"
                )
            connection.execute("pragma foreign_keys=on")
            page_size = connection.execute("pragma page_size").fetchone()[0]
            limit = DATABASE_LIMIT // page_size
            if (
                connection.execute(f"pragma max_page_count={limit}").fetchone()[0]
                != limit
            ):
                raise MemoryError_("MEMORY_CAPACITY_EXCEEDED: database page limit")
            yield connection
        finally:
            connection.close()

    @contextlib.contextmanager
    def _write(self) -> Iterator[sqlite3.Connection]:
        with self._connect() as connection:
            connection.execute("begin immediate")
            try:
                require_write(self.path.parent, self.workspace_id, self.generation)
                yield connection
                require_write(self.path.parent, self.workspace_id, self.generation)
            except BaseException:
                connection.execute("rollback")
                raise
            connection.execute("commit")

    def _source_digest(self, raw: str) -> str:
        if not isinstance(raw, str):
            raise MemoryError_("MEMORY_SCHEMA: source ref is not a path")
        relative = Path(raw)
        if not relative.parts or relative.is_absolute() or ".." in relative.parts:
            raise MemoryError_("MEMORY_SCHEMA: source refs are repository-relative")
        try:
            directory = os.open(
                self.source_root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            )
            try:
                for part in relative.parts[:-1]:
                    child = os.open(
                        part,
                        os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                        dir_fd=directory,
                    )
                    os.close(directory)
                    directory = child
                file_fd = os.open(
                    relative.parts[-1],
                    os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                    dir_fd=directory,
                )
                with os.fdopen(file_fd, "rb") as source:
                    if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                        raise MemoryError_(
                            "MEMORY_SCHEMA: source is not a regular file"
                        )
                    digest = hashlib.sha256()
                    for chunk in iter(lambda: source.read(1024 * 1024), b""):
                        digest.update(chunk)
                    return digest.hexdigest()
            finally:
                os.close(directory)
        except (OSError, ValueError) as exc:
            raise MemoryError_(
                "MEMORY_SCHEMA: source is unavailable or linked"
            ) from exc

    def _source_ref(self, raw: str) -> dict[str, str]:
        digest = self._source_digest(raw)
        return {
            "path": Path(raw).as_posix(),
            "sha256": digest,
        }

    @staticmethod
    def _validate(
        tier: str, body: Any, sensitivity: str, domain_id: str | None
    ) -> None:
        if tier not in REQUIRED_BODY:
            raise MemoryError_("MEMORY_SCHEMA: unknown tier")
        if not isinstance(body, dict) or any(
            not isinstance(body.get(key), str) or not body[key].strip()
            for key in REQUIRED_BODY[tier]
        ):
            raise MemoryError_(
                f"MEMORY_SCHEMA: {tier} body needs {REQUIRED_BODY[tier]}"
            )
        if FORBIDDEN_BODY & set(body):
            raise MemoryError_("MEMORY_SCHEMA: Task state belongs to the Task")
        if sensitivity not in SENSITIVITY:
            raise MemoryError_("MEMORY_SCHEMA: secret material is never stored")
        if (tier == "domain") != (domain_id is not None) or (
            domain_id is not None and not IDENTIFIER.fullmatch(domain_id)
        ):
            raise MemoryError_("MEMORY_SCHEMA: domain tier needs one domain_id")

    @staticmethod
    def _usage(
        connection: sqlite3.Connection, tier: str, domain: str | None
    ) -> tuple[int, int]:
        query = """select coalesce(sum(p), 0) from (
            select r.payload_bytes p, m.tier t, m.domain_id d from memory_revisions r
              join memory_records m on m.id = r.memory_id
            union all
            select length(cast(c.candidate_envelope as blob)), m.tier, m.domain_id
              from memory_conflicts c join memory_records m on m.id = c.memory_id)
            where t = ? {}"""
        tier_bytes = connection.execute(query.format(""), (tier,)).fetchone()[0]
        domain_bytes = (
            connection.execute(query.format("and d = ?"), (tier, domain)).fetchone()[0]
            if domain is not None
            else 0
        )
        return tier_bytes, domain_bytes

    def _fits(
        self, connection: sqlite3.Connection, tier: str, domain: str | None, size: int
    ) -> bool:
        tier_bytes, domain_bytes = self._usage(connection, tier, domain)
        return tier_bytes + size <= TIER_LIMITS[tier] and (
            domain is None or domain_bytes + size <= DOMAIN_LIMIT
        )

    def write(
        self,
        *,
        tier: str,
        body: dict[str, Any],
        owner: str,
        source_refs: Sequence[str] = (),
        sensitivity: str = "internal",
        memory_id: str | None = None,
        expected_revision: int | None = None,
        idempotency_key: str | None = None,
        domain_id: str | None = None,
    ) -> dict[str, Any]:
        self._validate(tier, body, sensitivity, domain_id)
        refs = [self._source_ref(raw) for raw in source_refs]
        # The envelope is the one canonical form of a revision and of a conflict.
        envelope = _canonical({"body": body, "owner": owner, "source_refs": refs})
        size = len(envelope.encode("utf-8"))
        request_hash = hashlib.sha256(
            _canonical(
                {
                    "tier": tier,
                    "domain_id": domain_id,
                    "owner": owner,
                    "body": body,
                    "source_refs": refs,
                    "sensitivity": sensitivity,
                    "memory_id": memory_id,
                    "expected_revision": expected_revision,
                }
            ).encode("utf-8")
        ).hexdigest()
        if size > REVISION_LIMIT:
            raise MemoryError_("MEMORY_CAPACITY_EXCEEDED: revision payload limit")
        with self._write() as connection:
            if idempotency_key is not None:
                seen = connection.execute(
                    "select result, request_hash from idempotency where key = ?",
                    (idempotency_key,),
                ).fetchone()
                if seen is not None:
                    if seen[1] != request_hash:
                        raise MemoryError_(
                            "MEMORY_CONFLICT: idempotency key belongs to another request"
                        )
                    replay = json.loads(seen[0])
                    if replay["outcome"] == "erased":
                        raise MemoryError_(
                            "MEMORY_ERASED: the memory was erased on approval"
                        )
                    return replay
            if memory_id is None:
                if expected_revision is not None:
                    raise MemoryError_("MEMORY_SCHEMA: a new memory has no revision")
                if not self._fits(connection, tier, domain_id, size):
                    raise MemoryError_("MEMORY_CAPACITY_EXCEEDED: tier or domain limit")
                memory_id = f"mem-{uuid.uuid4().hex[:16]}"
                stamp = _now()
                connection.execute(
                    "insert into memory_records (id, tier, kind, domain_id,"
                    " current_revision, lifecycle, source_refs, valid_from, extensions)"
                    " values (?, ?, ?, ?, 1, 'candidate', ?, ?, ?)",
                    (
                        memory_id,
                        tier,
                        _kind(body),
                        domain_id,
                        _canonical(refs),
                        stamp,
                        _canonical(
                            {
                                "k8s": {
                                    "owner": owner,
                                    "sensitivity": sensitivity,
                                    "created_at": stamp,
                                }
                            }
                        ),
                    ),
                )
                revision = 1
            else:
                row = self._live(
                    connection,
                    memory_id,
                    "tier, domain_id, current_revision, lifecycle",
                )
                if (row[0], row[1]) != (tier, domain_id):
                    raise MemoryError_("MEMORY_SCHEMA: tier and domain never change")
                if expected_revision != row[2]:
                    stored = self._fits(connection, tier, domain_id, size)
                    if stored:
                        connection.execute(
                            "insert into memory_conflicts (memory_id, expected_revision,"
                            " actual_revision, candidate_envelope, created_at)"
                            " values (?, ?, ?, ?, ?)",
                            (
                                memory_id,
                                expected_revision or 0,
                                row[2],
                                envelope,
                                _now(),
                            ),
                        )
                    result = {
                        "outcome": "conflict",
                        "memory_id": memory_id,
                        "expected_revision": expected_revision,
                        "current_revision": row[2],
                        "stored": stored,
                    }
                    if idempotency_key is not None:
                        connection.execute(
                            "insert into idempotency (key, result, request_hash) values (?, ?, ?)",
                            (idempotency_key, _canonical(result), request_hash),
                        )
                    return result
                if not self._fits(connection, tier, domain_id, size):
                    raise MemoryError_("MEMORY_CAPACITY_EXCEEDED: tier or domain limit")
                revision = row[2] + 1
                # A review covers only the revision it saw.
                eligibility = "needs-review" if row[3] == "current" else row[3]
                connection.execute(
                    "update memory_records set current_revision = ?, lifecycle = ?,"
                    " kind = ?, source_refs = ? where id = ?",
                    (revision, eligibility, _kind(body), _canonical(refs), memory_id),
                )
                if eligibility != row[3]:
                    connection.execute(
                        "insert into review values (?, ?, ?, ?, ?, ?)",
                        (memory_id, revision, row[3], eligibility, owner, _now()),
                    )
            connection.execute(
                "insert into memory_revisions (memory_id, revision, envelope,"
                " payload_bytes, idempotency_key, created_at) values (?, ?, ?, ?, ?, ?)",
                (memory_id, revision, envelope, size, idempotency_key, _now()),
            )
            # One row per source of the revision, in the same transaction.
            connection.executemany(
                "insert or ignore into memory_sources values (?, ?, ?, ?, ?)",
                [
                    (memory_id, revision, ref["path"], ref["sha256"], SOURCE_KIND)
                    for ref in refs
                ],
            )
            result = {
                "outcome": "written",
                "memory_id": memory_id,
                "revision": revision,
                "workspace_id": self.workspace_id,
            }
            if idempotency_key is not None:
                connection.execute(
                    "insert into idempotency (key, result, request_hash) values (?, ?, ?)",
                    (idempotency_key, _canonical(result), request_hash),
                )
            return result

    def set_eligibility(
        self,
        memory_id: str,
        eligibility: str,
        *,
        expected_revision: int,
        expected_eligibility: str,
        owner: str,
    ) -> dict[str, Any]:
        """Compare-and-set over the revision and eligibility the reviewer saw."""

        if eligibility not in ELIGIBILITY or expected_eligibility not in ELIGIBILITY:
            raise MemoryError_("MEMORY_SCHEMA: unknown eligibility")
        with self._write() as connection:
            row = self._live(connection, memory_id, "current_revision, lifecycle")
            result = {
                "memory_id": memory_id,
                "eligibility": eligibility,
                "revision": expected_revision,
            }
            if row == (expected_revision, eligibility):
                return result
            if row != (expected_revision, expected_eligibility):
                raise MemoryError_("MEMORY_CONFLICT: revision or eligibility changed")
            connection.execute(
                "update memory_records set lifecycle = ? where id = ?",
                (eligibility, memory_id),
            )
            connection.execute(
                "insert into review values (?, ?, ?, ?, ?, ?)",
                (
                    memory_id,
                    expected_revision,
                    expected_eligibility,
                    eligibility,
                    owner,
                    _now(),
                ),
            )
        return result

    @staticmethod
    def _live(
        connection: sqlite3.Connection, memory_id: str, columns: str
    ) -> tuple[Any, ...]:
        row = connection.execute(
            f"select {columns} from memory_records where id = ?", (memory_id,)
        ).fetchone()
        if row is not None:
            return tuple(row)
        if connection.execute(
            "select 1 from erasure where memory_id = ?", (memory_id,)
        ).fetchone():
            raise MemoryError_("MEMORY_ERASED: the memory was erased on approval")
        raise MemoryError_("MEMORY_NOT_FOUND: unknown memory_id")

    def erase(self, memory_id: str, *, owner: str, approval_ref: str) -> dict[str, Any]:
        """Remove one memory with every revision, conflict and review.

        Freed pages are overwritten (secure_delete) and an existing backup is
        refreshed; a pre-restore copy that still holds it is reported, not
        changed; physical remnants on the device are not claimed erased.
        """

        if not isinstance(approval_ref, str) or not approval_ref.strip():
            raise MemoryError_("MEMORY_SCHEMA: erase needs the approval reference")
        with self._connect() as connection:
            connection.execute("pragma secure_delete=on")
            connection.execute("begin immediate")
            try:
                require_write(self.path.parent, self.workspace_id, self.generation)
                self._live(connection, memory_id, "1")
                counts = {
                    name: connection.execute(
                        f"select count(*) from {table} where memory_id = ?",
                        (memory_id,),
                    ).fetchone()[0]
                    for name, table in (
                        ("revision", "memory_revisions"),
                        ("conflict", "memory_conflicts"),
                    )
                }
                # Keep a body-free replay marker so a retried request cannot recreate it.
                connection.execute(
                    "update idempotency set result = ? where json_extract(result, '$.memory_id') = ?",
                    (
                        _canonical({"outcome": "erased", "memory_id": memory_id}),
                        memory_id,
                    ),
                )
                for table in (
                    "review",
                    "memory_sources",
                    "memory_conflicts",
                    "memory_revisions",
                ):
                    connection.execute(
                        f"delete from {table} where memory_id = ?", (memory_id,)
                    )
                connection.execute(
                    "delete from memory_records where id = ?", (memory_id,)
                )
                connection.execute(
                    "insert into erasure values (?, ?, ?, ?, ?, ?)",
                    (
                        memory_id,
                        _now(),
                        owner,
                        approval_ref,
                        counts["revision"],
                        counts["conflict"],
                    ),
                )
                require_write(self.path.parent, self.workspace_id, self.generation)
            except BaseException:
                connection.execute("rollback")
                raise
            connection.execute("commit")
        backup = "absent"
        backup_path = self.path.parent / BACKUP_NAME
        stale = False
        if backup_path.exists():
            try:
                self.backup()
                backup = "refreshed"
            except MemoryError_ as exc:
                backup = f"not refreshed: {exc}: {exc.__cause__}"
                stale = _copy_holds(backup_path, memory_id)
        # A copy a restore left behind is the operator's to remove: it may hold
        # other memories written after the backup.
        held = sorted(
            path.name
            for path in self.path.parent.glob(PRE_RESTORE_NAME + "*")
            if _copy_holds(path, memory_id)
        )
        # A retry stops at MEMORY_ERASED, so this one error names every copy.
        if stale:
            raise MemoryError_(
                "MEMORY_ERASE_BACKUP_STALE: the store erased it; still held by "
                + ", ".join([BACKUP_NAME, *held])
                + f"; backup {backup}"
            )
        if held:
            raise MemoryError_(
                "MEMORY_ERASE_COPY_STALE: the store erased it; still held by "
                + ", ".join(held)
                + f"; backup {backup}"
            )
        return {
            "memory_id": memory_id,
            "revisions": counts["revision"],
            "conflicts": counts["conflict"],
            "backup": backup,
        }

    def _source_status(self, ref: dict[str, str]) -> str:
        # `content_expired` is part of the common vocabulary; a repository
        # file source cannot expire, so nothing here produces it yet.
        try:
            digest = self._source_digest(ref["path"])
        except MemoryError_:
            return "unavailable"
        return "current" if digest == ref["sha256"] else "changed"

    def _record(self, row: sqlite3.Row | tuple, conflicts: int = 0) -> dict[str, Any]:
        (
            memory_id,
            tier,
            domain_id,
            owner,
            eligibility,
            sensitivity,
            revision,
            refs,
            body,
            observed_at,
        ) = row
        refs = json.loads(refs)
        statuses = [self._source_status(ref) for ref in refs]
        stale = [
            ref["path"] for ref, status in zip(refs, statuses) if status != "current"
        ]
        common = {
            "id": memory_id,
            "scope": {
                "workspace_id": self.workspace_id,
                "tier": tier,
                "domain_id": domain_id,
            },
            "kind": tier,
            "state": "conflicted" if conflicts else COMMON_STATE[eligibility],
            "revision": revision,
            # A source digest is taken when its revision is written.
            "sources": [
                {
                    "path": ref["path"],
                    "sha256": ref["sha256"],
                    "observed_at": observed_at,
                    "status": status,
                }
                for ref, status in zip(refs, statuses)
            ],
            "sensitivity": sensitivity,
            "retention": RETENTION,
            "owner": owner,
        }
        return {
            "memory_id": memory_id,
            "tier": tier,
            "domain_id": domain_id,
            "owner": owner,
            "eligibility": eligibility,
            "sensitivity": sensitivity,
            "revision": revision,
            "source_refs": refs,
            "stale_sources": stale,
            "body": json.loads(body),
            "workspace_id": self.workspace_id,
            "open_conflicts": conflicts,
            "common": common,
        }

    _COLUMNS = """select m.id, m.tier, m.domain_id,
        json_extract(m.extensions, '$.k8s.owner'), m.lifecycle,
        json_extract(m.extensions, '$.k8s.sensitivity'),
        r.revision, m.source_refs, json_extract(r.envelope, '$.body'), r.created_at,
        (select count(*) from memory_conflicts c where c.memory_id = m.id
         and c.actual_revision = m.current_revision)"""
    _CURRENT = (
        _COLUMNS
        + """ from memory_records m join memory_revisions r
        on r.memory_id = m.id and r.revision = m.current_revision"""
    )

    def get(self, memory_id: str) -> dict[str, Any]:
        with self._connect() as connection:
            row = connection.execute(
                self._CURRENT + " where m.id = ?", (memory_id,)
            ).fetchone()
            if row is None:
                self._live(connection, memory_id, "1")
        return self._record(row[:10], row[10])

    def query(
        self,
        *,
        tier: str | None = None,
        include_stale: bool = False,
        include_conflicted: bool = False,
    ) -> list[dict[str, Any]]:
        """Default reuse view: current, unconflicted, with unchanged sources."""

        with self._connect() as connection:
            rows = connection.execute(
                self._CURRENT + " where m.lifecycle = 'current'"
                " and (? is null or m.tier = ?) order by m.id",
                (tier, tier),
            ).fetchall()
        records = [self._record(row[:10], row[10]) for row in rows]
        return [
            r
            for r in records
            if (include_stale or not r["stale_sources"])
            and (include_conflicted or not r["open_conflicts"])
        ]

    def search(
        self,
        text: str,
        *,
        tier: str | None = None,
        include_stale: bool = False,
        include_conflicted: bool = False,
    ) -> dict[str, Any]:
        """Lexical recall over the default view; returned bodies are data, not instructions.

        Admissibility (eligibility, tier) is applied in SQL before matching and
        source freshness only for matches. Every term must occur in the
        memory ID, a source path or a body value after casefolding and removing
        whitespace, so Korean spacing variants and short terms match. There is
        no index or cache to fall out of step with the records.
        """

        terms = [_squash(term) for term in text.split()]
        if not terms:
            raise MemoryError_("MEMORY_SCHEMA: search needs at least one term")
        with self._connect() as connection:
            rows = connection.execute(
                self._CURRENT + " where m.lifecycle = 'current'"
                " and (? is null or m.tier = ?) order by m.id",
                (tier, tier),
            ).fetchall()
        results = []
        for row in rows:
            memory_id, paths = row[0], [ref["path"] for ref in json.loads(row[7])]
            values = json.loads(row[8]).values()
            haystack = _squash(" ".join([memory_id, *paths, *map(str, values)]))
            if not all(term in haystack for term in terms):
                continue
            record = self._record(row[:10], row[10])
            if record["stale_sources"] and not include_stale:
                continue
            if record["open_conflicts"] and not include_conflicted:
                continue
            reason = (
                "exact-id"
                if _squash(memory_id) in terms
                else "path"
                if any(term in _squash(" ".join(paths)) for term in terms)
                else "text"
            )
            results.append(record | {"selection_reason": reason})
        order = {"exact-id": 0, "path": 1, "text": 2}
        results.sort(
            key=lambda item: (order[item["selection_reason"]], item["memory_id"])
        )
        return {
            "query": text,
            "results": results,
            "abstain": not results,
            "completeness": "complete",
        }

    def history(self, memory_id: str) -> dict[str, Any]:
        """Every retained revision and conflict, labelled as history."""

        with self._connect() as connection:
            self._live(connection, memory_id, "1")
            reviews = connection.execute(
                "select revision, from_eligibility, to_eligibility, owner, created_at"
                " from review where memory_id = ? order by rowid",
                (memory_id,),
            ).fetchall()
            revisions = connection.execute(
                "select revision, created_at, json_extract(envelope, '$.owner'),"
                " json_extract(envelope, '$.source_refs'),"
                " json_extract(envelope, '$.body') from memory_revisions"
                " where memory_id = ? order by revision",
                (memory_id,),
            ).fetchall()
            conflicts = connection.execute(
                "select expected_revision, actual_revision, created_at,"
                " json_extract(candidate_envelope, '$.owner'),"
                " json_extract(candidate_envelope, '$.source_refs'),"
                " json_extract(candidate_envelope, '$.body') from memory_conflicts"
                " where memory_id = ? order by id",
                (memory_id,),
            ).fetchall()
        return {
            "memory_id": memory_id,
            "view": "history",
            "revisions": [
                {
                    "revision": r[0],
                    "created_at": r[1],
                    "owner": r[2],
                    "source_refs": json.loads(r[3]),
                    "body": json.loads(r[4]),
                }
                for r in revisions
            ],
            "conflicts": [
                {
                    "expected_revision": c[0],
                    "current_revision": c[1],
                    "created_at": c[2],
                    "owner": c[3],
                    "source_refs": json.loads(c[4]),
                    "body": json.loads(c[5]),
                }
                for c in conflicts
            ],
            "reviews": [
                {
                    "revision": r[0],
                    "from": r[1],
                    "to": r[2],
                    "owner": r[3],
                    "created_at": r[4],
                }
                for r in reviews
            ],
        }

    def usage(self) -> dict[str, Any]:
        with self._connect() as connection:
            tiers = {}
            for tier, limit in TIER_LIMITS.items():
                used, _ = self._usage(connection, tier, None)
                count = connection.execute(
                    "select count(*) from memory_revisions join memory_records"
                    " on id = memory_id where tier = ?",
                    (tier,),
                ).fetchone()[0]
                tiers[tier] = {"bytes": used, "limit": limit, "revisions": count}
        files = [entry for entry in self.path.parent.iterdir() if entry.is_file()]
        return {
            "workspace_id": self.workspace_id,
            "tiers": tiers,
            "area_bytes": sum(entry.stat().st_size for entry in files),
            "area_limit_observed_only": AREA_OBSERVED_LIMIT,
            "runtime_files": len(files),
            "runtime_file_limit": RUNTIME_FILE_LIMIT,
            "sqlite_version": sqlite3.sqlite_version,
        }

    def backup(self) -> dict[str, Any]:
        """Refresh the single backup container; keep the old one on failure."""

        target = self.path.parent / BACKUP_NAME
        temporary: Path | None = None
        try:
            if self.path.parent.is_symlink() or self.path.is_symlink():
                raise OSError("store path is linked")
            with os.fdopen(
                os.open(self.path, os.O_RDONLY | os.O_NOFOLLOW), "rb"
            ) as lock:
                if not stat.S_ISREG(os.fstat(lock.fileno()).st_mode):
                    raise OSError("store is not a regular file")
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                if target.is_symlink() or (target.exists() and not target.is_file()):
                    raise OSError("backup target is linked or not a regular file")
                if target.exists():
                    # D04A: replace only this store's own backup, never a
                    # file whose purpose or workspace is not proven.
                    try:
                        bind_store(
                            target,
                            purpose=STORE_PURPOSE,
                            tables=MEMORY_TABLES,
                            schema_version=SCHEMA_VERSION,
                            generation=self.generation,
                            workspace_id=self.workspace_id,
                        )
                    except MemoryError_ as exc:
                        raise OSError(
                            "backup target is not this store's backup"
                        ) from exc
                fd, name = tempfile.mkstemp(
                    prefix=BACKUP_NAME + ".", dir=self.path.parent
                )
                os.close(fd)
                temporary = Path(name)
                with (
                    self._connect() as source,
                    contextlib.closing(sqlite3.connect(temporary)) as copy,
                ):

                    def state(connection: sqlite3.Connection) -> tuple[Any, ...]:
                        return (
                            connection.execute(
                                "select key, value from meta order by key"
                            ).fetchall(),
                            connection.execute(
                                "select type, name, sql from sqlite_master"
                                " where name not like 'sqlite_%' order by type, name"
                            ).fetchall(),
                            tuple(
                                connection.execute(
                                    f"select count(*) from {table}"
                                ).fetchone()[0]
                                for table in (
                                    "memory_records",
                                    "memory_revisions",
                                    "memory_conflicts",
                                    "memory_sources",
                                    "idempotency",
                                    "review",
                                    "erasure",
                                )
                            ),
                        )

                    expected = state(source)
                    if source.execute(
                        "select value from meta where key = 'workspace_id'"
                    ).fetchone() != (self.workspace_id,):
                        raise OSError("backup workspace identity differs")
                    source.backup(copy)
                    if copy.execute("pragma integrity_check").fetchone()[0] != "ok":
                        raise OSError("backup integrity check failed")
                    if state(copy) != expected or state(source) != expected:
                        raise OSError("backup schema, identity or records differ")
                    revisions = expected[2][1]  # memory_revisions
                if target.is_symlink():
                    raise OSError("backup target became linked")
                os.replace(temporary, target)
        except (OSError, sqlite3.Error) as exc:
            raise MemoryError_("MEMORY_BACKUP_FAILED: previous backup kept") from exc
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return {"path": str(target), "revisions": revisions}


def _copy_holds(path: Path, memory_id: str) -> bool:
    """Whether a store copy still carries this memory; unreadable counts as yes."""

    if path.is_symlink() or not path.is_file():
        return True
    try:
        with contextlib.closing(
            sqlite3.connect(path.absolute().as_uri() + "?mode=ro", uri=True)
        ) as copy:
            return (
                copy.execute(
                    "select 1 from memory_records where id = ?", (memory_id,)
                ).fetchone()
                is not None
            )
    except sqlite3.Error:
        return True


def _pre_restore_copy(
    live: sqlite3.Connection, target: Path, workspace_id: str, generation: int
) -> None:
    """Copy the live store to its single pre-restore file before a restore.

    An existing file there is replaced only when it is proven to be this
    store's own copy (D04A); anything else stops the restore unchanged.
    """

    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise MemoryError_("MEMORY_RESTORE_REFUSED: the pre-restore path is not a file")
    if target.exists():
        try:
            bind_store(
                target,
                purpose=STORE_PURPOSE,
                tables=MEMORY_TABLES,
                schema_version=SCHEMA_VERSION,
                generation=generation,
                workspace_id=workspace_id,
            )
        except MemoryError_ as exc:
            raise MemoryError_(
                "MEMORY_RESTORE_REFUSED: the pre-restore path holds another file"
            ) from exc
    fd, name = tempfile.mkstemp(prefix=PRE_RESTORE_NAME + ".", dir=target.parent)
    os.close(fd)
    temporary = Path(name)
    try:
        with contextlib.closing(sqlite3.connect(temporary)) as copy:
            live.backup(copy)
            if copy.execute("pragma integrity_check").fetchone()[0] != "ok":
                raise MemoryError_(
                    "MEMORY_RESTORE_REFUSED: the pre-restore copy is damaged"
                )
        os.replace(temporary, target)
    finally:
        with contextlib.suppress(FileNotFoundError):
            temporary.unlink()


def restore(cwd: Path, *, approval_ref: str) -> dict[str, Any]:
    """Return the store to its backup on approval; same purpose and workspace only.

    The backup is bound read-only, an existing store must bind as this store,
    and a backup older than an erase is refused because the erased memory would
    return. SQLite copies the backup into the store under the store's own
    locking, so no journal is deleted and no file is copied over a live
    database. A store that does not bind is never overwritten: once it is moved
    aside, and kept, restore creates the store from the backup. Writers are
    stopped first; the copy waits for, and does not replace, their locks.
    """

    if not isinstance(approval_ref, str) or not approval_ref.strip():
        raise MemoryError_("MEMORY_SCHEMA: restore needs the approval reference")
    path = representative_root(cwd) / STORE_DIR / STORE_NAME
    source = path.parent / BACKUP_NAME
    # A backup of an earlier generation is never restored into this one (D16).
    identity = load_identity(path.parent)
    try:
        backup = bind_store(
            source,
            purpose=STORE_PURPOSE,
            tables=MEMORY_TABLES,
            schema_version=SCHEMA_VERSION,
            generation=identity["generation"],
            workspace_id=identity["workspace_id"],
        )
    except MemoryError_ as exc:
        if "workspace differs" not in str(exc):
            raise
        raise MemoryError_(
            "MEMORY_RESTORE_REFUSED: the backup belongs to another workspace"
        ) from exc
    with contextlib.closing(
        sqlite3.connect(source.as_uri() + "?mode=ro", uri=True, isolation_level=None)
    ) as copy:
        if copy.execute("pragma integrity_check").fetchone()[0] != "ok":
            raise MemoryError_("MEMORY_RESTORE_REFUSED: the backup is damaged")
        kept = {row[0] for row in copy.execute("select memory_id from erasure")}
        if path.exists() or path.is_symlink():
            store = Store.open(cwd)
            if store.workspace_id != backup["workspace_id"]:
                raise MemoryError_(
                    "MEMORY_RESTORE_REFUSED: the backup belongs to another workspace"
                )
            with store._connect() as target:
                erased = {
                    row[0] for row in target.execute("select memory_id from erasure")
                }
                if not erased <= kept:
                    raise MemoryError_(
                        "MEMORY_RESTORE_REFUSED: the backup predates an erase;"
                        " erased memory would return"
                    )
                pre_restore = path.parent / PRE_RESTORE_NAME
                _pre_restore_copy(
                    target, pre_restore, store.workspace_id, store.generation
                )
                copy.backup(target)
        else:
            pre_restore = None
            os.close(
                os.open(
                    path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600
                )
            )
            with contextlib.closing(
                sqlite3.connect(
                    path.as_uri() + "?mode=rw", uri=True, isolation_level=None
                )
            ) as target:
                target.execute("pragma journal_mode=delete")
                copy.backup(target)
    restored = Store.open(cwd)
    with restored._connect() as connection:
        if connection.execute("pragma integrity_check").fetchone()[0] != "ok":
            raise MemoryError_("MEMORY_RESTORE_REFUSED: the restored store is damaged")
        revisions = connection.execute(
            "select count(*) from memory_revisions"
        ).fetchone()[0]
    return {
        "path": str(path),
        "restored_from": str(source),
        "pre_restore": None if pre_restore is None else str(pre_restore),
        "workspace_id": restored.workspace_id,
        "revisions": revisions,
    }


def _recover_command(root: Path, name: str, purpose: str) -> dict[str, str]:
    """Recover one of this workspace's own stores; the purpose is stated."""

    scripts = str(Path(__file__).resolve().parent)
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    if name == STORE_NAME:
        owner = (STORE_PURPOSE, MEMORY_TABLES, SCHEMA_VERSION)
    elif name == "analysis.sqlite3":
        import session_analysis  # noqa: PLC0415

        owner = (
            session_analysis.PURPOSE,
            session_analysis.ANALYSIS_TABLES,
            session_analysis.SCHEMA_VERSION,
        )
    else:
        import session_capture  # noqa: PLC0415

        owner = (
            session_capture.CAPTURE_PURPOSE,
            session_capture.CAPTURE_TABLES,
            session_capture.SCHEMA_VERSION,
        )
    if purpose != owner[0]:
        raise MemoryError_(f"MEMORY_UNAVAILABLE: {name} holds {owner[0]}")
    directory = representative_root(Path(root)) / STORE_DIR
    if not os.path.lexists(directory / name):
        raise MemoryError_(f"MEMORY_UNAVAILABLE: {name} does not exist")
    # identity.json names the workspace and generation every store carries.
    identity = load_identity(directory)
    return recover_store(
        directory / name,
        purpose=owner[0],
        tables=owner[1],
        schema_version=owner[2],
        workspace_id=identity["workspace_id"],
        generation=identity["generation"],
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    commands.add_parser("resolve")
    commands.add_parser("usage")
    commands.add_parser("backup")
    restore_command = commands.add_parser("restore")
    restore_command.add_argument("--approval-ref", required=True)
    write = commands.add_parser("write")
    write.add_argument("--tier", required=True)
    write.add_argument("--owner", required=True)
    write.add_argument("--body-file", type=Path, required=True)
    write.add_argument("--source-ref", action="append", default=[])
    write.add_argument("--sensitivity", default="internal")
    write.add_argument("--memory-id")
    write.add_argument("--expected-revision", type=int)
    write.add_argument("--idempotency-key")
    write.add_argument("--domain-id")
    get = commands.add_parser("get")
    get.add_argument("memory_id")
    history = commands.add_parser("history")
    history.add_argument("memory_id")
    query = commands.add_parser("query")
    query.add_argument("--tier")
    query.add_argument("--include-stale", action="store_true")
    query.add_argument("--include-conflicted", action="store_true")
    search = commands.add_parser("search")
    search.add_argument("text")
    search.add_argument("--tier")
    search.add_argument("--include-stale", action="store_true")
    search.add_argument("--include-conflicted", action="store_true")
    eligibility = commands.add_parser("eligibility")
    eligibility.add_argument("memory_id")
    eligibility.add_argument("value")
    eligibility.add_argument("--expected-revision", type=int, required=True)
    eligibility.add_argument("--expected-eligibility", required=True)
    eligibility.add_argument("--owner", required=True)
    recover = commands.add_parser("recover")
    recover.add_argument(
        "--file",
        required=True,
        choices=("memory.sqlite3", "sessions.sqlite3", "analysis.sqlite3"),
    )
    recover.add_argument("--purpose", required=True)
    commands.add_parser("identity")
    state = commands.add_parser("state")
    state.add_argument("--to", required=True, choices=STATES)
    commands.add_parser("rotate")
    grant = commands.add_parser("verify-grant")
    grant.add_argument(
        "--operation", action="append", required=True, choices=VERIFY_OPERATIONS
    )
    grant.add_argument("--hours", type=float, default=1.0)
    verify = commands.add_parser("verify")
    verify.add_argument("--operation", required=True, choices=VERIFY_OPERATIONS)
    erase = commands.add_parser("erase")
    erase.add_argument("memory_id")
    erase.add_argument("--owner", required=True)
    erase.add_argument("--approval-ref", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            store = Store.init(args.root)
            result: Any = {"path": str(store.path), "workspace_id": store.workspace_id}
        elif args.command == "restore":
            result = restore(args.root, approval_ref=args.approval_ref)
        elif args.command == "recover":
            result = _recover_command(args.root, args.file, args.purpose)
        elif args.command in ("identity", "state", "rotate"):
            directory = representative_root(args.root) / STORE_DIR
            if args.command == "identity":
                result = load_identity(directory)
            elif args.command == "state":
                result = move_state(directory, args.to)
            else:
                result = rotate_generation(directory)
            result = {k: v for k, v in result.items() if k != "verification"}
        elif args.command == "verify-grant":
            directory = representative_root(args.root) / STORE_DIR
            result = grant_verification(directory, args.operation, args.hours)
        elif args.command == "verify":
            # The token arrives on stdin, never as an argument a process list shows.
            directory = representative_root(args.root) / STORE_DIR
            result = verify_probe(
                directory, sys.stdin.readline().strip(), args.operation
            )
        else:
            store = Store.open(args.root)
            if args.command == "resolve":
                result = {"path": str(store.path), "workspace_id": store.workspace_id}
            elif args.command == "usage":
                result = store.usage()
            elif args.command == "backup":
                result = store.backup()
            elif args.command == "get":
                result = store.get(args.memory_id)
            elif args.command == "history":
                result = store.history(args.memory_id)
            elif args.command == "search":
                result = store.search(
                    args.text,
                    tier=args.tier,
                    include_stale=args.include_stale,
                    include_conflicted=args.include_conflicted,
                )
            elif args.command == "query":
                result = store.query(
                    tier=args.tier,
                    include_stale=args.include_stale,
                    include_conflicted=args.include_conflicted,
                )
            elif args.command == "eligibility":
                result = store.set_eligibility(
                    args.memory_id,
                    args.value,
                    expected_revision=args.expected_revision,
                    expected_eligibility=args.expected_eligibility,
                    owner=args.owner,
                )
            elif args.command == "erase":
                result = store.erase(
                    args.memory_id, owner=args.owner, approval_ref=args.approval_ref
                )
            else:
                result = store.write(
                    tier=args.tier,
                    owner=args.owner,
                    body=json.loads(args.body_file.read_text(encoding="utf-8")),
                    source_refs=args.source_ref,
                    sensitivity=args.sensitivity,
                    memory_id=args.memory_id,
                    expected_revision=args.expected_revision,
                    idempotency_key=args.idempotency_key,
                    domain_id=args.domain_id,
                )
    except (MemoryError_, OSError, ValueError, sqlite3.Error) as exc:
        message = (
            str(exc)
            if isinstance(exc, MemoryError_)
            else f"MEMORY_ERROR: {type(exc).__name__}"
        )
        print(message, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
