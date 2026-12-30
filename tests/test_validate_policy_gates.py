"""Input selection of the Conftest policy gate."""

from pathlib import Path
import os
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ValidatePolicyGatesTests(unittest.TestCase):
    def test_scoped_policy_keeps_verify_and_only_selected_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in (
                "gitops",
                "infrastructure",
                "examples",
                "policy/conftest",
                "bin",
            ):
                (root / folder).mkdir(parents=True)
            (root / "gitops/changed.yaml").write_text("kind: ConfigMap\n")
            (root / "gitops/unrelated.yaml").write_text("kind: ConfigMap\n")
            tool = root / "bin/conftest"
            tool.write_text(
                '#!/bin/sh\ncase "$*" in *unrelated.yaml*) exit 9;; esac\nprintf "%s\\n" "$1"\n'
            )
            tool.chmod(0o755)
            result = subprocess.run(
                [
                    "bash",
                    str(ROOT / "scripts/validate-policy-gates.sh"),
                    str(root),
                    "--changed-path=gitops/changed.yaml",
                ],
                env={**os.environ, "HY_HOME_K8S_CONFTEST_EXECUTABLE": str(tool)},
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("verify", result.stdout)
            self.assertIn("test", result.stdout)


if __name__ == "__main__":
    unittest.main()
