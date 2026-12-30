"""The agent edit hook names findings of the edited files and never blocks."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/edit_feedback.py"
SPEC = importlib.util.spec_from_file_location("edit_feedback", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class EditFeedbackTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.venv = Path(folder.name)
        (self.venv / "bin").mkdir()
        # Stand-ins for the pinned tools: they print their arguments and fail.
        for name in ("pre-commit", "python3"):
            tool = self.venv / "bin" / name
            tool.write_text('#!/bin/sh\necho "$0 $*"\nexit 1\n')
            tool.chmod(0o755)

    def run_hook(
        self, event: object, *, provider: str | None = None, venv: str | None = None
    ) -> str:
        """Run the program, or a provider adapter, and return its context text."""
        command = (
            [sys.executable, str(SCRIPT)]
            if provider is None
            else ["bash", str(ROOT / f".{provider}/hooks/edit-feedback.sh")]
        )
        result = subprocess.run(
            command,
            input=event if isinstance(event, str) else json.dumps(event),
            capture_output=True,
            text=True,
            timeout=60,
            env={
                **os.environ,
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": "hyhome.validationVenv",
                "GIT_CONFIG_VALUE_0": str(self.venv) if venv is None else venv,
            },
        )
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        if not result.stdout:
            return ""
        output = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "PostToolUse")
        return output["additionalContext"]

    @staticmethod
    def write(name: str) -> dict[str, object]:
        return {
            "tool_name": "Write",
            "cwd": str(ROOT),
            "tool_input": {"file_path": str(ROOT / name)},
        }

    def test_paths_come_from_every_payload_form(self) -> None:
        patch = (
            "*** Begin Patch\n*** Update File: a.py\n*** Move to: b.py\n"
            "*** Add File: c.sh\n+*** Delete File: d.py\n*** End Patch\n"
        )
        shell = {"bashEditDiff": {"changedFiles": ["/r/x.py", 3]}}
        for event, expected in (
            ({"tool_input": {"file_path": "/r/a.py"}}, ["/r/a.py"]),
            (
                {"tool_name": "apply_patch", "tool_input": {"command": patch}},
                ["/r/a.py", "/r/b.py", "/r/c.sh"],
            ),
            ({"tool_input": {"command": patch}, "tool_response": shell}, ["/r/x.py"]),
            ({"tool_input": "text", "tool_response": "text"}, []),
        ):
            with self.subTest(event=event):
                self.assertEqual(
                    [str(path) for path in MODULE.edited_paths({"cwd": "/r", **event})],
                    expected,
                )

    def test_only_the_edited_file_reaches_the_matching_linters(self) -> None:
        for provider in ("claude", "codex"):
            with self.subTest(provider=provider):
                text = self.run_hook(self.write("scripts/qa.py"), provider=provider)
                self.assertIn(f"ruff-check --files {ROOT}/scripts/qa.py\n", text)
                self.assertIn(f"-- {ROOT}/scripts/qa.py", text)
                self.assertNotIn("shellcheck", text)
        text = self.run_hook(self.write(".claude/hooks/request-intake.sh"))
        self.assertIn("shellcheck --files", text)
        self.assertNotIn("ruff-check", text)

    def test_it_stays_silent_for_everything_else(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            outside = Path(folder, "outside.py")
            outside.write_text("import os\n")
            link = Path(folder, "link.py")
            link.symlink_to(SCRIPT)
            for name, event in (
                ("document", self.write("README.md")),
                ("missing file", self.write("scripts/absent.py")),
                ("other folder", self.write(str(outside))),
                ("symlink", self.write(str(link))),
                ("no file", {"tool_name": "Bash", "tool_input": {"command": "ls"}}),
                ("not an object", []),
                ("not JSON", "{"),
            ):
                with self.subTest(name=name):
                    self.assertEqual(self.run_hook(event), "")
        event = self.write("scripts/qa.py")
        self.assertEqual(self.run_hook(event, venv="relative"), "")
        self.assertEqual(self.run_hook(event, venv="/nonexistent"), "")
        for tool in (self.venv / "bin").iterdir():
            tool.write_text("#!/bin/sh\nexit 0\n")
        self.assertEqual(self.run_hook(event), "", "clean files still gave feedback")


if __name__ == "__main__":
    unittest.main()
