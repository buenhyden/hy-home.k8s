"""The Antigravity adapter answers allow only when the shared guard admits."""

from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "antigravity_hook", ROOT / "scripts/antigravity_hook.py"
)
HOOK = importlib.util.module_from_spec(spec)
spec.loader.exec_module(HOOK)


def _event(**changes):
    event = {
        "conversationId": "c1",
        "workspacePaths": [str(ROOT)],
        "cwd": str(ROOT),
        "lastUserInput": "fix the link",
        "toolCall": {"id": "t1", "name": "write_file", "args": {"Path": "docs/a.md"}},
        "stepIdx": 1,
    }
    event.update(changes)
    return event


class AntigravityHookTest(unittest.TestCase):
    def setUp(self):
        # The request store is exercised separately; here it stays current.
        patcher = mock.patch.object(HOOK, "_current_request")
        self.current = patcher.start()
        self.addCleanup(patcher.stop)

    def guard(self, returncode, stdout="", stderr=""):
        completed = subprocess.CompletedProcess([], returncode, stdout, stderr)
        return mock.patch.object(HOOK.subprocess, "run", return_value=completed)

    def run_main(self, argv, raw):
        stdin = mock.Mock(buffer=io.BytesIO(raw))
        out = io.StringIO()
        with (
            mock.patch.object(sys, "stdin", stdin),
            mock.patch.object(sys, "stdout", out),
        ):
            HOOK.main(argv)
        return json.loads(out.getvalue())

    def test_an_admitted_write_is_allowed_with_the_guard_message(self):
        message = json.dumps({"systemMessage": "Brief for request r1"})
        with self.guard(0, stdout=message) as run:
            result = HOOK.pre_tool(_event())
        self.assertEqual(
            result, {"decision": "allow", "reason": "Brief for request r1"}
        )
        argv = run.call_args.args[0]
        self.assertEqual(argv[2:4], ["--provider", "antigravity"])
        payload = json.loads(run.call_args.kwargs["input"])
        self.assertEqual(payload["tool_input"], {"file_path": str(ROOT / "docs/a.md")})

    def test_a_command_maps_to_the_shell_field(self):
        call = {"id": "t2", "name": "run_command", "args": {"CommandLine": "ls"}}
        with self.guard(0) as run:
            HOOK.pre_tool(_event(toolCall=call))
        payload = json.loads(run.call_args.kwargs["input"])
        self.assertEqual(payload["tool_input"], {"command": "ls"})

    def test_a_guard_refusal_or_timeout_is_a_deny(self):
        with self.guard(2, stderr="[FAIL] BRIEF-NOT-SHOWN: record the brief"):
            result = HOOK.pre_tool(_event())
        self.assertEqual(result["decision"], "deny")
        self.assertIn("BRIEF-NOT-SHOWN", result["reason"])
        with mock.patch.object(
            HOOK.subprocess, "run", side_effect=subprocess.TimeoutExpired("g", 1)
        ):
            self.assertEqual(HOOK.pre_tool(_event())["decision"], "deny")

    def test_a_malformed_unguarded_or_outside_call_is_a_deny_without_the_guard(self):
        cases = (
            _event(toolCall={"id": "t", "name": "read_file", "args": {"Path": "a"}}),
            _event(toolCall={"id": "t", "name": "write_file", "args": {}}),
            _event(
                toolCall={
                    "id": "t",
                    "name": "edit_file",
                    "args": {"Path": "docs/a.md", "TargetFile": "scripts/b.py"},
                }
            ),
            _event(
                toolCall={"id": "t", "name": "write_file", "args": {"Path": "../x"}}
            ),
            _event(cwd="relative"),
            _event(conversationId=""),
            _event(workspacePaths=[str(ROOT), "/tmp"]),
            _event(toolCall="not an object"),
        )
        with self.guard(0) as run:
            for case in cases:
                with self.subTest(case=case):
                    self.assertEqual(HOOK.pre_tool(case)["decision"], "deny")
        run.assert_not_called()

    def test_an_undocumented_argument_is_a_deny(self):
        for name, args in (
            ("run_command", {"CommandLine": "ls", "cwd": "/tmp"}),
            ("run_command", {"CommandLine": "ls", "WorkingDirectory": "/tmp"}),
            ("write_file", {"Path": "docs/a.md", "Content": "x", "Extra": "y"}),
        ):
            with self.subTest(args=args), self.guard(0) as run:
                call = {"id": "t", "name": name, "args": args}
                self.assertEqual(
                    HOOK.pre_tool(_event(toolCall=call))["decision"], "deny"
                )
                run.assert_not_called()

    def test_a_sandbox_bypass_is_a_deny(self):
        for value in (True, "true", 1):
            with self.subTest(value=value), self.guard(0) as run:
                args = {"CommandLine": "ls", "BypassSandbox": value}
                call = {"id": "t", "name": "run_command", "args": args}
                self.assertEqual(
                    HOOK.pre_tool(_event(toolCall=call))["decision"], "deny"
                )
                run.assert_not_called()
        call = {
            "id": "t",
            "name": "run_command",
            "args": {"CommandLine": "ls", "BypassSandbox": False},
        }
        with self.guard(0):
            self.assertEqual(HOOK.pre_tool(_event(toolCall=call))["decision"], "allow")

    def test_a_command_outside_the_workspace_root_is_a_deny(self):
        for args in (
            {"CommandLine": "echo x > a.md", "Cwd": str(ROOT / "docs")},
            {"CommandLine": "ls", "Cwd": "relative"},
        ):
            with self.subTest(args=args), self.guard(0) as run:
                call = {"id": "t", "name": "run_command", "args": args}
                self.assertEqual(
                    HOOK.pre_tool(_event(toolCall=call))["decision"], "deny"
                )
                run.assert_not_called()
        call = {"id": "t", "name": "run_command", "args": {"CommandLine": "ls"}}
        with self.guard(0):
            event = _event(toolCall=call, cwd=str(ROOT / "docs"))
            self.assertEqual(HOOK.pre_tool(event)["decision"], "deny")

    def test_the_event_comes_from_the_command_not_the_payload(self):
        with self.guard(2, stderr="[FAIL] BRIEF-NOT-SHOWN"):
            raw = json.dumps(_event()).encode()
            # A tool call is checked even with no event name in the payload.
            self.assertEqual(self.run_main([], raw)["decision"], "deny")
            self.assertEqual(self.run_main(["pre-tool"], raw)["decision"], "deny")
        self.assertEqual(self.run_main(["elsewhere"], raw)["decision"], "deny")
        self.assertEqual(self.run_main(["pre-tool"], b"{broken")["decision"], "deny")
        self.assertEqual(self.run_main([], b"{}"), {})

    def test_an_unreadable_request_store_is_a_deny(self):
        self.current.side_effect = OSError("store")
        with self.guard(0) as run:
            self.assertEqual(HOOK.pre_tool(_event())["decision"], "deny")
        run.assert_not_called()


class CurrentRequestTest(unittest.TestCase):
    def test_a_missing_user_input_is_refused(self):
        with self.assertRaises(ValueError):
            HOOK._current_request(_event(lastUserInput=None), str(ROOT))

    def test_a_changed_input_takes_a_new_request(self):
        with tempfile.TemporaryDirectory() as directory:
            event = _event(workspacePaths=[directory])
            with (
                mock.patch.object(HOOK._store(), "state_dir") as state,
                mock.patch.object(HOOK._store(), "_load", return_value=None),
                mock.patch.object(HOOK._store(), "intake") as intake,
            ):
                state.return_value = Path(directory)
                HOOK._current_request(event, directory)
                intake.assert_called_once()
                self.assertEqual(intake.call_args.args[1], "antigravity")
                same = {
                    "request_digest": HOOK.hashlib.sha256(b"fix the link").hexdigest()
                }
                HOOK._store()._load.return_value = same
                intake.reset_mock()
                HOOK._current_request(event, directory)
                intake.assert_not_called()


if __name__ == "__main__":
    unittest.main()
