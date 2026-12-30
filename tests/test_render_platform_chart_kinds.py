"""The chart render check with a synthetic root and a fake helm."""

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/render-platform-chart-kinds.sh"
SERVICE = {
    "apiVersion": "v1",
    "kind": "Service",
    "metadata": {"name": "demo"},
    "spec": {"ports": [{"port": 80}]},
}
APPLICATION = {
    "apiVersion": "argoproj.io/v1alpha1",
    "kind": "Application",
    "metadata": {"name": "platform-demo"},
    "spec": {
        "source": {
            "repoURL": "https://charts.invalid",
            "chart": "demo",
            "targetRevision": "1.0.0",
            "helm": {"values": "a: 1\n"},
        },
        "destination": {"namespace": "demo"},
    },
}
PROJECT = {
    "spec": {
        "namespaceResourceWhitelist": [
            {"group": "", "kind": "Service"},
            {"group": "networking.istio.io", "kind": "Sidecar"},
        ]
    },
}
FAKE_HELM = """#!/bin/sh
echo run >> "$FAKE_DIR/runs"
if [ "$(wc -l < "$FAKE_DIR/runs")" -le "$FAKE_FAILURES" ]; then
  echo "registry unavailable" >&2
  exit 1
fi
cat "$FAKE_DIR/rendered"
"""


class RenderPlatformChartKindsTest(unittest.TestCase):
    def render(self, *documents, failures=0, application=APPLICATION, extra=None):
        with tempfile.TemporaryDirectory() as directory:
            base = pathlib.Path(directory)
            for path, value in (
                ("root/gitops/apps/root/platform-demo-app.yaml", application),
                ("root/gitops/clusters/local/appproject-platform.yaml", PROJECT),
                *((f"root/{path}", value) for path, value in (extra or {}).items()),
            ):
                target = base / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(value), encoding="utf-8")
            (base / "rendered").write_text(
                "\n---\n".join(json.dumps(item) for item in documents),
                encoding="utf-8",
            )
            helm = base / "bin/helm"
            helm.parent.mkdir()
            helm.write_text(FAKE_HELM, encoding="utf-8")
            helm.chmod(0o755)
            python = helm.parent / "python3"
            python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
            python.chmod(0o755)
            result = subprocess.run(
                ["bash", str(SCRIPT), str(base / "root")],
                env={
                    **os.environ,
                    "PATH": f"{helm.parent}:{os.environ['PATH']}",
                    "FAKE_DIR": str(base),
                    "FAKE_FAILURES": str(failures),
                },
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            log = base / "runs"
            runs = len(log.read_text().splitlines()) if log.exists() else 0
        return result.returncode, result.stdout + result.stderr, runs

    def test_an_allowed_and_valid_render_passes(self):
        code, output, runs = self.render(SERVICE)
        self.assertEqual((code, runs), (0, 1), output)
        self.assertIn("not checked: none", output)

    def test_a_kind_outside_the_project_fails(self):
        secret = {"apiVersion": "v1", "kind": "Secret", "metadata": {"name": "demo"}}
        code, output, _ = self.render(SERVICE, secret)
        self.assertEqual(code, 1, output)
        self.assertIn("core/Secret is missing from the platform AppProject", output)

    def test_a_document_that_breaks_its_schema_fails(self):
        broken = {**SERVICE, "spec": {"ports": [{"port": "eighty"}]}}
        code, output, _ = self.render(broken)
        self.assertEqual(code, 1, output)
        self.assertIn("Service/demo does not match its schema", output)

        sidecar = {
            "apiVersion": "networking.istio.io/v1",
            "kind": "Sidecar",
            "metadata": {"name": "demo"},
            "spec": {"egress": "broken"},
        }
        code, output, _ = self.render(sidecar)
        self.assertEqual(code, 1, output)
        self.assertIn("Sidecar/demo does not match its schema", output)

    def test_an_empty_render_and_unread_values_fail(self):
        code, output, _ = self.render()
        self.assertEqual(code, 1, output)
        self.assertIn("platform-demo: chart rendered no object", output)
        moved = json.loads(json.dumps(APPLICATION))
        moved["spec"]["source"]["helm"] = {"valuesObject": {"a": 1}}
        code, output, runs = self.render(SERVICE, application=moved)
        self.assertEqual((code, runs), (1, 0), output)
        self.assertIn("does not read: valuesObject", output)

    def test_a_chart_in_another_source_form_fails(self):
        source = APPLICATION["spec"]["source"]
        several = {**APPLICATION, "spec": {"sources": [source]}}
        for path, document in (
            ("gitops/apps/root/other.yaml", several),
            ("gitops/apps/root/other.yml", APPLICATION),
            ("gitops/apps/root/nested/other.yaml", APPLICATION),
            (
                "gitops/clusters/local/set.yaml",
                {
                    "kind": "ApplicationSet",
                    "spec": {"template": {"spec": {"source": source}}},
                },
            ),
        ):
            with self.subTest(path=path, kind=document["kind"]):
                code, output, runs = self.render(SERVICE, extra={path: document})
                self.assertEqual((code, runs), (1, 0), output)
                self.assertIn(
                    f"chart source in a form that is not read: {path}", output
                )

    def test_a_rendered_object_without_a_type_fails(self):
        for broken in ({"kind": "Deployment"}, {"apiVersion": "v1"}, ["text"], "text"):
            with self.subTest(broken=broken):
                code, output, _ = self.render(SERVICE, broken)
                self.assertEqual(code, 1, output)
                self.assertIn("rendered an object without apiVersion or kind", output)
        # Charts leave empty documents between their templates.
        self.assertEqual(self.render(SERVICE, None)[0], 0)

    def test_one_repository_failure_is_retried_and_two_fail(self):
        code, output, runs = self.render(SERVICE, failures=1)
        self.assertEqual((code, runs), (0, 2), output)
        code, output, runs = self.render(SERVICE, failures=2)
        self.assertEqual((code, runs), (1, 2), output)
        self.assertIn("chart render failed twice", output)


if __name__ == "__main__":
    unittest.main()
