"""Shared workspace memory store contract."""

from __future__ import annotations

import contextlib
import datetime as dt
import hashlib
import importlib.util
import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "workspace_memory", ROOT / "scripts/workspace_memory.py"
)
assert SPEC is not None and SPEC.loader is not None
MEMORY = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MEMORY
SPEC.loader.exec_module(MEMORY)

SHORT = {"context": "Task context", "narrative": "why the check failed"}


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


class WorkspaceMemoryTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="workspace-memory-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "test@example.invalid")
        git(self.root, "config", "user.name", "test")
        (self.root / "policy.md").write_text("v1\n", encoding="utf-8")
        git(self.root, "add", ".")
        git(self.root, "commit", "-qm", "fixture")
        self.store = MEMORY.Store.init(self.root)

    def write(self, **changes):
        values = {
            "tier": "short-term",
            "body": SHORT,
            "owner": "platform",
            "source_refs": [],
        } | changes
        return self.store.write(**values)

    def test_store_is_never_created_implicitly(self) -> None:
        other = Path(self.root.parent) / "other"
        other.mkdir()
        git(other, "init", "-q")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_UNAVAILABLE"):
            MEMORY.Store.open(other)
        self.assertFalse((other / MEMORY.STORE_DIR).exists())
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_EXISTS"):
            MEMORY.Store.init(self.root)

    def test_store_path_symlink_is_unavailable(self) -> None:
        external = self.root.parent / "moved.sqlite3"
        self.store.path.rename(external)
        self.store.path.symlink_to(external)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_UNAVAILABLE"):
            MEMORY.Store.open(self.root)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_UNAVAILABLE"):
            self.store.query()

    def test_linked_worktree_resolves_the_same_database(self) -> None:
        linked = self.root.parent / "linked"
        git(self.root, "worktree", "add", "-q", "--detach", str(linked))
        memory = self.write()
        opened = MEMORY.Store.open(linked)
        self.assertEqual(opened.path, self.store.path)
        self.assertEqual(opened.get(memory["memory_id"])["body"], SHORT)
        self.assertEqual(opened.workspace_id, self.store.workspace_id)

    def test_git_timeout_reports_the_store_unavailable(self) -> None:
        expired = subprocess.TimeoutExpired(["git"], MEMORY.GIT_TIMEOUT_SECONDS)
        with mock.patch.object(MEMORY.subprocess, "run", side_effect=expired):
            with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_UNAVAILABLE"):
                MEMORY.representative_root(Path("."))

    def test_tier_schema_and_task_state_copies_are_rejected(self) -> None:
        for tier, body in (
            ("short-term", {"context": "x"}),
            ("long-term", {"claim": "x"}),
            ("domain", {"symptom": "x", "cause": "y"}),
            ("short-term", SHORT | {"status": "completed"}),
            ("unknown", SHORT),
        ):
            with self.subTest(tier=tier, body=body):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
                    self.write(tier=tier, body=body)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
            self.write(sensitivity="secret")
        domain = self.write(
            tier="domain",
            domain_id="gitops",
            body={"symptom": "s", "cause": "c", "resolution": "r"},
        )
        self.assertEqual(self.store.get(domain["memory_id"])["domain_id"], "gitops")

    def test_revision_conflict_is_kept_without_last_write_wins(self) -> None:
        first = self.write()
        second = self.write(
            memory_id=first["memory_id"],
            expected_revision=1,
            body=SHORT | {"narrative": "revised"},
        )
        self.assertEqual(second["revision"], 2)
        stale = self.write(
            memory_id=first["memory_id"],
            expected_revision=1,
            body=SHORT | {"narrative": "stale"},
        )
        self.assertEqual(stale["outcome"], "conflict")
        self.assertTrue(stale["stored"])
        self.assertEqual(stale["current_revision"], 2)
        current = self.store.get(first["memory_id"])
        self.assertEqual(current["body"]["narrative"], "revised")
        history = self.store.history(first["memory_id"])
        self.assertEqual([item["revision"] for item in history["revisions"]], [1, 2])
        self.assertEqual(len(history["conflicts"]), 1)

    def test_concurrent_writers_with_one_expected_revision_never_both_win(self) -> None:
        first = self.write()
        body = self.root.parent / "race.json"
        body.write_text(json.dumps(SHORT), encoding="utf-8")
        command = [
            sys.executable,
            str(ROOT / "scripts/workspace_memory.py"),
            "--root",
            str(self.root),
            "write",
            "--tier",
            "short-term",
            "--owner",
            "platform",
            "--body-file",
            str(body),
            "--memory-id",
            first["memory_id"],
            "--expected-revision",
            "1",
        ]
        racers = [
            subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
            for _ in range(4)
        ]
        outcomes = sorted(
            json.loads(racer.communicate()[0])["outcome"] for racer in racers
        )
        self.assertEqual(outcomes, ["conflict", "conflict", "conflict", "written"])
        self.assertEqual(self.store.get(first["memory_id"])["revision"], 2)

    def test_idempotent_retry_returns_the_first_result(self) -> None:
        first = self.write(idempotency_key="retry-1")
        again = self.write(idempotency_key="retry-1")
        self.assertEqual(first["memory_id"], again["memory_id"])
        self.assertEqual(self.store.usage()["tiers"]["short-term"]["revisions"], 1)

    def test_idempotency_key_binds_the_complete_request(self) -> None:
        first = self.write(idempotency_key="bound")
        for changes in (
            {"body": SHORT | {"narrative": "different"}},
            {"source_refs": ["policy.md"]},
            {"owner": "another-owner"},
            {"memory_id": first["memory_id"], "expected_revision": 1},
        ):
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_CONFLICT"):
                    self.write(idempotency_key="bound", **changes)
        self.assertEqual(self.store.usage()["tiers"]["short-term"]["revisions"], 1)

    def test_conflict_retry_replays_result_without_storing_or_charging_twice(
        self,
    ) -> None:
        first = self.write()
        self.write(memory_id=first["memory_id"], expected_revision=1)
        request = {
            "memory_id": first["memory_id"],
            "expected_revision": 1,
            "body": SHORT | {"narrative": "stale"},
            "idempotency_key": "stale-retry",
        }
        conflict = self.write(**request)
        used = self.store.usage()["tiers"]["short-term"]["bytes"]
        self.assertEqual(self.write(**request), conflict)
        self.assertEqual(len(self.store.history(first["memory_id"])["conflicts"]), 1)
        self.assertEqual(self.store.usage()["tiers"]["short-term"]["bytes"], used)
        for changes in ({"expected_revision": 0}, {"body": SHORT}):
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_CONFLICT"):
                    self.write(**(request | changes))

    def test_conflict_history_retains_source_provenance(self) -> None:
        first = self.write()
        conflict = self.write(
            memory_id=first["memory_id"],
            expected_revision=0,
            source_refs=["policy.md"],
        )
        self.assertTrue(conflict["stored"])
        source_refs = self.store.history(first["memory_id"])["conflicts"][0][
            "source_refs"
        ]
        self.assertEqual([ref["path"] for ref in source_refs], ["policy.md"])
        self.assertEqual(len(source_refs[0]["sha256"]), 64)

    def test_store_of_an_older_schema_is_unavailable(self) -> None:
        with (
            contextlib.closing(sqlite3.connect(self.store.path)) as connection,
            connection,
        ):
            connection.execute(
                "update meta set value = '1' where key = 'schema_version'"
            )
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_UNAVAILABLE"):
            MEMORY.Store.open(self.root)

    def test_capacity_refusal_keeps_existing_memory(self) -> None:
        kept = self.write()
        before = self.store.usage()["tiers"]["short-term"]["bytes"]
        limits = dict(MEMORY.TIER_LIMITS) | {"short-term": before + 10}
        with mock.patch.object(MEMORY, "TIER_LIMITS", limits):
            with self.assertRaisesRegex(
                MEMORY.MemoryError_, "MEMORY_CAPACITY_EXCEEDED"
            ):
                self.write(body=SHORT | {"narrative": "x" * 100})
            refused = self.write(
                memory_id=kept["memory_id"],
                expected_revision=0,
                body=SHORT | {"narrative": "y" * 100},
                idempotency_key="capacity-conflict",
            )
            self.assertEqual(
                self.write(
                    memory_id=kept["memory_id"],
                    expected_revision=0,
                    body=SHORT | {"narrative": "y" * 100},
                    idempotency_key="capacity-conflict",
                ),
                refused,
            )
        self.assertEqual(refused["outcome"], "conflict")
        self.assertFalse(refused["stored"])
        self.assertEqual(self.store.usage()["tiers"]["short-term"]["bytes"], before)
        self.assertEqual(self.store.get(kept["memory_id"])["body"], SHORT)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_CAPACITY_EXCEEDED"):
            self.write(body={"context": "c", "narrative": "z" * MEMORY.REVISION_LIMIT})

    def test_default_query_excludes_stale_sources_but_history_keeps_them(self) -> None:
        fresh = self.write(source_refs=["policy.md"])
        self.store.set_eligibility(
            fresh["memory_id"],
            "current",
            expected_revision=1,
            expected_eligibility="candidate",
            owner="platform",
        )
        candidate = self.write()
        self.assertEqual(
            [item["memory_id"] for item in self.store.query()], [fresh["memory_id"]]
        )
        (self.root / "policy.md").write_text("v2\n", encoding="utf-8")
        self.assertEqual(self.store.query(), [])
        stale = self.store.query(include_stale=True)
        self.assertEqual(stale[0]["stale_sources"], ["policy.md"])
        self.assertEqual(
            self.store.get(candidate["memory_id"])["eligibility"], "candidate"
        )

    def test_source_symlinks_outside_repository_are_never_read(self) -> None:
        external = self.root.parent / "outside.txt"
        external.write_text("private fixture\n", encoding="utf-8")
        (self.root / "outside-link").symlink_to(external)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
            self.write(source_refs=["outside-link"])
        (self.root / "linked-dir").symlink_to(
            self.root.parent, target_is_directory=True
        )
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
            self.write(source_refs=["linked-dir/outside.txt"])
        os.mkfifo(self.root / "pipe")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
            self.write(source_refs=["pipe"])
        fresh = self.write(source_refs=["policy.md"])
        self.store.set_eligibility(
            fresh["memory_id"],
            "current",
            expected_revision=1,
            expected_eligibility="candidate",
            owner="platform",
        )
        (self.root / "policy.md").unlink()
        (self.root / "policy.md").symlink_to(external)
        self.assertEqual(self.store.query(), [])
        self.assertEqual(
            self.store.get(fresh["memory_id"])["stale_sources"], ["policy.md"]
        )

    def test_malformed_source_refs_have_a_stable_schema_error(self) -> None:
        for raw in ("./", None):
            with self.subTest(raw=raw):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
                    self.write(source_refs=[raw])

    def test_source_freshness_uses_the_callers_worktree(self) -> None:
        linked = self.root.parent / "linked-source"
        git(self.root, "worktree", "add", "-q", "--detach", str(linked))
        (linked / "policy.md").write_text("linked version\n", encoding="utf-8")
        linked_store = MEMORY.Store.open(linked)
        item = linked_store.write(
            tier="short-term", body=SHORT, owner="platform", source_refs=["policy.md"]
        )
        linked_store.set_eligibility(
            item["memory_id"],
            "current",
            expected_revision=1,
            expected_eligibility="candidate",
            owner="platform",
        )
        self.assertEqual(len(linked_store.query()), 1)
        self.assertEqual(self.store.query(), [])

    def test_reconnected_database_retains_its_page_limit(self) -> None:
        with self.store._connect() as connection:
            page_size = connection.execute("pragma page_size").fetchone()[0]
            self.assertEqual(
                connection.execute("pragma max_page_count").fetchone()[0],
                MEMORY.DATABASE_LIMIT // page_size,
            )

    def test_backup_failure_keeps_the_previous_copy(self) -> None:
        first = self.write()
        self.write(memory_id=first["memory_id"], expected_revision=1, body=SHORT)
        result = self.store.backup()
        with mock.patch.object(MEMORY.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_BACKUP_FAILED"):
                self.store.backup()
        with contextlib.closing(sqlite3.connect(result["path"])) as copy, copy:
            self.assertEqual(
                copy.execute("select count(*) from memory_revisions").fetchone()[0], 2
            )
        self.assertLessEqual(
            len(os.listdir(self.store.path.parent)), MEMORY.RUNTIME_FILE_LIMIT
        )

    def test_backup_never_replaces_a_foreign_file_at_its_target(self) -> None:
        self.write()
        target = self.store.path.parent / MEMORY.BACKUP_NAME
        with contextlib.closing(sqlite3.connect(target)) as foreign, foreign:
            foreign.execute("create table wiki_docs (body text)")
            foreign.execute("insert into wiki_docs values ('keep me')")
        before = target.read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_BACKUP_FAILED"):
            self.store.backup()
        self.assertEqual(target.read_bytes(), before)

    def test_only_an_approved_itemized_erase_removes_a_memory(self) -> None:
        self.assertEqual(
            [n for n in dir(MEMORY.Store) if "delete" in n or "purge" in n], []
        )
        marker = "erase-me-7f3c"
        erased = self.write(body=SHORT | {"narrative": marker}, idempotency_key="k1")
        self.write(
            memory_id=erased["memory_id"],
            expected_revision=0,
            body=SHORT | {"narrative": marker + "-conflict"},
        )
        kept = self.write()
        self.store.backup()
        for approval in ("", "  "):
            with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
                self.store.erase(
                    erased["memory_id"], owner="platform", approval_ref=approval
                )
        result = self.store.erase(
            erased["memory_id"], owner="platform", approval_ref="user 2026-11-18"
        )
        self.assertEqual(
            (result["revisions"], result["conflicts"], result["backup"]),
            (1, 1, "refreshed"),
        )
        for read in (self.store.get, self.store.history):
            with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_ERASED"):
                read(erased["memory_id"])
        self.assertEqual(self.store.get(kept["memory_id"])["body"], SHORT)
        for path in (self.store.path, self.store.path.parent / MEMORY.BACKUP_NAME):
            self.assertNotIn(marker.encode(), path.read_bytes())
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_ERASED"):
            self.write(body=SHORT | {"narrative": marker}, idempotency_key="k1")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_ERASED"):
            self.write(memory_id=erased["memory_id"], expected_revision=1)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_ERASED"):
            self.store.erase(
                erased["memory_id"], owner="platform", approval_ref="user 2026-11-18"
            )
        for path in (self.store.path, self.store.path.parent / MEMORY.BACKUP_NAME):
            self.assertNotIn(marker.encode(), path.read_bytes())

    def test_erase_reports_a_backup_that_still_holds_the_memory(self) -> None:
        erased = self.write()
        self.store.backup()
        with mock.patch.object(MEMORY.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(
                MEMORY.MemoryError_, "MEMORY_ERASE_BACKUP_STALE.*disk full"
            ):
                self.store.erase(
                    erased["memory_id"], owner="platform", approval_ref="user"
                )
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_ERASED"):
            self.store.get(erased["memory_id"])

    def test_erase_does_not_blame_a_backup_that_never_held_the_memory(self) -> None:
        self.write()
        self.store.backup()
        later = self.write(idempotency_key="later")
        with mock.patch.object(MEMORY.os, "replace", side_effect=OSError("disk full")):
            result = self.store.erase(
                later["memory_id"], owner="platform", approval_ref="user"
            )
        self.assertRegex(result["backup"], "^not refreshed: .*disk full")

    def test_concurrent_reviews_of_one_state_never_both_win(self) -> None:
        first = self.write()
        state = {"expected_revision": 1, "expected_eligibility": "candidate"}
        self.store.set_eligibility(
            first["memory_id"], "current", owner="reviewer-a", **state
        )
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_CONFLICT"):
            self.store.set_eligibility(
                first["memory_id"], "withdrawn", owner="reviewer-b", **state
            )
        retried = self.store.set_eligibility(
            first["memory_id"], "current", owner="reviewer-a", **state
        )
        self.assertEqual(retried["eligibility"], "current")
        reviews = self.store.history(first["memory_id"])["reviews"]
        self.assertEqual(
            [(r["owner"], r["from"], r["to"], r["revision"]) for r in reviews],
            [("reviewer-a", "candidate", "current", 1)],
        )
        self.write(memory_id=first["memory_id"], expected_revision=1, owner="writer")
        self.assertEqual(
            self.store.get(first["memory_id"])["eligibility"], "needs-review"
        )
        self.assertEqual(self.store.query(), [])
        self.assertEqual(
            self.store.history(first["memory_id"])["reviews"][-1],
            self.store.history(first["memory_id"])["reviews"][-1]
            | {
                "owner": "writer",
                "from": "current",
                "to": "needs-review",
                "revision": 2,
            },
        )
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_CONFLICT"):
            self.store.set_eligibility(
                first["memory_id"],
                "withdrawn",
                owner="reviewer-b",
                expected_revision=1,
                expected_eligibility="current",
            )

    def test_store_refuses_to_run_without_the_rollback_journal(self) -> None:
        holder = sqlite3.connect(self.store.path)
        self.addCleanup(holder.close)
        holder.execute("pragma journal_mode=wal")
        holder.execute("begin")
        holder.execute("select count(*) from memory_records").fetchone()
        with mock.patch.object(MEMORY, "BUSY_TIMEOUT_MS", 0):
            with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_UNAVAILABLE"):
                self.store.get("mem-any")

    def test_restored_backup_reads_the_same_records(self) -> None:
        first = self.write()
        self.write(memory_id=first["memory_id"], expected_revision=1, body=SHORT)
        expected = self.store.query()
        self.store.backup()
        self.write()
        restored = MEMORY.restore(self.root, approval_ref="user 2026-12-01")
        self.assertEqual(restored["revisions"], 2)
        self.assertEqual(MEMORY.Store.open(self.root).query(), expected)
        # A damaged store is not overwritten; moved aside, it is recreated.
        self.store.path.write_bytes(b"damaged")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_UNAVAILABLE"):
            MEMORY.restore(self.root, approval_ref="user 2026-12-01")
        self.assertEqual(self.store.path.read_bytes(), b"damaged")
        self.store.path.rename(self.root.parent / "damaged.sqlite3")
        MEMORY.restore(self.root, approval_ref="user 2026-12-01")
        restored = MEMORY.Store.open(self.root)
        self.assertEqual(restored.query(), expected)
        self.assertEqual(restored.workspace_id, self.store.workspace_id)
        with restored._connect() as connection:
            self.assertEqual(
                connection.execute("pragma integrity_check").fetchone()[0], "ok"
            )
        for approval in ("", "  "):
            with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
                MEMORY.restore(self.root, approval_ref=approval)

    def test_restore_keeps_a_copy_of_the_live_store_first(self) -> None:
        self.write()
        self.store.backup()
        self.write()
        with self.store._connect() as connection:
            live = connection.execute("select count(*) from memory_records").fetchone()[
                0
            ]
        result = MEMORY.restore(self.root, approval_ref="user 2026-12-02")
        snapshot = Path(result["pre_restore"])
        self.assertEqual(snapshot.name, MEMORY.PRE_RESTORE_NAME)
        with (
            contextlib.closing(
                sqlite3.connect(f"file:{snapshot}?mode=ro", uri=True)
            ) as copy,
            copy,
        ):
            self.assertEqual(
                copy.execute("select count(*) from memory_records").fetchone()[0], live
            )
        # A foreign file at the snapshot path is never replaced.
        snapshot.unlink()
        with contextlib.closing(sqlite3.connect(snapshot)) as foreign, foreign:
            foreign.execute("create table wiki_docs (body text)")
        before = snapshot.read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_RESTORE_REFUSED"):
            MEMORY.restore(self.root, approval_ref="user 2026-12-02")
        self.assertEqual(snapshot.read_bytes(), before)

    def test_erase_reports_a_pre_restore_copy_that_still_holds_the_memory(self) -> None:
        kept = self.write()
        self.store.backup()
        MEMORY.restore(self.root, approval_ref="user 2026-12-02")
        later = self.write()
        store = MEMORY.Store.open(self.root)
        # The copy predates this memory, so nothing of it is left behind.
        store.erase(later["memory_id"], owner="platform", approval_ref="user")
        with self.assertRaisesRegex(
            MEMORY.MemoryError_, "^MEMORY_ERASE_COPY_STALE.*pre-restore"
        ):
            store.erase(kept["memory_id"], owner="platform", approval_ref="user")
        # The store itself erased it and the copy is left for the operator.
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_ERASED"):
            store.erase(kept["memory_id"], owner="platform", approval_ref="user")
        self.assertTrue((store.path.parent / MEMORY.PRE_RESTORE_NAME).exists())

    def test_erase_names_every_stale_copy_when_the_backup_refresh_fails(self) -> None:
        erased = self.write()
        self.store.backup()
        MEMORY.restore(self.root, approval_ref="user 2026-12-02")
        store = MEMORY.Store.open(self.root)
        with mock.patch.object(MEMORY.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(
                MEMORY.MemoryError_, "MEMORY_ERASE_BACKUP_STALE.*pre-restore"
            ):
                store.erase(erased["memory_id"], owner="platform", approval_ref="user")

    def test_restore_refuses_another_purpose_workspace_or_erased_memory(self) -> None:
        erased = self.write()
        backup = Path(self.store.backup()["path"])
        older = self.root.parent / "older-backup"
        older.write_bytes(backup.read_bytes())
        self.store.erase(erased["memory_id"], owner="platform", approval_ref="user")
        store_bytes = self.store.path.read_bytes()

        def refused(pattern: str) -> None:
            with self.assertRaisesRegex(MEMORY.MemoryError_, pattern):
                MEMORY.restore(self.root, approval_ref="user")
            self.assertEqual(self.store.path.read_bytes(), store_bytes)

        # A backup older than an erase would bring the erased memory back.
        backup.write_bytes(older.read_bytes())
        refused("MEMORY_RESTORE_REFUSED: .*erased")
        # Another workspace's or another purpose's file is no backup of this store.
        foreign_root = self.root.parent / "foreign"
        foreign_root.mkdir()
        git(foreign_root, "init", "-q")
        foreign = MEMORY.Store.init(foreign_root)
        backup.write_bytes(foreign.path.read_bytes())
        refused("MEMORY_RESTORE_REFUSED: .*workspace")
        with contextlib.closing(sqlite3.connect(backup)) as connection, connection:
            connection.execute(
                "update meta set value = 'session-capture' where key = 'store_purpose'"
            )
        refused("MEMORY_UNAVAILABLE: store purpose differs")

    def test_foreign_or_wrong_purpose_sqlite_is_refused_unchanged(self) -> None:
        path = self.store.path
        path.unlink()
        with contextlib.closing(sqlite3.connect(path)) as connection:
            connection.execute("pragma journal_mode=wal")
            connection.execute("create table pages (id integer primary key, body text)")
            connection.execute("insert into pages values (1, 'wiki page')")
            connection.commit()
        before = path.read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "store purpose differs"):
            MEMORY.Store.open(self.root)
        self.assertEqual(path.read_bytes(), before)
        path.unlink()
        for leftover in path.parent.glob(path.name + "-*"):
            leftover.unlink()
        (path.parent / MEMORY.IDENTITY_NAME).unlink()
        self.store = MEMORY.Store.init(self.root)
        with contextlib.closing(sqlite3.connect(path)) as connection, connection:
            connection.execute(
                "update meta set value = 'session-analysis' where key = 'store_purpose'"
            )
        before = path.read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "store purpose differs"):
            MEMORY.Store.open(self.root)
        self.assertEqual(path.read_bytes(), before)

    def test_verify_store_refuses_without_writing(self) -> None:
        self.write()
        path = self.store.path
        before = path.read_bytes()
        verify = MEMORY.verify_store
        args = {"tables": MEMORY.MEMORY_TABLES}
        meta = verify(
            path,
            purpose=MEMORY.STORE_PURPOSE,
            schema_version=MEMORY.SCHEMA_VERSION,
            **args,
        )
        for purpose, version, workspace in (
            ("session-capture", MEMORY.SCHEMA_VERSION, None),
            (MEMORY.STORE_PURPOSE, MEMORY.SCHEMA_VERSION + 1, None),
            (MEMORY.STORE_PURPOSE, MEMORY.SCHEMA_VERSION, "another"),
        ):
            with self.subTest(purpose=purpose, version=version, workspace=workspace):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_UNAVAILABLE"):
                    verify(
                        path,
                        purpose=purpose,
                        schema_version=version,
                        workspace_id=workspace,
                        **args,
                    )
        self.assertEqual(meta["workspace_id"], self.store.workspace_id)
        self.assertEqual(path.read_bytes(), before)

    def test_interrupted_write_journal_needs_explicit_recovery(self) -> None:
        kept = self.write()
        script = (
            "import os, sqlite3\n"
            f"c = sqlite3.connect({str(self.store.path)!r}, isolation_level=None)\n"
            "c.execute('pragma cache_size=1')\n"
            "c.execute('begin immediate')\n"
            "c.executemany('insert into idempotency values (?, ?, ?)',"
            " [(str(i), 'x' * 512, 'h') for i in range(4000)])\n"
            "os._exit(9)\n"
        )
        subprocess.run([sys.executable, "-c", script], check=False)
        journal = Path(str(self.store.path) + "-journal")
        self.assertTrue(journal.exists())
        before = (self.store.path.read_bytes(), journal.read_bytes())
        # No reader rolls a hot journal back on its own: the store and its
        # journal stay exactly as the interrupted writer left them.
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_RECOVERY_REQUIRED"):
            MEMORY.Store.open(self.root)
        self.assertEqual((self.store.path.read_bytes(), journal.read_bytes()), before)
        # Run from a subdirectory: recover resolves the workspace root itself.
        nested = self.root / "nested"
        nested.mkdir()
        wrong = ["--root", str(nested), "recover", "--file", MEMORY.STORE_NAME]
        with self.assertRaisesRegex(MEMORY.MemoryError_, "holds workspace-memory"):
            MEMORY._recover_command(nested, MEMORY.STORE_NAME, "session-capture")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "does not exist"):
            MEMORY._recover_command(nested, "analysis.sqlite3", "session-analysis")
        self.assertTrue(journal.exists())
        MEMORY.main(
            [
                *wrong,
                "--purpose",
                MEMORY.STORE_PURPOSE,
            ]
        )
        self.assertFalse(journal.exists())
        reopened = MEMORY.Store.open(self.root)
        self.assertEqual(reopened.get(kept["memory_id"])["body"], SHORT)

    def test_backup_rejects_existing_target_symlink(self) -> None:
        external = self.root.parent / "external-backup"
        external.write_text("untouched", encoding="utf-8")
        target = self.store.path.parent / MEMORY.BACKUP_NAME
        target.symlink_to(external)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_BACKUP_FAILED"):
            self.store.backup()
        self.assertTrue(target.is_symlink())
        self.assertEqual(external.read_text(encoding="utf-8"), "untouched")

    def test_backup_preserves_previous_copy_if_store_identity_changes(self) -> None:
        self.write()
        backup = self.store.backup()["path"]
        foreign_root = self.root.parent / "foreign"
        foreign_root.mkdir()
        git(foreign_root, "init", "-q")
        foreign_store = MEMORY.Store.init(foreign_root)
        self.store.path.rename(self.root.parent / "original.sqlite3")
        foreign_store.path.rename(self.store.path)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_BACKUP_FAILED"):
            self.store.backup()
        with contextlib.closing(sqlite3.connect(backup)) as copy, copy:
            self.assertEqual(
                copy.execute(
                    "select value from meta where key='workspace_id'"
                ).fetchone()[0],
                self.store.workspace_id,
            )

    def test_backup_uses_a_new_temporary_file_and_preserves_conflicts(self) -> None:
        external = self.root.parent / "external-temp"
        external.write_text("untouched", encoding="utf-8")
        (self.store.path.parent / (MEMORY.BACKUP_NAME + ".tmp")).symlink_to(external)
        first = self.write()
        self.write(memory_id=first["memory_id"], expected_revision=0)
        result = self.store.backup()
        with contextlib.closing(sqlite3.connect(result["path"])) as copy, copy:
            self.assertEqual(
                copy.execute("select count(*) from memory_conflicts").fetchone()[0], 1
            )
            self.assertEqual(
                copy.execute(
                    "select value from meta where key='workspace_id'"
                ).fetchone()[0],
                self.store.workspace_id,
            )
        self.assertEqual(external.read_text(encoding="utf-8"), "untouched")

    def test_parallel_backups_produce_a_valid_container(self) -> None:
        self.write()
        script = ROOT / "scripts/workspace_memory.py"
        command = [sys.executable, str(script), "--root", str(self.root), "backup"]
        racers = [
            subprocess.Popen(
                command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            for _ in range(4)
        ]
        results = [racer.communicate() for racer in racers]
        self.assertEqual([racer.returncode for racer in racers], [0] * 4, results)
        with (
            contextlib.closing(
                sqlite3.connect(self.store.path.parent / MEMORY.BACKUP_NAME)
            ) as copy,
            copy,
        ):
            self.assertEqual(copy.execute("pragma integrity_check").fetchone()[0], "ok")
            self.assertEqual(
                copy.execute("select count(*) from memory_revisions").fetchone()[0], 1
            )

    def test_rollback_journal_is_used(self) -> None:
        with (
            contextlib.closing(sqlite3.connect(self.store.path)) as connection,
            connection,
        ):
            self.assertEqual(
                connection.execute("pragma journal_mode").fetchone()[0], "delete"
            )

    def current(self, body, **changes):
        written = self.write(body=SHORT | body, **changes)
        self.store.set_eligibility(
            written["memory_id"],
            "current",
            expected_revision=1,
            expected_eligibility="candidate",
            owner="reviewer",
        )
        return written["memory_id"]

    def found(self, text, **options):
        return [
            (item["memory_id"], item["selection_reason"])
            for item in self.store.search(text, **options)["results"]
        ]

    def test_search_matches_id_path_korean_and_mixed_identifiers(self) -> None:
        (self.root / "gitops").mkdir()
        (self.root / "gitops/values.yaml").write_text("x\n", encoding="utf-8")
        ko = self.current(
            {"narrative": "띄어쓰기 규칙 변경 뒤 검증 스크립트가 실패했다"}
        )
        short = self.current({"narrative": "캐시 만료 때문에 빌드가 느렸다"})
        mixed = self.current(
            {"narrative": "cert-manager 인증서는 hy-home-issuer 로 갱신"}
        )
        path = self.current(
            {"narrative": "retention"}, source_refs=["gitops/values.yaml"]
        )
        self.assertEqual(self.found(ko), [(ko, "exact-id")])
        self.assertEqual(self.found("gitops/values"), [(path, "path")])
        for query in ("띄어 쓰기", "검증스크립트", "띄어쓰기 실패"):
            with self.subTest(query=query):
                self.assertEqual(self.found(query), [(ko, "text")])
        self.assertEqual(self.found("캐시"), [(short, "text")])
        self.assertEqual(self.found("HY-HOME-ISSUER 인증서"), [(mixed, "text")])
        self.assertEqual(self.found("narrative"), [])

    def test_search_abstains_without_an_admissible_answer(self) -> None:
        self.current({"narrative": "postgres port 는 5433"})
        result = self.store.search("kafka 파티션")
        self.assertEqual((result["results"], result["abstain"]), ([], True))
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
            self.store.search("   ")

    def test_search_never_returns_inadmissible_memories(self) -> None:
        marker = "admissible-probe"
        visible = self.current({"narrative": marker}, source_refs=["policy.md"])
        candidate = self.write(body=SHORT | {"narrative": marker})
        withdrawn = self.current({"narrative": marker})
        self.store.set_eligibility(
            withdrawn,
            "withdrawn",
            expected_revision=1,
            expected_eligibility="current",
            owner="reviewer",
        )
        updated = self.current({"narrative": marker})
        self.write(
            memory_id=updated, expected_revision=1, body=SHORT | {"narrative": marker}
        )
        erased = self.current({"narrative": marker})
        self.store.erase(erased, owner="platform", approval_ref="user")
        self.assertEqual(self.found(marker), [(visible, "text")])
        self.assertNotIn(candidate["memory_id"], str(self.store.search(marker)))
        (self.root / "policy.md").write_text("v2\n", encoding="utf-8")
        self.assertEqual(self.found(marker), [])
        self.assertEqual(self.found(marker, include_stale=True), [(visible, "text")])

    def test_search_marks_an_unresolved_conflict(self) -> None:
        # D09: a conflicted memory is not evidence by default.
        item = self.current({"narrative": "port 5433"})
        self.write(
            memory_id=item, expected_revision=0, body=SHORT | {"narrative": "port 5432"}
        )
        self.assertTrue(self.store.search("port")["abstain"])
        result = self.store.search("port", include_conflicted=True)["results"][0]
        self.assertEqual(result["open_conflicts"], 1)

    def test_cli_round_trip(self) -> None:
        body = self.root.parent / "body.json"
        body.write_text(json.dumps(SHORT), encoding="utf-8")
        script = ROOT / "scripts/workspace_memory.py"
        written = json.loads(
            subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--root",
                    str(self.root),
                    "write",
                    "--tier",
                    "short-term",
                    "--owner",
                    "platform",
                    "--body-file",
                    str(body),
                ],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
        )
        read = json.loads(
            subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--root",
                    str(self.root),
                    "get",
                    written["memory_id"],
                ],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
        )
        self.assertEqual(read["body"], SHORT)
        missing = subprocess.run(
            [
                sys.executable,
                str(script),
                "--root",
                str(self.root),
                "get",
                "mem-absent",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(missing.returncode, 2)
        self.assertIn("MEMORY_NOT_FOUND", missing.stderr)


class SharedCoreTest(unittest.TestCase):
    """Storage revision 3: the tables are the shared core with K8s extensions."""

    setUp = WorkspaceMemoryTest.setUp
    write = WorkspaceMemoryTest.write

    CORE = {
        "memory_records": [
            "id",
            "tier",
            "kind",
            "domain_id",
            "current_revision",
            "lifecycle",
            "source_refs",
            "valid_from",
            "expires_at",
            "extensions",
        ],
        "memory_revisions": [
            "memory_id",
            "revision",
            "envelope",
            "payload_bytes",
            "idempotency_key",
            "created_at",
            "extensions",
        ],
        "memory_conflicts": [
            "id",
            "memory_id",
            "expected_revision",
            "actual_revision",
            "candidate_envelope",
            "created_at",
            "extensions",
        ],
        "memory_sources": [
            "memory_id",
            "revision",
            "owner_path",
            "content_digest",
            "source_kind",
        ],
    }

    def rows(self, sql: str, *args) -> list[dict]:
        with contextlib.closing(sqlite3.connect(self.store.path)) as connection:
            connection.row_factory = sqlite3.Row
            return [dict(row) for row in connection.execute(sql, args)]

    def test_the_tables_are_exactly_the_shared_core(self) -> None:
        self.assertEqual(MEMORY.SCHEMA_VERSION, 3)
        names = {
            row["name"]
            for row in self.rows("select name from sqlite_master where type = 'table'")
        }
        self.assertEqual(names, set(MEMORY.MEMORY_TABLES))
        for table, columns in self.CORE.items():
            self.assertEqual(
                [r["name"] for r in self.rows(f"pragma table_info({table})")], columns
            )
        self.assertEqual(
            [
                r["name"]
                for r in self.rows("select name from sqlite_master where type = 'view'")
            ],
            ["memory_usage"],
        )

    def test_a_revision_envelope_is_the_canonical_body_owner_and_sources(self) -> None:
        (self.root / "policy.md").write_text("v1\n", encoding="utf-8")
        first = self.write(source_refs=["policy.md"], owner="platform")
        conflict = self.write(
            memory_id=first["memory_id"],
            expected_revision=0,
            body=SHORT | {"narrative": "late"},
        )
        self.assertEqual(conflict["outcome"], "conflict")
        digest = hashlib.sha256(b"v1\n").hexdigest()
        refs = [{"path": "policy.md", "sha256": digest}]
        (revision,) = self.rows("select * from memory_revisions")
        envelope = MEMORY._canonical(
            {"body": SHORT, "owner": "platform", "source_refs": refs}
        )
        self.assertEqual(revision["envelope"], envelope)
        self.assertEqual(revision["payload_bytes"], len(envelope.encode("utf-8")))
        self.assertEqual(list(json.loads(envelope)), ["body", "owner", "source_refs"])
        (record,) = self.rows("select * from memory_records")
        self.assertEqual(
            (record["id"], record["lifecycle"], record["kind"], record["expires_at"]),
            (first["memory_id"], "candidate", None, None),
        )
        self.assertEqual(json.loads(record["source_refs"]), refs)
        self.assertEqual(record["valid_from"], revision["created_at"])
        local = json.loads(record["extensions"])["k8s"]
        self.assertEqual(
            (local["owner"], local["sensitivity"], local["created_at"]),
            ("platform", "internal", record["valid_from"]),
        )
        (stored,) = self.rows("select * from memory_conflicts")
        self.assertEqual(stored["actual_revision"], 1)
        self.assertEqual(
            json.loads(stored["candidate_envelope"]),
            {
                "body": SHORT | {"narrative": "late"},
                "owner": "platform",
                "source_refs": [],
            },
        )
        # A conflict's size is its envelope's; nothing else is stored for it.
        self.assertEqual(stored["extensions"], "{}")
        # The reads keep their meaning over the envelope.
        history = self.store.history(first["memory_id"])
        self.assertEqual(history["revisions"][0]["source_refs"], refs)
        self.assertEqual(history["conflicts"][0]["body"]["narrative"], "late")

    def test_a_body_kind_is_kept_only_when_the_body_carries_one(self) -> None:
        self.write(body=SHORT | {"kind": "decision"})
        self.write()
        self.assertEqual(
            sorted(
                r["kind"] or "" for r in self.rows("select kind from memory_records")
            ),
            ["", "decision"],
        )

    def test_each_revision_keeps_its_own_source_rows_and_erase_removes_them(
        self,
    ) -> None:
        marker = "unique-source-5b1e.md"
        (self.root / marker).write_text("only here\n", encoding="utf-8")
        first = self.write(source_refs=["policy.md"])
        self.write(
            memory_id=first["memory_id"],
            expected_revision=1,
            source_refs=["policy.md", marker],
        )
        kept = self.write(source_refs=["policy.md"])
        digest = hashlib.sha256(b"only here\n").hexdigest()
        rows = self.rows(
            "select memory_id, revision, owner_path, source_kind from memory_sources"
            " order by memory_id, revision, owner_path"
        )
        mine = [r for r in rows if r["memory_id"] == first["memory_id"]]
        self.assertEqual(
            [(r["revision"], r["owner_path"]) for r in mine],
            [(1, "policy.md"), (2, "policy.md"), (2, marker)],
        )
        self.assertEqual({r["source_kind"] for r in rows}, {"repository_file"})
        self.assertEqual(
            self.rows(
                "select content_digest from memory_sources where owner_path = ?", marker
            ),
            [{"content_digest": digest}],
        )
        self.store.erase(first["memory_id"], owner="platform", approval_ref="user")
        self.assertEqual(
            [r["memory_id"] for r in self.rows("select memory_id from memory_sources")],
            [kept["memory_id"]],
        )
        data = self.store.path.read_bytes()
        self.assertNotIn(marker.encode(), data)
        self.assertNotIn(digest.encode(), data)

    def test_the_usage_view_equals_usage(self) -> None:
        first = self.write()
        self.write(
            memory_id=first["memory_id"],
            expected_revision=1,
            body=SHORT | {"narrative": "two"},
        )
        self.write(memory_id=first["memory_id"], expected_revision=0)  # a conflict
        self.write(
            tier="long-term",
            body={"claim": "c", "reason": "r", "applicability": "a"},
        )
        usage = self.store.usage()["tiers"]
        view = {r["scope"]: r["bytes"] for r in self.rows("select * from memory_usage")}
        self.assertEqual(
            {tier: view[tier] for tier in usage},
            {t: u["bytes"] for t, u in usage.items()},
        )
        self.assertEqual(view["total"], sum(u["bytes"] for u in usage.values()))
        self.assertEqual(view["domain"], 0)
        self.assertGreater(view["short-term"], 0)
        with contextlib.closing(sqlite3.connect(self.store.path)) as connection:
            with self.assertRaises(sqlite3.OperationalError):
                connection.execute("insert into memory_usage values ('x', 1)")

    def test_a_conflict_counts_by_its_envelope_whatever_its_extensions_hold(
        self,
    ) -> None:
        first = self.write(body=SHORT | {"narrative": "né 한글"})
        self.write(
            memory_id=first["memory_id"],
            expected_revision=0,
            body=SHORT | {"narrative": "late 한글"},
        )
        counted = self.store.usage()["tiers"]["short-term"]["bytes"]
        (revision,) = self.rows("select payload_bytes from memory_revisions")
        (conflict,) = self.rows("select candidate_envelope from memory_conflicts")
        # Bytes, not characters: the envelope holds multibyte text.
        size = len(conflict["candidate_envelope"].encode("utf-8"))
        self.assertGreater(size, len(conflict["candidate_envelope"]))
        self.assertEqual(counted, revision["payload_bytes"] + size)
        with contextlib.closing(sqlite3.connect(self.store.path)) as connection:
            connection.execute(
                "update memory_conflicts set extensions = '{\"k8s\": {}}'"
            )
            connection.commit()
        self.assertEqual(self.store.usage()["tiers"]["short-term"]["bytes"], counted)
        view = {r["scope"]: r["bytes"] for r in self.rows("select * from memory_usage")}
        self.assertEqual(view["short-term"], counted)
        # The limit sees it too: a tier that only the conflict fills is full.
        with (
            mock.patch.dict(MEMORY.TIER_LIMITS, {"short-term": counted + 1}),
            self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_CAPACITY_EXCEEDED"),
        ):
            self.write()

    def test_a_revision_names_the_idempotency_key_that_wrote_it(self) -> None:
        first = self.write(idempotency_key="key-1")
        replay = self.write(idempotency_key="key-1")
        self.assertEqual(replay, first)
        second = self.write(
            memory_id=first["memory_id"], expected_revision=1, idempotency_key="key-2"
        )
        third = self.write(memory_id=first["memory_id"], expected_revision=2)
        self.assertEqual(second["revision"], 2)
        self.assertEqual(third["revision"], 3)
        self.assertEqual(
            [
                (r["revision"], r["idempotency_key"])
                for r in self.rows(
                    "select revision, idempotency_key from memory_revisions order by revision"
                )
            ],
            [(1, "key-1"), (2, "key-2"), (3, None)],
        )
        for key, revision in (("key-1", 1), ("key-2", 2)):
            (stored,) = self.rows("select result from idempotency where key = ?", key)
            self.assertEqual(json.loads(stored["result"])["revision"], revision)


class CommonMemoryMeaningTest(unittest.TestCase):
    """D09 common meaning on the existing store."""

    setUp = WorkspaceMemoryTest.setUp
    write = WorkspaceMemoryTest.write

    def current(self, **changes):
        written = self.write(**changes)
        self.store.set_eligibility(
            written["memory_id"],
            "current",
            expected_revision=written["revision"],
            expected_eligibility="candidate",
            owner="reviewer",
        )
        return written["memory_id"]

    def test_non_finite_numbers_are_refused(self) -> None:
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
                    self.write(body=SHORT | {"weight": value})

    def test_typed_values_keep_requests_distinct(self) -> None:
        self.write(body=SHORT | {"flag": True}, idempotency_key="typed-1")
        for changed in ({"flag": 1}, {"flag": None}, {}):
            with self.subTest(changed=changed):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_CONFLICT"):
                    self.write(body=SHORT | changed, idempotency_key="typed-1")

    def test_common_view_maps_scope_state_sources_and_retention(self) -> None:
        memory_id = self.current(source_refs=["policy.md"])
        common = self.store.get(memory_id)["common"]
        self.assertEqual(common["id"], memory_id)
        self.assertEqual(
            common["scope"],
            {
                "workspace_id": self.store.workspace_id,
                "tier": "short-term",
                "domain_id": None,
            },
        )
        self.assertEqual((common["state"], common["revision"]), ("active", 1))
        self.assertEqual(common["retention"], "until-approved-erase")
        (source,) = common["sources"]
        self.assertEqual((source["path"], source["status"]), ("policy.md", "current"))
        self.assertTrue(source["observed_at"])
        (self.root / "policy.md").write_text("v2\n", encoding="utf-8")
        (source,) = self.store.get(memory_id)["common"]["sources"]
        self.assertEqual(source["status"], "changed")
        (self.root / "policy.md").unlink()
        (source,) = self.store.get(memory_id)["common"]["sources"]
        self.assertEqual(source["status"], "unavailable")

    def test_a_conflicted_memory_leaves_the_default_views(self) -> None:
        memory_id = self.current()
        conflict = self.write(memory_id=memory_id, expected_revision=0)
        self.assertEqual(conflict["outcome"], "conflict")
        self.assertEqual(self.store.query(), [])
        self.assertTrue(self.store.search("context")["abstain"])
        (kept,) = self.store.query(include_conflicted=True)
        self.assertEqual(kept["common"]["state"], "conflicted")
        (found,) = self.store.search("context", include_conflicted=True)["results"]
        self.assertEqual(found["open_conflicts"], 1)


PHRASE = "verification-fixture-phrase"
GOOD = {"secret": PHRASE}


class StoreStateTest(unittest.TestCase):
    """D16 admission and transitions over a disposable identity."""

    NOW = dt.datetime(2026, 12, 11, tzinfo=dt.UTC)

    def identity(self, state: str, **extra: Any) -> dict[str, Any]:
        return {"workspace_id": "w-1", "generation": 3, "state": state} | extra

    def admit(self, identity: dict[str, Any], **kwargs: Any) -> dict[str, str]:
        args = {"workspace_id": "w-1", "generation": 3, "now": self.NOW} | kwargs
        return MEMORY.admit(identity, **args)

    def test_only_an_active_store_admits_a_normal_writer(self) -> None:
        self.assertEqual(self.admit(self.identity("active")), {})
        for state in ("maintenance", "fenced", "verify_only"):
            with self.subTest(state=state):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "WRITE_FENCED"):
                    self.admit(self.identity(state))
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STATE_DISALLOWED"):
            self.admit(self.identity("uninitialized"))
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STATE_DISALLOWED"):
            self.admit(self.identity("ACTIVE"))

    def test_old_or_missing_generation_and_another_workspace_are_refused(self) -> None:
        for generation in (2, None, "3", True, 3.0):
            with self.subTest(generation=generation):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "STALE_GENERATION"):
                    self.admit(self.identity("active"), generation=generation)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "workspace differs"):
            self.admit(self.identity("active"), workspace_id="w-2")
        unnamed = {"generation": 3, "state": "active"}
        with self.assertRaisesRegex(MEMORY.MemoryError_, "workspace differs"):
            self.admit(unnamed, workspace_id=None)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STALE_GENERATION"):
            self.admit(self.identity("active", generation=True), generation=True)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STATE_DISALLOWED"):
            self.admit(self.identity("active"), work=["write"])

    def test_owner_work_needs_the_owner_and_its_state(self) -> None:
        with self.assertRaisesRegex(MEMORY.MemoryError_, "transition owner"):
            self.admit(self.identity("maintenance"), work="drain")
        self.assertEqual(
            self.admit(self.identity("maintenance"), work="drain", owner=True), {}
        )
        self.assertEqual(self.admit(self.identity("fenced"), work="purpose-check"), {})
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STATE_DISALLOWED"):
            self.admit(self.identity("active"), work="drain", owner=True)

    def test_a_verification_token_is_bound_and_limited(self) -> None:
        grant = {
            "fingerprint": hashlib.sha256(PHRASE.encode()).hexdigest(),
            "generation": 3,
            "operations": ["capture"],
            "expires_at": "2026-12-12T00:00:00+00:00",
            "run_id": "run-1",
        }
        identity = self.identity("verify_only", verification=grant)
        binding = self.admit(identity, work="verify", token=GOOD, operation="capture")
        self.assertEqual(binding["verification_run_id"], "run-1")
        self.assertNotIn(PHRASE, json.dumps(binding))
        for token, operation, extra in (
            ({"secret": PHRASE + "-other"}, "capture", {}),
            (GOOD, "promote", {}),
            (None, "capture", {}),
            (
                GOOD,
                "capture",
                {"expires_at": "2026-12-10T00:00:00+00:00"},
            ),
            (GOOD, "capture", {"generation": 2}),
            (GOOD, "capture", {"generation": True}),
            (GOOD, "cap", {"operations": "capture-all"}),
            (GOOD, None, {"operations": "x"}),
            (
                GOOD,
                "capture",
                {"expires_at": "9999-01-01T00:00:00+00:00"},
            ),
            (GOOD, "capture", {"expires_at": "2026-12-11T12:00:00"}),
            (GOOD, "capture", {"fingerprint": "é"}),
            (GOOD, "capture", {"run_id": 7}),
            (PHRASE, "capture", {}),
        ):
            with self.subTest(token=token, operation=operation, extra=extra):
                with self.assertRaisesRegex(
                    MEMORY.MemoryError_, "VERIFY_TOKEN_INVALID"
                ):
                    self.admit(
                        self.identity("verify_only", verification=grant | extra),
                        work="verify",
                        token=token,
                        operation=operation,
                    )

    def test_transitions_follow_the_d16_edges_only(self) -> None:
        identity = self.identity("uninitialized")
        for state in ("maintenance", "fenced", "verify_only", "active", "maintenance"):
            identity = MEMORY.transition(identity, state, owner=True)
        self.assertEqual(identity["state"], "maintenance")
        for start, state in (("active", "fenced"), ("fenced", "active")):
            with self.subTest(start=start, state=state):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "STATE_DISALLOWED"):
                    MEMORY.transition(self.identity(start), state, owner=True)
        for owner in (False, "no", 1):
            with self.subTest(owner=owner):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "STATE_DISALLOWED"):
                    MEMORY.transition(
                        self.identity("active"), "maintenance", owner=owner
                    )
        carried = MEMORY.transition(
            self.identity("fenced", verification={"run_id": "old"}),
            "verify_only",
            owner=True,
        )
        self.assertNotIn("verification", carried)
        left = MEMORY.transition(
            self.identity("verify_only", verification={"run_id": "r"}),
            "fenced",
            owner=True,
        )
        self.assertNotIn("verification", left)


