#!/usr/bin/env python3
"""Scheduled, deterministic analysis of the local session capture (W08-ANALYSIS).

A run scans the capture archive, then analyzes each Asia/Seoul day up to
yesterday whose input changed since its last analysis, so a missed day is
caught up and an unchanged one is never analyzed twice. One lease with a
fencing token admits one writer; a busy store is retried a bounded number of
times; cancellation and failure are recorded and release the lease. Rules turn
counts into improvement candidates with fixed wording: no transcript text and
no model call, so the cost is a known zero. A candidate is only a proposal; it
reaches memory or a Task only after review, and never changes a policy, skill,
check or the analyzer itself.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import signal
import sqlite3
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any, cast
from collections.abc import Callable, Generator, Sequence
from zoneinfo import ZoneInfo

import session_capture as capture
import workspace_memory as memory

SCHEMA_VERSION = 2
RULES_EDITION = 2
STATE_NAME = "analysis.sqlite3"
ZONE = ZoneInfo("Asia/Seoul")
LEASE_TTL = dt.timedelta(minutes=15)
ATTEMPTS = 3
BACKOFF_SECONDS = (5, 15)
FAILURE_THRESHOLD = 3
COMPACTION_THRESHOLD = 2
SOURCE_REF_LIMIT = 20
UNIT_PREFIX = "hy-home-k8s-session-analysis"
SYSTEMCTL_TIMEOUT = 5
# D10 and the shared retention contract: an unpromoted candidate expires at the
# earliest of 90 days after it was created, 30 days after its decision and the
# end of its evidence (the window's first-event day plus 90 days, the day the
# capture metadata it cites expires). A pending promotion never extends it.
CANDIDATE_DAYS = 90
DECIDED_DAYS = 30
ANALYSIS_TABLES = frozenset(
    {
        "meta",
        "lease",
        "analysis_runs",
        "analysis_cursors",
        "candidates",
        "recheck",
        "candidate_reviews",
        "promotion_outbox",
    }
)
PURPOSE = "session-analysis"
# Failure classes from the capture, each a harness improvement pattern.
CLASSIFIED = {
    "repeated-permission-denial": "permission_denied",
    "repeated-hook-rejection": "hook_rejected",
}

# Storage revision 2: these tables are the shared logical core 2.0.0 for the
# analysis store; `lease` and `recheck` are K8s extension tables. K8s-only values
# live under `extensions.k8s`. A candidate's (window, pattern, subject) identity
# is an expression index on its extensions, so the core table keeps exactly the
# contract columns and no K8s column.
SCHEMA = """
create table if not exists meta (key text primary key, value text not null);
create table if not exists lease (
  name text primary key, holder text not null, token integer not null,
  expires_at text not null);
create table if not exists analysis_runs (
  id integer primary key, input_high_watermark text, window_start text,
  window_end text, policy_version text not null, state text not null,
  started_at text not null, finished_at text, unobserved_reason text,
  extensions text not null default '{}');
create table if not exists analysis_cursors (
  source text primary key, high_watermark text not null,
  observed_generation integer not null, last_success_at text not null,
  extensions text not null default '{}');
create table if not exists candidates (
  id integer primary key, revision integer not null, source_refs text not null,
  problem text not null, proposal text not null, risk text not null,
  acceptance text not null, created_at text not null, decided_at text,
  expires_at text not null, extensions text not null default '{}');
create unique index if not exists candidates_k8s_key on candidates (
  json_extract(extensions, '$.k8s.window'), json_extract(extensions, '$.k8s.pattern'),
  json_extract(extensions, '$.k8s.subject'));
create table if not exists recheck (
  candidate_id integer not null, window text not null, outcome text not null,
  frequency integer not null, sessions integer not null, observed_at text not null,
  primary key (candidate_id, window));
create table if not exists candidate_reviews (
  candidate_id integer not null, revision integer not null,
  source_digest text not null, decision text not null, reviewer text not null,
  decided_at text not null, extensions text not null default '{}',
  primary key (candidate_id, revision));
create table if not exists promotion_outbox (
  candidate_id integer primary key, generation integer not null,
  reviewed_revision integer not null, source_digest text not null,
  target_revision text, idempotency_key text not null, state text not null,
  attempts integer not null default 0, expires_at text,
  extensions text not null default '{}');
