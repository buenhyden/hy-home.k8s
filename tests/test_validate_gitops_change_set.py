"""Focused regressions for GitOps change-set validation."""

from __future__ import annotations

import errno
import importlib.util
import json
import shutil
import sys
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.gitops_change_set_cases import (
    create_non_regular_fixture,
    render_case,
    run_boundaries,
    write_case,
)


SCRIPT_PATH = (
    Path(__file__).resolve().parents[1] / "scripts/validate-gitops-change-set.py"
)
FIXTURE_PATH = Path(__file__).resolve().parent / "fixtures/gitops-change-set"
SPEC = importlib.util.spec_from_file_location("validate_gitops_change_set", SCRIPT_PATH)
assert SPEC is not None
assert SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class CreateNonRegularFixtureTests(unittest.TestCase):
    def test_equal_identity_in_distinct_files_is_still_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("a", "b"):
                owner = root / "gitops" / name
                owner.mkdir(parents=True)
                (owner / "kustomization.yaml").write_text(
                    "apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\nresources: [object.yaml]\n"
                )
                (owner / "object.yaml").write_text(
                    "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: same, namespace: apps}\n"
                )
            with self.assertRaises(MODULE.GitOpsValidationError) as caught:
                MODULE.render_identity_graph(root, MODULE.WORKTREE_REVISION)
            self.assertEqual(caught.exception.code, "IDENTITY_DUPLICATE")

    def test_one_shared_base_path_is_not_a_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, resources in (("root", "base"), ("root/base", "object.yaml")):
                owner = root / "gitops" / name
                owner.mkdir(parents=True)
                (owner / "kustomization.yaml").write_text(
                    "apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\nresources: ["
                    + resources
                    + "]\n"
                )
            (root / "gitops/root/base/object.yaml").write_text(
                "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: shared, namespace: apps}\n"
            )
            self.assertEqual(
                len(MODULE.render_identity_graph(root, MODULE.WORKTREE_REVISION)), 1
            )

    def test_fixture_change_set_matches_expected_object_identities(self) -> None:
        cases = json.loads((FIXTURE_PATH / "cases.json").read_text(encoding="utf-8"))
        rows = MODULE._render_path_diff(FIXTURE_PATH / "base", FIXTURE_PATH / "head")
        self.assertEqual(rows, cases["expected"])
        output = "\n".join(rows)
        self.assertFalse(any(value in output for value in cases["forbidden_output"]))

    def test_supported_fifo_creator_returns_fifo(self) -> None:
        created: list[Path] = []

        def supported(path: Path) -> None:
            created.append(path)

        with tempfile.TemporaryDirectory() as raw:
            target = Path(raw) / "resource.yaml"
            result = create_non_regular_fixture(target, supported)
            self.assertEqual(result, "fifo")
            self.assertEqual(created, [target])

    def test_unsupported_fifo_uses_directory_fallback(self) -> None:
        def unsupported(_path: Path) -> None:
            raise OSError(errno.EOPNOTSUPP, "unsupported")

        with tempfile.TemporaryDirectory() as raw:
            target = Path(raw) / "resource.yaml"
            result = create_non_regular_fixture(target, unsupported)
            self.assertEqual(result, "directory-fallback")
            self.assertTrue(target.is_dir())

    def test_unexpected_fifo_error_is_not_downgraded(self) -> None:
        def denied(_path: Path) -> None:
            raise OSError(errno.EACCES, "denied")

        with tempfile.TemporaryDirectory() as raw:
            with self.assertRaises(OSError) as raised:
                create_non_regular_fixture(Path(raw) / "resource.yaml", denied)
            self.assertEqual(raised.exception.errno, errno.EACCES)

    def test_none_creator_uses_directory_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            target = Path(raw) / "resource.yaml"
            result = create_non_regular_fixture(target, None)
            self.assertEqual(result, "directory-fallback")
            self.assertTrue(target.is_dir())

    def test_directory_fallback_is_rejected_as_non_regular_resource(self) -> None:
        def unsupported(_path: Path) -> None:
            raise OSError(errno.EOPNOTSUPP, "unsupported")

        supported = (
            f"apiVersion: {MODULE.KUSTOMIZATION_API_VERSION}\n"
            f"kind: {MODULE.KUSTOMIZATION_KIND}\n"
        )
        with tempfile.TemporaryDirectory() as raw:
            root = write_case(
                MODULE,
                Path(raw),
                "non-regular",
                supported + "resources: [pipe.yaml]\n",
            )
            fixture_kind = create_non_regular_fixture(root / "pipe.yaml", unsupported)
            self.assertEqual(fixture_kind, "directory-fallback")
            with self.assertRaises(MODULE.GitOpsValidationError) as raised:
                render_case(MODULE, root)
            self.assertEqual(raised.exception.code, "RESOURCE_NOT_REGULAR")

    def test_self_test_boundaries_complete(self) -> None:
        run_boundaries(MODULE)

    def test_git_runner_maps_output_limit_and_timeout_to_domain_diagnostics(
        self,
    ) -> None:
        for failure, expected in (
            (
                MODULE.BoundedOutputError("stdout exceeds its byte budget"),
                "GIT_OUTPUT_LIMIT",
            ),
            (subprocess.TimeoutExpired(["git"], 1), "GIT_TIMEOUT"),
        ):
            with (
                self.subTest(expected=expected),
                mock.patch.object(MODULE, "run_bounded_process", side_effect=failure),
            ):
                with self.assertRaises(MODULE.GitOpsValidationError) as raised:
                    MODULE._run_git(Path.cwd(), ["status"])
                self.assertEqual(raised.exception.code, expected)


class WorkloadKustomizationTests(unittest.TestCase):
    def test_a_workload_without_a_kustomization_is_refused(self) -> None:
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "scripts").mkdir()
            script = root / "scripts/validate-gitops-structure.sh"
            shutil.copyfile(source / "scripts/validate-gitops-structure.sh", script)
            shutil.copytree(source / "gitops", root / "gitops")

            def run() -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    ["bash", str(script)], capture_output=True, text=True, timeout=60
                )

            self.assertEqual(run().returncode, 0)
            app = root / "gitops/workloads/my-api"
            app.mkdir()
            (app / "kustomisation.yaml").write_text("kind: Kustomization\n")
            result = run()
            self.assertEqual(result.returncode, 1)
            self.assertIn("gitops/workloads/my-api: kustomization.yaml", result.stdout)


if __name__ == "__main__":
    unittest.main()
