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
from unittest import mock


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
        (self.venv / "bin").chmod(0o755)
        # Stand-ins for the pinned tools: they print their arguments as a finding.
        for name in ("pre-commit", "python3"):
            tool = self.venv / "bin" / name
            tool.write_text(
                '#!/bin/sh\necho "- exit code: 1"\necho "$0 $*: error[x]"\nenv\nexit 1\n'
            )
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
                self.assertIn(f"ruff-check --files {ROOT}/scripts/qa.py: ", text)
                self.assertIn(f"-- {ROOT}/scripts/qa.py", text)
                self.assertIn(f"-I {ROOT}/scripts/validate-python-types.py", text)
                self.assertNotIn("shellcheck", text)
        text = self.run_hook(self.write(".claude/hooks/request-intake.sh"))
        self.assertIn("shellcheck --files", text)
        self.assertNotIn("ruff-check", text)

    def test_the_tools_cannot_fetch_or_leave_files(self) -> None:
        text = self.run_hook(self.write("scripts/qa.py"))
        for line in (
            "GIT_ALLOW_PROTOCOL=none",
            "PIP_NO_INDEX=1",
            "PYTHONDONTWRITEBYTECODE=1",
            "RUFF_NO_CACHE=true",
        ):
            self.assertIn(f"{line}\n", text)
        self.assertNotIn("GIT_CONFIG_COUNT", text)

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
        tool = self.venv / "bin/pre-commit"
        tool.chmod(0o775)
        self.assertEqual(self.run_hook(event), "", "writable by the group")
        tool.chmod(0o755)
        self.assertNotEqual(self.run_hook(event), "")
        for name, script in (
            ("clean", "exit 0"),
            ("tool failure", "echo 'An error has occurred'; exit 3"),
            ("no finding named", "echo 'Unmerged files'; exit 1"),
            ("tool error", "echo '- hook id: x'; echo '- exit code: 2'; exit 1"),
            (
                "linter that cannot start",
                "echo '- exit code: 1'; echo 'Executable `ruff` not found'; exit 1",
            ),
        ):
            for tool in (self.venv / "bin").iterdir():
                tool.write_text(f"#!/bin/sh\n{script}\n")
            with self.subTest(name=name):
                self.assertEqual(self.run_hook(event), "")

    def test_a_link_inside_the_checkout_is_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True, timeout=30)
            (root / "a.py").write_text("")
            (root / "link.py").symlink_to("a.py")
            with mock.patch.object(MODULE, "ROOT", root):
                self.assertEqual(MODULE.checkout_of(root / "a.py"), root)
                self.assertIsNone(MODULE.checkout_of(root / "link.py"))

    def test_a_script_named_like_a_module_is_not_run(self) -> None:
        for provider in ("claude", "codex"):
            with (
                self.subTest(provider=provider),
                tempfile.TemporaryDirectory() as folder,
            ):
                root = Path(folder)
                adapter = root / f".{provider}/hooks/edit-feedback.sh"
                adapter.parent.mkdir(parents=True)
                adapter.write_bytes(
                    (ROOT / f".{provider}/hooks/edit-feedback.sh").read_bytes()
                )
                (root / "scripts").mkdir()
                program = root / "scripts/edit_feedback.py"
                program.write_text("import json\nprint(json.dumps('ran'))\n")
                (root / "scripts/json.py").write_text("print('planted')\n")
                result = subprocess.run(
                    ["bash", str(adapter)],
                    input="{}",
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                self.assertEqual(result.stdout, '"ran"\n')

    def test_a_name_that_reads_as_an_option_is_skipped(self) -> None:
        # ruff would take --output-file=scripts/qa.py, or the same line read from
        # options.py, and overwrite that file.
        root = self.venv
        for name, checked in (
            ("--output-file=scripts/qa.py", 0),
            ("@options.py", 0),
            ("@folder/x.py", 0),
            ("a/-b.py", 1),
            (".claude/hooks/a.sh", 1),
        ):
            with (
                self.subTest(name=name),
                mock.patch.object(MODULE, "checkout_of", return_value=root),
                mock.patch.object(MODULE, "trusted_environment", return_value=root),
                mock.patch.object(MODULE, "findings", return_value=[]) as findings,
            ):
                MODULE.feedback({"tool_input": {"file_path": str(root / name)}})
                self.assertEqual(findings.call_count, checked)

    def test_an_environment_inside_a_worktree_is_refused(self) -> None:
        for tree, expected in (
            (self.venv.parent, None),
            (self.venv / "bin", self.venv.resolve()),
        ):

            def git(_directory, *arguments, tree=tree):
                if arguments[0] == "config":
                    return f"{self.venv}\n"
                return f"worktree {tree}\0HEAD 0\0\0"

            with (
                self.subTest(tree=tree),
                mock.patch.object(MODULE, "_git", git),
            ):
                self.assertEqual(MODULE.trusted_environment(), expected)

    def test_the_output_of_the_installed_tools_is_recognised(self) -> None:
        # Real pre-commit and ty; a local hook stands in for ruff, which
        # pre-commit would have to fetch.
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve() / "tree"
            (root / "scripts/validation/platform").mkdir(parents=True)
            for name in ("ty.toml", "scripts/validate-python-types.py"):
                (root / name).write_bytes((ROOT / name).read_bytes())
            lint = root / "lint.sh"
            lint.write_text('#!/bin/sh\n! grep -Hn text "$@"\n')
            lint.chmod(0o755)
            (root / ".pre-commit-config.yaml").write_text(
                "repos:\n- repo: local\n  hooks:\n"
                "  - {id: ruff-check, name: lint, language: system,"
                f" entry: {lint}, types: [python], stages: [manual]}}\n"
            )
            bad = root / "scripts/bad.py"
            bad.write_text('value: int = "text"\n')
            subprocess.run(["git", "init", "-q", str(root)], check=True, timeout=30)
            with (
                mock.patch.object(MODULE, "ROOT", root),
                mock.patch.dict(os.environ, {"PRE_COMMIT_HOME": folder + "/cache"}),
            ):
                found = MODULE.findings(root, [str(bad)], Path(sys.prefix))
            self.assertEqual(len(found), 2, found)
            self.assertIn("scripts/bad.py:1:value", found[0])
            self.assertIn("invalid-assignment", found[1])

    def test_one_slow_tool_keeps_the_other_findings(self) -> None:
        def run(command, **_options):
            if "ruff-check" in command:
                raise subprocess.TimeoutExpired(command, 1)
            return subprocess.CompletedProcess(command, 1, "a.py:1:1: error[x] y", "")

        with mock.patch.object(MODULE.subprocess, "run", run):
            self.assertEqual(
                MODULE.findings(ROOT, ["a.py"], self.venv), ["a.py:1:1: error[x] y"]
            )


if __name__ == "__main__":
    unittest.main()