class LayoutIdentityTest(unittest.TestCase):
    """D16: identity.json and the store generation gate every write."""

    write = WorkspaceMemoryTest.write

    def setUp(self) -> None:
        WorkspaceMemoryTest.setUp(self)  # type: ignore[arg-type]
        self.directory = self.store.path.parent

    def move(self, *states: str) -> None:
        for state in states:
            MEMORY.move_state(self.directory, state)

    def test_init_writes_an_active_first_generation(self) -> None:
        identity = MEMORY.load_identity(self.directory)
        self.assertEqual(
            {k: identity[k] for k in ("generation", "contract_version", "state")},
            {"generation": 1, "contract_version": "2.0.0", "state": "active"},
        )
        self.assertEqual(identity["workspace_id"], self.store.workspace_id)

    def test_a_store_without_identity_needs_migration(self) -> None:
        (self.directory / MEMORY.IDENTITY_NAME).unlink()
        before = self.store.path.read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MIGRATION_REQUIRED"):
            MEMORY.Store.open(self.root)
        self.assertEqual(self.store.path.read_bytes(), before)
        self.assertFalse((self.directory / MEMORY.IDENTITY_NAME).exists())

    def test_a_malformed_identity_is_refused(self) -> None:
        path = self.directory / MEMORY.IDENTITY_NAME
        good = json.loads(path.read_text(encoding="utf-8"))
        for broken in (
            dict(good, generation="1"),
            dict(good, generation=True),
            dict(good, state="ACTIVE"),
            dict(good, contract_version="1.0.0"),
            dict(good, extra=1),
            {k: v for k, v in good.items() if k != "started_at"},
            dict(good, started_at="yesterday"),
            dict(good, started_at="2026-12-11T00:00:00"),
            [good],
        ):
            with self.subTest(broken=broken):
                path.write_text(json.dumps(broken), encoding="utf-8")
                with self.assertRaisesRegex(MEMORY.MemoryError_, "D16 shape"):
                    MEMORY.load_identity(self.directory)

    def test_a_linked_oversized_or_nested_identity_is_unreadable(self) -> None:
        path = self.directory / MEMORY.IDENTITY_NAME
        good = path.read_bytes()
        elsewhere = self.root.parent / "identity-elsewhere.json"
        elsewhere.write_bytes(good)
        path.unlink()
        path.symlink_to(elsewhere)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "linked"):
            MEMORY.load_identity(self.directory)
        path.unlink()
        for body in (b" " * (MEMORY.IDENTITY_LIMIT + 1), b"[" * 4000 + b"]" * 4000):
            path.write_bytes(body[: MEMORY.IDENTITY_LIMIT + 1])
            with self.assertRaisesRegex(MEMORY.MemoryError_, "small file|unreadable"):
                MEMORY.load_identity(self.directory)
        path.write_bytes(b"[" * 2000 + b"]" * 2000)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "unreadable|D16 shape"):
            MEMORY.load_identity(self.directory)

    def test_rotation_moves_every_store_and_the_identity_only_when_fenced(self):
        self.write()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STATE_DISALLOWED"):
            MEMORY.rotate_generation(self.directory)
        late = MEMORY.Store.open(self.root)
        self.move("maintenance", "fenced")
        rotated = MEMORY.rotate_generation(self.directory)
        self.assertEqual((rotated["generation"], rotated["state"]), (2, "fenced"))
        with (
            contextlib.closing(sqlite3.connect(self.store.path)) as connection,
            connection,
        ):
            meta = dict(connection.execute("select key, value from meta"))
        self.assertEqual(meta["generation"], "2")
        self.move("verify_only", "active")
        # A writer or late event still holding generation 1 is refused.
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STALE_GENERATION"):
            late.write(
                tier="short-term",
                body=SHORT | {"narrative": "late"},
                owner="platform",
                source_refs=[],
            )
        MEMORY.Store.open(self.root)

    def test_a_backup_must_be_retired_before_rotating(self):
        self.write()
        self.store.backup()
        backup = self.directory / MEMORY.BACKUP_NAME
        self.assertTrue(backup.exists())
        self.move("maintenance", "fenced")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_BACKUP_STALE"):
            MEMORY.rotate_generation(self.directory)
        self.assertEqual(MEMORY.load_identity(self.directory)["generation"], 1)
        backup.rename(self.root.parent / "retired.sqlite3")
        self.assertEqual(MEMORY.rotate_generation(self.directory)["generation"], 2)

    def test_a_stopped_rotation_finishes_when_run_again(self):
        self.move("maintenance", "fenced")
        with mock.patch.object(MEMORY, "write_identity", side_effect=OSError("disk")):
            with self.assertRaises(OSError):
                MEMORY.rotate_generation(self.directory)
        # The store moved, the identity did not; a rerun completes the move.
        self.assertEqual(MEMORY.load_identity(self.directory)["generation"], 1)
        self.assertEqual(MEMORY.rotate_generation(self.directory)["generation"], 2)
        with (
            contextlib.closing(sqlite3.connect(self.store.path)) as connection,
            connection,
        ):
            meta = dict(connection.execute("select key, value from meta"))
        self.assertEqual(meta["generation"], "2")

    def test_a_store_with_a_journal_is_not_rotated(self):
        self.move("maintenance", "fenced")
        journal = Path(f"{self.store.path}-journal")
        journal.write_bytes(b"hot")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_RECOVERY_REQUIRED"):
            MEMORY.rotate_generation(self.directory)
        self.assertEqual(journal.read_bytes(), b"hot")
        self.assertEqual(MEMORY.load_identity(self.directory)["generation"], 1)

    def test_a_store_of_another_generation_stops_the_whole_rotation(self):
        self.move("maintenance", "fenced")
        other = self.directory / "sessions.sqlite3"
        with contextlib.closing(sqlite3.connect(other)) as connection, connection:
            connection.execute("create table meta (key text primary key, value text)")
            connection.execute("insert into meta values ('workspace_id', 'elsewhere')")
            connection.execute("insert into meta values ('generation', '1')")
        before = self.store.path.read_bytes()
        identity = (self.directory / MEMORY.IDENTITY_NAME).read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STALE_GENERATION"):
            MEMORY.rotate_generation(self.directory)
        self.assertEqual(self.store.path.read_bytes(), before)
        self.assertEqual((self.directory / MEMORY.IDENTITY_NAME).read_bytes(), identity)

    def test_writes_wait_outside_active_and_change_nothing(self) -> None:
        self.write()
        self.move("maintenance")
        before = self.store.path.read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "WRITE_FENCED"):
            self.write(body=SHORT | {"narrative": "another"})
        self.assertEqual(self.store.path.read_bytes(), before)
        self.move("fenced", "verify_only")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "WRITE_FENCED"):
            self.write(body=SHORT | {"narrative": "another"})
        self.move("active")
        self.write(body=SHORT | {"narrative": "another"})

    def test_a_state_change_before_commit_rolls_the_write_back(self) -> None:
        before = self.store.path.read_bytes()
        identity = MEMORY.load_identity(self.directory)
        fenced = dict(identity, state="maintenance")
        with mock.patch.object(MEMORY, "load_identity", side_effect=[identity, fenced]):
            with self.assertRaisesRegex(MEMORY.MemoryError_, "WRITE_FENCED"):
                self.write()
        self.assertEqual(self.store.path.read_bytes(), before)

    def test_a_store_of_another_generation_is_stale(self) -> None:
        identity = MEMORY.load_identity(self.directory)
        MEMORY.write_identity(self.directory, dict(identity, generation=2))
        before = self.store.path.read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STALE_GENERATION"):
            MEMORY.Store.open(self.root)
        self.assertEqual(self.store.path.read_bytes(), before)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STALE_GENERATION"):
            MEMORY.verify_store(
                self.store.path,
                purpose=MEMORY.STORE_PURPOSE,
                tables=MEMORY.MEMORY_TABLES,
                schema_version=MEMORY.SCHEMA_VERSION,
                generation=2,
            )

    def test_a_backup_of_an_earlier_generation_is_not_restored(self) -> None:
        self.write()
        self.store.backup()
        with (
            contextlib.closing(sqlite3.connect(self.store.path)) as connection,
            connection,
        ):
            connection.execute("update meta set value = '2' where key = 'generation'")
        identity = MEMORY.load_identity(self.directory)
        MEMORY.write_identity(self.directory, dict(identity, generation=2))
        before = self.store.path.read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STALE_GENERATION"):
            MEMORY.restore(self.root, approval_ref="user")
        self.assertEqual(self.store.path.read_bytes(), before)

    def test_the_state_command_moves_only_along_d16_edges(self) -> None:
        def run(*argv: str) -> dict:
            out = io.StringIO()
            with mock.patch("sys.stdout", out):
                MEMORY.main(["--root", str(self.root), *argv])
            return json.loads(out.getvalue())

        self.assertEqual(run("identity")["state"], "active")
        with mock.patch("sys.stderr"):
            self.assertNotEqual(
                MEMORY.main(["--root", str(self.root), "state", "--to", "fenced"]), 0
            )
        self.assertEqual(run("identity")["state"], "active")
        self.assertEqual(run("state", "--to", "maintenance")["state"], "maintenance")

    def test_a_verification_grant_needs_verify_only_and_a_bounded_lifetime(
        self,
    ) -> None:
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STATE_DISALLOWED"):
            MEMORY.grant_verification(self.directory, ["probe"], 1)
        self.move("maintenance", "fenced", "verify_only")
        for operations, hours in (
            (["probe"], 0),
            (["probe"], 25),
            (["write"], 1),
            ([], 1),
        ):
            with self.subTest(operations=operations, hours=hours):
                with self.assertRaisesRegex(
                    MEMORY.MemoryError_, "VERIFY_TOKEN_INVALID"
                ):
                    MEMORY.grant_verification(self.directory, operations, hours)
        self.assertNotIn("verification", MEMORY.load_identity(self.directory))

    def test_the_probe_admits_the_token_and_changes_nothing(self) -> None:
        self.move("maintenance", "fenced", "verify_only")
        issued = MEMORY.grant_verification(self.directory, ["probe"], 1)
        stored = (self.directory / MEMORY.IDENTITY_NAME).read_text(encoding="utf-8")
        self.assertNotIn(issued["token"], stored)
        grant = MEMORY.load_identity(self.directory)["verification"]
        self.assertEqual(grant["run_id"], issued["run_id"])
        self.assertEqual(
            grant["fingerprint"],
            hashlib.sha256(issued["token"].encode("utf-8")).hexdigest(),
        )
        before = self.store.path.read_bytes()
        result = MEMORY.verify_probe(self.directory, issued["token"], "probe")
        self.assertEqual(result["verification_run_id"], issued["run_id"])
        self.assertEqual(result["stores"]["memory.sqlite3"], "ok")
        self.assertNotIn(issued["token"], json.dumps(result))
        self.assertEqual(self.store.path.read_bytes(), before)
        later = dt.datetime.now(dt.UTC) + dt.timedelta(hours=2)
        for token, moment in ((issued["token"] + "x", None), (issued["token"], later)):
            with self.subTest(moment=moment):
                with self.assertRaisesRegex(
                    MEMORY.MemoryError_, "VERIFY_TOKEN_INVALID"
                ):
                    MEMORY.verify_probe(self.directory, token, "probe", now=moment)
        self.move("active")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "STATE_DISALLOWED"):
            MEMORY.verify_probe(self.directory, issued["token"], "probe")

    def test_the_verify_command_reads_its_token_from_stdin(self) -> None:
        self.move("maintenance", "fenced", "verify_only")
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            MEMORY.main(
                ["--root", str(self.root), "verify-grant", "--operation", "probe"]
            )
        issued = json.loads(out.getvalue())
        out = io.StringIO()
        with (
            mock.patch("sys.stdout", out),
            mock.patch("sys.stdin", io.StringIO(issued["token"] + "\n")),
        ):
            code = MEMORY.main(
                ["--root", str(self.root), "verify", "--operation", "probe"]
            )
        self.assertEqual(code, 0)
        self.assertEqual(
            json.loads(out.getvalue())["verification_run_id"], issued["run_id"]
        )


