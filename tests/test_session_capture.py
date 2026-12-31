"""Session capture contract (W08-CAPTURE): pointers and structured events only."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
import os
import sqlite3
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


MEMORY = _load("workspace_memory", "scripts/workspace_memory.py")
CAPTURE = _load("session_capture", "scripts/session_capture.py")
# Selected content expires after 30 days, so default fixture records are recent.
RECENT = (
    CAPTURE.dt.datetime.now(CAPTURE.dt.timezone.utc) - CAPTURE.dt.timedelta(days=1)
).strftime("%Y-%m-%d")
PRIVATE_TEXT = "prompt text that must never be stored"


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


class SessionCaptureTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="session-capture-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q")
        MEMORY.Store.init(self.root)
        self.claude_home = self.base / "claude-home"
        self.codex_home = self.base / "codex-home"
        self.antigravity_home = self.base / "antigravity-home"
        environment = mock.patch.dict(
            os.environ,
            {
                "CLAUDE_CONFIG_DIR": str(self.claude_home),
                "CODEX_HOME": str(self.codex_home),
                "ANTIGRAVITY_HOME": str(self.antigravity_home),
            },
        )
        environment.start()
        self.addCleanup(environment.stop)
        self.capture = CAPTURE.Capture.open(self.root)
        self.transcript = self.claude_file("s-1.jsonl")

    def claude_file(self, name: str) -> Path:
        path = self.claude_home / "projects" / "repo" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
        return path

    def codex_file(self, name: str) -> Path:
        path = self.codex_home / "sessions" / "2026" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
        return path

    def hook(self, event: str, provider: str = "claude", **fields):
        payload = {
            "hook_event_name": event,
            "session_id": "s-1",
            "transcript_path": str(self.transcript),
            "cwd": str(self.root),
        } | fields
        return self.capture.hook(provider, payload)

    def test_capture_writes_wait_while_the_store_is_fenced(self) -> None:
        self.hook("SessionStart")
        MEMORY.move_state(self.capture.path.parent, "maintenance")
        before = self.capture.path.read_bytes()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "WRITE_FENCED"):
            self.hook("Stop")
        self.assertEqual(self.capture.path.read_bytes(), before)

    def append(self, *records: dict, path: Path | None = None, tail: str = "") -> None:
        with (path or self.transcript).open("a", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record) + "\n")
            handle.write(tail)

    def stored_bytes(self) -> bytes:
        return self.capture.path.read_bytes()

    def test_hook_keeps_only_allowed_fields_and_deduplicates(self) -> None:
        for _ in range(2):
            self.hook(
                "Stop",
                prompt=PRIVATE_TEXT,
                last_assistant_message=PRIVATE_TEXT,
                tool_input={"command": PRIVATE_TEXT},
            )
        events = self.capture.status("claude", "s-1")["events"]
        self.assertEqual([e["event"] for e in events], ["Stop"])
        self.assertNotIn(PRIVATE_TEXT.encode(), self.stored_bytes())

    def test_hook_from_another_workspace_is_ignored(self) -> None:
        other = self.base / "other"
        other.mkdir()
        git(other, "init", "-q")
        MEMORY.Store.init(other)
        payload = {"hook_event_name": "Stop", "session_id": "s-2", "cwd": str(other)}
        result = CAPTURE.run_hook("claude", json.dumps(payload), root=self.root)
        self.assertEqual(result["outcome"], "ignored")
        self.assertEqual(self.capture.sessions(), [])
        self.assertEqual(CAPTURE.Capture.open(other).sessions(), [])

    def test_hook_failure_never_raises(self) -> None:
        self.capture.path.write_bytes(b"not a database")
        payload = {
            "hook_event_name": "Stop",
            "session_id": "s-1",
            "cwd": str(self.root),
        }
        result = CAPTURE.run_hook("claude", json.dumps(payload), root=self.root)
        self.assertEqual(result["outcome"], "failed")

    def test_a_hot_journal_stops_capture_and_is_named(self) -> None:
        self.hook("Stop")
        script = (
            "import os, sqlite3\n"
            f"c = sqlite3.connect({str(self.capture.path)!r}, isolation_level=None)\n"
            "c.execute('pragma cache_size=1')\n"
            "c.execute('begin immediate')\n"
            "c.execute('create table filler (body text)')\n"
            "c.executemany('insert into filler values (?)',"
            " [('x' * 512,) for _ in range(4000)])\n"
            "os._exit(9)\n"
        )
        subprocess.run([sys.executable, "-c", script], check=False)
        journal = Path(str(self.capture.path) + "-journal")
        self.assertTrue(journal.exists())
        before = (self.capture.path.read_bytes(), journal.read_bytes())
        payload = {
            "hook_event_name": "Stop",
            "session_id": "s-1",
            "cwd": str(self.root),
        }
        with contextlib.redirect_stderr(io.StringIO()) as err:
            result = CAPTURE.run_hook("claude", json.dumps(payload), root=self.root)
        self.assertEqual(
            result, {"outcome": "failed", "error": "MEMORY_RECOVERY_REQUIRED"}
        )
        self.assertIn("recover --file sessions.sqlite3", err.getvalue())
        self.assertEqual((self.capture.path.read_bytes(), journal.read_bytes()), before)

    def test_no_capture_store_is_created_while_fenced(self) -> None:
        directory = self.capture.path.parent
        self.capture.path.unlink()
        MEMORY.move_state(directory, "maintenance")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "WRITE_FENCED"):
            CAPTURE.Capture.open(self.root)
        self.assertFalse(os.path.lexists(self.capture.path))

    def test_an_empty_capture_file_is_not_initialized_while_fenced(self) -> None:
        self.capture.path.unlink()
        self.capture.path.write_bytes(b"")
        MEMORY.move_state(self.capture.path.parent, "maintenance")
        with self.assertRaisesRegex(MEMORY.MemoryError_, "WRITE_FENCED"):
            CAPTURE.Capture.open(self.root)
        self.assertEqual(self.capture.path.read_bytes(), b"")

    def test_a_hook_on_a_fenced_store_names_the_code(self) -> None:
        MEMORY.move_state(self.capture.path.parent, "maintenance")
        payload = {
            "hook_event_name": "Stop",
            "session_id": "s-1",
            "cwd": str(self.root),
        }
        with contextlib.redirect_stderr(io.StringIO()):
            result = CAPTURE.run_hook("claude", json.dumps(payload), root=self.root)
        self.assertEqual(result, {"outcome": "failed", "error": "WRITE_FENCED"})

    def antigravity(self, event: str = "SessionStart", **fields) -> dict:
        other = self.base / "other"
        other.mkdir(exist_ok=True)
        git(other, "init", "-q")
        transcript = self.antigravity_home / "antigravity-cli" / "c-1.jsonl"
        transcript.parent.mkdir(parents=True, exist_ok=True)
        transcript.touch()
        return {
            "conversationId": "c-1",
            "hookEventName": event,
            # Another workspace first: selection must not take the first entry.
            "workspacePaths": [str(other), str(self.root)],
            "cwd": str(self.root),
            "transcriptPath": str(transcript),
            "modelName": "model-x",
            "lastUserInput": PRIVATE_TEXT,
        } | fields

    def test_antigravity_envelope_maps_fields_and_keeps_no_prompt_text(self) -> None:
        payload = self.antigravity("PreToolUse", toolCall={"id": "t-9", "args": {}})
        envelope = CAPTURE.antigravity_envelope(payload, self.root, surface="cli")
        self.assertEqual(envelope["session_id"], "c-1")
        self.assertEqual(envelope["workspace"], str(self.root))
        self.assertEqual(envelope["provider_surface"], "cli")
        self.assertEqual(envelope["tool_call_id"], "t-9")
        self.assertTrue(envelope["transcript_path"].endswith("c-1.jsonl"))
        self.assertIsNone(envelope["exit_status"])
        self.assertIn("exit_status", envelope["unobserved"])
        self.assertNotIn(PRIVATE_TEXT, json.dumps(envelope))
        for fields in (
            {"workspacePaths": [str(self.base / "other")]},
            {"workspacePaths": [str(self.root), str(self.root / ".")]},
            {"cwd": str(self.base / "other")},
        ):
            with self.subTest(fields=fields):
                self.assertIsNone(
                    CAPTURE.antigravity_envelope(self.antigravity(**fields), self.root)
                )
        outside = self.antigravity(transcriptPath=str(self.claude_file("x.jsonl")))
        self.assertIsNone(
            CAPTURE.antigravity_envelope(outside, self.root)["transcript_path"]
        )
        link = self.antigravity_home / "antigravity-cli" / "link.jsonl"
        link.symlink_to(self.antigravity_home / "antigravity-cli" / "c-1.jsonl")
        linked = self.antigravity(transcriptPath=str(link))
        self.assertIsNone(
            CAPTURE.antigravity_envelope(linked, self.root)["transcript_path"]
        )
        # A subdirectory of the workspace resolves to its canonical root.
        (self.root / "sub").mkdir()
        nested = self.antigravity(workspacePaths=[str(self.root / "sub")])
        self.assertEqual(
            CAPTURE.antigravity_envelope(nested, self.root)["workspace"], str(self.root)
        )

    def test_antigravity_hook_records_lifecycle_rows_only(self) -> None:
        text = json.dumps(self.antigravity())
        self.assertEqual(
            CAPTURE.run_hook("antigravity", text, root=self.root)["outcome"], "recorded"
        )
        ignored = json.dumps(self.antigravity("PreToolUse"))
        self.assertEqual(
            CAPTURE.run_hook("antigravity", ignored, root=self.root)["outcome"],
            "ignored",
        )
        for event in ("PostInvocation", "Stop"):
            text = json.dumps(self.antigravity(event))
            self.assertEqual(
                CAPTURE.run_hook("antigravity", text, root=self.root)["outcome"],
                "recorded",
            )
        for event in ("PostToolUse", "PreInvocation", "SessionEnd", "AfterAgent"):
            text = json.dumps(self.antigravity(event))
            self.assertEqual(
                CAPTURE.run_hook("antigravity", text, root=self.root)["outcome"],
                "ignored",
            )
        events = self.capture.status("antigravity", "c-1")["events"]
        self.assertEqual(
            sorted(e["event"] for e in events),
            ["PostInvocation", "SessionStart", "Stop"],
        )
        # Stop ends a turn, not the session: the session is never marked ended.
        (session,) = [
            s for s in self.capture.sessions() if s["provider"] == "antigravity"
        ]
        self.assertFalse(session["ended"])
        self.assertNotIn(PRIVATE_TEXT.encode(), self.stored_bytes())

    def test_claude_and_codex_ignore_an_antigravity_event(self) -> None:
        for provider in ("claude", "codex"):
            payload = {
                "hook_event_name": "PostInvocation",
                "session_id": "s-" + provider,
                "cwd": str(self.root),
            }
            self.assertEqual(
                CAPTURE.run_hook(provider, json.dumps(payload), root=self.root)[
                    "outcome"
                ],
                "ignored",
            )

    def test_antigravity_rows_keep_structure_and_no_content(self) -> None:
        line = json.dumps(
            {
                "type": "message",
                "timestamp": "2026-12-11T00:00:00Z",
                "text": PRIVATE_TEXT,
            }
        ).encode()
        shape = CAPTURE.describe("antigravity", line)
        self.assertEqual(shape["kind"], "message")
        self.assertIsNone(shape["tool"])
        self.assertIsNone(shape["error"])
        self.assertEqual(CAPTURE.select("antigravity", line), [])

    def test_transcript_outside_the_provider_session_directory_is_never_read(
        self,
    ) -> None:
        outside = self.base / "credentials.json"
        outside.write_text(json.dumps({"type": "service_account"}) + "\n")
        linked = self.claude_home / "projects" / "repo" / "linked.jsonl"
        linked.symlink_to(outside)
        for path in (outside, linked, self.codex_file("rollout.jsonl")):
            with self.subTest(path=path.name):
                self.hook("SessionStart", session_id="s-x", transcript_path=str(path))
                self.capture.scan()
                status = self.capture.status("claude", "s-x")
                self.assertEqual(
                    (status["transcript_path"], status["completeness"]),
                    (None, "unavailable"),
                )
        self.assertNotIn(b"service_account", self.stored_bytes())

    def test_line_fields_that_are_not_identifiers_are_never_stored(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(
            {
                "type": PRIVATE_TEXT,
                "timestamp": "password=hunter2",
                "message": {"content": [{"type": "tool_use", "name": PRIVATE_TEXT}]},
            },
            {"type": "user", "timestamp": "2026-11-18T09:40:18.123Z"},
        )
        self.capture.scan()
        records = self.capture.status("claude", "s-1")["records"]
        self.assertEqual(
            [(r["kind"], r["occurred_at"], r["tool"]) for r in records],
            [("other", None, "other"), ("user", "2026-11-18T09:40:18.123Z", None)],
        )
        for text in (PRIVATE_TEXT.encode(), b"hunter2"):
            self.assertNotIn(text, self.stored_bytes())

    def test_scan_records_structure_and_the_selected_prompt(self) -> None:
        # Q02: the visible prompt is selected content; structure is unchanged.
        self.hook("SessionStart", source="startup")
        self.append(
            {"type": "user", "message": {"content": PRIVATE_TEXT}},
            {
                "type": "assistant",
                "message": {"content": [{"type": "tool_use", "name": "Bash"}]},
            },
        )
        self.capture.scan()
        records = self.capture.status("claude", "s-1")["records"]
        self.assertEqual(
            [(r["kind"], r["tool"]) for r in records],
            [("user", None), ("assistant", "Bash")],
        )
        self.assertEqual(
            [
                (c["role"], c["selection"], c["text"])
                for c in self.capture.contents("claude", "s-1")
            ],
            [("prompt", "selected", PRIVATE_TEXT)],
        )

    def test_tool_failure_is_recorded_as_a_flag_and_selected_evidence(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(
            {
                "type": "user",
                "message": {
                    "content": [
                        {
                            "type": "tool_result",
                            "is_error": True,
                            "content": PRIVATE_TEXT,
                        }
                    ]
                },
            },
            {"type": "user", "message": {"content": [{"type": "tool_result"}]}},
            {"type": "assistant"},
        )
        rollout = self.codex_file("rollout-errors.jsonl")
        self.hook(
            "SessionStart",
            provider="codex",
            session_id="c-1",
            transcript_path=str(rollout),
        )
        self.append(
            {
                "type": "event_msg",
                "payload": {"type": "exec_command_end", "exit_code": 2},
            },
            {
                "type": "event_msg",
                "payload": {"type": "exec_command_end", "exit_code": 0},
            },
            path=rollout,
        )
        self.capture.scan()
        claude = [r["error"] for r in self.capture.status("claude", "s-1")["records"]]
        codex = [r["error"] for r in self.capture.status("codex", "c-1")["records"]]
        self.assertEqual((claude, codex), ([1, 0, None], [1, 0]))
        failed = self.capture.contents("claude", "s-1")[0]
        self.assertEqual(
            (failed["failure_class"], failed["selection"], failed["text"]),
            ("command_failed", "selected", PRIVATE_TEXT),
        )

    def test_partial_tail_waits_and_rescan_never_duplicates(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append({"type": "user"}, tail='{"type": "assist')
        self.capture.scan()
        status = self.capture.status("claude", "s-1")
        self.assertEqual(
            (len(status["records"]), status["completeness"]), (1, "partial")
        )
        with self.transcript.open("a", encoding="utf-8") as handle:
            handle.write('ant"}\r\n')
        self.capture.scan()
        self.capture.scan()
        self.assertEqual(len(self.capture.status("claude", "s-1")["records"]), 2)

    def test_scan_commits_in_bounded_batches(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(*({"type": "user"} for _ in range(5)))
        with mock.patch.object(CAPTURE, "SCAN_CHUNK_LIMIT", 20):
            self.capture.scan()
        self.assertEqual(len(self.capture.status("claude", "s-1")["records"]), 5)

    def test_a_line_longer_than_one_batch_is_reported_not_skipped(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append({"type": "user", "pad": "x" * 100})
        self.hook("SessionEnd", reason="exit")
        with mock.patch.object(CAPTURE, "SCAN_CHUNK_LIMIT", 20):
            self.capture.scan()
        status = self.capture.status("claude", "s-1")
        self.assertEqual((status["records"], status["completeness"]), ([], "partial"))
        self.assertTrue(status["oversized_line"])

    def test_session_end_alone_is_not_complete_and_resume_reopens(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append({"type": "user"})
        self.hook("SessionEnd", reason="exit")
        self.assertEqual(
            self.capture.status("claude", "s-1")["completeness"], "partial"
        )
        self.capture.scan()
        self.assertEqual(
            self.capture.status("claude", "s-1")["completeness"], "complete"
        )
        self.append({"type": "assistant"})
        self.assertEqual(
            self.capture.status("claude", "s-1")["completeness"], "partial"
        )
        self.capture.scan()
        self.hook("SessionStart", source="resume")
        self.assertEqual(
            self.capture.status("claude", "s-1")["completeness"], "partial"
        )

    def test_replaced_file_of_equal_size_is_not_complete(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append({"type": "user"})
        self.hook("SessionEnd", reason="exit")
        self.capture.scan()
        replacement = self.transcript.with_suffix(".new")
        replacement.write_bytes(self.transcript.read_bytes())
        replacement.replace(self.transcript)
        self.assertEqual(
            self.capture.status("claude", "s-1")["completeness"], "partial"
        )

    def test_crash_before_cursor_advance_replays_without_duplicates(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append({"type": "user"}, {"type": "user"})
        self.capture.scan()
        with self.capture._connect() as connection:
            connection.execute(
                "update capture_cursors set offset_or_revision = 0, head_digest = null"
            )
        self.capture.scan()
        status = self.capture.status("claude", "s-1")
        self.assertEqual((len(status["records"]), status["modified"]), (2, False))

    def test_rewritten_transcript_is_marked_modified(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append({"type": "user"})
        self.capture.scan()
        self.transcript.write_text(
            json.dumps({"type": "other"}) + "\n", encoding="utf-8"
        )
        self.capture.scan()
        status = self.capture.status("claude", "s-1")
        self.assertTrue(status["modified"])
        self.assertEqual(status["completeness"], "partial")

    def test_codex_ordinal_gap_is_reported(self) -> None:
        rollout = self.codex_file("rollout.jsonl")
        self.hook("SessionStart", provider="codex", transcript_path=str(rollout))
        self.append(
            {"type": "session_meta", "ordinal": 1, "payload": {}},
            {
                "type": "response_item",
                "ordinal": 3,
                "payload": {
                    "type": "function_call",
                    "name": "shell",
                    "arguments": PRIVATE_TEXT,
                },
            },
            path=rollout,
        )
        self.hook("SessionEnd", provider="codex", transcript_path=str(rollout))
        self.capture.scan()
        status = self.capture.status("codex", "s-1")
        self.assertEqual(status["ordinal_gaps"], 1)
        self.assertEqual(status["completeness"], "partial")
        self.assertEqual(status["records"][1]["kind"], "response_item/function_call")
        self.assertEqual(status["records"][1]["tool"], "shell")
        self.assertNotIn(PRIVATE_TEXT.encode(), self.stored_bytes())

    def test_missing_transcript_is_unavailable(self) -> None:
        self.hook("SessionStart", transcript_path=None)
        self.capture.scan()
        self.assertEqual(
            self.capture.status("claude", "s-1")["completeness"], "unavailable"
        )

    def test_forgotten_session_is_never_captured_again(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append({"type": "user"})
        self.capture.scan()
        moved = self.claude_file("s-1-moved.jsonl")
        self.append({"type": "user"}, path=moved)
        self.hook("Stop", transcript_path=str(moved))
        self.capture.scan()
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
            self.capture.forget("claude", "s-1", owner="platform", approval_ref=" ")
        self.capture.forget("claude", "s-1", owner="platform", approval_ref="user")
        self.assertEqual(self.hook("Stop")["outcome"], "ignored")
        self.capture.scan()
        self.assertEqual(self.capture.sessions(), [])
        with self.capture._connect() as connection:
            for table in (
                "events",
                "capture_cursors",
                "session_relations",
                "sessions",
            ):
                self.assertEqual(
                    connection.execute(f"select count(*) from {table}").fetchone()[0], 0
                )

    def test_scan_after_forget_writes_nothing(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append({"type": "user"})
        self.capture.forget("claude", "s-1", owner="platform", approval_ref="user")
        self.assertEqual(
            self.capture._scan_file("claude", "s-1", str(self.transcript)), "forgotten"
        )
        with self.capture._connect() as connection:
            self.assertEqual(
                connection.execute("select count(*) from events").fetchone()[0], 0
            )

    def test_forgetting_one_session_keeps_another_on_the_same_file(self) -> None:
        self.hook("SessionStart", source="startup")
        self.hook("SessionStart", session_id="s-2", source="startup")
        self.append({"type": "user"})
        self.capture.scan()
        self.capture.forget("claude", "s-1", owner="platform", approval_ref="user")
        self.assertEqual(len(self.capture.status("claude", "s-2")["records"]), 1)
        self.capture.forget("claude", "S-2", owner="platform", approval_ref="user")
        self.assertEqual(len(self.capture.status("claude", "s-2")["records"]), 1)

    def test_subagent_transcript_is_its_own_cursor_and_can_be_forgotten(self) -> None:
        agent = self.claude_file("agent.jsonl")
        self.append({"type": "assistant"}, path=agent)
        self.hook("SessionStart", source="startup")
        self.hook("SubagentStop", agent_id="a-1", agent_transcript_path=str(agent))
        self.capture.scan()
        sessions = {(s["provider"], s["session_id"]) for s in self.capture.sessions()}
        self.assertEqual(sessions, {("claude", "s-1"), ("claude", "s-1/agent/a-1")})
        child = "s-1/agent/a-1"
        self.assertEqual(len(self.capture.status("claude", child)["records"]), 1)
        self.capture.forget("claude", child, owner="platform", approval_ref="user")
        self.hook("SubagentStop", agent_id="a-1", agent_transcript_path=str(agent))
        self.assertEqual({s["session_id"] for s in self.capture.sessions()}, {"s-1"})

    def test_subagent_start_is_one_parent_pointer_row(self) -> None:
        """A child's start keeps its agent id only, on the parent."""
        self.hook("SessionStart", source="startup")
        outcomes = [
            self.hook(
                "SubagentStart",
                agent_id="a-1",
                agent_type="Explore",
                prompt=PRIVATE_TEXT,
            )["outcome"]
            for _ in range(2)
        ]
        self.assertEqual(outcomes, ["recorded", "duplicate"])
        self.capture.forget(
            "claude", "s-1/agent/a-2", owner="platform", approval_ref="u"
        )
        for agent in (
            {},
            {"agent_id": ""},
            {"agent_id": "../a"},
            {"agent_id": "x/agent/y"},
            {"agent_id": "a-2"},
        ):
            with self.subTest(agent=agent):
                self.assertEqual(
                    self.hook("SubagentStart", **agent)["outcome"], "ignored"
                )
        starts = [
            event["detail"]
            for event in self.capture.status("claude", "s-1")["events"]
            if event["event"] == "SubagentStart"
        ]
        self.assertEqual(starts, ["a-1"])
        stamps = [
            event["captured_at"]
            for event in self.capture.status("claude", "s-1")["events"]
            if event["event"] == "SubagentStart"
        ]
        self.assertRegex(stamps[0], r"T\d{2}:\d{2}:\d{2}\.\d{3}\+00:00$")
        self.assertEqual({s["session_id"] for s in self.capture.sessions()}, {"s-1"})
        self.assertNotIn(PRIVATE_TEXT.encode(), self.stored_bytes())

    def test_forgetting_a_child_removes_its_start_pointer(self) -> None:
        self.hook("SessionStart", source="startup")
        self.hook("SubagentStart", agent_id="a-1")
        self.hook("SubagentStart", agent_id="a-3")
        self.capture.forget(
            "claude", "s-1/agent/a-1", owner="platform", approval_ref="u"
        )
        starts = [
            event["detail"]
            for event in self.capture.status("claude", "s-1")["events"]
            if event["event"] == "SubagentStart"
        ]
        self.assertEqual(starts, ["a-3"])

    def test_cli_hook_reads_stdin_and_prints_nothing(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "-I",  # as the hooks start it
                str(ROOT / "scripts/session_capture.py"),
                "--root",
                str(self.root),
                "hook",
                "--provider",
                "claude",
            ],
            input=json.dumps(
                {"hook_event_name": "Stop", "session_id": "s-9", "cwd": str(self.root)}
            ),
            capture_output=True,
            text=True,
            cwd=self.root,
            timeout=30,
        )
        self.assertEqual((result.returncode, result.stdout), (0, ""))
        self.assertEqual([s["session_id"] for s in self.capture.sessions()], ["s-9"])