"""
# The reviewed content of a candidate: what a memory promotion writes.
REVIEWED_FIELDS = (
    "window",
    "pattern",
    "subject",
    "problem",
    "proposal",
    "acceptance_test",
)


def _reviewed_digest(row: dict[str, Any]) -> str:
    content = {field: row[field] for field in REVIEWED_FIELDS}
    return hashlib.sha256(
        json.dumps(content, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


RULES = {
    "repeated-permission-denial": {
        "problem": "A permission rule refused tool calls {n} times in one day.",
        "condition": "At least {threshold} permission refusals on {window}.",
        "proposal": "Check whether the refused calls were needed; propose a reviewed permission or workflow change, or record the avoided pattern as reviewed memory.",
        "risk": "A refusal is often the intended safety boundary; counts do not show that the rule is wrong.",
        "acceptance_test": "A comparable later day shows fewer than {threshold} permission refusals.",
    },
    "repeated-hook-rejection": {
        "problem": "A pre-action hook refused tool calls {n} times in one day.",
        "condition": "At least {threshold} hook refusals on {window}.",
        "proposal": "Find which hook rule refused them and whether the agent's workflow or the hook's detection should change.",
        "risk": "A hook refusal is often the intended boundary or a detection false positive; inspect the refused calls before changing either.",
        "acceptance_test": "A comparable later day shows fewer than {threshold} hook refusals.",
    },
    "repeated-tool-failure": {
        "problem": "Tool results failed {n} times in one day.",
        "condition": "At least {threshold} failed tool results on {window}.",
        "proposal": "Find the shared cause of these failures and record its fix as reviewed memory or a Task change.",
        "risk": "Unrelated failures can share a tool; counts alone do not prove one cause.",
        "acceptance_test": "A comparable later day shows fewer than {threshold} failed tool results.",
    },
    "session-without-end": {
        "problem": "{n} session(s) started on {window} had recorded no end when the day was analyzed.",
        "condition": "A session start without a session end by the analysis after its day.",
        "proposal": "Check whether these sessions were cancelled, crashed or ran where the end hook is not delivered.",
        "risk": "A session can legitimately stay open; the end hook is advisory.",
        "acceptance_test": "Later days record an end for each started session or explain its absence.",
    },
    "capture-incomplete": {
        "problem": "{n} ended session(s) on {window} were captured incompletely.",
        "condition": "An ended session whose capture is partial or unavailable.",
        "proposal": "Inspect the capture status of these sessions for gaps, rewrites or missing transcripts.",
        "risk": "A transcript written after the scan reads as partial until the next scan.",
        "acceptance_test": "A rescan reports these sessions complete, or the cause is recorded.",
    },
    "frequent-compaction": {
        "problem": "{n} session(s) on {window} compacted at least {threshold} times.",
        "condition": "At least {threshold} compaction events in one session.",
        "proposal": "Review whether these tasks load more context than needed and split or narrow them.",
        "risk": "Long tasks compact by design; frequency alone is not a defect.",
        "acceptance_test": "Comparable later tasks compact fewer times.",
    },
}


class AnalysisError(Exception):
    """A stable analysis diagnostic: CODE: detail."""


class Cancelled(Exception):
    """The run was cancelled by a signal."""


def _now() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


def _iso(moment: dt.datetime) -> str:
    return moment.astimezone(dt.UTC).isoformat(timespec="seconds")


def _day(stamp: str) -> dt.date:
    return dt.datetime.fromisoformat(stamp).astimezone(ZONE).date()


def candidate_expiry(window: str, created_at: str, decided_at: str | None) -> str:
    """The instant an unpromoted candidate expires (`expires_at`).

    The earliest of created + 90 days, decided + 30 days when decided, and the
    end of the evidence: the window is the first-event day of the cited sessions
    and capture metadata expires 90 days after its first_seen, so the window day
    plus 90 days ends no later than the earliest source. The last term also keeps
    a migrated or re-analyzed candidate from outliving the sources it cites.
    """

    start = dt.datetime.combine(dt.date.fromisoformat(window), dt.time(), ZONE)
    limits = [
        dt.datetime.fromisoformat(created_at) + dt.timedelta(days=CANDIDATE_DAYS),
        start + dt.timedelta(days=CANDIDATE_DAYS),
    ]
    if decided_at is not None:
        limits.append(
            dt.datetime.fromisoformat(decided_at) + dt.timedelta(days=DECIDED_DAYS)
        )
    return _iso(min(limits))


def _expired(row: Any, now: dt.datetime) -> bool:
    """Whether an unpromoted candidate is past its deadline at the instant `now`.

    One rule for the sweep and for every read and write of a candidate, so a
    stopped sweep never lets an expired candidate through.
    """

    if row["promoted_to"] is not None:
        return False
    return dt.datetime.fromisoformat(row["expires_at"]) <= now


def _candidate(row: sqlite3.Row) -> dict[str, Any]:
    """One `candidates` row with its K8s fields, under the names callers use."""

    local = json.loads(row["extensions"])["k8s"]
    return {
        "candidate_id": row["id"],
        "revision": row["revision"],
        "window": local["window"],
        "pattern": local["pattern"],
        "subject": local["subject"],
        "problem": row["problem"],
        "source_refs": row["source_refs"],
        "frequency": local["frequency"],
        "condition": local["condition"],
        "proposal": row["proposal"],
        "risk": row["risk"],
        "acceptance_test": row["acceptance"],
        "decision": local["decision"],
        "reviewer": local["reviewer"],
        "reviewed_at": row["decided_at"],
        "promoted_to": local["promoted_to"],
        "promoted_ref": local["promoted_ref"],
        "created_at": row["created_at"],
        "expires_at": row["expires_at"],
    }


def _intent(row: sqlite3.Row) -> dict[str, Any]:
    local = json.loads(row["extensions"])["k8s"]
    return {
        "candidate_id": row["candidate_id"],
        "state": row["state"],
        "idempotency_key": row["idempotency_key"],
        "owner": local["owner"],
        "memory_id": row["target_revision"],
    }


def _run(row: sqlite3.Row) -> dict[str, Any]:
    local = json.loads(row["extensions"])["k8s"]
    return {
        "run_id": row["id"],
        "trigger": local["trigger"],
        "started_at": row["started_at"],
        "finished_at": row["finished_at"],
        "state": row["state"],
        "attempts": local["attempts"],
        "windows": local["windows"],
        "token": local["token"],
        "error": row["unobserved_reason"]
        if row["state"] in ("failed", "cancelled")
        else None,
        "backend": local["backend"],
        "cost_usd": local["cost_usd"],
    }


def _patch(connection: sqlite3.Connection, table: str, value: Any, **fields):
    """Set `extensions.k8s` fields of one row by its primary key."""

    sets = ", ".join(f"'$.k8s.{name}', ?" for name in fields)
    column = "id" if table == "candidates" else "candidate_id"
    return connection.execute(
        f"update {table} set extensions = json_set(extensions, {sets})"
        f" where {column} = ?",
        (*fields.values(), value),
    )


def _effect(decision: str, rechecks: list[dict[str, Any]]) -> dict[str, Any]:
    """The observed effect of a candidate, never a zero count in place of none.

    This is the last link of source, hypothesis, review, Task and check; it is
    not the user's acceptance of anything. A recurrence is never hidden by a
    later met day, and a candidate without a comparable later day stays
    unobserved with its reason.
    """
    if decision != "accepted":
        reason = (
            "the candidate was rejected"
            if decision == "rejected"
            else "the candidate is not reviewed"
        )
        return {"state": "not-tracked", "reason": reason}
    outcomes = {check["outcome"] for check in rechecks}
    for state in ("recurred", "met"):
        if state in outcomes:
            return {"state": state, "reason": None}
    if outcomes:
        reason = "later days had fewer sessions than the candidate's evidence"
    else:
        reason = "no later day with sessions is analyzed"
    return {"state": "unobserved", "reason": reason}


class Analysis:
    def __init__(self, path: Path, root: Path):
        self.path = path
        self.root = root
        self.workspace_id: str | None = None
        self.generation: int | None = None

    @classmethod
    def open(cls, cwd: Path) -> Analysis:
        store = memory.Store.open(cwd)
        analysis = cls(store.path.parent / STATE_NAME, store.root)
        analysis.workspace_id = store.workspace_id
        analysis.generation = store.generation
        if analysis.path.is_symlink():
            raise AnalysisError("ANALYSIS_UNAVAILABLE: state path is linked")
        # D04A: only a file that does not exist is created, and only while
        # writes are admitted (D16); an existing file is read read-only and
        # bound before anything is written to it.
        if not os.path.lexists(analysis.path):
            analysis._admit()
        try:
            descriptor = os.open(
                analysis.path,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                0o600,
            )
        except FileExistsError:
            pass
        except OSError as exc:
            raise AnalysisError(f"ANALYSIS_UNAVAILABLE: {exc.strerror}") from exc
        else:
            os.close(descriptor)
        try:
            memory.bind_store(
                analysis.path,
                purpose=PURPOSE,
                tables=ANALYSIS_TABLES,
                schema_version=SCHEMA_VERSION,
                generation=store.generation,
                workspace_id=store.workspace_id,
                schema=SCHEMA,
            )
        except memory.MemoryError_ as exc:
            detail = str(exc).partition(": ")[2] or str(exc)
            raise AnalysisError(f"ANALYSIS_UNAVAILABLE: {detail}") from exc
        return analysis

    @contextlib.contextmanager
    def _connect(self) -> Generator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, isolation_level=None)
        try:
            connection.execute("pragma busy_timeout=5000")
            if (
                connection.execute("pragma journal_mode=delete").fetchone()[0]
                != "delete"
            ):
                raise AnalysisError(
                    "ANALYSIS_UNAVAILABLE: rollback journal is unavailable"
                )
            yield connection
        finally:
            connection.close()

    @contextlib.contextmanager
    def _read(self) -> Generator[sqlite3.Connection]:
        """A read-only connection: no journal mode, no create, no write."""
        connection = sqlite3.connect(
            self.path.as_uri() + "?mode=ro", uri=True, isolation_level=None
        )
        try:
            connection.execute("pragma busy_timeout=5000")
            yield connection
        finally:
            connection.close()

    @contextlib.contextmanager
    def _write(self) -> Generator[sqlite3.Connection]:
        with self._connect() as connection:
            connection.execute("pragma secure_delete=on")
            connection.execute("begin immediate")
            try:
                self._admit()
                yield connection
                self._admit()
            except BaseException:
                connection.execute("rollback")
                raise
            connection.execute("commit")

    def _admit(self) -> None:
        try:
            memory.require_write(
                self.path.parent,
                cast(str, self.workspace_id),
                cast(int, self.generation),
            )
        except memory.MemoryError_ as exc:
            raise AnalysisError(str(exc)) from exc

    def acquire(self, holder: str, *, now: dt.datetime) -> int | None:
        """Take the lease if it is free or expired; return the new fencing token."""

        with self._write() as connection:
            row = connection.execute(
                "select holder, token, expires_at from lease where name = 'analysis'"
            ).fetchone()
            held = row and row[0] and row[0] != holder
            if held and dt.datetime.fromisoformat(row[2]) > now:
                return None
            token = (row[1] if row else 0) + 1
            connection.execute(
                "insert or replace into lease values ('analysis', ?, ?, ?)",
                (holder, token, _iso(now + LEASE_TTL)),
            )
        return token

    def check_token(
        self, token: int, connection: sqlite3.Connection | None = None
    ) -> None:
        with contextlib.ExitStack() as stack:
            if connection is None:
                connection = stack.enter_context(self._connect())
            row = connection.execute(
                "select token from lease where name = 'analysis'"
            ).fetchone()
        if row is None or row[0] != token:
            raise AnalysisError("ANALYSIS_FENCED: another run holds a newer lease")

    def release(self, token: int) -> None:
        with self._write() as connection:
            # Keep the row so the next token stays larger than every earlier one.
            connection.execute(
                "update lease set holder = '', expires_at = ?"
                " where name = 'analysis' and token = ?",
                (_iso(dt.datetime.fromtimestamp(0, dt.UTC)), token),
            )

    def run(self, *, trigger: str, now: dt.datetime | None = None) -> dict[str, Any]:
        now = now or _now()
        holder = f"{os.getpid()}-{uuid.uuid4().hex[:8]}"
        token = self.acquire(holder, now=now)
        attempts, windows, error, state = 0, [], None, "failed"
        try:
            with self._write() as connection:
                if token is not None:
                    connection.execute(
                        "update analysis_runs set state = 'abandoned', finished_at = ?"
                        " where state = 'running'"
                        " and json_extract(extensions, '$.k8s.token') < ?",
                        (_iso(now), token),
                    )
                run_id = cast(
                    int,
                    connection.execute(
                        "insert into analysis_runs (policy_version, state, started_at,"
                        " extensions) values (?, ?, ?, ?)",
                        (
                            str(RULES_EDITION),
                            "running" if token else "busy",
                            _iso(now),
                            json.dumps(
                                {
                                    "k8s": {
                                        "trigger": trigger,
                                        "attempts": 0,
                                        "windows": [],
                                        "token": token,
                                        "backend": "deterministic",
                                        "cost_usd": 0,
                                    }
                                }
                            ),
                        ),
                    ).lastrowid,
                )
            if token is None:
                return self._finish(run_id, "busy", 0, [], None, now)
            try:
                while attempts < ATTEMPTS:
                    attempts += 1
                    _check_cancel()
                    try:
                        self._analyze(run_id, token, now, windows)
                        state = "completed"
                        break
                    except sqlite3.OperationalError as exc:
                        error = f"{type(exc).__name__}: {exc}"
                        if attempts < ATTEMPTS:
                            time.sleep(
                                BACKOFF_SECONDS[
                                    min(attempts - 1, len(BACKOFF_SECONDS) - 1)
                                ]
                            )
            except Cancelled:
                state, error = "cancelled", "cancelled by signal"
            except (AnalysisError, memory.MemoryError_) as exc:
                error = str(exc)
            except Exception as exc:  # noqa: BLE001 - every failure must end the run row
                error = f"{type(exc).__name__}: {exc}"
            if state == "completed":
                error = None
            return self._finish(run_id, state, attempts, windows, error, now)
        finally:
            if token is not None:
                with contextlib.suppress(sqlite3.Error):
                    self.release(token)

    def _finish(
        self,
        run_id: int,
        state: str,
        attempts: int,
        windows: list[str],
        error: str | None,
        now: dt.datetime,
    ) -> dict[str, Any]:
        with self._write() as connection:
            row = connection.execute(
                "select extensions from analysis_runs where id = ?"
                " and state in ('running', 'busy')",
                (run_id,),
            ).fetchone()
            if row is not None:
                local = json.loads(row[0])
                local["k8s"] |= {"attempts": attempts, "windows": windows}
                # The newest input the run analyzed, unobserved when it analyzed none.
                marks = [
                    mark
                    for (mark,) in connection.execute(
                        "select high_watermark from analysis_cursors where source in"
                        f" ({', '.join('?' * len(windows))})",
                        windows,
                    )
                ]
                reason = error or (
                    "lease_held"
                    if state == "busy"
                    else "no_window_analyzed"
                    if not windows
                    else None
                )
                connection.execute(
                    "update analysis_runs set state = ?, finished_at = ?,"
                    " window_start = ?, window_end = ?, input_high_watermark = ?,"
                    " unobserved_reason = ?, extensions = ? where id = ?",
                    (
                        state,
                        _iso(now),
                        min(windows, default=None),
                        max(windows, default=None),
                        max(marks, default=None),
                        reason,
                        json.dumps(local),
                        run_id,
                    ),
                )
        return {
            "run_id": run_id,
            "state": state,
            "attempts": attempts,
            "windows": windows,
            "error": error,
            "backend": "deterministic",
            "cost_usd": 0,
        }

    def _analyze(
        self, run_id: int, token: int, now: dt.datetime, analyzed: list[str]
    ) -> None:
        archive = capture.Capture.open(self.root)
        archive.scan()
        archive.expire(now=now)
        self._expire_candidates(token, now)
        sessions = self._sessions(archive, now)
        last = now.astimezone(ZONE).date() - dt.timedelta(days=1)
        with self._connect() as connection:
            done = dict(
                connection.execute(
                    "select source, high_watermark from analysis_cursors"
                    " where json_extract(extensions, '$.k8s.rules_edition') = ?",
                    (RULES_EDITION,),
                ).fetchall()
            )
        # A day stays in range after its sessions are forgotten, so it is reanalyzed.
        days = sorted(
            {s["day"] for s in sessions} | {dt.date.fromisoformat(w) for w in done}
        )
        if not days or days[0] > last:
            return
        live = {f"{s['provider']}:{s['session_id']}" for s in sessions}
        day = days[0]
        while day <= last:
            _check_cancel()
            window = day.isoformat()
            members = [s for s in sessions if s["day"] == day]
            watermark = hashlib.sha256(
                json.dumps(
                    [
                        (
                            s["provider"],
                            s["session_id"],
                            s["events"],
                            s["records"],
                            s["status"]["ended"],
                            s["status"]["completeness"],
                        )
                        for s in members
                    ]
                ).encode()
            ).hexdigest()
            if done.get(window) != watermark:
                found = self._analyze_window(window, members, now)
                with self._write() as connection:
                    self.check_token(token, connection)
                    self._store_candidates(connection, window, found, now)
                    self._recheck(connection, window, members, found, now)
                    for identifier, refs in connection.execute(
                        "select id, source_refs from candidates"
                        " where json_extract(extensions, '$.k8s.window') = ?",
                        (window,),
                    ).fetchall():
                        kept = [
                            ref
                            for ref in json.loads(refs)
                            if any(ref == k or ref.startswith(k + ":") for k in live)
                        ]
                        connection.execute(
                            "update candidates set source_refs = ? where id = ?",
                            (json.dumps(kept), identifier),
                        )
                    connection.execute(
                        "insert or replace into analysis_cursors values (?, ?, ?, ?, ?)",
                        (
                            window,
                            watermark,
                            self.generation,
                            _iso(now),
                            json.dumps(
                                {
                                    "k8s": {
                                        "rules_edition": RULES_EDITION,
                                        "run_id": run_id,
                                    }
                                }
                            ),
                        ),
                    )
                if window not in analyzed:
                    analyzed.append(window)
            day += dt.timedelta(days=1)
        return

    def _store_candidates(
        self,
        connection: sqlite3.Connection,
        window: str,
        found: list[dict[str, Any]],
        now: dt.datetime,
    ) -> None:
        """Replace the window's unreviewed candidates with the day's findings.

        A re-created candidate keeps its original `created_at`, so re-analysis
        never restarts its 90 days. A new candidate's `created_at` is the analysis
        time; a candidate migrated from storage revision 1, which kept no creation
        time, takes the `analyzed_at` of its window row, and its expiry is capped
        by the window rule so the migration never extends a deadline.
        """

        keyed = "json_extract(extensions, '$.k8s.%s')"
        created = {
            (pattern, subject): stamp
            for pattern, subject, stamp in connection.execute(
                f"select {keyed % 'pattern'}, {keyed % 'subject'}, created_at"
                f" from candidates where {keyed % 'window'} = ?"
                f" and {keyed % 'decision'} = 'proposed'"
                f" and {keyed % 'promoted_to'} is null",
                (window,),
            )
        }
        connection.execute(
            f"delete from candidates where {keyed % 'window'} = ?"
            f" and {keyed % 'decision'} = 'proposed' and {keyed % 'promoted_to'} is null",
            (window,),
        )
        for item in found:
            local = {
                "window": window,
                "pattern": item["pattern"],
                "subject": item["subject"],
                "frequency": item["frequency"],
                "condition": item["condition"],
                "decision": "proposed",
                "reviewer": None,
                "promoted_to": None,
                "promoted_ref": None,
            }
            existing = connection.execute(
                f"select id from candidates where {keyed % 'window'} = ?"
                f" and {keyed % 'pattern'} = ? and {keyed % 'subject'} = ?",
                (window, item["pattern"], item["subject"]),
            ).fetchone()
            fields = (
                json.dumps(item["source_refs"]),
                item["problem"],
                item["proposal"],
                item["risk"],
                item["acceptance_test"],
            )
            if existing is not None:  # a reviewed candidate keeps its decision
                connection.execute(
                    "update candidates set source_refs = ?, problem = ?, proposal = ?,"
                    " risk = ?, acceptance = ?, extensions = json_set(extensions,"
                    " '$.k8s.frequency', ?, '$.k8s.condition', ?) where id = ?",
                    (*fields, item["frequency"], item["condition"], existing[0]),
                )
                continue
            stamp = created.get((item["pattern"], item["subject"])) or _iso(now)
            connection.execute(
                "insert into candidates (revision, source_refs, problem, proposal,"
                " risk, acceptance, created_at, expires_at, extensions)"
                " values (1, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    *fields,
                    stamp,
                    candidate_expiry(window, stamp, None),
                    json.dumps({"k8s": local}),
                ),
            )

    def _expire_candidates(self, token: int, now: dt.datetime) -> None:
        """Drop expired unpromoted candidates, a pending promotion with them."""

        with self._write() as connection:
            self.check_token(token, connection)
            connection.row_factory = sqlite3.Row
            expired = [
                row["id"]
                for row in connection.execute("select * from candidates").fetchall()
                if _expired(_candidate(row), now)
            ]
            for table, column in (
                ("recheck", "candidate_id"),
                ("candidate_reviews", "candidate_id"),
                ("promotion_outbox", "candidate_id"),
                ("candidates", "id"),
            ):
                connection.executemany(
                    f"delete from {table} where {column} = ?",
                    [(identifier,) for identifier in expired],
                )

    @staticmethod
    def _sessions(archive: Any, now: dt.datetime) -> list[dict[str, Any]]:
        """Each captured session with its first-event day and structural counts."""

        with archive._connect() as connection:
            rows = connection.execute(
                "select provider, session_key, min(occurred_at), count(*),"
                " sum(native_kind = 'PreCompact') from events"
                " where kind = 'lifecycle' group by provider, session_key"
            ).fetchall()
        sessions = []
        for provider, key, first, events, compactions in rows:
            session_id = key.partition(":")[2]
            status = archive.status(provider, session_id, now=now)
            sessions.append(
                {
                    "provider": provider,
                    "session_id": session_id,
                    "day": _day(first),
                    "started": dt.datetime.fromisoformat(first),
                    "events": events,
                    "compactions": compactions or 0,
                    "records": len(status["records"]),
                    "status": status,
                }
            )
        return sessions

    @staticmethod
    def _measure(members: list[dict[str, Any]]) -> dict[str, list[str]]:
        """Every pattern's matching refs for one day, matched or not."""
        # A failed result is not tied to its tool call here, so failures are counted
        # for the day as a whole rather than attributed to one tool.
        classified = {
            pattern: [
                f"{session['provider']}:{session['session_id']}:{record['offset']}"
                for session in members
                for record in session["status"]["records"]
                if record.get("failure_class") == failure
            ]
            for pattern, failure in CLASSIFIED.items()
        }
        return classified | {
            "repeated-tool-failure": [
                f"{session['provider']}:{session['session_id']}:{record['offset']}"
                for session in members
                for record in session["status"]["records"]
                if record["error"] == 1
            ],
            "session-without-end": [
                f"{s['provider']}:{s['session_id']}"
                for s in members
                if not s["status"]["ended"]
            ],
            "capture-incomplete": [
                f"{s['provider']}:{s['session_id']}"
                for s in members
                if s["status"]["ended"] and s["status"]["completeness"] != "complete"
            ],
            "frequent-compaction": [
                f"{s['provider']}:{s['session_id']}"
                for s in members
                if s["compactions"] >= COMPACTION_THRESHOLD
            ],
        }

    def _analyze_window(
        self, window: str, members: list[dict[str, Any]], now: dt.datetime
    ) -> list[dict[str, Any]]:
        found = []
        for pattern, refs in self._measure(members).items():
            subject = (
                "tools"
                if pattern == "repeated-tool-failure"
                else "harness"
                if pattern in CLASSIFIED
                else "sessions"
            )
            limit = FAILURE_THRESHOLD if subject in ("tools", "harness") else 1
            if len(refs) >= limit:
                found.append(self._candidate(pattern, window, subject, refs))
        return found

    @staticmethod
    def _recheck(connection, window, members, found, now) -> None:
        """Test each accepted candidate's acceptance on a later day that has sessions.

        This is the re-evaluation step of the improvement loop. A day records
        `recurred` when the pattern shows up again; `met` only when it stays
        below its condition on at least as many sessions as the candidate's own
        evidence named; otherwise the day was too thin and is `inconclusive`.
        A reanalyzed day replaces its rechecks, so a day that lost its sessions
        keeps none.
        """
        connection.execute("delete from recheck where window = ?", (window,))
        if not members:
            return
        seen = {(item["pattern"], item["subject"]) for item in found}
        measured = Analysis._measure(members)
        day = dt.date.fromisoformat(window)
        for identifier, pattern, subject, reviewed_at, refs in connection.execute(
            "select id, json_extract(extensions, '$.k8s.pattern'),"
            " json_extract(extensions, '$.k8s.subject'), decided_at, source_refs"
            " from candidates where json_extract(extensions, '$.k8s.decision')"
            " = 'accepted' and json_extract(extensions, '$.k8s.window') < ?",
            (window,),
        ).fetchall():
            if reviewed_at is None or _day(reviewed_at) >= day:
                continue
            floor = len({":".join(ref.split(":")[:2]) for ref in json.loads(refs)})
            if (pattern, subject) in seen:
                outcome = "recurred"
            elif len(members) >= max(1, floor):
                outcome = "met"
            else:
                outcome = "inconclusive"
            connection.execute(
                "insert into recheck values (?, ?, ?, ?, ?, ?)",
                (
                    identifier,
                    window,
                    outcome,
                    len(measured.get(pattern, [])),
                    len(members),
                    _iso(now),
                ),
            )

    @staticmethod
    def _candidate(
        pattern: str, window: str, subject: str, refs: list[str]
    ) -> dict[str, Any]:
        values = {
            "n": len(refs),
            "subject": subject,
            "window": window,
            "threshold": FAILURE_THRESHOLD
            if pattern == "repeated-tool-failure" or pattern in CLASSIFIED
            else COMPACTION_THRESHOLD,
        }
        text = {key: value.format(**values) for key, value in RULES[pattern].items()}
        return {
            "pattern": pattern,
            "subject": subject,
            "frequency": len(refs),
            "source_refs": refs[:SOURCE_REF_LIMIT],
            **text,
        }

    def candidates(
        self, *, now: dt.datetime | None = None, read_only: bool = False
    ) -> list[dict[str, Any]]:
        now = now or _now()
        with self._read() if read_only else self._connect() as connection:
            connection.row_factory = sqlite3.Row
            rows = [
                _candidate(row)
                for row in connection.execute(
                    "select * from candidates order by"
                    " json_extract(extensions, '$.k8s.window'),"
                    " json_extract(extensions, '$.k8s.pattern'),"
                    " json_extract(extensions, '$.k8s.subject')"
                )
            ]
            checks: dict[int, list[dict[str, Any]]] = {}
            for check in connection.execute(
                "select * from recheck order by window"
            ).fetchall():
                checks.setdefault(check["candidate_id"], []).append(
                    {
                        k: check[k]
                        for k in ("window", "outcome", "frequency", "sessions")
                    }
                )
        result = []
        for row in rows:
            if _expired(row, now):
                continue
            rechecks = checks.get(row["candidate_id"], [])
            result.append(
                row
                | {
                    "source_refs": json.loads(row["source_refs"]),
                    "rechecks": rechecks,
                    "effect": _effect(row["decision"], rechecks),
                }
            )
        return result

    def status(
        self,
        *,
        now: dt.datetime | None = None,
        runner: Callable[[list[str]], subprocess.CompletedProcess[str]] | None = None,
    ) -> dict[str, Any]:
        """Live state: last runs by trigger, review backlog and this clone's timer.

        Counts and run metadata only; no transcript or candidate content.
        """

        now = now or _now()
        with self._connect() as connection:
            connection.row_factory = sqlite3.Row
            last = connection.execute(
                "select * from analysis_runs order by id desc limit 1"
            ).fetchone()
            lease = connection.execute("select * from lease").fetchone()
            runs: dict[str, Any] = {}
            for trigger in ("scheduled", "manual"):
                row = connection.execute(
                    "select * from analysis_runs"
                    " where json_extract(extensions, '$.k8s.trigger') = ?"
                    " order by id desc limit 1",
                    (trigger,),
                ).fetchone()
                runs[f"last_{trigger}"] = (
                    {
                        key: _run(row)[key]
                        for key in ("run_id", "started_at", "finished_at", "state")
                        + ("error",)
                    }
                    if row
                    else None
                )
            # `running` and `busy` are not failures: one is in flight, the other
            # a run refused by a held lease.
            runs["failed_since_last_success"] = connection.execute(
                "select count(*) from analysis_runs where state in ('failed',"
                " 'cancelled', 'abandoned') and id > coalesce((select max(id)"
                " from analysis_runs where state = 'completed'), 0)"
            ).fetchone()[0]
            candidates = [
                _candidate(row)
                for row in connection.execute("select * from candidates").fetchall()
            ]
            expired = sum(_expired(row, now) for row in candidates)
            backlog = {
                "awaiting_review": sum(
                    row["decision"] not in ("accepted", "rejected")
                    and not _expired(row, now)
                    for row in candidates
                ),
                "expired_not_removed": expired,
                "promotions_pending": connection.execute(
                    "select count(*) from promotion_outbox where state = 'pending'"
                ).fetchone()[0],
            }
        try:
            name = unit_name(memory.Store.open(self.root).workspace_id)
        except memory.MemoryError_ as exc:
            timer: dict[str, Any] = {
                "unit": None,
                "observed": False,
                "reason": f"workspace identity unreadable: {exc}"[:200],
            }
        else:
            timer = timer_state(name, runner or _systemctl)
        return {
            "last_run": _run(last) if last else None,
            "lease": dict(lease) if lease else None,
            "runs": runs,
            "backlog": backlog,
            "timer": timer,
        }

    def _refuse_forgotten_sources(self, refs: str) -> None:
        """D04: a source withdrawn by forget stops review and promotion at once,
        not only after the next analysis run drops its pointer."""

        cited = json.loads(refs)
        if not cited:
            return
        archive = capture.Capture.open(self.root)
        with archive._connect() as connection:
            for ref in cited:
                provider, _, rest = str(ref).partition(":")
                if archive._forgotten(connection, provider, rest.split(":", 1)[0]):
                    raise AnalysisError(
                        "ANALYSIS_SOURCE_FORGOTTEN: a cited session was forgotten"
                    )

    def review(
        self,
        candidate_id: int,
        *,
        decision: str,
        owner: str,
        now: dt.datetime | None = None,
    ) -> dict[str, Any]:
        if decision not in ("accepted", "rejected"):
            raise AnalysisError("ANALYSIS_SCHEMA: decision is accepted or rejected")
        moment = now or _now()
        stamp = _iso(moment)
        with self._write() as connection:
            connection.row_factory = sqlite3.Row
            stored = connection.execute(
                "select * from candidates where id = ?", (candidate_id,)
            ).fetchone()
            if stored is None:
                raise AnalysisError("ANALYSIS_NOT_FOUND: unknown candidate")
            row = _candidate(stored)
            if row["promoted_to"] is not None:
                raise AnalysisError("ANALYSIS_PROMOTED: a promoted candidate is final")
            if _expired(row, moment):
                raise AnalysisError("ANALYSIS_CANDIDATE_EXPIRED: the candidate expired")
            self._refuse_forgotten_sources(row["source_refs"])
            if connection.execute(
                "select 1 from promotion_outbox where candidate_id = ?"
                " and state = 'pending'",
                (candidate_id,),
            ).fetchone():
                raise AnalysisError(
                    "ANALYSIS_PROMOTING: finish the pending promotion first"
                )
            # A changed decision, or a review of content that differs from what the
            # current revision's review saw, is a new revision: an earlier review
            # row is never overwritten.
            digest = _reviewed_digest(row)
            seen = connection.execute(
                "select source_digest from candidate_reviews"
                " where candidate_id = ? and revision = ?",
                (candidate_id, row["revision"]),
            ).fetchone()
            revision = row["revision"] + int(
                row["decision"] != decision or (seen is not None and seen[0] != digest)
            )
            connection.execute(
                "update candidates set revision = ?, decided_at = ?, expires_at = ?"
                " where id = ?",
                (
                    revision,
                    stamp,
                    candidate_expiry(row["window"], row["created_at"], stamp),
                    candidate_id,
                ),
            )
            _patch(
                connection,
                "candidates",
                candidate_id,
                decision=decision,
                reviewer=owner,
            )
            # The review covers only the content it saw (D09).
            connection.execute(
                "insert into candidate_reviews (candidate_id, revision, source_digest,"
                " decision, reviewer, decided_at) values (?, ?, ?, ?, ?, ?)"
                " on conflict (candidate_id, revision) do update set"
                " source_digest = excluded.source_digest, decision = excluded.decision,"
                " reviewer = excluded.reviewer, decided_at = excluded.decided_at",
                (candidate_id, revision, digest, decision, owner, stamp),
            )
        return {"candidate_id": candidate_id, "decision": decision}

    def promote(
        self,
        candidate_id: int,
        *,
        to: str,
        owner: str,
        ref: str | None = None,
        now: dt.datetime | None = None,
    ) -> dict[str, Any]:
        """An accepted candidate becomes a memory candidate or a Task reference.

        A memory promotion is an outbox (D09): one transaction checks the
        reviewed content and records the intent with a stable idempotency key;
        the memory write runs without the analysis lock; a second transaction
        records the memory ID. A retry after a crash replays the same write, a
        changed candidate cancels the intent, and an erased memory ends it.
        """

        if to not in ("memory", "task") or (
            to == "task" and not (isinstance(ref, str) and ref.strip())
        ):
            raise AnalysisError(
                "ANALYSIS_SCHEMA: promote to memory, or to task with a ref"
            )
        moment = now or _now()
        stamp = _iso(moment)
        stale = lapsed = False
        with self._write() as connection:
            connection.row_factory = sqlite3.Row
            stored = connection.execute(
                "select * from candidates where id = ?", (candidate_id,)
            ).fetchone()
            if stored is None:
                raise AnalysisError("ANALYSIS_NOT_FOUND: unknown candidate")
            row = _candidate(stored)
            if row["decision"] != "accepted":
                raise AnalysisError("ANALYSIS_NOT_ACCEPTED: review the candidate first")
            self._refuse_forgotten_sources(row["source_refs"])
            if row["promoted_to"] is not None:
                raise AnalysisError(
                    "ANALYSIS_PROMOTED: the candidate is already promoted"
                )
            receipt = connection.execute(
                "select source_digest from candidate_reviews where candidate_id = ?"
                " and revision = ? and decision = 'accepted'",
                (candidate_id, row["revision"]),
            ).fetchone()
            intent = connection.execute(
                "select * from promotion_outbox where candidate_id = ?",
                (candidate_id,),
            ).fetchone()
            intent = _intent(intent) if intent is not None else None
            digest = _reviewed_digest(row)
            if intent is not None and intent["state"] == "erased":
                raise AnalysisError(
                    "ANALYSIS_PROMOTION_ERASED: its memory was erased on approval"
                )
            lapsed = _expired(row, moment)
            if lapsed or receipt is None or receipt[0] != digest:
                stale = True
                self._close_intent(connection, candidate_id, "cancelled", stamp)
            elif to == "task":
                _patch(
                    connection,
                    "candidates",
                    candidate_id,
                    promoted_to="task",
                    promoted_ref=ref,
                )
                return {
                    "candidate_id": candidate_id,
                    "promoted_to": "task",
                    "promoted_ref": ref,
                }
            elif intent is None or intent["state"] != "pending":
                key = f"session-analysis-{candidate_id}-{digest[:16]}"
                # The outbox entry ends with the candidate: it never extends its TTL.
                connection.execute(
                    "insert into promotion_outbox (candidate_id, generation,"
                    " reviewed_revision, source_digest, idempotency_key, state,"
                    " attempts, expires_at, extensions)"
                    " values (?, ?, ?, ?, ?, 'pending', 0, ?, ?)"
                    " on conflict (candidate_id) do update set"
                    " generation = excluded.generation,"
                    " reviewed_revision = excluded.reviewed_revision,"
                    " source_digest = excluded.source_digest,"
                    " target_revision = null,"
                    " idempotency_key = excluded.idempotency_key, state = 'pending',"
                    " attempts = 0, expires_at = excluded.expires_at,"
                    " extensions = excluded.extensions",
                    (
                        candidate_id,
                        self.generation,
                        row["revision"],
                        digest,
                        key,
                        row["expires_at"],
                        json.dumps(
                            {
                                "k8s": {
                                    "owner": owner,
                                    "created_at": stamp,
                                    "finished_at": None,
                                }
                            }
                        ),
                    ),
                )
                intent = _intent(
                    connection.execute(
                        "select * from promotion_outbox where candidate_id = ?",
                        (candidate_id,),
                    ).fetchone()
                )
            if not (stale or lapsed):
                connection.execute(
                    "update promotion_outbox set attempts = attempts + 1"
                    " where candidate_id = ? and state = 'pending'",
                    (candidate_id,),
                )
            body = {
                "context": row["problem"],
                "narrative": f"{row['proposal']} Acceptance: {row['acceptance_test']}",
            }
        if lapsed:
            raise AnalysisError("ANALYSIS_CANDIDATE_EXPIRED: the candidate expired")
        if stale:
            raise AnalysisError(
                "ANALYSIS_REVIEW_STALE: the candidate changed after its review"
            )
        assert intent is not None  # Written above unless stale or lapsed.
        try:
            written = memory.Store.open(self.root).write(
                tier="short-term",
                owner=intent["owner"],
                body=body,
                idempotency_key=intent["idempotency_key"],
            )
        except memory.MemoryError_ as exc:
            if not str(exc).startswith("MEMORY_ERASED"):
                raise
            with self._write() as connection:
                self._close_intent(connection, candidate_id, "erased", stamp)
            raise AnalysisError(
                "ANALYSIS_PROMOTION_ERASED: its memory was erased on approval"
            ) from exc
        return self._finish_promotion(
            candidate_id, intent["idempotency_key"], written["memory_id"]
        )

    @staticmethod
    def _close_intent(
        connection: sqlite3.Connection, candidate_id: int, state: str, when: str
    ) -> None:
        """End a pending outbox entry as cancelled or erased."""

        connection.execute(
            "update promotion_outbox set state = ?, extensions = json_set(extensions,"
            " '$.k8s.finished_at', ?) where candidate_id = ? and state = 'pending'",
            (state, when, candidate_id),
        )

    def _finish_promotion(
        self, candidate_id: int, key: str, memory_id: str
    ) -> dict[str, Any]:
        with self._write() as connection:
            if not connection.execute(
                "update promotion_outbox set state = 'done', target_revision = ?,"
                " extensions = json_set(extensions, '$.k8s.finished_at', ?)"
                " where candidate_id = ? and idempotency_key = ? and state = 'pending'",
                (memory_id, _iso(_now()), candidate_id, key),
            ).rowcount:
                if not connection.execute(
                    "select 1 from candidates where id = ?", (candidate_id,)
                ).fetchone():
                    raise AnalysisError(
                        "ANALYSIS_CANDIDATE_EXPIRED: the candidate expired"
                        " while its memory was written"
                    )
                raise AnalysisError(
                    "ANALYSIS_PROMOTED: the promotion intent is no longer pending"
                )
            _patch(
                connection,
                "candidates",
                candidate_id,
                promoted_to="memory",
                promoted_ref=memory_id,
            )
        return {
            "candidate_id": candidate_id,
            "promoted_to": "memory",
            "promoted_ref": memory_id,
            "memory_id": memory_id,
        }