class RuntimeProfileTest(unittest.TestCase):
    """The adopted contract and this workspace's profile name what the code does."""

    def test_profile_and_contract_match_the_stores(self) -> None:
        config = ROOT / ".agents" / "config"
        contract = json.loads(
            (config / "shared-memory-contract.json").read_text(encoding="utf-8")
        )
        profile = json.loads(
            (config / "workspace-runtime-profile.json").read_text(encoding="utf-8")
        )
        self.assertEqual(contract["contract_version"], MEMORY.CONTRACT_VERSION)
        self.assertEqual(profile["contract_version"], MEMORY.CONTRACT_VERSION)
        self.assertEqual(contract["canonical_root"], MEMORY.STORE_DIR)
        self.assertEqual(contract["identity"]["file"], MEMORY.IDENTITY_NAME)
        self.assertEqual(set(contract["identity"]["states"]), set(MEMORY.STATES))
        purposes = {store["file"]: store["purpose"] for store in contract["stores"]}
        self.assertEqual(
            purposes,
            {store["file"]: store["purpose"] for store in profile["stores"]},
        )
        self.assertEqual(purposes[MEMORY.STORE_NAME], MEMORY.STORE_PURPOSE)
        self.assertEqual(
            {store["file"]: store["storage_revision"] for store in profile["stores"]}[
                MEMORY.STORE_NAME
            ],
            MEMORY.SCHEMA_VERSION,
        )


if __name__ == "__main__":
    unittest.main()