class SelectedContentTest(unittest.TestCase):
    """Q02/D10 selected content: redacted, abridged, bounded, expiring."""

    setUp = SessionCaptureTest.setUp
    claude_file = SessionCaptureTest.claude_file
    hook = SessionCaptureTest.hook
    append = SessionCaptureTest.append
    stored_bytes = SessionCaptureTest.stored_bytes

    def contents(self):
        return self.capture.contents("claude", "s-1")

    @staticmethod
    def prompt(text, when=RECENT + "T09:00:00Z"):
        return {"type": "user", "timestamp": when, "message": {"content": text}}

    @staticmethod
    def answer(text, when=RECENT + "T09:00:01Z"):
        return {
            "type": "assistant",
            "timestamp": when,
            "message": {"content": [{"type": "text", "text": text}]},
        }

    @staticmethod
    def result(text, call="toolu_1", error=False, when=RECENT + "T09:00:02Z"):
        return {
            "type": "user",
            "timestamp": when,
            "message": {
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": call,
                        "is_error": error,
                        "content": text,
                    }
                ]
            },
        }

    def test_redaction_runs_on_the_whole_value_before_it_is_cut(self) -> None:
        secret = "sk-ant-" + "Q" * 40  # pragma: allowlist secret
        self.hook("SessionStart", source="startup")
        self.append(self.prompt("x" * 16370 + " " + secret + " mail a@b.example"))
        self.capture.scan()
        (row,) = self.contents()
        self.assertEqual((row["role"], row["selection"]), ("prompt", "selected"))
        self.assertLessEqual(len(row["text"].encode()), CAPTURE.SELECTED_LIMIT)
        self.assertTrue(row["truncated"])
        self.assertNotIn(b"sk-ant-", self.stored_bytes())
        self.assertNotIn(b"a@b.example", self.stored_bytes())

    def test_a_turn_keeps_its_final_response_and_abridges_earlier_ones(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(
            self.prompt("fix the link"),
            self.answer("draft " * 2000),
            self.answer("final answer"),
        )
        self.capture.scan()
        rows = {r["offset"]: r for r in self.contents()}
        first, second = sorted(o for o, r in rows.items() if r["role"] == "response")
        self.assertEqual(rows[first]["selection"], "summary")
        self.assertLessEqual(
            len(rows[first]["text"].encode()), CAPTURE.SUMMARY_TURN_LIMIT
        )
        self.assertEqual(
            (rows[second]["selection"], rows[second]["text"]),
            ("selected", "final answer"),
        )

    def test_tool_results_carry_call_ids_and_failure_classes(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(
            self.prompt("run it"),
            self.result(
                "Permission to use Bash with command ls has been denied.", "c1", True
            ),
            self.result(
                "PreToolUse:Edit hook error: [FAIL] BRIEF-MISSING: x", "c2", True
            ),
            self.result("Exit code 1\nboom", "c3", True),
            self.result("ok output", "c4", False),
        )
        self.capture.scan()
        results = [r for r in self.contents() if r["role"] == "tool_result"]
        self.assertEqual(
            [(r["call_id"], r["failure_class"], r["selection"]) for r in results],
            [
                ("c1", "permission_denied", "selected"),
                ("c2", "hook_rejected", "selected"),
                ("c3", "command_failed", "selected"),
                ("c4", None, "summary"),
            ],
        )
        records = self.capture.status("claude", "s-1")["records"]
        self.assertIn("permission_denied", [r["failure_class"] for r in records])

    def test_hidden_reasoning_and_tool_arguments_are_never_stored(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(
            {
                "type": "assistant",
                "message": {
                    "content": [
                        {"type": "thinking", "thinking": "hidden-thought-text"},
                        {
                            "type": "tool_use",
                            "name": "Bash",
                            "input": {"command": "argument-text"},
                        },
                    ]
                },
            },
            {
                "type": "user",
                "isMeta": True,
                "message": {"content": "injected-meta-text"},
            },
        )
        self.capture.scan()
        self.assertEqual(self.contents(), [])
        for text in (b"hidden-thought-text", b"argument-text", b"injected-meta-text"):
            self.assertNotIn(text, self.stored_bytes())

    def test_redelivery_stores_each_line_once(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(self.prompt("same"), self.prompt("same"))
        for _ in range(2):
            self.capture.scan()
        self.assertEqual(len(self.contents()), 2)

    def test_content_expires_at_30_days_and_metadata_at_90(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(
            self.prompt("old prompt", "2026-08-01T00:00:00Z"),
            self.result("ok output", "c9", False, "2026-08-01T00:00:01Z"),
        )
        self.capture.scan()
        self.capture.expire(
            now=CAPTURE.dt.datetime(2026, 9, 5, tzinfo=CAPTURE.dt.timezone.utc)
        )
        before = CAPTURE.dt.datetime(2026, 9, 5, tzinfo=CAPTURE.dt.timezone.utc)
        self.assertEqual(
            [
                r["selection"]
                for r in self.capture.contents("claude", "s-1", now=before)
            ],
            ["summary"],
        )
        later = CAPTURE.dt.datetime.now(CAPTURE.dt.timezone.utc) + CAPTURE.dt.timedelta(
            days=91
        )
        self.capture.expire(now=later)
        self.assertEqual(self.capture.sessions(), [])
        self.capture.scan()
        self.assertNotIn(b"old prompt", self.stored_bytes())

    def test_a_read_never_returns_expired_content_before_any_sweep(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(
            self.prompt("kept prompt", "2026-11-18T09:00:00Z"),
            self.result("boom", "c1", True, "2026-11-18T09:00:02Z"),
        )
        self.capture.scan()
        edge = CAPTURE.dt.datetime(
            2026, 12, 18, 9, 0, 0, tzinfo=CAPTURE.dt.timezone.utc
        )
        step = CAPTURE.dt.timedelta(seconds=1)

        def texts(now):
            return [r["text"] for r in self.capture.contents("claude", "s-1", now=now)]

        def failure(now):
            records = self.capture.status("claude", "s-1", now=now)["records"]
            return [(r["failure_class"], r["call_id"]) for r in records if r["error"]]

        self.assertEqual(texts(edge - step), ["kept prompt", "boom"])
        self.assertEqual(texts(edge), ["boom"])
        self.assertEqual(texts(edge + step), ["boom"])
        self.assertEqual(texts(edge + 2 * step), [])
        # the result expires with the same 30 days, two seconds later
        self.assertEqual(failure(edge), [("command_failed", "c1")])
        self.assertEqual(failure(edge + 2 * step), [(None, None)])
        with self.capture._connect() as connection:
            stored = sum(
                len(CAPTURE._parts(*row))
                for row in connection.execute(
                    "select selected_content, summary from events"
                )
            )
        self.assertEqual(stored, 2)  # nothing was swept

    def test_a_session_past_its_metadata_days_is_not_read_before_any_sweep(
        self,
    ) -> None:
        self.hook("SessionStart", source="startup")
        self.append(self.prompt("far prompt", "2030-01-01T00:00:00Z"))
        self.capture.scan()
        with self.capture._connect() as connection:
            first = connection.execute(
                "select json_extract(extensions, '$.k8s.first_seen') from sessions"
            ).fetchone()[0]
        start = CAPTURE.dt.datetime.fromisoformat(first)
        last = start + CAPTURE.dt.timedelta(days=CAPTURE.METADATA_DAYS)
        second = CAPTURE.dt.timedelta(seconds=1)
        # The future source time no longer extends the content: it expires with
        # the 30 days from capture, well before the metadata days end.
        selected = start + CAPTURE.dt.timedelta(days=CAPTURE.SELECTED_DAYS)
        hour = CAPTURE.dt.timedelta(hours=1)
        self.assertEqual(
            len(self.capture.contents("claude", "s-1", now=selected - hour)), 1
        )
        self.assertEqual(self.capture.contents("claude", "s-1", now=last), [])
        self.assertEqual(len(self.capture.sessions(now=last - second)), 1)
        self.assertEqual(self.capture.sessions(now=last), [])
        self.capture.status("claude", "s-1", now=last - second)
        with self.assertRaisesRegex(CAPTURE.memory.MemoryError_, "MEMORY_NOT_FOUND"):
            self.capture.status("claude", "s-1", now=last)

    def test_a_future_source_time_never_extends_the_content_days(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(self.prompt("future prompt", "2030-01-01T00:00:00Z"))
        self.capture.scan()
        with self.capture._connect() as connection:
            first = connection.execute(
                "select json_extract(extensions, '$.k8s.first_seen') from sessions"
            ).fetchone()[0]
        edge = CAPTURE.dt.datetime.fromisoformat(first) + CAPTURE.dt.timedelta(
            days=CAPTURE.SELECTED_DAYS
        )
        hour = CAPTURE.dt.timedelta(hours=1)
        self.assertEqual(
            len(self.capture.contents("claude", "s-1", now=edge - hour)), 1
        )
        self.assertEqual(self.capture.contents("claude", "s-1", now=edge + hour), [])

    def test_a_full_body_store_records_a_gap_not_the_text(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(self.prompt("first"), self.prompt("second"))
        with mock.patch.object(CAPTURE, "BODY_STORE_LIMIT", 5):
            self.capture.scan()
        rows = self.contents()
        self.assertEqual(
            [(r["selection"], r["gap"]) for r in rows][-1], ("gap", "capacity")
        )
        self.assertNotIn(b"second", self.stored_bytes())


class SharedCoreTest(unittest.TestCase):
    """Storage revision 3: the tables are the shared core with typed observations."""

    setUp = SessionCaptureTest.setUp
    claude_file = SessionCaptureTest.claude_file
    codex_file = SessionCaptureTest.codex_file
    hook = SessionCaptureTest.hook
    append = SessionCaptureTest.append

    SESSION_COLUMNS = [
        "session_key",
        "provider",
        "provider_surface",
        "session_id",
        "origin_id",
        "provider_version",
        "parser_version",
        "completeness",
        "lineage_observations",
        "terminal_event_id",
        "field_observations",
        "metadata_expires_at",
        "withdrawn_at",
        "extensions",
    ]
    EVENT_COLUMNS = [
        "event_id",
        "provider",
        "provider_surface",
        "model_name",
        "model_provider",
        "session_key",
        "session_id",
        "agent_id",
        "task_id",
        "request_revision",
        "occurrence_id",
        "native_kind",
        "kind",
        "provider_version",
        "parser_version",
        "occurred_at",
        "observed_at",
        "sequence",
        "source_cursor",
        "outcome_subject_kind",
        "outcome_subject_id",
        "native_status",
        "outcome",
        "exit_code",
        "field_observations",
        "selected_content",
        "summary",
        "content_expires_at",
        "metadata_expires_at",
        "extensions",
    ]

    def rows(self, sql: str, *args) -> list[dict]:
        with self.capture._connect() as connection:
            connection.row_factory = sqlite3.Row
            return [dict(row) for row in connection.execute(sql, args)]

    def lines(self) -> list[dict]:
        return self.rows(
            "select * from events where kind = 'transcript_line'"
            " order by json_extract(source_cursor, '$.offset_or_revision')"
        )

    @staticmethod
    def failed_result(call: str = "c1") -> dict:
        return {
            "type": "user",
            "message": {
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": call,
                        "is_error": True,
                        "content": "boom",
                    }
                ]
            },
        }

    RECEIPT_TIME = "2026-12-11T00:00:00+00:00"

    def admit(self, task: str, revision) -> dict:
        return {
            "task_id": task,
            "request_revision": revision,
            "source_ref": f"receipt-{task}",
            "observed_at": self.RECEIPT_TIME,
        }

    def payload(self, event: str, **fields) -> dict:
        return {
            "hook_event_name": event,
            "session_id": "s-1",
            "cwd": str(self.root),
        } | fields

    def test_tables_are_exactly_the_shared_core(self) -> None:
        self.assertEqual(
            CAPTURE.CAPTURE_TABLES,
            {
                "meta",
                "sessions",
                "events",
                "capture_cursors",
                "session_relations",
                "forgotten",
            },
        )
        columns = {
            table: [row["name"] for row in self.rows(f"pragma table_info({table})")]
            for table in ("sessions", "events", "capture_cursors", "session_relations")
        }
        self.assertEqual(columns["sessions"], self.SESSION_COLUMNS)
        self.assertEqual(columns["events"], self.EVENT_COLUMNS)
        self.assertEqual(
            columns["capture_cursors"],
            [
                "provider",
                "session_key",
                "session_id",
                "source_identity",
                "source_format",
                "offset_or_revision",
                "head_digest",
                "observed_generation",
                "extensions",
            ],
        )
        self.assertEqual(CAPTURE.SCHEMA_VERSION, 3)

    def test_a_hook_event_id_is_the_digest_of_its_old_primary_key(self) -> None:
        for _ in range(2):
            self.hook("Stop")
        (row,) = self.rows("select * from events")
        self.assertEqual(
            row["event_id"], CAPTURE._digest("claude", "s-1", "Stop", "", 0)
        )
        self.assertEqual(
            (row["kind"], row["native_kind"], row["parser_version"]),
            ("lifecycle", "Stop", CAPTURE.PARSER_VERSION),
        )

    def test_one_session_keeps_each_task_and_revision_binding(self) -> None:
        bindings = [
            ("SessionStart", self.admit("task-a", 1)),
            ("PreCompact", self.admit("task-a", 2)),
            ("Stop", self.admit("task-b", "r7")),
            ("SessionEnd", None),
        ]
        for event, admission in bindings:
            self.capture.hook("claude", self.payload(event), admission)
        events = self.capture.status("claude", "s-1")["events"]
        self.assertEqual(
            [(e["event"], e["task_id"], e["request_revision"]) for e in events],
            [
                ("SessionStart", "task-a", 1),
                ("PreCompact", "task-a", 2),
                ("Stop", "task-b", "r7"),
                ("SessionEnd", None, None),
            ],
        )
        rows = self.rows("select field_observations from events order by rowid")
        bound, unbound = (json.loads(rows[i]["field_observations"]) for i in (0, 3))
        self.assertEqual(bound["task_id"]["status"], "observed")
        (receipt,) = bound["task_id"]["evidence_refs"]
        self.assertEqual(
            (receipt["kind"], receipt["source_ref"], receipt["observed_at"]),
            ("workspace_admission", "receipt-task-a", self.RECEIPT_TIME),
        )
        self.assertEqual(
            (unbound["task_id"]["status"], unbound["task_id"]["reason"]),
            ("unobserved", "no_task_binding_in_source"),
        )
        # The session row never takes a single latest task.
        self.assertNotIn("task_id", self.SESSION_COLUMNS)
        outcome = self.capture.hook(
            "claude", self.payload("Stop"), self.admit("task-b", "r7")
        )
        self.assertEqual(outcome["outcome"], "duplicate")

    def test_an_admission_needs_its_receipt_reference(self) -> None:
        for name, admission in {
            "no receipt": {"task_id": "task-a", "request_revision": 1},
            "no time": {"task_id": "task-a", "source_ref": "receipt-1"},
            "bad time": self.admit("task-a", 1) | {"observed_at": "yesterday"},
            "bad receipt": self.admit("task-a", 1) | {"source_ref": ""},
        }.items():
            with self.subTest(name):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
                    self.capture.hook("claude", self.payload("Stop"), admission)
        self.assertEqual(self.rows("select * from events"), [])

    def test_a_native_child_agent_makes_one_edge_and_no_id_makes_none(self) -> None:
        agent = self.claude_file("agent.jsonl")
        self.append({"type": "assistant"}, path=agent)
        self.hook("SessionStart", source="startup")
        outcomes = [self.hook("SubagentStart", agent_id="a-1")["outcome"] for _ in "ab"]
        self.assertEqual(outcomes, ["recorded", "duplicate"])
        (edge,) = self.rows("select * from session_relations")
        self.assertEqual(
            (
                edge["relation_kind"],
                edge["parent_session_key"],
                edge["parent_session_id"],
                edge["child_agent_id"],
                edge["child_session_key"],
                edge["child_session_id"],
            ),
            ("native_parent_child", "claude:s-1", "s-1", "a-1", None, None),
        )
        self.hook("SubagentStop", agent_id="a-1", agent_transcript_path=str(agent))
        self.hook("SubagentStop", agent_id="a-1", agent_transcript_path=str(agent))
        (edge,) = self.rows("select * from session_relations")
        self.assertEqual(edge["child_session_key"], "claude:s-1/agent/a-1")
        self.assertEqual(len(json.loads(edge["evidence_refs"])), 2)
        # No native agent ID, no edge: the stop is recorded, the start is ignored.
        self.hook("SubagentStop", agent_transcript_path=str(agent))
        self.assertEqual(self.hook("SubagentStart")["outcome"], "ignored")
        self.assertEqual(len(self.rows("select * from session_relations")), 1)
        self.hook("SubagentStart", agent_id="a-2")
        self.assertEqual(len(self.rows("select * from session_relations")), 2)
        sessions = {
            row["session_key"]: json.loads(row["lineage_observations"])
            for row in self.rows("select * from sessions")
        }
        self.assertEqual(sessions["claude:s-1"]["children"]["status"], "partial")
        self.assertEqual(
            sessions["claude:s-1/agent/a-1"]["parent"]["status"], "observed"
        )
        # Zero edges is a coverage gap, never "root" or "no children".
        self.hook("SessionStart", session_id="s-2")
        self.assertEqual(
            sessions["claude:s-1"]["parent"],
            {
                "status": "unobserved",
                "reason": "no_parent_in_source",
                "evidence_refs": [],
            },
        )
        lone = {
            row["session_key"]: json.loads(row["lineage_observations"])
            for row in self.rows("select * from sessions")
        }["claude:s-2"]
        self.assertEqual(lone["children"]["reason"], "no_subagent_event_observed")

    def test_forgetting_a_child_removes_its_edge_and_keeps_the_marker(self) -> None:
        agent = self.claude_file("agent.jsonl")
        self.hook("SessionStart")
        self.hook("SubagentStop", agent_id="a-1", agent_transcript_path=str(agent))
        self.capture.forget(
            "claude", "s-1/agent/a-1", owner="platform", approval_ref="user"
        )
        self.assertEqual(self.rows("select * from session_relations"), [])
        self.assertEqual(len(self.rows("select * from forgotten")), 1)
        (parent,) = self.rows("select * from sessions")
        self.assertEqual(
            json.loads(parent["lineage_observations"])["children"]["status"],
            "unobserved",
        )

    def test_failed_result_stop_and_missing_value_carry_different_metadata(
        self,
    ) -> None:
        self.hook("SessionStart", source="startup")
        self.append(self.failed_result("c1"), {"type": "user"})
        self.hook("Stop")
        self.capture.scan()
        failed, plain = self.lines()
        self.assertEqual(
            (
                failed["outcome_subject_kind"],
                failed["outcome_subject_id"],
                failed["native_status"],
                failed["outcome"],
                failed["exit_code"],
            ),
            ("tool_call", "c1", "is_error:true", "failed", None),
        )
        stop = [
            r for r in self.rows("select * from events") if r["native_kind"] == "Stop"
        ]
        for row in (plain, stop[0]):
            self.assertEqual(
                (row["outcome"], row["outcome_subject_kind"], row["exit_code"]),
                (None, None, None),
            )
        observed = {
            name: json.loads(row["field_observations"])
            for name, row in (("failed", failed), ("plain", plain), ("stop", stop[0]))
        }
        self.assertEqual(observed["failed"]["outcome"]["status"], "observed")
        self.assertEqual(
            observed["failed"]["outcome"]["evidence_refs"][0]["kind"],
            "native_transcript",
        )
        self.assertEqual(
            observed["plain"]["outcome"]["reason"], "no_failure_marker_in_source"
        )
        self.assertEqual(
            observed["stop"]["outcome"]["reason"], "no_status_in_hook_payload"
        )
        for each in observed.values():
            self.assertEqual(each["exit_code"]["status"], "unobserved")
        (session,) = self.rows("select * from sessions")
        self.assertIsNone(session["terminal_event_id"])
        self.assertEqual(
            json.loads(session["field_observations"])["terminal_event_id"]["reason"],
            "no_terminal_status_observed",
        )

    def test_a_codex_command_end_keeps_its_real_code_for_the_command_only(self) -> None:
        rollout = self.codex_file("rollout-exit.jsonl")
        self.hook("SessionStart", provider="codex", transcript_path=str(rollout))
        self.append(
            {
                "type": "event_msg",
                "payload": {
                    "type": "exec_command_end",
                    "call_id": "k1",
                    "exit_code": 2,
                },
            },
            {
                "type": "event_msg",
                "payload": {
                    "type": "exec_command_end",
                    "call_id": "k2",
                    "exit_code": 0,
                },
            },
            {"type": "event_msg", "payload": {"type": "exec_command_end"}},
            path=rollout,
        )
        self.capture.scan()
        failed, ok, missing = self.lines()
        self.assertEqual(
            (
                failed["outcome_subject_kind"],
                failed["outcome_subject_id"],
                failed["outcome"],
                failed["exit_code"],
            ),
            ("local_command", "k1", "failed", 2),
        )
        self.assertEqual(
            (failed["native_status"], ok["native_status"]), ("exit:2", "exit:0")
        )
        self.assertEqual((ok["outcome"], ok["exit_code"]), ("succeeded", 0))
        self.assertEqual((missing["outcome"], missing["exit_code"]), (None, None))
        self.assertEqual(
            json.loads(failed["field_observations"])["exit_code"]["status"], "observed"
        )
        self.assertEqual(
            json.loads(missing["field_observations"])["exit_code"]["reason"],
            "no_exit_code_in_source",
        )

    def test_metadata_stays_queryable_after_selected_content_expires(self) -> None:
        self.hook("SessionStart", source="startup")
        self.append(
            {"type": "user", "message": {"content": "keep until expiry"}},
            self.failed_result("c1"),
        )
        self.capture.scan()
        later = CAPTURE.dt.datetime.now(CAPTURE.dt.timezone.utc) + CAPTURE.dt.timedelta(
            days=CAPTURE.SELECTED_DAYS + 1
        )
        self.capture.expire(now=later)
        prompt, failed = self.lines()
        self.assertIsNone(prompt["selected_content"])
        self.assertIsNone(failed["selected_content"])
        self.assertEqual(self.capture.contents("claude", "s-1", now=later), [])
        self.assertEqual(
            (failed["outcome"], failed["outcome_subject_id"], failed["native_status"]),
            ("failed", "c1", "is_error:true"),
        )
        self.assertEqual(
            json.loads(failed["field_observations"])["outcome"]["status"], "observed"
        )
        self.assertEqual(len(self.capture.sessions(now=later)), 1)
        # Past the metadata days nothing is left to reuse as evidence.
        self.capture.expire(now=later + CAPTURE.dt.timedelta(days=61))
        self.assertEqual(self.rows("select * from events"), [])
        self.assertEqual(self.rows("select * from sessions"), [])

    def test_model_and_version_are_observed_only_when_the_line_carries_them(
        self,
    ) -> None:
        self.hook("SessionStart", source="startup")
        self.append(
            {
                "type": "assistant",
                "version": "2.1.9",
                "message": {"model": "claude-x", "content": []},
            },
            {"type": "user"},
        )
        self.capture.scan()
        carried, bare = self.lines()
        self.assertEqual(
            (carried["model_name"], carried["provider_version"]), ("claude-x", "2.1.9")
        )
        seen = json.loads(carried["field_observations"])
        for name in ("model_name", "provider_version"):
            self.assertEqual(seen[name]["status"], "observed")
            self.assertEqual(
                seen[name]["evidence_refs"][0]["kind"], "native_transcript"
            )
        self.assertEqual(
            (bare["model_name"], bare["provider_version"], bare["provider_surface"]),
            (None, None, None),
        )
        self.assertEqual(
            json.loads(bare["field_observations"])["model_provider"]["status"],
            "unobserved",
        )
        (session,) = self.rows("select * from sessions")
        self.assertEqual(session["provider_version"], "2.1.9")
        cursor = json.loads(carried["source_cursor"])
        self.assertEqual(
            (cursor["source_format"], cursor["offset_or_revision"]), ("jsonl", 0)
        )

    def test_each_childs_stop_is_its_own_event_and_edge_source(self) -> None:
        self.hook("SessionStart")
        for agent in ("a-1", "a-2", "a-1"):
            self.hook("SubagentStop", agent_id=agent)
        stops = self.rows(
            "select event_id, agent_id from events where native_kind = 'SubagentStop'"
        )
        self.assertEqual(sorted(row["agent_id"] for row in stops), ["a-1", "a-2"])
        owner = {row["event_id"]: row["agent_id"] for row in stops}
        edges = self.rows(
            "select child_agent_id, source_event_id from session_relations"
        )
        self.assertEqual(len(edges), 2)
        for edge in edges:
            self.assertEqual(owner[edge["source_event_id"]], edge["child_agent_id"])

    def test_forgetting_a_child_leaves_its_agent_id_only_in_the_marker(self) -> None:
        agent = self.claude_file("agent.jsonl")
        self.append({"type": "assistant"}, path=agent)
        child_id = "agent-child_id-77"
        self.hook("SessionStart")
        self.hook("SubagentStart", agent_id=child_id)
        self.hook("SubagentStop", agent_id=child_id, agent_transcript_path=str(agent))
        self.hook("Stop", agent_id=child_id)
        self.hook("Stop", agent_id="other-agent")
        self.capture.scan()
        self.capture.forget(
            "claude", f"s-1/agent/{child_id}", owner="platform", approval_ref="user"
        )
        self.assertEqual(
            self.rows("select * from events where agent_id = ?", child_id), []
        )
        self.assertEqual(self.rows("select * from session_relations"), [])
        self.assertEqual(
            self.rows(
                "select * from capture_cursors where session_key like '%/agent/%'"
            ),
            [],
        )
        # The forgotten marker is the one place the ID stays, so a later hook is refused.
        (marker,) = self.rows("select session_id from forgotten")
        self.assertEqual(marker["session_id"], f"s-1/agent/{child_id}")
        # Bytes: the marker row and its primary-key index copy, nothing else.
        data = self.capture.path.read_bytes()
        self.assertEqual(
            data.count(child_id.encode()), data.count(f"s-1/agent/{child_id}".encode())
        )
        self.assertLessEqual(data.count(child_id.encode()), 2)
        self.assertEqual(
            self.rows("select count(*) n from events where agent_id = 'other-agent'")[
                0
            ]["n"],
            1,
        )

    def test_expiry_keeps_the_cursor_so_an_expired_session_is_not_read_again(
        self,
    ) -> None:
        self.hook("SessionStart", source="startup")
        self.append({"type": "user", "message": {"content": "expired prompt"}})
        self.capture.scan()
        later = CAPTURE.dt.datetime.now(CAPTURE.dt.timezone.utc) + CAPTURE.dt.timedelta(
            days=CAPTURE.METADATA_DAYS + 1
        )
        self.capture.expire(now=later)
        self.assertEqual(self.rows("select * from events"), [])
        self.assertEqual(self.rows("select * from sessions"), [])
        self.assertEqual(len(self.rows("select * from capture_cursors")), 1)
        self.hook("SessionStart", source="resume")
        self.assertEqual(self.capture.scan(), {"claude:s-1": "scanned"})
        self.assertEqual(self.lines(), [])
        self.assertEqual(self.capture.contents("claude", "s-1"), [])
        self.assertNotIn(b"expired prompt", self.capture.path.read_bytes())

    def test_field_observations_shape_is_enforced(self) -> None:
        ref = CAPTURE._ref("native_event", "e1", "path", "2026-12-11T00:00:00+00:00")
        fields = CAPTURE.SESSION_FIELDS

        def entry(status, reason=None, refs=()):
            return {"status": status, "reason": reason, "evidence_refs": list(refs)}

        def full(**overrides):
            base = {name: entry("unobserved", "not_in_source") for name in fields}
            return base | overrides

        good = full(session_id=entry("observed", None, [ref]))
        CAPTURE.validate_observations(fields, good, {"session_id": "s"})
        CAPTURE.validate_observations(
            fields,
            full(provider_surface=entry("unsupported", "capability_checked")),
            {},
        )
        broken = {
            "observed without evidence": (
                full(session_id=entry("observed")),
                {"session_id": "s"},
            ),
            "observed with a null value": (good, {}),
            "non-observed with a value": (full(), {"session_id": "s"}),
            "non-observed without a reason": (
                full(session_id=entry("unobserved")),
                {},
            ),
            "reason that is not a code": (
                full(session_id=entry("unobserved", "Not A Code")),
                {},
            ),
            "unknown status": (full(session_id=entry("success", "x")), {}),
            "unknown evidence kind": (
                full(session_id=entry("observed", None, [ref | {"kind": "guess"}])),
                {"session_id": "s"},
            ),
            "missing key": ({k: v for k, v in good.items() if k != "session_id"}, {}),
            "extra key": (good | {"extra": entry("unobserved", "x")}, {}),
        }
        for name, (observations, values) in broken.items():
            with self.subTest(name):
                with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
                    CAPTURE.validate_observations(fields, observations, values)
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
            CAPTURE.build_observations(fields, {"session_id": "s"}, [], {})
        with self.assertRaisesRegex(MEMORY.MemoryError_, "MEMORY_SCHEMA"):
            CAPTURE.validate_lineage(
                {"parent": entry("observed"), "children": entry("partial", "x")}
            )


class CaptureBindingTest(unittest.TestCase):
    """D04A: an existing capture file is read and bound before anything is written."""

    setUp = SessionCaptureTest.setUp
    claude_file = SessionCaptureTest.claude_file

    def meta(self) -> dict[str, str]:
        with closing(
            sqlite3.connect(self.capture.path.as_uri() + "?mode=ro", uri=True)
        ) as c:
            return dict(c.execute("select key, value from meta"))

    def files(self) -> dict[str, bytes]:
        folder = self.capture.path.parent
        return {p.name: p.read_bytes() for p in sorted(folder.iterdir())}

    def tables(self, path: Path) -> list[str]:
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as c:
            return sorted(r[0] for r in c.execute("select name from sqlite_master"))

    def refuse(self) -> None:
        before = self.files()
        with self.assertRaisesRegex(CAPTURE.memory.MemoryError_, "MEMORY_UNAVAILABLE"):
            CAPTURE.Capture.open(self.root)
        self.assertEqual(self.files(), before)

    def test_a_foreign_database_is_refused_and_left_unchanged(self) -> None:
        self.capture.path.unlink()
        with closing(sqlite3.connect(self.capture.path)) as foreign:
            foreign.execute("pragma journal_mode=wal")
            foreign.execute("create table pages (id integer primary key, body text)")
            foreign.execute("insert into pages values (1, 'foreign page')")
            foreign.commit()
        tables = self.tables(self.capture.path)
        self.assertIn("pages", tables)
        self.refuse()
        self.assertEqual(self.tables(self.capture.path), tables)

    def test_another_purpose_is_refused_and_left_unchanged(self) -> None:
        with closing(sqlite3.connect(self.capture.path)) as connection:
            connection.execute(
                "update meta set value = 'workspace-memory' where key = 'store_purpose'"
            )
            connection.commit()
        self.refuse()

    def test_another_workspaces_capture_file_is_refused_and_left_unchanged(
        self,
    ) -> None:
        other = self.base / "other"
        other.mkdir()
        git(other, "init", "-q")
        MEMORY.Store.init(other)
        theirs = CAPTURE.Capture.open(other).path.read_bytes()
        self.capture.path.write_bytes(theirs)
        self.refuse()

    def test_an_absent_file_is_created_private_with_schema_and_identity(self) -> None:
        self.capture.path.unlink()
        capture = CAPTURE.Capture.open(self.root)
        self.assertEqual(stat.S_IMODE(capture.path.stat().st_mode), 0o600)
        self.assertEqual(
            self.meta(),
            {
                "schema_version": str(CAPTURE.SCHEMA_VERSION),
                "store_purpose": CAPTURE.CAPTURE_PURPOSE,
                "workspace_id": capture.workspace_id,
                "generation": "1",
            },
        )
        with closing(sqlite3.connect(capture.path)) as connection:
            names = {
                r[0]
                for r in connection.execute(
                    "select name from sqlite_master where type = 'table'"
                )
            }
            mode = connection.execute("pragma journal_mode").fetchone()[0]
        self.assertEqual(names, CAPTURE.CAPTURE_TABLES)
        self.assertEqual(mode, "delete")

    def test_an_empty_file_left_by_a_killed_creation_is_initialized(self) -> None:
        # A hook killed between creating the file and committing its schema
        # leaves an empty file; the next open initializes it under a lock.
        self.capture.path.unlink()
        self.capture.path.write_bytes(b"")
        CAPTURE.Capture.open(self.root)
        self.assertEqual(self.meta()["store_purpose"], "session-capture")
        self.assertLessEqual(
            set(CAPTURE.CAPTURE_TABLES), set(self.tables(self.capture.path))
        )

    def test_a_linked_capture_path_is_still_refused(self) -> None:
        target = self.base / "elsewhere.sqlite3"
        target.write_bytes(self.capture.path.read_bytes())
        self.capture.path.unlink()
        self.capture.path.symlink_to(target)
        with self.assertRaisesRegex(CAPTURE.memory.MemoryError_, "linked"):
            CAPTURE.Capture.open(self.root)


class SpoolTest(unittest.TestCase):
    """A failed or timed-out hook run leaves one content-free record."""

    SECRET = "prompt-secret-text"  # pragma: allowlist secret

    def test_codex_bounds_fit_the_session_end_timeout(self) -> None:
        """Codex runs SessionEnd for at most its registered timeout; the read and
        capture bounds must end first so a failure is still spooled."""

        adapter = (ROOT / ".codex/hooks/session-capture.sh").read_text()
        run = re.search(r"bound=\(timeout ([0-9.]+)\)", adapter)
        read = re.search(r"read_bound=\(timeout ([0-9.]+)\)", adapter)
        hooks = json.loads((ROOT / ".codex/hooks.json").read_text())["hooks"]
        limit = min(h["timeout"] for e in hooks["SessionEnd"] for h in e["hooks"])
        self.assertIsNotNone(run)
        self.assertIsNotNone(read)
        self.assertLess(float(run.group(1)) + float(read.group(1)), limit)

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="capture-spool-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q")
        MEMORY.Store.init(self.root)
        self.spool = self.root / ".workspace-memory" / "spool" / "capture"
        (self.root / "scripts").mkdir()
        self.stub = self.root / "scripts" / "session_capture.py"

    def run_adapter(self, provider: str, body: str, event: str = "Stop"):
        hooks = self.root / f".{provider}" / "hooks"
        hooks.mkdir(parents=True, exist_ok=True)
        adapter = hooks / "session-capture.sh"
        adapter.write_bytes(
            (ROOT / f".{provider}/hooks/session-capture.sh").read_bytes()
        )
        self.stub.write_text(body, encoding="utf-8")
        payload = json.dumps(
            {"hook_event_name": event, "prompt": self.SECRET, "session_id": "s-1"}
        )
        return subprocess.run(
            ["bash", str(adapter)],
            input=payload,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )

    def records(self) -> list[dict]:
        return [json.loads(p.read_text()) for p in sorted(self.spool.glob("*.json"))]

    def put(self, name: str, text: str, age_hours: float = 0) -> Path:
        self.spool.mkdir(mode=0o700, parents=True, exist_ok=True)
        when = CAPTURE.dt.datetime.now(CAPTURE.dt.timezone.utc) - CAPTURE.dt.timedelta(
            hours=age_hours
        )
        path = self.spool / name
        path.write_text(
            text
            or json.dumps(
                {
                    "provider": "claude",
                    "event": "Stop",
                    "status": 1,
                    "at": when.isoformat(timespec="seconds"),
                }
            ),
            encoding="utf-8",
        )
        return path

    def test_a_failed_run_leaves_one_content_free_record(self) -> None:
        for provider in ("claude", "codex"):
            result = self.run_adapter(
                provider,
                f"import sys\nsys.stderr.write('{self.SECRET}')\nsys.exit(3)\n",
                "SessionEnd",
            )
            self.assertEqual((result.returncode, result.stdout), (0, ""))
        records = self.records()
        self.assertEqual(
            sorted((r["provider"], r["event"], r["status"]) for r in records),
            [("claude", "SessionEnd", 3), ("codex", "SessionEnd", 3)],
        )
        for path in self.spool.glob("*.json"):
            self.assertLessEqual(len(path.read_bytes()), 256)
            self.assertNotIn(self.SECRET.encode(), path.read_bytes())
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.spool.stat().st_mode & 0o777, 0o700)
        for record in records:
            self.assertEqual(sorted(record), ["at", "event", "provider", "status"])

    def test_a_timed_out_run_is_recorded_with_status_124(self) -> None:
        result = self.run_adapter("claude", "import time\ntime.sleep(10)\n")
        self.assertEqual((result.returncode, result.stdout), (0, ""))
        self.assertEqual([r["status"] for r in self.records()], [124])

    def test_a_successful_run_and_a_missing_event_name(self) -> None:
        self.run_adapter("claude", "pass\n")
        self.assertFalse(self.spool.exists())
        self.stub.write_text("import sys\nsys.exit(1)\n", encoding="utf-8")
        adapter = self.root / ".claude" / "hooks" / "session-capture.sh"
        subprocess.run(["bash", str(adapter)], input="not json", text=True, check=True)
        self.assertEqual([r["event"] for r in self.records()], ["unknown"])

    def test_a_repeated_failure_in_one_minute_is_one_record(self) -> None:
        for _ in range(3):
            self.run_adapter("claude", "import sys\nsys.exit(1)\n")
        self.assertEqual(len(self.records()), 1)

    def test_a_full_spool_drops_the_record_and_counts_it(self) -> None:
        self.spool.mkdir(mode=0o700, parents=True)
        for index in range(4096):
            (self.spool / f"a{index:04d}.json").write_text("{}")
        for _ in range(2):
            self.run_adapter("claude", "import sys\nsys.exit(1)\n")
        self.assertEqual(len(list(self.spool.glob("*.json"))), 4096)
        self.assertEqual((self.spool / "dropped").stat().st_size, 2)
        summary = CAPTURE.Capture.open(self.root).spool()
        self.assertEqual(summary["dropped"], 2)

    def test_a_linked_spool_parent_is_never_drained(self) -> None:
        elsewhere = self.root.parent / "elsewhere"
        (elsewhere / "capture").mkdir(parents=True)
        victim = elsewhere / "capture" / "20200101T0000-claude-Stop-1.json"
        victim.write_text("{}", encoding="utf-8")
        (self.root / ".workspace-memory" / "spool").symlink_to(elsewhere)
        capture = CAPTURE.Capture.open(self.root)
        self.assertEqual(capture.spool(drain=True)["examined"], 0)
        self.assertTrue(victim.exists())

    def test_no_memory_root_means_no_spool_and_no_failure(self) -> None:
        (self.root / ".workspace-memory" / "memory.sqlite3").unlink()
        (self.root / ".workspace-memory" / "sessions.sqlite3").unlink(missing_ok=True)
        (self.root / ".workspace-memory" / "identity.json").unlink()
        (self.root / ".workspace-memory").rmdir()
        result = self.run_adapter("claude", "import sys\nsys.exit(1)\n")
        self.assertEqual((result.returncode, result.stdout), (0, ""))
        self.assertFalse((self.root / ".workspace-memory").exists())

    def test_a_python_side_failure_exits_non_zero_for_the_adapter(self) -> None:
        with (
            mock.patch.object(
                CAPTURE, "run_hook", return_value={"outcome": "failed", "error": "X"}
            ),
            mock.patch("sys.stderr"),
            # main() reads the hook payload first; never inherit a live stdin.
            mock.patch("sys.stdin", io.TextIOWrapper(io.BytesIO(b"{}"))),
        ):
            self.assertEqual(CAPTURE.main(["hook", "--provider", "claude"]), 1)

    def test_status_summarizes_without_deleting_and_expire_drains(self) -> None:
        capture = CAPTURE.Capture.open(self.root)
        self.put("20260101T0000-claude-Stop-1.json", "", 1)
        self.put("20260101T0001-claude-Stop-1.json", "", 2)
        self.put("20260101T0002-claude-Stop-1.json", "", 30)
        self.put("20260101T0003-claude-Stop-1.json", "{broken")
        self.put("20260101T0004-claude-Stop-1.json", "x" * (8 * 1024 + 1))
        status = capture.spool()
        self.assertEqual(status["depth"], 5)
        self.assertEqual(status["failures"], {"claude/Stop": 2})
        self.assertEqual((status["expired"], status["invalid"]), (1, 2))
        self.assertAlmostEqual(status["oldest_age_seconds"], 2 * 3600, delta=60)
        self.assertEqual(len(list(self.spool.glob("*.json"))), 5)
        removed = capture.expire()
        self.assertEqual((removed["spool_expired"], removed["spool_invalid"]), (1, 2))
        self.assertEqual(len(list(self.spool.glob("*.json"))), 2)

    def test_a_drain_reads_at_most_100_records(self) -> None:
        capture = CAPTURE.Capture.open(self.root)
        for index in range(130):
            self.put(f"20260101T{index:04d}-claude-Stop-1.json", "", 30)
        self.assertEqual(capture.spool(drain=True)["examined"], 100)
        self.assertEqual(len(list(self.spool.glob("*.json"))), 30)
        capture.spool(drain=True)
        self.assertEqual(list(self.spool.glob("*.json")), [])

    def test_an_old_drop_counter_is_removed_at_drain(self) -> None:
        capture = CAPTURE.Capture.open(self.root)
        self.spool.mkdir(mode=0o700, parents=True)
        (self.spool / "dropped").write_text("xxx")
        self.assertEqual(capture.spool(drain=True)["dropped"], 3)
        self.assertTrue((self.spool / "dropped").exists())
        old = CAPTURE.dt.datetime.now(CAPTURE.dt.timezone.utc) + CAPTURE.dt.timedelta(
            hours=25
        )
        capture.spool(now=old, drain=True)
        self.assertFalse((self.spool / "dropped").exists())

    def test_status_reports_the_spool(self) -> None:
        capture = CAPTURE.Capture.open(self.root)
        with capture._write() as connection:
            capture._session(connection, "claude", "s-1", now=CAPTURE._now())
        self.put("20260101T0000-claude-Stop-1.json", "", 1)
        spool = capture.status("claude", "s-1")["spool"]
        self.assertEqual(spool["failures"], {"claude/Stop": 1})


if __name__ == "__main__":
    unittest.main()