def unit_name(workspace_id: str) -> str:
    """One timer per independent clone: the workspace ID is in the name (D10)."""

    return f"{UNIT_PREFIX}-{workspace_id[:8]}"


def _systemctl(argv: list[str]) -> subprocess.CompletedProcess[str]:
    """One bounded, read-only systemctl call; tests replace it."""

    return subprocess.run(
        argv, check=False, capture_output=True, text=True, timeout=SYSTEMCTL_TIMEOUT
    )


def _show(
    runner: Callable[[list[str]], subprocess.CompletedProcess[str]],
    unit: str,
    properties: Sequence[str],
) -> dict[str, str]:
    argv = ["systemctl", "--user", "show", unit]
    for prop in properties:
        argv += ["-p", prop]
    done = runner(argv)
    if done.returncode != 0:
        raise AnalysisError(f"systemctl exited {done.returncode}")
    pairs = (line.partition("=") for line in done.stdout.splitlines())
    return {key: value for key, sep, value in pairs if sep}


def timer_state(
    name: str, runner: Callable[[list[str]], subprocess.CompletedProcess[str]]
) -> dict[str, Any]:
    """The live state of this clone's timer and its last service result.

    Read only. Any failure, timeout or unloaded unit is `observed: false`; a
    missing observation is never reported as success.
    """

    try:
        timer = _show(
            runner,
            f"{name}.timer",
            ("LoadState", "ActiveState", "LastTriggerUSec", "NextElapseUSecRealtime"),
        )
        if timer.get("LoadState") == "not-found":
            return {"unit": name, "observed": False, "reason": "unit not loaded"}
        service = _show(
            runner,
            f"{name}.service",
            ("Result", "ExecMainStatus", "ExecMainExitTimestamp"),
        )
    except (OSError, subprocess.SubprocessError, AnalysisError) as exc:
        return {
            "unit": name,
            "observed": False,
            "reason": f"{type(exc).__name__}: {exc}"[:200],
        }

    def present(value: str | None) -> str | None:
        return value if value and value != "n/a" else None

    # systemd reports `Result=success` for a service that never ran; without an
    # exit time there is no result to report.
    exited = present(service.get("ExecMainExitTimestamp"))
    return {
        "unit": name,
        "observed": True,
        "active_state": timer.get("ActiveState"),
        "last_trigger": present(timer.get("LastTriggerUSec")),
        "next_elapse": present(timer.get("NextElapseUSecRealtime")),
        "ran": exited is not None,
        "service_result": service.get("Result") if exited else None,
        "service_exit_status": service.get("ExecMainStatus") if exited else None,
        "service_exit_timestamp": exited,
    }


