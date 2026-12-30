"""The type check reports a wrong type and is selected for every script."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validate-python-types.py"


def check(root: Path, *paths: str, **env: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), *paths],
        capture_output=True,
        text=True,
        timeout=150,
        env={**os.environ, **env},
    )


class PythonTypesTests(unittest.TestCase):
    def test_a_wrong_type_fails_and_a_right_one_passes(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "scripts/validation/platform").mkdir(parents=True)
            (root / "tests").mkdir()
            sample = root / "scripts/sample.py"
            sample.write_text("import yaml\n\nvalue: int = 1\nprint(yaml, value)\n")
            result = check(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("ty.toml is missing", result.stderr)

            (root / "ty.toml").write_bytes((ROOT / "ty.toml").read_bytes())
            (root / "tests/outside.py").write_text('value: int = "text"\n')
            result = check(root)
            self.assertEqual(result.returncode, 0, result.stderr)

            sample.unlink()
            result = check(root)
            self.assertEqual(result.returncode, 1, "an empty scope passed")

            skill = root / ".agents/skills/x/program.py"
            skill.parent.mkdir(parents=True)
            sample.write_text("value: int = 1\n")
            skill.write_text('value: int = "text"\n')
            result = check(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn(".agents/skills/x/program.py", result.stderr)

    def test_only_the_tracked_contract_decides(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "tree"
            (root / "scripts/validation/platform").mkdir(parents=True)
            (root / "ty.toml").write_bytes((ROOT / "ty.toml").read_bytes())
            (root / "scripts/sample.py").write_text('value: int = "text"\n')
            # A module of the checked tree must not stand in for ty.
            (root / "ty.py").write_text("pass\n")
            (root / "scripts/good.py").write_text("value: int = 1\n")
            (root / ".ignore").write_text("sample.py\n")
            user = Path(folder) / "ty/ty.toml"
            user.parent.mkdir()
            user.write_text('[rules]\nall = "ignore"\n')
            for env in (
                {},
                {"TY_CONFIG_FILE": str(user)},
                {"XDG_CONFIG_HOME": folder},
            ):
                with self.subTest(env=env):
                    result = check(root, **env)
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertIn("scripts/sample.py", result.stderr)

    def test_given_files_are_checked_only_inside_the_scope(self) -> None:
        for name, message in (
            ("tests/test_release.py", "no given file is in the scope"),
            ("scripts/qa.py", "ty reports no finding"),
        ):
            with self.subTest(name=name):
                result = check(ROOT, str(ROOT / name))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(message, result.stdout)

    def test_only_the_given_files_are_checked(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "scripts/validation/platform").mkdir(parents=True)
            (root / "ty.toml").write_bytes((ROOT / "ty.toml").read_bytes())
            good, bad = root / "scripts/good.py", root / "scripts/bad.py"
            good.write_text("value: int = 1\n")
            bad.write_text('value: int = "text"\n')
            result = check(root, str(good))
            self.assertEqual(result.returncode, 0, result.stderr)
            result = check(root, str(bad))
            self.assertEqual(result.returncode, 1)
            self.assertIn("scripts/bad.py", result.stderr)

    def test_every_checked_file_selects_the_check(self) -> None:
        registry = json.loads((ROOT / "scripts/validation/registry.json").read_text())
        paths = [
            path.relative_to(ROOT).as_posix()
            for folder in tomllib.loads((ROOT / "ty.toml").read_text())["src"][
                "include"
            ]
            for path in (ROOT / folder).rglob("*.py")
        ]
        self.assertGreater(len(paths), 50)
        for path in [*paths, "scripts/not-written-yet.py"]:
            selected = {
                name
                for surface in registry["surfaces"]
                for route in surface["routes"]
                if (route["kind"] == "exact" and route["value"] == path)
                or (route["kind"] == "regex" and re.search(route["value"], path))
                for name in surface["validators"]
            }
            with self.subTest(path=path):
                self.assertIn("python-types", selected)


if __name__ == "__main__":
    unittest.main()
