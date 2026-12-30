"""Platform assurance rejects unsafe render inputs and false schema claims."""

from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validation/platform/assurance.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("platform_assurance", SCRIPT)
ASSURANCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ASSURANCE)


class PlatformAssuranceTests(unittest.TestCase):
    def test_explicit_empty_changed_scope_has_no_render_claim(self):
        with (
            tempfile.TemporaryDirectory() as raw,
            mock.patch.object(ASSURANCE, "validate_manifest_candidates") as candidates,
        ):
            self.assertEqual(ASSURANCE.run(Path(raw), Path("/unused"), []), [])
        candidates.assert_not_called()

    def test_scoped_render_rejects_collision_with_untouched_root(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for name, value in (("a", "new"), ("b", "old")):
                directory = root / "gitops" / name
                directory.mkdir(parents=True)
                (directory / "kustomization.yaml").write_text(
                    "apiVersion: kustomize.config.k8s.io/v1beta1\n"
                    "kind: Kustomization\nresources: [map.yaml]\n"
                )
                (directory / "map.yaml").write_text(
                    "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: shared}\n"
                    f"data: {{value: {value}}}\n"
                )
            changed = {
                "apiVersion": "v1",
                "kind": "ConfigMap",
                "metadata": {"name": "shared"},
                "data": {"value": "new"},
            }
            with (
                mock.patch.object(ASSURANCE, "validate_manifest_candidates"),
                mock.patch.object(ASSURANCE, "_tool_is_pinned", return_value=True),
                mock.patch.object(
                    ASSURANCE, "_render", return_value=[changed]
                ) as render,
                mock.patch.object(
                    ASSURANCE, "validate_project_scope", return_value=set()
                ),
            ):
                rows = ASSURANCE.run(
                    root, Path("/tmp/kustomize"), ["gitops/a/map.yaml"]
                )
            self.assertEqual(render.call_count, 1)
            self.assertEqual(
                [row["result"] for row in rows if row["depth"] == "product-semantic"],
                ["FAIL"],
            )

    def test_manifest_paths_selects_raw_scope_and_policy_corpus(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            names = (
                "gitops/a.yaml",
                "infrastructure/b.yml",
                "examples/sample-app/c.yaml",
                "examples/demo/kubernetes/d.yaml",
                "examples/demo/gitops/e.yml",
                "examples/demo/other/f.yaml",
            )
            for name in names:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("kind: ConfigMap\n")
            self.assertEqual(
                ASSURANCE.manifest_paths(root, ["gitops/a.yaml"]),
                [Path("gitops/a.yaml")],
            )
            self.assertEqual(ASSURANCE.manifest_paths(root, ["gitops/gone.yaml"]), [])
            self.assertEqual(
                ASSURANCE.manifest_paths(root),
                [Path(name) for name in sorted(names)],
            )
            self.assertEqual(
                ASSURANCE.manifest_paths(root, ["scripts/validate-policy-gates.sh"]),
                [Path(name) for name in sorted(names)],
            )
            self.assertEqual(
                ASSURANCE.manifest_paths(root, ["policy/conftest/main.rego"]),
                [Path(name) for name in sorted(names)],
            )
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.manifest_paths(root, ["../outside.yaml"])
            linked = root / "gitops/linked.yaml"
            linked.symlink_to(root / "gitops/a.yaml")
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.manifest_paths(root, ["gitops/linked.yaml"])
            (root / "gitops/linked-dir").symlink_to(root / "infrastructure")
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.manifest_paths(root, ["gitops/linked-dir/b.yml"])

    def test_manifest_paths_cli_nul_preserves_newline_in_name(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "gitops").mkdir()
            (root / "infrastructure").mkdir()
            (root / "examples").mkdir()
            relative = "gitops/new\nline.yaml"
            (root / relative).write_text("kind: ConfigMap\n")
            completed = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--root",
                    str(root),
                    "--manifest-paths",
                    "--changed-path",
                    relative,
                ],
                capture_output=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr.decode())
            self.assertEqual(completed.stdout, relative.encode() + b"\0")

    def test_manifest_paths_cli_reports_empty_broad_scope(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "gitops").mkdir()
            (root / "infrastructure").mkdir()
            (root / "examples").mkdir()
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), "--root", str(root), "--manifest-paths"],
                capture_output=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 1)
            self.assertIn(b"no YAML manifests matched", completed.stderr)

    def test_changed_manifest_selects_owner_and_inbound_base_consumer(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for name, resources in {
                "gitops/base": ["shared.yaml"],
                "gitops/overlay": ["../base"],
                "gitops/other": ["other.yaml"],
            }.items():
                directory = root / name
                directory.mkdir(parents=True)
                (directory / "kustomization.yaml").write_text(
                    "apiVersion: kustomize.config.k8s.io/v1beta1\n"
                    "kind: Kustomization\nresources:\n"
                    + "".join(f"  - {item}\n" for item in resources)
                )
            (root / "gitops/base/shared.yaml").write_text("kind: ConfigMap\n")
            (root / "gitops/other/other.yaml").write_text("kind: ConfigMap\n")
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/base/shared.yaml"]),
                [Path("gitops/base"), Path("gitops/overlay")],
            )
            self.assertEqual(ASSURANCE.affected_roots(root, ["docs/a.md"]), [])
            self.assertEqual(
                ASSURANCE.affected_roots(
                    root, ["scripts/validation/platform/assurance.py"]
                ),
                ASSURANCE.discover_roots(root),
            )
            (root / "gitops/base/shared.yaml").unlink()
            (root / "gitops/base/kustomization.yaml").unlink()
            (root / "gitops/base").rmdir()
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/base/shared.yaml"]),
                [Path("gitops/overlay")],
            )

    def test_changed_path_rejects_traversal_and_missing_reference(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            directory = root / "gitops/one"
            directory.mkdir(parents=True)
            (directory / "kustomization.yaml").write_text(
                "apiVersion: kustomize.config.k8s.io/v1beta1\n"
                "kind: Kustomization\nresources: [missing.yaml]\n"
            )
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/one/missing.yaml"]),
                [Path("gitops/one")],
            )
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.affected_roots(root, ["../outside.yaml"])

    def test_deleted_root_is_empty_head_scope_but_new_unowned_file_fails(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            existing = root / "gitops/current"
            existing.mkdir(parents=True)
            (existing / "kustomization.yaml").write_text(
                "apiVersion: kustomize.config.k8s.io/v1beta1\n"
                "kind: Kustomization\nresources: []\n"
            )
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/removed/kustomization.yaml"]),
                [],
            )
            unowned = root / "gitops/unowned.yaml"
            unowned.write_text("kind: ConfigMap\n")
            with self.assertRaisesRegex(
                ASSURANCE.AssuranceError, "no Kustomize owner: gitops/unowned.yaml"
            ):
                ASSURANCE.affected_roots(root, ["gitops/unowned.yaml"])
            # A change that selects every root hides no unowned manifest.
            (root / "gitops/README.md").write_text("# GitOps\n")
            for wide in (
                "infrastructure/a.sh",
                "scripts/json_schema_validation.py",
                "scripts/validation/registry.json",
            ):
                with self.subTest(wide=wide):
                    self.assertEqual(
                        ASSURANCE.affected_roots(root, [wide, "gitops/README.md"]),
                        ASSURANCE.discover_roots(root),
                    )
                    with self.assertRaisesRegex(
                        ASSURANCE.AssuranceError, "no Kustomize owner"
                    ):
                        ASSURANCE.affected_roots(root, [wide, "gitops/unowned.yaml"])

    def test_patch_path_selects_owner_but_unsupported_render_still_fails(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            directory = root / "gitops/patched"
            directory.mkdir(parents=True)
            (directory / "kustomization.yaml").write_text(
                "apiVersion: kustomize.config.k8s.io/v1beta1\n"
                "kind: Kustomization\nresources: [base.yaml]\n"
                "patches: [{path: name-patch.yaml}]\n"
            )
            (directory / "base.yaml").write_text("kind: ConfigMap\n")
            (directory / "name-patch.yaml").write_text("kind: ConfigMap\n")
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/patched/name-patch.yaml"]),
                [Path("gitops/patched")],
            )
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.check_kustomization(root, Path("gitops/patched"))

    def test_scoped_render_checks_unchanged_identity_without_rerendering(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for name in ("gitops/a", "gitops/b"):
                directory = root / name
                directory.mkdir(parents=True)
                (directory / "kustomization.yaml").write_text(
                    "apiVersion: kustomize.config.k8s.io/v1beta1\n"
                    "kind: Kustomization\nresources: [map.yaml]\n"
                )
                (directory / "map.yaml").write_text(
                    "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: a}\n"
                )
            document = {
                "apiVersion": "v1",
                "kind": "ConfigMap",
                "metadata": {"name": "a"},
            }
            with (
                mock.patch.object(ASSURANCE, "validate_manifest_candidates"),
                mock.patch.object(ASSURANCE, "_tool_is_pinned", return_value=True),
                mock.patch.object(
                    ASSURANCE, "validate_project_scope", return_value=set()
                ),
                mock.patch.object(
                    ASSURANCE, "_render", return_value=[document]
                ) as render,
            ):
                rows = ASSURANCE.run(
                    root, Path("/tmp/kustomize"), ["gitops/a/map.yaml"]
                )
            self.assertEqual(render.call_count, 1)
            self.assertEqual(
                [row["result"] for row in rows if row["depth"] == "product-semantic"],
                ["PASS"],
            )

    def test_manifest_walk_stops_consuming_at_entry_limit(self):
        consumed = 0

        class Entries:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def __iter__(self):
                nonlocal consumed
                for index in range(5):
                    consumed += 1
                    entry = mock.Mock(path=f"/tmp/manifest-{index}.txt")
                    entry.stat.return_value.st_mode = 0
                    yield entry

        with (
            mock.patch.object(ASSURANCE.os, "scandir", return_value=Entries()),
            mock.patch.object(ASSURANCE, "MAX_MANIFEST_WALK_ENTRIES", 2),
        ):
            with self.assertRaises(ASSURANCE.AssuranceError):
                list(ASSURANCE._walk_no_follow(Path("/unused")))
        self.assertEqual(consumed, 3)

    def test_unreferenced_manifest_symlink_is_rejected_in_each_candidate_area(self):
        for relative in (
            "gitops/unused.yaml",
            "infrastructure/unused.yml",
            "examples/sample-app/unused.yaml",
            "examples/provider/kubernetes/unused.yaml",
            "examples/provider/gitops/unused.yaml",
        ):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / "gitops").mkdir()
                (root / "infrastructure").mkdir()
                (root / "examples").mkdir()
                target = root / "malformed.txt"
                target.write_text("kind: [invalid\n")
                link = root / relative
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(target)
                with self.assertRaises(ASSURANCE.AssuranceError):
                    ASSURANCE.validate_manifest_candidates(root)

    def test_manifest_candidate_roots_and_nonempty_set_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "gitops").mkdir()
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.validate_manifest_candidates(root)
            (root / "infrastructure").mkdir()
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.validate_manifest_candidates(root)

    def test_a_chart_outside_the_platform_applications_is_refused(self):
        chart = (
            "kind: Application\n"
            "spec: {source: {chart: demo, repoURL: https://a.invalid, targetRevision: 1}}\n"
        )
        for path, text, cause in (
            ("gitops/apps/root/a.yaml", chart, None),
            ("gitops/workloads/a.yaml", chart, "chart source in a form"),
            ("gitops/apps/root/b.yaml", "kind: [broken\n", "not valid YAML"),
            (
                "gitops/apps/root/c.yaml",
                chart.replace("repoURL", "repoUrl"),
                "chart source in a form",
            ),
            (
                "gitops/apps/root/d.yaml",
                chart.replace("demo", "''"),
                "chart source in a form",
            ),
            (
                "gitops/apps/root/e.yaml",
                f"{chart}---\n{chart}",
                "chart source in a form",
            ),
            (
                "gitops/apps/root/f.yaml",
                "- {value: {chart: a, repoURL: b}}\n",
                "chart source in a form",
            ),
            (
                "gitops/apps/root/g.json",
                '{"spec": {"source": {"chart": "a"}}}',
                "chart source in a form",
            ),
            (
                "gitops/platform/h.yaml",
                "helmCharts: [{name: a}]\n",
                "chart source in a form",
            ),
            (
                "gitops/apps/root/i.yaml",
                "spec: {source: {repoURL: 'oci://charts.invalid/a', path: .}}\n",
                "chart source in a form",
            ),
        ):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / "infrastructure").mkdir()
                (root / "infrastructure/a.yaml").write_text("kind: ConfigMap\n")
                target = root / path
                target.parent.mkdir(parents=True)
                target.write_text(text)
                if cause is None:
                    found = ASSURANCE.chart_applications(root)
                    self.assertEqual([item[0] for item in found], [target])
                    continue
                with self.assertRaisesRegex(
                    ASSURANCE.AssuranceError, f"{cause}.*: {path}"
                ):
                    ASSURANCE.run(root, Path("/nonexistent/kustomize"), [path])

    def test_nested_example_candidates_are_walked_once(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "gitops").mkdir()
            (root / "infrastructure").mkdir()
            (root / "gitops/base.yaml").write_text("kind: ConfigMap\n")
            nested = root / "examples/provider/gitops/nested/kubernetes/sample.yaml"
            nested.parent.mkdir(parents=True)
            nested.write_text("kind: ConfigMap\n")
            original = ASSURANCE._walk_no_follow
            seen = 0

            def counted(directory):
                nonlocal seen
                for path, mode in original(directory):
                    if path == nested:
                        seen += 1
                    yield path, mode

            with mock.patch.object(ASSURANCE, "_walk_no_follow", side_effect=counted):
                ASSURANCE.validate_manifest_candidates(root)
            self.assertEqual(seen, 1)

    def test_remote_escape_symlink_and_plugin_fields_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            package = root / "gitops/platform/sample"
            package.mkdir(parents=True)
            manifest = package / "service.yaml"
            manifest.write_text(
                "apiVersion: v1\nkind: Service\nmetadata:\n  name: sample\n"
            )
            kustomization = package / "kustomization.yaml"
            for resources, extra in (
                (["https://example.org/service.yaml"], {}),
                (["../service.yaml"], {}),
                (["service.yaml"], {"generators": ["generator.yaml"]}),
            ):
                kustomization.write_text(
                    json.dumps(
                        {
                            "apiVersion": "kustomize.config.k8s.io/v1beta1",
                            "kind": "Kustomization",
                            "resources": resources,
                            **extra,
                        }
                    )
                )
                with self.assertRaises(ASSURANCE.AssuranceError):
                    ASSURANCE.check_kustomization(root, Path("gitops/platform/sample"))
            (package.parent / "service.yaml").write_text(
                "apiVersion: v1\nkind: Service\nmetadata: {name: outside}\n"
            )
            kustomization.write_text(
                json.dumps(
                    {
                        "apiVersion": "kustomize.config.k8s.io/v1beta1",
                        "kind": "Kustomization",
                        "resources": ["../service.yaml"],
                    }
                )
            )
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.check_kustomization(root, Path("gitops/platform/sample"))
            manifest.unlink()
            manifest.symlink_to(kustomization)
            kustomization.write_text(
                json.dumps(
                    {
                        "apiVersion": "kustomize.config.k8s.io/v1beta1",
                        "kind": "Kustomization",
                        "resources": ["service.yaml"],
                    }
                )
            )
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.check_kustomization(root, Path("gitops/platform/sample"))

    def test_pinned_schema_rejects_invalid_builtin_and_tamper(self):
        corpus = ROOT / "scripts/validation/platform/schemas"
        schema = ASSURANCE.load_schema(corpus, "apps/v1:Deployment")
        invalid = {
            "apiVersion": "apps/v1",
            "kind": "Deployment",
            "metadata": {"name": "bad"},
            "spec": {"replicas": "not-an-integer"},
        }
        self.assertTrue(ASSURANCE.schema_findings(schema, invalid))
        with tempfile.TemporaryDirectory() as temporary:
            copied = Path(temporary)
            (copied / "manifest.json").write_bytes(
                (corpus / "manifest.json").read_bytes()
            )
            (copied / "deployment-apps-v1.json").write_text("{}")
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.load_schema(copied, "apps/v1:Deployment")
            (copied / "deployment-apps-v1.json").write_bytes(
                (corpus / "deployment-apps-v1.json").read_bytes()
            )
            manifest = json.loads((copied / "manifest.json").read_text())
            manifest["schemas"]["v1:Service"] = manifest["schemas"][
                "apps/v1:Deployment"
            ]
            (copied / "manifest.json").write_text(json.dumps(manifest))
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.load_schema(copied, "v1:Service")

    def test_unknown_gvk_cannot_become_schema_pass(self):
        self.assertEqual(ASSURANCE.schema_class("example.io/v1:Gadget"), "UNSUPPORTED")
        for gvk in sorted(ASSURANCE.KNOWN_CR):
            with self.subTest(gvk=gvk):
                self.assertEqual(ASSURANCE.schema_class(gvk), "PASS")
        self.assertEqual(ASSURANCE.schema_class("v1:Service"), "PASS")
        with mock.patch.object(
            ASSURANCE, "KNOWN_CR", ASSURANCE.KNOWN_CR | {"example.io/v1:PendingCR"}
        ):
            self.assertEqual(
                ASSURANCE.schema_class("example.io/v1:PendingCR"), "SKIPPED"
            )

    def _argo_tree(self, root: Path, helm: str = "") -> None:
        for name, body in {
            "gitops/platform/holder": "resources: [app.yaml]\n",
            "gitops/platform/base": "resources: [map.yaml]\n",
        }.items():
            directory = root / name
            directory.mkdir(parents=True)
            (directory / "kustomization.yaml").write_text(
                "apiVersion: kustomize.config.k8s.io/v1beta1\n"
                "kind: Kustomization\n" + body
            )
        (root / "gitops/platform/base/map.yaml").write_text("kind: ConfigMap\n")
        (root / "gitops/platform/holder/app.yaml").write_text(
            "apiVersion: argoproj.io/v1alpha1\nkind: Application\n"
            "metadata: {name: base, namespace: argocd}\n"
            "spec:\n  source:\n    path: gitops/platform/base\n"
        )

    def test_changed_base_selects_the_application_root_that_consumes_it(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._argo_tree(root)
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/platform/base/map.yaml"]),
                [Path("gitops/platform/base"), Path("gitops/platform/holder")],
            )

    def test_changed_application_selects_its_source_root(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._argo_tree(root)
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/platform/holder/app.yaml"]),
                [Path("gitops/platform/base"), Path("gitops/platform/holder")],
            )
            (root / "gitops/platform/holder/app.yaml").write_text(
                "apiVersion: argoproj.io/v1alpha1\nkind: Application\n"
                "spec: {source: [not, a, mapping]}\n"
            )
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE.affected_roots(root, ["gitops/platform/base/map.yaml"])

    def test_applicationset_directories_close_over_workload_roots(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._argo_tree(root)
            workload = root / "gitops/workloads/app"
            workload.mkdir(parents=True)
            (workload / "kustomization.yaml").write_text(
                "apiVersion: kustomize.config.k8s.io/v1beta1\n"
                "kind: Kustomization\nresources: [map.yaml]\n"
            )
            (workload / "map.yaml").write_text("kind: ConfigMap\n")
            (root / "gitops/platform/holder/app.yaml").write_text(
                "apiVersion: argoproj.io/v1alpha1\nkind: ApplicationSet\n"
                "spec:\n  generators:\n  - git:\n      directories:\n"
                "      - path: gitops/workloads/*\n"
                "  template:\n    spec:\n      source: {path: '{{path}}'}\n"
            )
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/workloads/app/map.yaml"]),
                [Path("gitops/platform/holder"), Path("gitops/workloads/app")],
            )

    def test_an_app_change_selects_every_ingress_root(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            names = (
                "gitops/platform/ingress-routes",
                "gitops/platform/monitoring",
                "gitops/workloads/adminer",
                "gitops/workloads/my-api",
            )
            for name in names:
                (root / name).mkdir(parents=True)
                (root / name / "kustomization.yaml").write_text(
                    "apiVersion: kustomize.config.k8s.io/v1beta1\n"
                    "kind: Kustomization\nresources: [map.yaml]\n"
                )
                (root / name / "map.yaml").write_text("kind: ConfigMap\n")
            expected = [Path(n) for n in names if not n.endswith("monitoring")]
            for changed in expected:
                with self.subTest(changed=changed):
                    self.assertEqual(
                        ASSURANCE.affected_roots(root, [f"{changed}/map.yaml"]),
                        expected,
                    )
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/platform/monitoring/map.yaml"]),
                [Path("gitops/platform/monitoring")],
            )
            # A removed app can leave its route behind, so it is judged as well.
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/workloads/gone/ingress.yaml"]),
                expected,
            )
            self.assertEqual(
                ASSURANCE.affected_roots(root, ["gitops/platform/kiali/ingress.yaml"]),
                expected,
            )
            # A removed app never hides another manifest that no root owns.
            stray = root / "gitops/workloads/stray"
            stray.mkdir()
            (stray / "kustomisation.yaml").write_text("kind: Kustomization\n")
            (root / "gitops/workloads/README.md").write_text("# Workloads\n")
            removed = "gitops/workloads/gone/kustomization.yaml"
            with self.assertRaisesRegex(ASSURANCE.AssuranceError, "no Kustomize owner"):
                ASSURANCE.affected_roots(
                    root, [removed, "gitops/workloads/stray/kustomisation.yaml"]
                )
            self.assertEqual(
                ASSURANCE.affected_roots(root, [removed, "gitops/workloads/README.md"]),
                expected,
            )

    def test_a_scoped_app_change_runs_the_ingress_contract(self):
        for changed in (
            "gitops/workloads/adminer/ingress.yaml",
            "gitops/workloads/gone/ingress.yaml",
        ):
            with (
                self.subTest(changed=changed),
                mock.patch.object(
                    ASSURANCE, "validate_ingress", return_value=[]
                ) as contract,
                mock.patch.object(ASSURANCE, "_tool_is_pinned", return_value=True),
                mock.patch.object(ASSURANCE, "_render", return_value=[]),
                mock.patch.object(
                    ASSURANCE, "validate_project_scope", return_value=set()
                ),
            ):
                rows = ASSURANCE.run(ROOT, Path("/unused"), [changed])
                targets = {row["target"].partition("#")[0] for row in rows}
                self.assertNotIn("gitops/platform/monitoring", targets)
                contract.assert_called_once()

    def test_a_partial_root_set_never_judges_the_ingress_contract(self):
        with (
            mock.patch.object(
                ASSURANCE,
                "affected_roots",
                return_value=[Path("gitops/platform/network-policies")],
            ),
            mock.patch.object(ASSURANCE, "validate_ingress") as contract,
            mock.patch.object(ASSURANCE, "_tool_is_pinned", return_value=True),
            mock.patch.object(ASSURANCE, "_render", return_value=[]),
            mock.patch.object(ASSURANCE, "validate_project_scope", return_value=set()),
        ):
            ASSURANCE.run(ROOT, Path("/unused"), ["gitops/any.yaml"])
        contract.assert_not_called()

    def test_ingress_findings_fail_a_run_without_the_routes_root(self):
        routes = Path("gitops/platform/ingress-routes")
        roots = [path for path in ASSURANCE.discover_roots(ROOT) if path != routes]
        with (
            mock.patch.object(ASSURANCE, "discover_roots", return_value=roots),
            mock.patch.object(
                ASSURANCE, "validate_ingress", return_value=["INGRESS_MISSING a/b"]
            ),
            mock.patch.object(ASSURANCE, "_tool_is_pinned", return_value=True),
            mock.patch.object(ASSURANCE, "_render", return_value=[]),
            mock.patch.object(ASSURANCE, "validate_project_scope", return_value=set()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            rows = ASSURANCE.run(ROOT, Path("/unused"))
        self.assertEqual(
            [row["target"] for row in rows if row["result"] == "FAIL"],
            ["gitops/apps/root"],
        )

    def test_a_refusal_names_its_cause_and_a_system_error_does_not(self):
        for error, shown in (
            (ASSURANCE.AssuranceError("unsafe changed path"), "unsafe changed path"),
            (OSError("SENTINEL_VALUE"), "filesystem error"),
        ):
            with (
                self.subTest(shown=shown),
                mock.patch.object(sys, "argv", ["assurance.py"]),
                mock.patch.object(ASSURANCE, "run", side_effect=error),
                contextlib.redirect_stderr(io.StringIO()) as errors,
            ):
                self.assertEqual(ASSURANCE.main(), 1)
                self.assertEqual(errors.getvalue(), f"PLATFORM_REFUSED {shown}\n")

    def test_ingress_findings_reach_stderr_and_not_the_report(self):
        finding = "INGRESS_MESH apps/my-api"
        with (
            mock.patch.object(ASSURANCE, "validate_ingress", return_value=[finding]),
            mock.patch.object(ASSURANCE, "_tool_is_pinned", return_value=True),
            mock.patch.object(ASSURANCE, "_render", return_value=[]),
            mock.patch.object(ASSURANCE, "validate_project_scope", return_value=set()),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            rows = ASSURANCE.run(ROOT, Path("/unused"))
        self.assertEqual(errors.getvalue(), finding + "\n")
        self.assertNotIn("INGRESS_", json.dumps(rows))
        failed = [r["target"] for r in rows if r["result"] == "FAIL"]
        self.assertIn("gitops/platform/ingress-routes", failed)

    def test_applicationset_closure_fails_closed_on_unsupported_shapes(self):
        def document(generators, path="{{path}}"):
            return {
                "apiVersion": "argoproj.io/v1alpha1",
                "kind": "ApplicationSet",
                "spec": {
                    "generators": generators,
                    "template": {"spec": {"source": {"path": path}}},
                },
            }

        roots = [Path("gitops/workloads/app")]
        git = {"git": {"directories": [{"path": "gitops/workloads/*"}]}}
        self.assertEqual(ASSURANCE._application_targets(document([git]), roots), roots)
        for name, bad in {
            "matrix": document([{"matrix": {"generators": [git]}}]),
            "list": document([{"list": {"elements": []}}]),
            "merge": document([{"merge": {"generators": [git]}}]),
            "git-and-list": document([{**git, "list": {"elements": []}}]),
            "git-files": document([{"git": {"files": [{"path": "x.json"}]}}]),
            "templated-path": document([git], "{{path.path}}"),
            "templated-prefix": document([git], "gitops/{{path.basename}}"),
        }.items():
            with self.subTest(name), self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE._application_targets(bad, roots)

    def test_helm_value_files_and_parameters_are_unsupported(self):
        source = {"chart": "c", "repoURL": "https://r", "targetRevision": "1"}
        for key, value in (("valueFiles", ["v.yaml"]), ("parameters", [])):
            with self.assertRaises(ASSURANCE.AssuranceError):
                ASSURANCE._helm_options({**source, "helm": {key: value}})
            application = {
                "apiVersion": "argoproj.io/v1alpha1",
                "kind": "Application",
                "metadata": {"name": "chart", "namespace": "argocd"},
                "spec": {"project": "p", "source": {**source, "helm": {key: value}}},
            }
            self.assertEqual(
                ASSURANCE.validate_project_scope(
                    {"gitops/platform/holder": [application]}
                ),
                {"gitops/platform/holder"},
            )
        ASSURANCE._helm_options({**source, "helm": {"releaseName": "x", "values": ""}})

    def test_helm_application_yields_a_defer_render_row(self):
        application = {
            "apiVersion": "argoproj.io/v1alpha1",
            "kind": "Application",
            "metadata": {"name": "chart", "namespace": "argocd"},
            "spec": {
                "source": {"chart": "c", "repoURL": "https://r", "targetRevision": "1"}
            },
        }
        local = copy.deepcopy(application)
        local["metadata"]["name"] = "local"
        local["spec"]["source"] = {"path": "gitops/x"}
        with (
            mock.patch.object(
                ASSURANCE,
                "discover_roots",
                return_value=[Path("gitops/platform/holder")],
            ),
            mock.patch.object(ASSURANCE, "_tool_is_pinned", return_value=True),
            mock.patch.object(ASSURANCE, "_render", return_value=[application, local]),
        ):
            rows = ASSURANCE.run(ROOT, Path("/tmp/kustomize"))
        helm = [row for row in rows if row["target"].endswith("#Application/chart")]
        self.assertEqual(
            [(row["depth"], row["result"]) for row in helm], [("render", "DEFER")]
        )
        self.assertNotEqual(helm[0]["fallback"], "none")
        self.assertFalse([r for r in rows if r["target"].endswith("/local")])

    def _schema_rows(self, document):
        with (
            mock.patch.object(
                ASSURANCE, "discover_roots", return_value=[Path("gitops/platform/a")]
            ),
            mock.patch.object(ASSURANCE, "_tool_is_pinned", return_value=True),
            mock.patch.object(ASSURANCE, "_render", return_value=[document]),
        ):
            rows = ASSURANCE.run(ROOT, Path("/tmp/kustomize"))
        return [row for row in rows if row["depth"] == "schema-policy"]

    def test_known_crd_with_vendored_schema_passes_valid_and_fails_invalid(self):
        (valid_row,) = self._schema_rows(
            {
                "apiVersion": "argoproj.io/v1alpha1",
                "kind": "Rollout",
                "metadata": {"name": "r"},
                "spec": {"replicas": 1},
            }
        )
        self.assertEqual(valid_row["result"], "PASS")
        self.assertEqual(valid_row["fallback"], "none")
        self.assertIn("crd-vendored", valid_row["toolVersion"])

        (invalid_row,) = self._schema_rows(
            {
                "apiVersion": "argoproj.io/v1alpha1",
                "kind": "Rollout",
                "metadata": {"name": "r"},
                "spec": {"replicas": "not-an-integer"},
            }
        )
        self.assertEqual(invalid_row["result"], "FAIL")

    def test_known_crd_without_schema_is_skipped_and_not_blocking(self):
        with mock.patch.object(
            ASSURANCE, "KNOWN_CR", ASSURANCE.KNOWN_CR | {"example.io/v1:PendingCR"}
        ):
            (row,) = self._schema_rows(
                {
                    "apiVersion": "example.io/v1",
                    "kind": "PendingCR",
                    "metadata": {"name": "p"},
                }
            )
        self.assertEqual(row["result"], "SKIPPED")
        self.assertEqual(row["fallback"], "external-crd-schema-unavailable")
        self.assertNotIn(row["result"], ASSURANCE.BLOCKING_RESULTS)

    def test_unknown_kind_is_unsupported_and_blocking(self):
        (row,) = self._schema_rows(
            {
                "apiVersion": "example.io/v1",
                "kind": "Gadget",
                "metadata": {"name": "g"},
            }
        )
        self.assertEqual(row["result"], "UNSUPPORTED")
        self.assertEqual(row["fallback"], "no-pinned-schema")
        self.assertIn(row["result"], ASSURANCE.BLOCKING_RESULTS)
        self.assertIn("FAIL", ASSURANCE.BLOCKING_RESULTS)

    def test_cross_root_conflict_is_blocking_and_single_result(self):
        first = Path("gitops/platform/a")
        second = Path("gitops/platform/b")
        base = {"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "shared"}}
        changed = {**base, "data": {"key": "different"}}
        with (
            mock.patch.object(
                ASSURANCE, "discover_roots", return_value=[first, second]
            ),
            mock.patch.object(ASSURANCE, "_tool_is_pinned", return_value=True),
            mock.patch.object(ASSURANCE, "_render", side_effect=[[base], [changed]]),
        ):
            rows = ASSURANCE.run(ROOT, Path("/tmp/kustomize"))
        matching = [
            row
            for row in rows
            if row["target"] == second.as_posix() and row["depth"] == "product-semantic"
        ]
        self.assertEqual(len(matching), 1)
        self.assertEqual(matching[0]["result"], "FAIL")

    def test_ingress_class_is_judged_as_a_cluster_resource(self):
        control = "gitops/clusters/local"
        routes = "gitops/platform/ingress-routes"
        managers = [
            {"group": "argoproj.io", "kind": "AppProject"},
            {"group": "argoproj.io", "kind": "Application"},
        ]
        ingress_class = {"group": "networking.k8s.io", "kind": "IngressClass"}

        def rendered(cluster, namespaced):
            project = {
                "apiVersion": "argoproj.io/v1alpha1",
                "kind": "AppProject",
                "metadata": {"name": "platform", "namespace": "argocd"},
                "spec": {
                    "clusterResourceWhitelist": cluster,
                    "namespaceResourceWhitelist": namespaced,
                },
            }
            apps = [
                {
                    "apiVersion": "argoproj.io/v1alpha1",
                    "kind": "Application",
                    "metadata": {
                        "name": path.replace("/", "-"),
                        "namespace": "argocd",
                    },
                    "spec": {
                        "project": "platform",
                        "source": {
                            "path": path,
                            "repoURL": "https://github.com/buenhyden/hy-home.k8s.git",
                            "targetRevision": "main",
                        },
                    },
                }
                for path in (control, routes)
            ]
            document = {
                "apiVersion": "networking.k8s.io/v1",
                "kind": "IngressClass",
                "metadata": {"name": "nginx"},
            }
            return {control: [project, *apps], routes: [document]}

        self.assertEqual(
            ASSURANCE.validate_project_scope(rendered([ingress_class], managers)),
            set(),
        )
        self.assertEqual(
            ASSURANCE.validate_project_scope(rendered([], [*managers, ingress_class])),
            {routes},
        )

    def test_project_whitelist_uses_group_and_kind(self):
        control = "gitops/clusters/local"
        workload = "gitops/platform/service"
        project = {
            "apiVersion": "argoproj.io/v1alpha1",
            "kind": "AppProject",
            "metadata": {"name": "platform", "namespace": "argocd"},
            "spec": {
                "clusterResourceWhitelist": [],
                "namespaceResourceWhitelist": [
                    {"group": "argoproj.io", "kind": "AppProject"},
                    {"group": "argoproj.io", "kind": "Application"},
                    {"group": "", "kind": "Service"},
                ],
            },
        }

        def app(path):
            return {
                "apiVersion": "argoproj.io/v1alpha1",
                "kind": "Application",
                "metadata": {"name": path.replace("/", "-"), "namespace": "argocd"},
                "spec": {
                    "project": "platform",
                    "source": {
                        "path": path,
                        "repoURL": "https://github.com/buenhyden/hy-home.k8s.git",
                        "targetRevision": "main",
                    },
                },
            }

        service = {
            "apiVersion": "v1",
            "kind": "Service",
            "metadata": {"name": "sample", "namespace": "apps"},
        }
        rendered = {
            control: [project, app(control), app(workload)],
            workload: [service],
        }
        self.assertEqual(ASSURANCE.validate_project_scope(rendered), set())
        changed = {**service, "apiVersion": "example.io/v1"}
        self.assertEqual(
            ASSURANCE.validate_project_scope(
                {control: rendered[control], workload: [changed]}
            ),
            {workload},
        )
        self.assertEqual(
            ASSURANCE.validate_project_scope(
                {
                    control: [
                        project,
                        app(control),
                        app(workload),
                        app("gitops/platform/missing"),
                    ],
                    workload: [service],
                }
            ),
            {control},
        )
        moved_project = {
            **project,
            "metadata": {**project["metadata"], "namespace": "other"},
        }
        self.assertIn(
            control,
            ASSURANCE.validate_project_scope(
                {
                    control: [moved_project, app(control), app(workload)],
                    workload: [service],
                }
            ),
        )
        wrong_source = app(workload)
        wrong_source["spec"]["source"]["repoURL"] = (
            "https://github.com/example/other.git"
        )
        self.assertIn(
            control,
            ASSURANCE.validate_project_scope(
                {control: [project, app(control), wrong_source], workload: [service]}
            ),
        )
        valid_source = app(workload)["spec"]["source"]
        for spec in (
            {"project": "platform"},
            {"project": "platform", "source": valid_source, "sources": [valid_source]},
            {"project": "platform", "source": {**valid_source, "plugin": {}}},
            {
                "project": "platform",
                "source": {
                    "repoURL": valid_source["repoURL"],
                    "targetRevision": "main",
                },
            },
        ):
            with self.subTest(spec=sorted(spec)):
                unsupported = {**app(workload), "spec": spec}
                self.assertIn(
                    control,
                    ASSURANCE.validate_project_scope(
                        {
                            control: [project, app(control), unsupported],
                            workload: [service],
                        }
                    ),
                )

    def test_workload_generator_requires_local_repo_and_revision(self):
        control = "gitops/clusters/local"
        workload = "gitops/workloads/demo"
        repo = "https://github.com/buenhyden/hy-home.k8s.git"
        project = {
            "apiVersion": "argoproj.io/v1alpha1",
            "kind": "AppProject",
            "metadata": {"name": "platform", "namespace": "argocd"},
            "spec": {
                "clusterResourceWhitelist": [],
                "namespaceResourceWhitelist": [
                    {"group": "argoproj.io", "kind": kind}
                    for kind in ("AppProject", "Application", "ApplicationSet")
                ],
            },
        }
        apps = {
            **project,
            "metadata": {"name": "apps", "namespace": "argocd"},
            "spec": {
                "clusterResourceWhitelist": [],
                "namespaceResourceWhitelist": [{"group": "", "kind": "Service"}],
            },
        }
        app = {
            "apiVersion": "argoproj.io/v1alpha1",
            "kind": "Application",
            "metadata": {"name": "control", "namespace": "argocd"},
            "spec": {
                "project": "platform",
                "source": {"path": control, "repoURL": repo, "targetRevision": "main"},
            },
        }
        generator = {
            "apiVersion": "argoproj.io/v1alpha1",
            "kind": "ApplicationSet",
            "metadata": {"name": "apps", "namespace": "argocd"},
            "spec": {
                "generators": [
                    {
                        "git": {
                            "repoURL": repo,
                            "revision": "main",
                            "directories": [{"path": "gitops/workloads/*"}],
                        }
                    }
                ],
                "template": {
                    "spec": {
                        "project": "apps",
                        "source": {
                            "path": "{{path}}",
                            "repoURL": repo,
                            "targetRevision": "main",
                        },
                    }
                },
            },
        }
        service = {
            "apiVersion": "v1",
            "kind": "Service",
            "metadata": {"name": "demo", "namespace": "apps"},
        }
        rendered = {control: [project, apps, app, generator], workload: [service]}
        self.assertEqual(ASSURANCE.validate_project_scope(rendered), set())
        bad_generator = {
            **generator,
            "spec": {
                **generator["spec"],
                "generators": [
                    {
                        "git": {
                            **generator["spec"]["generators"][0]["git"],
                            "revision": "old-main",
                        }
                    }
                ],
            },
        }
        self.assertIn(
            control,
            ASSURANCE.validate_project_scope(
                {control: [project, apps, app, bad_generator], workload: [service]}
            ),
        )
        unsupported_generator = copy.deepcopy(generator)
        unsupported_generator["spec"]["template"]["spec"]["sources"] = [
            unsupported_generator["spec"]["template"]["spec"]["source"]
        ]
        self.assertIn(
            control,
            ASSURANCE.validate_project_scope(
                {
                    control: [project, apps, app, unsupported_generator],
                    workload: [service],
                }
            ),
        )


if __name__ == "__main__":
    unittest.main()