def unit_text(root: Path) -> tuple[str, str]:
    """Timer and service text; paths are quoted and `%` is escaped for systemd."""

    def escape(value: object) -> str:
        return str(value).replace("%", "%%")

    script = escape((root / "scripts" / "session_analysis.py").resolve())
    python = escape(
        Path("/usr/bin/python3")
        if Path("/usr/bin/python3").exists()
        else sys.executable
    )
    timer = f"""[Unit]
Description=Daily session analysis for {escape(root)}

[Timer]
OnCalendar=*-*-* 03:00:00 Asia/Seoul
Persistent=true
AccuracySec=1min

[Install]
WantedBy=timers.target
"""
    service = f"""[Unit]
Description=Session analysis for {escape(root)}

[Service]
Type=oneshot
WorkingDirectory={escape(root)}
ExecStart="{python}" "{script}" run --trigger scheduled
TimeoutStartSec=600
Nice=10
"""
    return timer, service


def install_timer(root: Path, workspace_id: str) -> dict[str, Any]:
    """Install this clone's named timer; every other unit is left alone."""

    directory = Path.home() / ".config" / "systemd" / "user"
    directory.mkdir(parents=True, exist_ok=True)
    name = unit_name(workspace_id)
    timer, service = unit_text(root)

    def run(command: list[str]) -> None:
        subprocess.run(command, check=True, capture_output=True, text=True, timeout=30)

    (directory / f"{name}.timer").write_text(timer, encoding="utf-8")
    (directory / f"{name}.service").write_text(service, encoding="utf-8")
    run(["systemctl", "--user", "daemon-reload"])
    run(["systemctl", "--user", "enable", "--now", f"{name}.timer"])
    return {"timer": f"{name}.timer", "directory": str(directory)}


