"""The upstream version report with synthetic pins and release indexes."""

import datetime as dt
import http.client
import http.server
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import threading
import unittest
from unittest import mock

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "check_upstream_versions", ROOT / "scripts/check-upstream-versions.py"
)
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
NOW = dt.datetime(2026, 1, 31, tzinfo=dt.UTC)


def index(**charts):
    return yaml.safe_dump(
        {
            "entries": {
                name.replace("_", "-"): [
                    {"version": version, "created": created}
                    for version, created in rows.items()
                ]
                for name, rows in charts.items()
            }
        }
    ).encode()


class UpstreamVersionsTest(unittest.TestCase):
    def report(
        self,
        demo,
        k3s=(("v1.36.8+k3s1", "2026-01-01T00:00:00Z", False),),
        trusted=(),
        advisories=None,
    ):
        old = "2026-01-01T00:00:00Z"
        pages = {
            "https://charts.invalid/index.yaml": demo,
            "https://argoproj.github.io/argo-helm/index.yaml": index(
                argo_cd={"10.0.0": old}
            ),
            "https://metallb.github.io/metallb/index.yaml": index(
                metallb={"0.16.2": old}
            ),
            CHECK.K3S_RELEASES: json.dumps(
                [
                    {
                        "tag_name": tag,
                        "published_at": published,
                        "prerelease": early,
                        "draft": False,
                    }
                    for tag, published, early in k3s
                ]
            ).encode(),
        }

        def read(url):
            if isinstance(pages[url], Exception):
                raise pages[url]
            return pages[url]

        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            for path, text in (
                (
                    "gitops/apps/root/demo.yaml",
                    "kind: Application\nmetadata: {name: platform-demo}\nspec: {source: {chart: demo, repoURL: 'https://charts.invalid/',"
                    " targetRevision: v1.0.0}}\n",
                ),
                (
                    "infrastructure/bootstrap-local.sh",
                    "helm upgrade --install metallb metallb/metallb \\\n"
                    "  --version 0.16.2 \\\n"
                    "helm upgrade --install argocd argo/argo-cd \\\n"
                    "  --version 10.0.0 \\\n",
                ),
                (
                    "infrastructure/k3d/k3d-cluster.yaml",
                    "image: rancher/k3s:v1.36.8-k3s1\n",
                ),
            ):
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(text, encoding="utf-8")
            (root / ".github").mkdir()
            policy = json.loads((ROOT / ".github/dependency-policy.json").read_text())
            policy["trusted"]["packages"] = list(trusted)
            (root / ".github/dependency-policy.json").write_text(json.dumps(policy))
            return CHECK.report(root, read, NOW, advisories=advisories)

    def test_the_token_goes_to_the_github_api_only_and_never_with_a_redirect(self):
        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "synthetic"}):
            chart = CHECK.request_for("https://charts.invalid/index.yaml")
            api = CHECK.request_for(CHECK.K3S_RELEASES)
        self.assertFalse(chart.has_header("Authorization"))
        self.assertNotIn("Authorization", api.headers)
        self.assertIn("Authorization", api.unredirected_hdrs)

    def test_a_response_cut_short_is_an_error(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Length", "4" if self.path == "/ok" else "9")
                self.end_headers()
                self.wfile.write(b"body")

            def log_message(self, *_):
                pass

        with http.server.HTTPServer(("127.0.0.1", 0), Handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            base = f"http://127.0.0.1:{server.server_port}"
            self.assertEqual(CHECK.fetch(f"{base}/ok"), b"body")
            with self.assertRaises(ValueError):
                CHECK.fetch(f"{base}/cut")
            server.shutdown()

    def test_a_chart_in_another_source_form_is_not_skipped(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory, "gitops/apps/root/demo.yaml")
            path.parent.mkdir(parents=True)
            path.write_text(
                "spec: {sources: [{chart: demo, repoURL: 'https://charts.invalid'}]}\n"
            )
            with self.assertRaisesRegex(ValueError, "chart source in a form"):
                CHECK.pins(pathlib.Path(directory))

    def test_current_pins_need_no_attention(self):
        text, attention = self.report(index(demo={"v1.0.0": "2026-01-01T00:00:00Z"}))
        self.assertFalse(attention, text)
        self.assertIn("`k3s` v1.36.8+k3s1", text)

    def test_the_newest_and_the_ready_release_are_both_named(self):
        text, attention = self.report(
            index(
                demo={
                    "v1.0.0": "2026-01-01T00:00:00Z",
                    "v1.10.0": "2026-01-20T00:00:00Z",
                    "v1.9.0": "2026-01-10T00:00:00Z",
                    "v2.0.0": "2026-01-20T00:00:00Z",
                    "v3.0.0-rc.1": "2026-01-01T00:00:00Z",
                    "v9.0.0\nREPORT_END": "2026-01-01T00:00:00Z",
                    "v٩.0.0": "2026-01-01T00:00:00Z",
                }
            )
        )
        self.assertTrue(attention)
        self.assertIn(
            "| `platform-demo` | v1.0.0 | v2.0.0 | major | 2026-01-20 | v1.10.0 |", text
        )
        self.assertNotIn("rc.1", text)

    def test_a_trusted_entry_names_the_chart(self):
        demo = index(
            demo={"v1.0.0": "2026-01-01T00:00:00Z", "v1.0.1": "2026-01-27T00:00:00Z"}
        )
        entry = {
            "ecosystem": "helm",
            "name": "demo",
            "days": 2,
            "owner": "platform",
            "reason": "synthetic",
            "expires": "2026-12-31",
        }
        self.assertIn("| 2026-01-27 | 없음 |", self.report(demo)[0])
        self.assertIn("| 2026-01-27 | v1.0.1 |", self.report(demo, trusted=[entry])[0])

    def test_a_k3s_prerelease_is_ignored_and_a_release_reported(self):
        demo = index(demo={"v1.0.0": "2026-01-01T00:00:00Z"})
        old = ("v1.36.8+k3s1", "2026-01-01T00:00:00Z", False)
        early = ("v1.38.0+k3s1", "2026-01-02T00:00:00Z", True)
        self.assertFalse(self.report(demo, (old, early))[1])
        text, attention = self.report(
            demo, (old, early, ("v1.36.8+k3s2", "2026-01-30T00:00:00Z", False))
        )
        self.assertTrue(attention)
        self.assertIn("| v1.36.8+k3s2 | patch | 2026-01-30 | 없음 |", text)

    def test_high_severity_advisory_bypasses_wait_while_moderate_waits(self):
        demo = index(
            demo={"v1.0.0": "2026-01-01T00:00:00Z", "v1.0.1": "2026-01-30T00:00:00Z"}
        )
        mod_text, _ = self.report(
            demo, advisories={("demo", "v1.0.1"): {"severity": "moderate", "cvss": 5.3}}
        )
        self.assertIn("| 2026-01-30 | 없음 |", mod_text)
        high_text, _ = self.report(
            demo, advisories={("demo", "v1.0.1"): {"severity": "high", "cvss": 7.5}}
        )
        self.assertIn("| 2026-01-30 | v1.0.1 |", high_text)
        self.assertIn("High/Critical(CVSS >= 7.0 또는 KEV)", high_text)

    def test_an_unreadable_or_incomplete_index_is_never_current(self):
        for demo in (
            OSError("unreachable"),
            http.client.IncompleteRead(b""),
            b"[" * 50_000,
            b"not: [valid",
            index(other={"v1.0.0": "2026-01-01T00:00:00Z"}),
            index(demo={"v0.9.0": "2026-01-01T00:00:00Z"}),
        ):
            with self.subTest(demo=demo):
                text, attention = self.report(demo)
                self.assertTrue(attention)
                self.assertIn(
                    "확인하지 못함(최신이라는 뜻이 아님):** `platform-demo`", text
                )
                self.assertIn("`k3s` v1.36.8+k3s1", text)


if __name__ == "__main__":
    unittest.main()
