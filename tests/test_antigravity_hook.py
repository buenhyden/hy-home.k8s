"""The Antigravity adapter answers allow only when the shared guard admits."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import shutil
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
        self.assertEqual(argv[1], "-I")
        self.assertEqual(argv[3:5], ["--provider", "antigravity"])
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
            self.assertEqual(self.run_main(["pre-tool"], raw)["decision"], "deny")
        with self.guard(0) as run:
            # Without the registered argument nothing is inferred from the
            # payload: a tool call is refused and the guard never runs.
            self.assertEqual(self.run_main([], raw)["decision"], "deny")
            self.assertEqual(self.run_main([], b"{}")["decision"], "deny")
            self.assertEqual(self.run_main(["elsewhere"], raw)["decision"], "deny")
            run.assert_not_called()
        self.assertEqual(self.run_main(["pre-tool"], b"{broken")["decision"], "deny")
        # Intake only observes: a broken event answers its valid output.
        self.assertEqual(self.run_main(["intake"], b"{broken"), {})

    def test_an_unreadable_request_store_is_a_deny(self):
        self.current.side_effect = OSError("store")
        with self.guard(0) as run:
            self.assertEqual(HOOK.pre_tool(_event())["decision"], "deny")
        run.assert_not_called()

    def test_edit_file_edits_argument_is_admitted(self):
        call = {
            "id": "t3",
            "name": "edit_file",
            "args": {
                "Path": "docs/a.md",
                "Edits": [{"Target": "a", "Replacement": "b"}],
            },
        }
        with self.guard(0):
            self.assertEqual(HOOK.pre_tool(_event(toolCall=call))["decision"], "allow")

    def test_artifact_writes_inside_own_conversation_brain_dir_are_allowed(self):
        with tempfile.TemporaryDirectory() as app_data:
            brain = Path(app_data) / "brain" / "c1"
            brain.mkdir(parents=True)
            other = Path(app_data) / "brain" / "c2"
            other.mkdir(parents=True)
            link = brain / "escape"
            link.symlink_to(other)
            env = {
                "ANTIGRAVITY_APP_DATA_DIR": app_data,
                "ANTIGRAVITY_CONVERSATION_ID": "c1",
            }
            with mock.patch.dict(os.environ, env, clear=False), self.guard(0) as run:
                for tool in ("write_file", "edit_file"):
                    call = {
                        "id": "a1",
                        "name": tool,
                        "args": {"Path": str(brain / "report.md")},
                    }
                    self.assertEqual(
                        HOOK.pre_tool(_event(toolCall=call))["decision"], "allow"
                    )
                for bad_call in (
                    {
                        "id": "b1",
                        "name": "write_file",
                        "args": {"Path": str(other / "report.md")},
                    },
                    {
                        "id": "b2",
                        "name": "write_file",
                        "args": {"Path": str(brain / ".." / "c2" / "report.md")},
                    },
                    {
                        "id": "b3",
                        "name": "write_file",
                        "args": {"Path": str(link / "report.md")},
                    },
                    {
                        "id": "b4",
                        "name": "run_command",
                        "args": {"CommandLine": "ls", "Cwd": str(brain)},
                    },
                ):
                    with self.subTest(bad_call=bad_call):
                        self.assertEqual(
                            HOOK.pre_tool(_event(toolCall=bad_call))["decision"], "deny"
                        )
                run.assert_not_called()

            # Missing or mismatched conversation env stays fail-closed.
            with (
                mock.patch.dict(
                    os.environ,
                    {
                        "ANTIGRAVITY_APP_DATA_DIR": app_data,
                        "ANTIGRAVITY_CONVERSATION_ID": "other",
                    },
                    clear=False,
                ),
                self.guard(0) as run,
            ):
                call = {
                    "id": "m1",
                    "name": "write_file",
                    "args": {"Path": str(brain / "report.md")},
                }
                self.assertEqual(
                    HOOK.pre_tool(_event(toolCall=call))["decision"], "deny"
                )
                run.assert_not_called()

    def test_artifact_writes_fall_back_to_default_home_gemini_brain_when_env_unset(
        self,
    ):
        with tempfile.TemporaryDirectory() as fake_home:
            brain = Path(fake_home) / ".gemini" / "antigravity-cli" / "brain" / "c1"
            brain.mkdir(parents=True)
            other = Path(fake_home) / ".gemini" / "antigravity-cli" / "brain" / "c2"
            other.mkdir(parents=True)
            cleaned = {
                k: v
                for k, v in os.environ.items()
                if k not in ("ANTIGRAVITY_APP_DATA_DIR", "ANTIGRAVITY_CONVERSATION_ID")
            }
            with (
                mock.patch.dict(os.environ, cleaned, clear=True),
                mock.patch.object(HOOK.Path, "home", return_value=Path(fake_home)),
                self.guard(0) as run,
            ):
                ok_call = {
                    "id": "f1",
                    "name": "write_file",
                    "args": {"Path": str(brain / "summary.md")},
                }
                self.assertEqual(
                    HOOK.pre_tool(_event(toolCall=ok_call))["decision"], "allow"
                )
                bad_call = {
                    "id": "f2",
                    "name": "write_file",
                    "args": {"Path": str(other / "summary.md")},
                }
                self.assertEqual(
                    HOOK.pre_tool(_event(toolCall=bad_call))["decision"], "deny"
                )
                run.assert_not_called()


class LaunchOutsideCheckoutTest(unittest.TestCase):
    """A launcher answers native JSON even when its program cannot run."""

    def run_registered(self, hook, event, *, path=None, plant=False):
        document = json.loads((ROOT / ".agents/hooks.json").read_text())
        entry = document[hook][event][0]
        command = entry["hooks"][0]["command"] if "hooks" in entry else entry["command"]
        with tempfile.TemporaryDirectory() as outside:
            marker = Path(outside) / "ran"
            if plant:
                # A stray script beside the hook's working directory must not run.
                (Path(outside) / "scripts").mkdir()
                for name in ("antigravity_hook.py", "session_capture.py"):
                    (Path(outside) / "scripts" / name).write_text(
                        f"open({str(marker)!r}, 'w').close()\n"
                    )
            environment = {
                key: value
                for key, value in os.environ.items()
                if not key.startswith("GIT_")
            }
            environment["GIT_CEILING_DIRECTORIES"] = str(Path(outside).parent)
            if path is not None:
                environment["PATH"] = path
            completed = subprocess.run(
                command,
                shell=True,
                cwd=outside if path is None else str(ROOT),
                env=environment,
                input="{}",
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertFalse(marker.exists(), "a script outside the checkout ran")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        return json.loads(completed.stdout)

    def test_outside_a_checkout_the_guard_denies_and_the_rest_answer_empty(self):
        guard = self.run_registered("k8s-write-guard", "PreToolUse", plant=True)
        self.assertEqual(guard["decision"], "deny")
        self.assertEqual(
            self.run_registered("k8s-request-intake", "PreInvocation", plant=True), {}
        )
        for event in ("SessionStart", "PostInvocation", "Stop"):
            self.assertEqual(
                self.run_registered("k8s-session-capture", event, plant=True), {}
            )

    def test_without_python_the_guard_still_denies(self):
        # A PATH that holds git but no python3.
        with tempfile.TemporaryDirectory() as empty:
            tools = Path(empty)
            for tool in ("sh", "git"):
                found = shutil.which(tool)
                if found:
                    (tools / tool).symlink_to(found)
            guard = self.run_registered(
                "k8s-write-guard", "PreToolUse", path=str(tools)
            )
            self.assertEqual(guard["decision"], "deny")
            self.assertEqual(
                self.run_registered(
                    "k8s-request-intake", "PreInvocation", path=str(tools)
                ),
                {},
            )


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