CANCEL = threading.Event()


def request_cancel(signum: int, frame: Any) -> None:
    """Signal handler: only request cancellation; the run stops at a safe point."""

    CANCEL.set()


def _check_cancel() -> None:
    if CANCEL.is_set():
        raise Cancelled()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--trigger", choices=("scheduled", "manual"), default="manual")
    commands.add_parser("status")
    commands.add_parser("candidates")
    review = commands.add_parser("review")
    review.add_argument("candidate_id", type=int)
    review.add_argument("--decision", required=True)
    review.add_argument("--owner", required=True)
    promote = commands.add_parser("promote")
    promote.add_argument("candidate_id", type=int)
    promote.add_argument("--to", required=True, choices=("memory", "task"))
    promote.add_argument("--owner", required=True)
    promote.add_argument("--ref")
    commands.add_parser("units")
    commands.add_parser("install-timer")
    args = parser.parse_args(argv)
    try:
        if args.command == "units":
            print("\n".join(unit_text(memory.Store.open(args.root).root)))
            return 0
        if args.command == "install-timer":
            store = memory.Store.open(args.root)
            result: Any = install_timer(store.root, store.workspace_id)
        else:
            analysis = Analysis.open(args.root)
            if args.command == "run":
                for signum in (signal.SIGTERM, signal.SIGINT):
                    signal.signal(signum, request_cancel)
                result = analysis.run(trigger=args.trigger)
            elif args.command == "status":
                result = analysis.status()
            elif args.command == "candidates":
                result = analysis.candidates()
            elif args.command == "review":
                result = analysis.review(
                    args.candidate_id, decision=args.decision, owner=args.owner
                )
            else:
                result = analysis.promote(
                    args.candidate_id, to=args.to, owner=args.owner, ref=args.ref
                )
    except (
        AnalysisError,
        memory.MemoryError_,
        OSError,
        sqlite3.Error,
        subprocess.SubprocessError,
    ) as exc:
        message = (
            str(exc)
            if isinstance(exc, (AnalysisError, memory.MemoryError_))
            else f"ANALYSIS_ERROR: {type(exc).__name__}"
        )
        print(message, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if isinstance(result, dict) and result.get("state") == "failed" else 0


if __name__ == "__main__":
    raise SystemExit(main())
