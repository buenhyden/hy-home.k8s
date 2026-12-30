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
    "spec": {"namespaceResourceWhitelist": [{"group": "", "kind": "Service"}]},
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
    def render(self, *documents, failures=0):
        with tempfile.TemporaryDirectory() as directory:
            base = pathlib.Path(directory)
            for path, value in (
                ("root/gitops/apps/root/platform-demo-app.yaml", APPLICATION),
                ("root/gitops/clusters/local/appproject-platform.yaml", PROJECT),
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
            runs = len((base / "runs").read_text().splitlines())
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

    def test_one_repository_failure_is_retried_and_two_fail(self):
        code, output, runs = self.render(SERVICE, failures=1)
        self.assertEqual((code, runs), (0, 2), output)
        code, output, runs = self.render(SERVICE, failures=2)
        self.assertEqual((code, runs), (1, 2), output)
        self.assertIn("chart render failed twice", output)


if __name__ == "__main__":
    unittest.main()
