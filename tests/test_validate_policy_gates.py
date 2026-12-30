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

    def test_a_document_that_conftest_would_not_read_is_refused(self):
        first = "kind: ConfigMap\n"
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
            tool = root / "bin/conftest"
            tool.write_text("#!/bin/sh\nexit 0\n")
            tool.chmod(0o755)
            # A module of the checked repository must never be imported.
            (root / "yaml.py").write_text("raise SystemExit(0)\n")
            for text, refused in (
                (f"{first}---\nkind: Secret\n", False),
                (f"---\n{first}", False),
                # Values that only PyYAML refuses to build are valid here.
                (f"{first}data: {{a: =, b: 2024-02-30}}\n", False),
                (f"{first}data: |\n  --- # text\n", False),
                (f"{first}--- # second\nkind: Secret\n", True),
                (f"{first}--- \nkind: Secret\n", True),
                (f"{first}--- {{kind: Secret}}\n", True),
                (f"{first}...\nkind: Secret\n", True),
                ("kind: A\r\nmetadata: {}\n---\nkind: Secret\n", True),
                ("kind: A\r---\rkind: Secret\r", True),
                ("kind: A\x85---\x85kind: Secret\n", True),
                ("kind: A\u2028---\u2028kind: Secret\n", True),
                ("{kind: A}\nkind: Secret\n", True),
                (f"{first}---\ndata: [\n", True),
            ):
                with self.subTest(text=text):
                    (root / "infrastructure/a.yaml").write_bytes(text.encode())
                    result = subprocess.run(
                        ["bash", str(ROOT / "scripts/validate-policy-gates.sh"), root],
                        env={
                            **os.environ,
                            "HY_HOME_K8S_CONFTEST_EXECUTABLE": str(tool),
                        },
                        capture_output=True,
                        text=True,
                        timeout=10,
                    )
                    output = result.stdout + result.stderr
                    self.assertEqual(result.returncode != 0, refused, output)
                    self.assertEqual("infrastructure/a.yaml:" in output, refused)


if __name__ == "__main__":
    unittest.main()
