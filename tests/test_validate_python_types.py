"""The type check reports a wrong type and is selected for every script."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validate-python-types.py"


def check(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root)],
        capture_output=True,
        text=True,
        timeout=150,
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

            sample.write_text('value: int = "text"\n')
            result = check(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("scripts/sample.py", result.stderr)

    def test_the_contract_uses_the_runtime_baseline(self) -> None:
        contract = tomllib.loads((ROOT / "ty.toml").read_text())
        self.assertEqual(
            contract["environment"]["python-version"],
            (ROOT / ".python-version").read_text().strip(),
        )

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
