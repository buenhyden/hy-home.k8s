"""Contract tests for scripts/validate-cloud-examples.py (REQ-0004-FR-0009)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_cloud_examples", ROOT / "scripts/validate-cloud-examples.py"
)
assert SPEC is not None and SPEC.loader is not None
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


def _copy_examples(dst: Path) -> None:
    shutil.copytree(ROOT / "examples/aws", dst / "examples/aws")
    shutil.copytree(ROOT / "examples/azure", dst / "examples/azure")


class CloudExamplesValidatorTest(unittest.TestCase):
    def test_repository_examples_pass_offline_validation(self) -> None:
        passed, report = VALIDATOR.validate_all(ROOT, skip_native=True)
        self.assertTrue(passed, report)
        by_target = {row["target"]: row for row in report["results"]}
        self.assertEqual(by_target["examples/aws/terraform"]["result"], "PASS")
        self.assertEqual(by_target["examples/aws/terraform"]["files"], 5)
        self.assertEqual(by_target["examples/azure/infrastructure"]["result"], "PASS")
        self.assertEqual(by_target["examples/azure/infrastructure"]["files"], 6)
        self.assertEqual(by_target["examples/cloud-guidance"]["result"], "PASS")

    def test_bicep_rejects_hash_comment(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_examples(root)
            db = root / "examples/azure/infrastructure/database.bicep"
            db.write_text(
                db.read_text(encoding="utf-8").replace(
                    "// pragma: allowlist secret", "# pragma: allowlist secret"
                ),
                encoding="utf-8",
            )
            passed, report = VALIDATOR.validate_all(root, skip_native=True)
            self.assertFalse(passed)
            bicep_row = next(
                r
                for r in report["results"]
                if r["target"] == "examples/azure/infrastructure"
            )
            self.assertEqual(bicep_row["result"], "FAIL")
            self.assertTrue(
                any("invalid '#' comment" in e for e in bicep_row["errors"]),
                bicep_row["errors"],
            )

    def test_bicep_rejects_undeclared_module_param_and_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_examples(root)
            main_bicep = root / "examples/azure/infrastructure/main.bicep"
            text = main_bicep.read_text(encoding="utf-8")
            text = text.replace(
                "aksSubnetId: network.outputs.aksSubnetId",
                "bogusParam: network.outputs.nonExistentOutput",
            )
            main_bicep.write_text(text, encoding="utf-8")
            passed, report = VALIDATOR.validate_all(root, skip_native=True)
            self.assertFalse(passed)
            bicep_row = next(
                r
                for r in report["results"]
                if r["target"] == "examples/azure/infrastructure"
            )
            self.assertTrue(
                any("undeclared param 'bogusParam'" in e for e in bicep_row["errors"]),
                bicep_row["errors"],
            )
            self.assertTrue(
                any(
                    "omits required param 'aksSubnetId'" in e
                    for e in bicep_row["errors"]
                ),
                bicep_row["errors"],
            )
            self.assertTrue(
                any(
                    "network.outputs.nonExistentOutput" in e
                    for e in bicep_row["errors"]
                ),
                bicep_row["errors"],
            )

    def test_terraform_rejects_undeclared_var_and_unbalanced_braces(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_examples(root)
            vpc = root / "examples/aws/terraform/vpc.tf"
            vpc.write_text(
                vpc.read_text(encoding="utf-8")
                + '\noutput "bad" {\n  value = var.missing_var\n',
                encoding="utf-8",
            )
            passed, report = VALIDATOR.validate_all(root, skip_native=True)
            self.assertFalse(passed)
            tf_row = next(
                r for r in report["results"] if r["target"] == "examples/aws/terraform"
            )
            self.assertEqual(tf_row["result"], "FAIL")
            self.assertTrue(
                any("unclosed delimiter" in e for e in tf_row["errors"]),
                tf_row["errors"],
            )

    def test_terraform_rejects_undeclared_module_reference(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_examples(root)
            eks = root / "examples/aws/terraform/eks.tf"
            eks.write_text(
                eks.read_text(encoding="utf-8").replace(
                    "module.vpc.vpc_id", "module.ghost.vpc_id"
                ),
                encoding="utf-8",
            )
            passed, report = VALIDATOR.validate_all(root, skip_native=True)
            self.assertFalse(passed)
            tf_row = next(
                r for r in report["results"] if r["target"] == "examples/aws/terraform"
            )
            self.assertTrue(
                any("undeclared module module.ghost" in e for e in tf_row["errors"]),
                tf_row["errors"],
            )

    def test_rejects_hardcoded_aws_access_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_examples(root)
            main_tf = root / "examples/aws/terraform/main.tf"
            fake_key = "AKIA" + "0123456789ABCDEF"
            main_tf.write_text(
                main_tf.read_text(encoding="utf-8") + f"\n# {fake_key}\n",
                encoding="utf-8",
            )
            passed, report = VALIDATOR.validate_all(root, skip_native=True)
            self.assertFalse(passed)
            tf_row = next(
                r for r in report["results"] if r["target"] == "examples/aws/terraform"
            )
            self.assertTrue(
                any("hardcoded-aws-access-key" in e for e in tf_row["errors"]),
                tf_row["errors"],
            )

    def test_rejects_missing_adjacent_guidance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_examples(root)
            (root / "examples/aws/README.md").unlink()
            passed, report = VALIDATOR.validate_all(root, skip_native=True)
            self.assertFalse(passed)
            guidance = next(
                r for r in report["results"] if r["target"] == "examples/cloud-guidance"
            )
            self.assertEqual(guidance["result"], "FAIL")

    def test_rejects_symlink_in_examples(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_examples(root)
            target = root / "examples/aws/terraform/extra.tf"
            target.symlink_to(root / "examples/aws/terraform/main.tf")
            passed, report = VALIDATOR.validate_all(root, skip_native=True)
            self.assertFalse(passed)
            tf_row = next(
                r for r in report["results"] if r["target"] == "examples/aws/terraform"
            )
            self.assertTrue(
                any("symlinks are not allowed" in e for e in tf_row["errors"]),
                tf_row["errors"],
            )


if __name__ == "__main__":
    unittest.main()
