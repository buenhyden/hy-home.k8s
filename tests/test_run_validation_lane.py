"""Production-isolation and pure selector regressions for validation lanes."""

from __future__ import annotations

import ast
import importlib.util
import itertools
import hashlib
from dataclasses import replace
import json
import os
import pwd
import re
import selectors
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from types import SimpleNamespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "run-validation-lane.py"
SPEC = importlib.util.spec_from_file_location("run_validation_lane_tested", MODULE_PATH)
if SPEC is None or SPEC.loader is None:  # pragma: no cover - import boundary
    raise RuntimeError(f"cannot load validation runner from {MODULE_PATH}")
RUNNER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = RUNNER
SPEC.loader.exec_module(RUNNER)

SELFTEST_ENV = "HY_HOME_K8S_VALIDATION_LANE_SELFTEST"
CONTEXT_ENV = "HY_HOME_K8S_VALIDATION_LANE_CONTEXT"
POST_VALIDATE_CONTEXT = "post-validate-bounded-selftest"
QUALITY_MARKER = "[PASS] repository quality gates passed"


class _ContractModule:
    @staticmethod
    def select_paths(contract, paths, lane, root):
        del contract, paths, lane, root
        return {"validators": ["repository-quality"]}


class _RemoteLiveContractModule:
    @staticmethod
    def select_paths(contract, paths, lane, root):
        del contract, paths, lane, root
        return {"validators": ["remote-live-check"]}


CONTRACT = {
    "validators": [
        {
            "id": "repository-quality",
            "argv": [
                "python3",
                "scripts/validation/repository/quality.py",
                "--root",
                ".",
            ],
            "lanes": ["affected", "staged"],
            "evidenceLane": "repo-static",
            "optional": False,
            "fallback": {"status": "FAIL", "reason": "required"},
        }
    ]
}


def bounded_result(stdout: str = "", stderr: str = "", returncode: int = 0) -> object:
    def stream(value: str):
        payload = value.encode("utf-8")
        return RUNNER.StreamObservation(
            observed_bytes=len(payload),
            sha256=hashlib.sha256(payload).hexdigest(),
            retained=payload,
            complete=True,
        )

    return RUNNER.BoundedCommandResult(
        status="completed",
        returncode=returncode,
        stdout=stream(stdout),
        stderr=stream(stderr),
        cleanup_complete=True,
    )


class StructuredPlatformResultTest(unittest.TestCase):
    CONTRACT = {
        "validators": [
            {
                "id": "platform-assurance",
                "argv": ["python3", "scripts/validate-platform-assurance.py"],
                "lanes": ["affected", "staged"],
                "evidenceLane": "repo-static",
                "optional": False,
                "fallback": {"status": "FAIL", "reason": "required"},
                "structuredResults": "platform-depth-v2",
            }
        ]
    }

    @staticmethod
    def row(**changes):
        return {
            "target": "gitops/apps/root",
            "depth": "render",
            "tool": "kubectl",
            "toolVersion": "v1.35.0",
            "fallback": "none",
            "result": "PASS",
        } | changes

    def complete_report(self):
        roots = {
            path.parent.relative_to(ROOT).as_posix()
            for path in ROOT.glob("gitops/**/kustomization.yaml")
        } | {"examples/sample-app"}
        rows = []
        for target in sorted(roots):
            rows.extend(
                (
                    self.row(
                        target=target,
                        depth="syntax",
                        tool="none",
                        toolVersion="none",
                        fallback="pre-commit-check-yaml",
                        result="DEFER",
                    ),
                    self.row(target=target),
                    self.row(
                        target=f"{target}#v1:ConfigMap",
                        depth="schema-policy",
                        tool="jsonschema",
                        toolVersion="4.26.0+k8s1.35.0",
                    ),
                    self.row(
                        target=target,
                        depth="product-semantic",
                        tool="none",
                        toolVersion="none",
                        fallback=(
                            "not-applicable"
                            if target == "examples/sample-app"
                            else "separate-required-gate"
                        ),
                        result=(
                            "NOT_APPLICABLE"
                            if target == "examples/sample-app"
                            else "DEFER"
                        ),
                    ),
                    self.row(
                        target=target,
                        depth="live-observation",
                        tool="none",
                        toolVersion="none",
                        fallback="operator-live-check",
                        result="DEFER",
                    ),
                )
            )
        return {"version": 2, "results": rows}

    def run_report(
        self,
        payload: str,
        *,
        returncode: int = 0,
        complete: bool = True,
        stderr: str = "",
    ):
        completed = bounded_result(payload, stderr, returncode=returncode)
        if not complete:
            completed = replace(
                completed,
                stdout=replace(completed.stdout, complete=False),
            )
        with (
            patch.object(RUNNER, "resolve_tool", return_value="/usr/bin/python3"),
            patch.object(RUNNER, "run_bounded_command", return_value=completed),
            redirect_stdout(StringIO()) as output,
        ):
            status = RUNNER.run_selected(
                ROOT,
                "staged",
                ["gitops/apps/root/kustomization.yaml"],
                self.CONTRACT,
                _ContractModule,
                validator_ids=["platform-assurance"],
            )
        return status, output.getvalue()

    def test_target_depth_results_expose_safe_metadata_and_defer(self):
        report = self.complete_report()
        report["results"].append(
            self.row(
                target="gitops/apps/root#argoproj.io/v1alpha1:Application",
                depth="schema-policy",
                tool="none",
                toolVersion="none",
                fallback="external-crd-schema-unavailable",
                result="DEFER",
            )
        )
        status, output = self.run_report(json.dumps(report))
        self.assertEqual(status, 0)
        self.assertIn("[PASS] platform-assurance ", output)
        self.assertIn("[PASS] platform-assurance-depth ", output)
        self.assertIn("[DEFER] platform-assurance-depth ", output)
        self.assertIn('target="gitops/apps/root"', output)
        self.assertIn('depth="render"', output)
        self.assertIn('toolVersion="v1.35.0"', output)
        self.assertIn('fallback="operator-live-check"', output)
        self.assertIn('lane="staged"', output)
        self.assertIn("[NOT_APPLICABLE] platform-assurance-depth ", output)

    def run_with_extra(self, *extra):
        report = self.complete_report()
        report["results"].extend(extra)
        return self.run_report(json.dumps(report))

    def schema_row(self, result, fallback, **changes):
        return (
            self.row(
                target="gitops/apps/root#argoproj.io/v1alpha1:Rollout",
                depth="schema-policy",
                tool="none",
                toolVersion="none",
                fallback=fallback,
                result=result,
            )
            | changes
        )

    def helm_row(self, **changes):
        return (
            self.row(
                target="gitops/apps/root#Application/chart",
                depth="render",
                tool="none",
                toolVersion="none",
                fallback="operator-chart-render",
                result="DEFER",
            )
            | changes
        )

    def test_blocking_results_match_the_producer(self):
        spec = importlib.util.spec_from_file_location(
            "platform_assurance_producer",
            ROOT / "scripts/validation/platform/assurance.py",
        )
        module = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(ROOT / "scripts/validation/platform"))
        try:
            spec.loader.exec_module(module)
        finally:
            sys.path.remove(str(ROOT / "scripts/validation/platform"))
        self.assertEqual(RUNNER.PLATFORM_BLOCKING_RESULTS, module.BLOCKING_RESULTS)

    def test_skipped_schema_row_is_accepted_and_not_blocking(self):
        status, output = self.run_with_extra(
            self.schema_row("SKIPPED", "external-crd-schema-unavailable")
        )
        self.assertEqual(status, 0)
        self.assertIn("[SKIPPED] platform-assurance-depth ", output)
        self.assertIn("[PASS] platform-assurance ", output)

    def test_unsupported_schema_row_blocks_the_gate(self):
        status, output = self.run_with_extra(
            self.schema_row("UNSUPPORTED", "no-pinned-schema")
        )
        self.assertEqual(status, 1)
        self.assertIn("[UNSUPPORTED] platform-assurance-depth ", output)
        self.assertIn("[FAIL] platform-assurance ", output)
        self.assertIn("structured_report=failed-depth", output)

    def test_helm_application_render_row_is_accepted(self):
        status, output = self.run_with_extra(self.helm_row())
        self.assertEqual(status, 0)
        self.assertIn('target="gitops/apps/root#Application/chart"', output)
        self.assertIn('fallback="operator-chart-render"', output)

    def test_malformed_new_shape_rows_are_rejected(self):
        skipped = self.schema_row("SKIPPED", "external-crd-schema-unavailable")
        unsupported = self.schema_row("UNSUPPORTED", "no-pinned-schema")
        for name, row in {
            "skipped-wrong-fallback": skipped | {"fallback": "no-pinned-schema"},
            "skipped-none-fallback": skipped | {"fallback": "none"},
            "unsupported-wrong-fallback": unsupported
            | {"fallback": "external-crd-schema-unavailable"},
            "skipped-on-render": self.row(
                result="SKIPPED", fallback="external-crd-schema-unavailable"
            ),
            "helm-not-defer": self.helm_row(result="PASS"),
            "helm-wrong-fallback": self.helm_row(fallback="operator-live-check"),
            "helm-bad-name": self.helm_row(target="gitops/apps/root#Application/A_b"),
            "helm-tool-claim": self.helm_row(tool="helm", toolVersion="3.0"),
            "chart-fallback-on-plain-render": self.row(
                tool="none",
                toolVersion="none",
                result="DEFER",
                fallback="operator-chart-render",
            ),
            "application-target-on-schema": skipped
            | {"target": "gitops/apps/root#Application/chart"},
        }.items():
            with self.subTest(name):
                status, output = self.run_with_extra(row)
                self.assertEqual(status, 1)
                self.assertIn("structured_report=invalid", output)

    def test_old_syntax_fallback_cannot_impersonate_current_hook_owner(self):
        report = self.complete_report()
        report["results"] = [
            row | {"fallback": "separate-required-gate"}
            if row["target"] == "gitops/apps/root" and row["depth"] == "syntax"
            else row
            for row in report["results"]
        ]
        status, output = self.run_report(json.dumps(report))
        self.assertEqual(status, 1)
        self.assertIn("structured_report=invalid", output)

    def test_syntax_hook_fallback_cannot_claim_product_semantic_depth(self):
        report = self.complete_report()
        report["results"] = [
            row | {"fallback": "pre-commit-check-yaml"}
            if row["target"] == "gitops/apps/root"
            and row["depth"] == "product-semantic"
            else row
            for row in report["results"]
        ]
        status, output = self.run_report(json.dumps(report))
        self.assertEqual(status, 1)
        self.assertIn("structured_report=invalid", output)

    def test_closed_report_rejects_unrun_depth_and_old_version(self):
        valid = self.complete_report()
        for report in (
            valid | {"version": 1},
            valid
            | {
                "results": [
                    row | {"result": "NOT_RUN"}
                    if row["target"] == "gitops/apps/root" and row["depth"] == "render"
                    else row
                    for row in valid["results"]
                ]
            },
        ):
            with self.subTest(version=report["version"]):
                status, output = self.run_report(json.dumps(report))
                self.assertEqual(status, 1)
                self.assertIn("structured_report=invalid", output)

    def test_only_deferred_depths_do_not_pass_static_gate(self):
        payload = json.dumps(
            {
                "version": 2,
                "results": [
                    self.row(
                        depth="live-observation",
                        tool="none",
                        toolVersion="none",
                        fallback="operator-live-check",
                        result="DEFER",
                    )
                ],
            }
        )
        status, output = self.run_report(payload)
        self.assertEqual(status, 1)
        self.assertIn("structured_report=invalid", output)
        self.assertIn("[FAIL] platform-assurance ", output)

    def test_failed_depth_fails_required_gate_even_when_child_exits_zero(self):
        report = self.complete_report()
        report["results"] = [
            self.row(result="FAIL")
            if row["target"] == "gitops/apps/root" and row["depth"] == "render"
            else row
            for row in report["results"]
            if row["target"]
            not in {
                "gitops/apps/root#v1:ConfigMap",
            }
            and not (
                row["target"] == "gitops/apps/root"
                and row["depth"] == "product-semantic"
            )
        ]
        payload = json.dumps(report)
        status, output = self.run_report(payload)
        self.assertEqual(status, 1)
        self.assertIn("[FAIL] platform-assurance-depth ", output)
        self.assertIn("[FAIL] platform-assurance ", output)

    def test_a_failed_depth_shows_only_well_formed_ingress_findings(self):
        report = self.complete_report()
        report["results"] = [
            row
            | {"tool": "python3", "toolVersion": "3.12", "fallback": "none"}
            | {"result": "FAIL"}
            if row["target"] == "gitops/apps/root"
            and row["depth"] == "product-semantic"
            else row
            for row in report["results"]
        ]
        shown = [f"INGRESS_MESH apps/app-{n}" for n in range(10)]
        unsafe = (
            "INGRESS_MESH apps/SENTINEL_VALUE",
            "INGRESS_MESH apps/app password=SENTINEL_VALUE",
            "INGRESS_mesh apps/app",
            "prefix INGRESS_MESH apps/sentinel",
            "Traceback SENTINEL_VALUE",
        )
        stderr = "\n".join([*unsafe, shown[0], *shown])
        status, output = self.run_report(json.dumps(report), stderr=stderr)
        self.assertEqual(status, 1)
        self.assertIn("structured_report=failed-depth", output)
        self.assertIn("findings=" + ",".join(shown[:8]) + ";omitted_findings=2", output)
        self.assertNotIn("SENTINEL_VALUE", output)
        self.assertNotIn("sentinel", output)
        status, output = self.run_report(
            json.dumps(self.complete_report()), stderr=stderr
        )
        self.assertEqual(status, 0)
        self.assertNotIn("INGRESS_", output)

    def test_a_long_or_secret_named_test_is_still_named(self):
        for method, tail in (
            ("test_long_case", " (path='" + "x" * 400 + "')"),
            ("test_a_value_is_not_a_plaintext_secret", ""),
            ("test_a_retry_uses_a_new_token", " (value='SENTINEL_VALUE')"),
        ):
            line = f"FAIL: {method} (tests.test_x.CaseTests.{method}){tail}"
            with self.subTest(method=method):
                shown = RUNNER.failure_snippet(
                    bounded_result(stderr=f"{line}\n\nFAILED (failures=1)\n")
                )
                self.assertIn(f"tests.test_x.CaseTests.{method}", shown)
                self.assertIn("failures=1", shown)
                self.assertNotIn("SENTINEL_VALUE", shown)
                self.assertNotIn("xxxx", shown)

    def test_many_subtests_hide_no_other_test_and_a_token_name_is_redacted(self):
        token = "ghp_" + "a" * 36
        lines = [
            *(
                f"FAIL: test_a (tests.test_x.C.test_a) (n={n}{'x' * 300})"
                for n in range(40)
            ),
            "FAIL: test_other (tests.test_x.C.test_other)",
            f"ERROR: {token} (unittest.loader._FailedTest.{token})",
            f"ERROR: test_{token} (unittest.loader._FailedTest.test_{token})",
            "FAILED (failures=41, errors=2)",
        ]
        shown = RUNNER.failure_snippet(bounded_result(stderr="\n".join(lines)))
        self.assertEqual(shown.count("tests.test_x.C.test_a"), 1)
        self.assertIn("tests.test_x.C.test_other", shown)
        self.assertNotIn(token, shown)

    def test_every_ingress_code_matches_the_released_grammar(self):
        source = (ROOT / "scripts/validation/platform/ingress.py").read_text()
        codes = set(re.findall(r'f?"(INGRESS_[^ "]*) ', source))
        self.assertGreater(len(codes), 15)
        for code in sorted(codes):
            for name in ("apps/my-api", "malformed"):
                with self.subTest(code=code, name=name):
                    self.assertTrue(
                        RUNNER._PLATFORM_FINDING.fullmatch(f"{code} {name}")
                    )

    def test_every_platform_refusal_matches_the_released_grammar(self):
        source = (ROOT / "scripts/validation/platform/assurance.py").read_text()
        causes = {
            node.args[0]
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Call)
            and getattr(node.func, "id", "") == "AssuranceError"
        }
        texts = {
            "".join(
                part.value if isinstance(part, ast.Constant) else "gitops/a/b-1.yaml"
                for part in getattr(cause, "values", [cause])
            )
            for cause in causes
        }
        self.assertGreater(len(texts), 50)
        for text in sorted(texts):
            with self.subTest(text=text):
                self.assertTrue(
                    RUNNER._PLATFORM_FINDING.fullmatch(f"PLATFORM_REFUSED {text}")
                )

    def test_a_refused_change_shows_its_cause_and_nothing_else(self):
        cause = (
            "PLATFORM_REFUSED changed GitOps path has no Kustomize owner: "
            "gitops/workloads/my-api/kustomisation.yaml"
        )
        unsafe = (
            "PLATFORM_REFUSED password=SENTINEL_VALUE",
            "PLATFORM_REFUSED bad input: secrets/SENTINEL_VALUE",
            "Traceback SENTINEL_VALUE",
        )
        status, output = self.run_report("", stderr="\n".join([*unsafe, cause]))
        self.assertEqual(status, 1)
        self.assertIn("structured_report=invalid;findings=" + cause, output)
        self.assertNotIn("SENTINEL_VALUE", output)

    def test_missing_malformed_and_unsafe_reports_fail_without_raw_stdout(self):
        valid = self.complete_report()
        cases = (
            "",
            json.dumps({"version": 1, "results": []}),
            json.dumps(valid | {"payload": "SENTINEL_SECRET_VALUE"}),
            json.dumps(
                valid
                | {"results": [*valid["results"], self.row(target="gitops/../private")]}
            ),
            json.dumps(
                valid
                | {
                    "results": [
                        *valid["results"],
                        self.row(fallback="SENTINEL_SECRET_VALUE"),
                    ]
                }
            ),
            json.dumps(valid | {"results": [*valid["results"], self.row()]}),
            '{"version":1,"version":1,"results":[]}',
            "SENTINEL_SECRET_VALUE",
            " " * (RUNNER.PLATFORM_REPORT_LIMIT_BYTES + 1),
        )
        for payload in cases:
            with self.subTest(payload=payload[:60]):
                status, output = self.run_report(payload)
                self.assertEqual(status, 1)
                self.assertIn("[FAIL] platform-assurance ", output)
                self.assertNotIn("SENTINEL_SECRET_VALUE", output)

    def test_incomplete_report_fails_closed(self):
        payload = json.dumps({"version": 2, "results": [self.row()]})
        status, output = self.run_report(payload, complete=False)
        self.assertEqual(status, 1)
        self.assertIn("[FAIL] platform-assurance ", output)

    def test_missing_root_or_required_depth_fails_closed(self):
        valid = self.complete_report()
        cases = (
            [
                row
                for row in valid["results"]
                if not row["target"].startswith("gitops/apps/root")
            ],
            [
                row
                for row in valid["results"]
                if not (
                    row["target"] == "gitops/apps/root" and row["depth"] == "syntax"
                )
            ],
            [
                row
                for row in valid["results"]
                if not (
                    row["target"] == "gitops/apps/root" and row["depth"] == "render"
                )
            ],
            [
                row
                for row in valid["results"]
                if row["target"] != "gitops/apps/root#v1:ConfigMap"
            ],
            [
                row
                for row in valid["results"]
                if not (
                    row["target"] == "gitops/apps/root"
                    and row["depth"] == "product-semantic"
                )
            ],
            [
                row
                for row in valid["results"]
                if not (
                    row["target"] == "gitops/apps/root"
                    and row["depth"] == "live-observation"
                )
            ],
        )
        for rows in cases:
            with self.subTest(rows=len(rows)):
                status, output = self.run_report(json.dumps(valid | {"results": rows}))
                self.assertEqual(status, 1)
                self.assertIn("[FAIL] platform-assurance ", output)

    def test_required_depth_cannot_claim_unobserved_evidence(self):
        cases = (
            ("render", {"result": "DEFER", "fallback": "operator-live-check"}),
            (
                "syntax",
                {
                    "result": "PASS",
                    "fallback": "none",
                    "tool": "python3",
                    "toolVersion": "3.12.14",
                },
            ),
            (
                "live-observation",
                {
                    "result": "PASS",
                    "fallback": "none",
                    "tool": "kubectl",
                    "toolVersion": "v1.35.0",
                },
            ),
        )
        for depth, change in cases:
            with self.subTest(depth=depth):
                report = self.complete_report()
                report["results"] = [
                    row | change
                    if row["target"] == "gitops/apps/root" and row["depth"] == depth
                    else row
                    for row in report["results"]
                ]
                status, output = self.run_report(json.dumps(report))
                self.assertEqual(status, 1)
                self.assertIn("[FAIL] platform-assurance ", output)


class ResultVocabularyTest(unittest.TestCase):
    def test_no_paths_and_no_selected_gate_are_not_applicable(self):
        with redirect_stdout(StringIO()) as output:
            self.assertEqual(
                RUNNER.run_selected(ROOT, "affected", [], CONTRACT, _ContractModule), 0
            )
        self.assertIn("[NOT_APPLICABLE] validation-lane ", output.getvalue())

        with redirect_stdout(StringIO()) as output:
            self.assertEqual(
                RUNNER.run_selected(
                    ROOT,
                    "affected",
                    ["README.md"],
                    CONTRACT,
                    _ContractModule,
                    validator_ids=[],
                ),
                0,
            )
        self.assertIn("[NOT_APPLICABLE] validation-lane ", output.getvalue())

    def test_missing_optional_tool_defers_with_reason_owner_and_fallback(self):
        row = dict(
            CONTRACT["validators"][0],
            id="optional-check",
            optional=True,
            fallback={
                "status": "DEFER",
                "reason": "local tool absent",
                "nextOwner": "operator",
            },
        )
        with (
            patch.object(RUNNER, "resolve_tool", return_value=None),
            redirect_stdout(StringIO()) as output,
        ):
            result = RUNNER.run_selected(
                ROOT,
                "affected",
                ["README.md"],
                {"validators": [row]},
                _ContractModule,
                validator_ids=["optional-check"],
            )
        self.assertEqual(result, 0)
        self.assertIn("[DEFER] optional-check ", output.getvalue())
        self.assertIn("next_owner=operator", output.getvalue())
        self.assertIn("[DEFER] optional-check-fallback ", output.getvalue())


class ProductionRunnerIsolationTest(unittest.TestCase):
    def _run(
        self,
        lane: str,
        environment: dict[str, str],
        *,
        stdout: str = QUALITY_MARKER + "\n",
    ):
        completed = bounded_result(stdout)
        output = StringIO()
        with (
            patch.dict(os.environ, environment, clear=False),
            patch.object(RUNNER.shutil, "which", return_value="/usr/bin/python3"),
            patch.object(
                RUNNER, "run_bounded_command", return_value=completed
            ) as invoked,
            redirect_stdout(output),
        ):
            result = RUNNER.run_selected(
                ROOT,
                lane,
                ["scripts/run-validation-lane.py"],
                CONTRACT,
                _ContractModule,
            )
        return result, output.getvalue(), invoked

    def test_repository_quality_requires_one_exact_success_marker(self):
        for label, stdout in (
            ("missing", ""),
            ("duplicate", f"{QUALITY_MARKER}\n{QUALITY_MARKER}\n"),
        ):
            with self.subTest(label=label):
                result, output, invoked = self._run(
                    "affected",
                    {},
                    stdout=stdout,
                )

                self.assertEqual(result, 1)
                invoked.assert_called_once()
                self.assertIn("[FAIL] repository-quality ", output)

    def test_repository_quality_preserves_text_splitline_marker_semantics(self):
        result, output, invoked = self._run(
            "affected",
            {},
            stdout=QUALITY_MARKER + "\u2028",
        )

        self.assertEqual(result, 0)
        invoked.assert_called_once()
        self.assertIn("[PASS] repository-quality ", output)

    def test_subprocess_uses_closed_environment_and_absolute_tool(self):
        hostile = {
            "PATH": f":relative:{ROOT}:/tmp/shadow:/usr/bin",
            "BASH_ENV": "/tmp/sentinel-bash-env",
            "ENV": "/tmp/sentinel-env",
            "PYTHONPATH": "/tmp/sentinel-pythonpath",
            "PYTHONHOME": "/tmp/sentinel-pythonhome",
            "NODE_OPTIONS": "--require=/tmp/sentinel-node",
        }

        result, _output, invoked = self._run("affected", hostile)

        self.assertEqual(result, 0)
        argv = invoked.call_args.args[0]
        environment = invoked.call_args.kwargs["env"]
        self.assertTrue(Path(argv[0]).is_absolute())
        for variable in (
            "BASH_ENV",
            "ENV",
            "PYTHONPATH",
            "PYTHONHOME",
            "NODE_OPTIONS",
        ):
            self.assertNotIn(variable, environment)
        path_entries = environment["PATH"].split(os.pathsep)
        self.assertTrue(path_entries)
        self.assertTrue(all(Path(entry).is_absolute() for entry in path_entries))
        self.assertTrue(all(entry and entry != "relative" for entry in path_entries))
        self.assertTrue(
            all(not Path(entry).is_relative_to(ROOT) for entry in path_entries)
        )
        self.assertTrue(
            all(not Path(entry).is_relative_to(Path("/tmp")) for entry in path_entries)
        )

    def test_hostile_ambient_gitleaks_hint_is_not_forwarded(self):
        hostile_hint = "/tmp/attacker/gitleaks"
        with patch.object(
            RUNNER,
            "secure_gitleaks_executable",
            return_value=None,
            create=True,
        ):
            result, _output, invoked = self._run(
                "affected",
                {"HY_HOME_K8S_GITLEAKS_EXECUTABLE": hostile_hint},
            )

        self.assertEqual(result, 0)
        environment = invoked.call_args.kwargs["env"]
        self.assertNotIn("HY_HOME_K8S_GITLEAKS_EXECUTABLE", environment)
        self.assertNotIn("/tmp/attacker", environment["PATH"])

    def test_secure_passwd_home_gitleaks_is_passed_without_broadening_path(self):
        executable = "/home/alice/.local/bin/gitleaks"
        with patch.object(
            RUNNER,
            "secure_gitleaks_executable",
            return_value=executable,
            create=True,
        ):
            result, _output, invoked = self._run("affected", {})

        self.assertEqual(result, 0)
        environment = invoked.call_args.kwargs["env"]
        self.assertEqual(
            environment["HY_HOME_K8S_GITLEAKS_EXECUTABLE"],
            executable,
        )
        self.assertNotIn("/home/alice/.local/bin", environment["PATH"])

    def test_hostile_ambient_conftest_hint_is_not_forwarded(self):
        hostile_hint = "/tmp/attacker/conftest"
        with patch.object(
            RUNNER,
            "secure_conftest_executable",
            return_value=None,
            create=True,
        ):
            result, _output, invoked = self._run(
                "affected",
                {"HY_HOME_K8S_CONFTEST_EXECUTABLE": hostile_hint},
            )

        self.assertEqual(result, 0)
        environment = invoked.call_args.kwargs["env"]
        self.assertNotIn("HY_HOME_K8S_CONFTEST_EXECUTABLE", environment)
        self.assertNotIn("/tmp/attacker", environment["PATH"])

    def test_secure_passwd_home_conftest_is_passed_without_broadening_path(self):
        """The policy gate needs Conftest without a sudo install to reach it."""

        executable = "/home/alice/.local/bin/conftest"
        with patch.object(
            RUNNER,
            "secure_conftest_executable",
            return_value=executable,
            create=True,
        ):
            result, _output, invoked = self._run("affected", {})

        self.assertEqual(result, 0)
        environment = invoked.call_args.kwargs["env"]
        self.assertEqual(
            environment["HY_HOME_K8S_CONFTEST_EXECUTABLE"],
            executable,
        )
        self.assertNotIn("/home/alice/.local/bin", environment["PATH"])

    def test_trusted_tool_candidate_is_bound_to_its_declared_name(self):
        """One tool's trusted location must not admit a different executable."""

        self.assertFalse(
            RUNNER.validate_trusted_tool_candidate(
                Path("/usr/local/bin/gitleaks"),
                Path("/repo"),
                owner_uid=0,
                required_chain=(Path("/usr/local/bin"),),
                name="conftest",
            )
        )

    def test_gitleaks_candidate_rejects_unsafe_shapes(self):
        metadata = {
            "/home/alice": stat.S_IFDIR | 0o750,
            "/home/alice/.local": stat.S_IFDIR | 0o755,
            "/home/alice/.local/bin": stat.S_IFDIR | 0o755,
            "/home/alice/.local/bin/gitleaks": stat.S_IFREG | 0o755,
        }
        owners = {path: 1000 for path in metadata}

        def fake_lstat(path):
            value = os.fspath(path)
            if value not in metadata:
                raise FileNotFoundError(value)
            return SimpleNamespace(
                st_mode=metadata[value],
                st_uid=owners[value],
                st_gid=1000,
            )

        with (
            patch.object(RUNNER.os, "lstat", side_effect=fake_lstat),
            patch.object(RUNNER.os, "geteuid", return_value=1000, create=True),
            patch.object(RUNNER.os, "getegid", return_value=1000, create=True),
            patch.object(RUNNER.os, "getgroups", return_value=[1000], create=True),
            patch.object(
                RUNNER.pwd,
                "getpwuid",
                return_value=pwd.struct_passwd(
                    ("alice", "x", 1000, 1000, "", "/home/alice", "/bin/sh")
                ),
            ),
        ):
            self.assertEqual(
                RUNNER.secure_gitleaks_executable(ROOT),
                "/home/alice/.local/bin/gitleaks",
            )

            for path in (
                Path("relative/gitleaks"),
                Path("/tmp/gitleaks"),
                ROOT / "gitleaks",
                Path("/home/alice/.local/bin/not-gitleaks"),
            ):
                with self.subTest(path=path):
                    self.assertFalse(
                        RUNNER.validate_trusted_tool_candidate(
                            path,
                            ROOT,
                            owner_uid=1000,
                            required_chain=(
                                Path("/home/alice"),
                                Path("/home/alice/.local"),
                                Path("/home/alice/.local/bin"),
                            ),
                        )
                    )

            metadata["/home/alice/.local/bin/gitleaks"] = stat.S_IFLNK | 0o777
            self.assertIsNone(RUNNER.secure_gitleaks_executable(ROOT))
            metadata["/home/alice/.local/bin/gitleaks"] = stat.S_IFREG | 0o775
            self.assertIsNone(RUNNER.secure_gitleaks_executable(ROOT))
            metadata["/home/alice/.local/bin/gitleaks"] = stat.S_IFREG | 0o755
            owners["/home/alice/.local/bin/gitleaks"] = 1001
            self.assertIsNone(RUNNER.secure_gitleaks_executable(ROOT))

    def test_gitleaks_candidate_requires_effective_execute_and_traversal(self):
        candidate = Path("/secure/bin/gitleaks")
        chain = (Path("/secure"), Path("/secure/bin"))
        metadata = {
            "/secure": SimpleNamespace(
                st_mode=stat.S_IFDIR | 0o755, st_uid=1000, st_gid=1000
            ),
            "/secure/bin": SimpleNamespace(
                st_mode=stat.S_IFDIR | 0o755, st_uid=1000, st_gid=1000
            ),
            "/secure/bin/gitleaks": SimpleNamespace(
                st_mode=stat.S_IFREG | 0o755, st_uid=1000, st_gid=1000
            ),
        }

        def fake_lstat(path):
            value = os.fspath(path)
            if value not in metadata:
                raise FileNotFoundError(value)
            return metadata[value]

        with (
            patch.object(RUNNER.os, "lstat", side_effect=fake_lstat),
            patch.object(RUNNER.os, "geteuid", return_value=1000, create=True),
            patch.object(RUNNER.os, "getegid", return_value=1000, create=True),
            patch.object(RUNNER.os, "getgroups", return_value=[1000], create=True),
        ):
            self.assertTrue(
                RUNNER.validate_trusted_tool_candidate(
                    candidate,
                    ROOT,
                    owner_uid=1000,
                    required_chain=chain,
                )
            )

            metadata[candidate.as_posix()].st_mode = stat.S_IFREG | 0o001
            self.assertFalse(
                RUNNER.validate_trusted_tool_candidate(
                    candidate,
                    ROOT,
                    owner_uid=1000,
                    required_chain=chain,
                )
            )

            for path in (*chain, candidate):
                metadata[path.as_posix()].st_uid = 0
                metadata[path.as_posix()].st_gid = 2000
                metadata[path.as_posix()].st_mode = (
                    stat.S_IFDIR if path != candidate else stat.S_IFREG
                ) | 0o010
            with patch.object(RUNNER.os, "getgroups", return_value=[2000], create=True):
                self.assertTrue(
                    RUNNER.validate_trusted_tool_candidate(
                        candidate,
                        ROOT,
                        owner_uid=0,
                        required_chain=chain,
                    )
                )
                metadata["/secure"].st_mode = stat.S_IFDIR | 0o100
                self.assertFalse(
                    RUNNER.validate_trusted_tool_candidate(
                        candidate,
                        ROOT,
                        owner_uid=0,
                        required_chain=chain,
                    )
                )

            metadata["/secure"].st_mode = stat.S_IFDIR | 0o001
            metadata["/secure/bin"].st_mode = stat.S_IFDIR | 0o001
            metadata[candidate.as_posix()].st_mode = stat.S_IFREG | 0o100
            with patch.object(RUNNER.os, "getgroups", return_value=[], create=True):
                self.assertFalse(
                    RUNNER.validate_trusted_tool_candidate(
                        candidate,
                        ROOT,
                        owner_uid=0,
                        required_chain=chain,
                    )
                )
                metadata[candidate.as_posix()].st_mode = stat.S_IFREG | 0o001
                self.assertTrue(
                    RUNNER.validate_trusted_tool_candidate(
                        candidate,
                        ROOT,
                        owner_uid=0,
                        required_chain=chain,
                    )
                )

        with (
            patch.object(RUNNER.os, "lstat", side_effect=fake_lstat),
            patch.object(RUNNER.os, "geteuid", return_value=0, create=True),
            patch.object(RUNNER.os, "getegid", return_value=0, create=True),
            patch.object(RUNNER.os, "getgroups", return_value=[0], create=True),
        ):
            metadata["/secure"].st_mode = stat.S_IFDIR
            metadata["/secure/bin"].st_mode = stat.S_IFDIR
            metadata[candidate.as_posix()].st_mode = stat.S_IFREG | 0o100
            self.assertTrue(
                RUNNER.validate_trusted_tool_candidate(
                    candidate,
                    ROOT,
                    owner_uid=0,
                    required_chain=chain,
                )
            )
            metadata[candidate.as_posix()].st_mode = stat.S_IFREG
            self.assertFalse(
                RUNNER.validate_trusted_tool_candidate(
                    candidate,
                    ROOT,
                    owner_uid=0,
                    required_chain=chain,
                )
            )

    def test_path_shadow_and_bash_env_cannot_forge_quality_success(self):
        with tempfile.TemporaryDirectory(prefix="runner-hostile-") as temporary:
            temp = Path(temporary)
            shadow = temp / "shadow"
            shadow.mkdir()
            fake_marker = temp / "fake-bash-ran"
            startup_marker = temp / "bash-env-ran"
            body_marker = temp / "aggregate-body-ran"
            fake_bash = shadow / "bash"
            fake_bash.write_text(
                f"#!/bin/sh\n: > {fake_marker}\nexit 0\n",
                encoding="utf-8",
            )
            fake_bash.chmod(0o755)
            bash_env = temp / "bash-env.sh"
            bash_env.write_text(
                f": > {startup_marker}\nexit 0\n",
                encoding="utf-8",
            )
            body = temp / "aggregate-under-test.sh"
            body.write_text(
                f"#!/usr/bin/bash\nprintf '%s\\n' '{QUALITY_MARKER}'\n: > {body_marker}\n",
                encoding="utf-8",
            )
            body.chmod(0o755)
            contract = {
                "validators": [
                    {
                        **CONTRACT["validators"][0],
                        "argv": ["bash", str(body)],
                    }
                ]
            }
            output = StringIO()
            with (
                patch.dict(
                    os.environ,
                    {
                        "PATH": (
                            f":relative:{ROOT}:{shadow}:{temp}:/tmp/shadow:/usr/bin"
                        ),
                        "BASH_ENV": str(bash_env),
                        "ENV": str(bash_env),
                        "PYTHONPATH": str(temp),
                        "PYTHONHOME": str(temp),
                        "NODE_OPTIONS": "--require=sentinel",
                    },
                    clear=False,
                ),
                redirect_stdout(output),
            ):
                result = RUNNER.run_selected(
                    ROOT,
                    "affected",
                    ["scripts/run-validation-lane.py"],
                    contract,
                    _ContractModule,
                )

            self.assertEqual(result, 0)
            self.assertIn("[PASS] repository-quality ", output.getvalue())
            self.assertIn('tool="/usr/bin/bash"', output.getvalue())
            self.assertTrue(body_marker.exists())
            self.assertFalse(fake_marker.exists())
            self.assertFalse(startup_marker.exists())

    def test_staged_lane_executes_contract_selected_validators(self):
        self.assertEqual(
            RUNNER.LOCAL_LANES,
            ("affected", "staged"),
        )
        result, output, invoked = self._run("staged", {})

        self.assertEqual(result, 0)
        invoked.assert_called_once()
        self.assertIn("[PASS] repository-quality ", output)
        self.assertIn('scope="staged:paths=1"', output)

    def test_affected_environment_without_post_validate_context_executes(self):
        result, output, invoked = self._run(
            "affected",
            {SELFTEST_ENV: "1", CONTEXT_ENV: ""},
        )

        self.assertEqual(result, 0)
        invoked.assert_called_once()
        self.assertIn("[PASS] repository-quality ", output)
        self.assertNotIn("[NOT_APPLICABLE] repository-quality ", output)

    def test_affected_forged_bounded_context_still_executes_repository_quality(self):
        result, output, invoked = self._run(
            "affected",
            {SELFTEST_ENV: "1", CONTEXT_ENV: POST_VALIDATE_CONTEXT},
        )

        self.assertEqual(result, 0)
        invoked.assert_called_once()
        self.assertIn("[PASS] repository-quality ", output)
        self.assertNotIn("[NOT_APPLICABLE] repository-quality ", output)

    def test_production_qa_and_runner_have_no_selftest_bypass(self):
        runner_text = MODULE_PATH.read_text(encoding="utf-8")
        qa_text = (ROOT / "scripts/qa.py").read_text(encoding="utf-8")

        for variable in (
            SELFTEST_ENV,
            CONTEXT_ENV,
            "HY_HOME_K8S_POST_VALIDATE_SELFTEST",
        ):
            self.assertNotIn(variable, runner_text)
            self.assertNotIn(variable, qa_text)

    def test_required_remote_live_gate_defers_without_subprocess_and_fails(self):
        contract = {
            "validators": [
                {
                    "id": "remote-live-check",
                    "argv": ["remote-validator", "--check"],
                    "evidenceLane": "remote/live",
                    "optional": False,
                    "fallback": {"status": "FAIL", "reason": "required"},
                }
            ]
        }
        output = StringIO()
        with (
            patch.object(RUNNER, "run_bounded_command") as invoked,
            redirect_stdout(output),
        ):
            result = RUNNER.run_selected(
                ROOT,
                "affected",
                ["scripts/run-validation-lane.py"],
                contract,
                _RemoteLiveContractModule,
            )

        self.assertEqual(result, 1)
        invoked.assert_not_called()
        self.assertEqual(
            re.findall(
                r"^\[DEFER\] remote-live-check ",
                output.getvalue(),
                re.MULTILINE,
            ),
            ["[DEFER] remote-live-check "],
        )


class BoundedValidationCommandTest(unittest.TestCase):
    # Wide default budgets: under CPU load a child interpreter can take
    # seconds to start, and the runner needs time to scan for descendants.
    # Tests of a timeout or cleanup boundary pass their own short values.
    @staticmethod
    def _run_python(
        source: str,
        *,
        timeout_seconds: float = 15.0,
        stdout_limit_bytes: int = 128,
        stderr_limit_bytes: int = 128,
        cleanup_seconds: float = 3.0,
    ):
        return RUNNER.run_bounded_command(
            [sys.executable, "-I", "-c", source],
            cwd=ROOT,
            env=RUNNER.closed_subprocess_environment(),
            timeout_seconds=timeout_seconds,
            stdout_limit_bytes=stdout_limit_bytes,
            stderr_limit_bytes=stderr_limit_bytes,
            cleanup_seconds=cleanup_seconds,
        )

    @staticmethod
    def _wait_for_process_exit(pid: int, timeout_seconds: float = 2.0) -> None:
        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            status_path = Path("/proc") / str(pid) / "status"
            try:
                status = status_path.read_text(encoding="utf-8")
            except FileNotFoundError, ProcessLookupError:
                return
            if "\nState:\tZ" in f"\n{status}":
                return
            time.sleep(0.01)
        raise AssertionError(f"process {pid} survived bounded cleanup")

    def test_normal_completion_drains_both_pipes_and_records_only_metadata(self):
        outcome = self._run_python(
            "import os; os.write(1, b'normal-out\\n'); os.write(2, b'normal-err\\n')"
        )

        self.assertEqual(outcome.status, "completed")
        self.assertEqual(outcome.returncode, 0)
        self.assertEqual(outcome.stdout.observed_bytes, len(b"normal-out\n"))
        self.assertEqual(outcome.stderr.observed_bytes, len(b"normal-err\n"))
        rendered = RUNNER.observation(outcome)
        self.assertNotIn("normal-out", rendered)
        self.assertNotIn("normal-err", rendered)
        self.assertRegex(rendered, r"stdout_sha256=[0-9a-f]{64}")
        self.assertRegex(rendered, r"stderr_sha256=[0-9a-f]{64}")

    def test_observation_carries_the_escape_that_failed_the_gate(self):
        """The verdict travels to the remote log; the evidence has to travel too."""

        empty = RUNNER.StreamObservation(
            observed_bytes=0, sha256="0" * 64, complete=True, retained=b""
        )
        clean = RUNNER.BoundedCommandResult(
            status="completed",
            returncode=0,
            stdout=empty,
            stderr=empty,
            cleanup_complete=True,
        )
        self.assertNotIn("escaped", RUNNER.observation(clean))

        escaped = replace(
            clean,
            status="descendant_cleanup",
            escaped_descendants=((4321, 4321, "gitleaks", "S"),),
        )
        rendered = RUNNER.observation(escaped)
        self.assertIn("status=descendant_cleanup", rendered)
        self.assertIn("escaped=4321:4321:gitleaks:S", rendered)

    def test_escape_diagnostics_never_read_process_arguments(self):
        from io import BytesIO

        for raw, expected in (
            (b"State:\tS (sleeping)\n", ((12345, 12345, "git", "S"),)),
            (b"State:\tZ (zombie)\n", ()),
            (b"State:\tX (dead)\n", ()),
            (b"State:\tunexpected-value\n", ((12345, 12345, "git", "unknown"),)),
        ):
            reads = []

            def open_process(path, *args, **kwargs):
                reads.append(path.name)
                if path.name == "cmdline":
                    self.fail("process arguments must never be collected")
                return BytesIO(raw)

            with (
                self.subTest(raw=raw),
                patch.object(Path, "open", open_process),
                patch.object(RUNNER, "_discover_owned_pids", return_value={12345}),
                patch.object(RUNNER, "_process_group_id", return_value=12345),
                patch.object(RUNNER, "_process_command_name", return_value="git"),
            ):
                self.assertEqual(
                    RUNNER._cross_session_owned_descendants(99, set()), expected
                )
            self.assertEqual(reads, ["status"])

    def test_process_state_is_bounded_and_rejects_malformed_fields(self):
        from io import BytesIO

        for raw, expected in (
            (b"State:\tR (running)\n", "R"),
            (b"State:\tZ (zombie)\n", "Z"),
            (b"State:\tunexpected-value\n", ""),
            (b"State:\t\n", ""),
            (b"x" * 4096 + b"\nState:\tS (sleeping)\n", ""),
        ):
            with (
                self.subTest(expected=expected),
                patch.object(Path, "open", return_value=BytesIO(raw)),
            ):
                self.assertEqual(RUNNER._process_state(12345), expected)
        with patch.object(Path, "open", side_effect=FileNotFoundError):
            self.assertEqual(RUNNER._process_state(12345), "")

    def test_process_state_observes_unreaped_exit(self):
        """A confirmed zombie state supports the terminated-process exclusion."""

        process = subprocess.Popen(["/bin/true"])
        try:
            deadline = time.monotonic() + 5.0
            while time.monotonic() < deadline:
                if RUNNER._process_state(process.pid) == "Z":
                    break
                time.sleep(0.01)
            self.assertEqual(RUNNER._process_state(process.pid), "Z")
        finally:
            process.wait()

    def test_reviewed_runner_limits_are_preserved(self):
        self.assertEqual(RUNNER.VALIDATOR_TIMEOUT_SECONDS, 1_200.0)
        self.assertEqual(RUNNER.VALIDATOR_STDOUT_LIMIT_BYTES, 4 * 1024 * 1024)
        self.assertEqual(RUNNER.VALIDATOR_STDERR_LIMIT_BYTES, 1 * 1024 * 1024)
        self.assertEqual(RUNNER.VALIDATOR_CLEANUP_SECONDS, 2.0)

    def test_timeout_fails_closed_and_reaps_direct_child(self):
        outcome = self._run_python(
            "import signal; signal.pause()",
            timeout_seconds=0.1,
        )

        self.assertEqual(outcome.status, "timeout")
        self.assertTrue(outcome.cleanup_complete)
        self.assertIsNotNone(outcome.returncode)

    def test_selector_start_failure_does_not_launch_a_child(self):
        with (
            patch.object(
                RUNNER.selectors,
                "DefaultSelector",
                side_effect=OSError("synthetic-selector-failure"),
            ),
            patch.object(RUNNER.subprocess, "Popen") as launched,
        ):
            outcome = self._run_python("raise AssertionError('must not run')")

        launched.assert_not_called()
        self.assertEqual(outcome.status, "pipe_failure")
        self.assertTrue(outcome.cleanup_complete)

    def test_missing_ownership_primitives_fail_closed_before_spawn(self):
        with (
            patch.object(RUNNER, "_ownership_primitives_available", return_value=False),
            patch.object(RUNNER.subprocess, "Popen") as launched,
        ):
            outcome = self._run_python("raise AssertionError('must not run')")

        launched.assert_not_called()
        self.assertEqual(outcome.status, "ownership_unavailable")
        self.assertTrue(outcome.cleanup_complete)

    def test_interrupted_collection_fails_closed_and_reaps_the_child(self):
        class _InterruptedSelector:
            def register(self, *_args):
                return None

            def get_map(self):
                return {"registered": True}

            def select(self, timeout):
                self.timeout = timeout
                raise InterruptedError

            def close(self):
                return None

        selector = _InterruptedSelector()
        with patch.object(RUNNER.selectors, "DefaultSelector", return_value=selector):
            outcome = self._run_python("import signal; signal.pause()")

        self.assertEqual(outcome.status, "collection_interrupted")
        self.assertTrue(outcome.cleanup_complete)
        self.assertIsNotNone(outcome.returncode)
        self.assertLessEqual(selector.timeout, RUNNER.VALIDATOR_PIPE_POLL_SECONDS)

    def test_post_spawn_interrupt_still_finalizes_owned_child(self):
        real_popen = RUNNER.subprocess.Popen
        real_monotonic = RUNNER.time.monotonic
        spawned = []
        clock_calls = 0

        def capture_spawn(*args, **kwargs):
            process = real_popen(*args, **kwargs)
            spawned.append(process)
            return process

        def interrupt_before_collection():
            nonlocal clock_calls
            clock_calls += 1
            if clock_calls == 1:
                raise KeyboardInterrupt("post-spawn synthetic interrupt")
            return real_monotonic()

        try:
            with (
                patch.object(RUNNER.subprocess, "Popen", side_effect=capture_spawn),
                patch.object(
                    RUNNER.time,
                    "monotonic",
                    side_effect=interrupt_before_collection,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                self._run_python("import signal; signal.pause()")

            self.assertEqual(len(spawned), 1)
            self.assertIsNotNone(spawned[0].returncode)
            self.assertTrue(spawned[0].stdout.closed)
            self.assertTrue(spawned[0].stderr.closed)
        finally:
            for process in spawned:
                if process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait(timeout=2)

    def test_spawn_assignment_interrupt_reaps_child_and_closes_owned_fds(self):
        real_popen = RUNNER.subprocess.Popen
        real_restore = RUNNER._restore_interrupt_signals
        spawned = []
        child_alive_at_restore = []
        baseline_fds = len(os.listdir("/proc/self/fd"))

        def spawn_then_interrupt(*args, **kwargs):
            process = real_popen(*args, **kwargs)
            spawned.append(process)
            raise KeyboardInterrupt("synthetic pre-assignment interrupt")

        def observe_restore(mask):
            if spawned:
                child_alive_at_restore.append(
                    (Path("/proc") / str(spawned[0].pid)).exists()
                )
            return real_restore(mask)

        try:
            with (
                patch.object(
                    RUNNER.subprocess,
                    "Popen",
                    side_effect=spawn_then_interrupt,
                ),
                patch.object(
                    RUNNER,
                    "_restore_interrupt_signals",
                    side_effect=observe_restore,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                self._run_python("import signal; signal.pause()")

            self.assertEqual(len(spawned), 1)
            with self.assertRaises(ProcessLookupError):
                os.kill(spawned[0].pid, 0)
            # The synthetic wrapper retained a Popen object that the runner
            # could not receive; mirror the external waitpid result so its
            # destructor does not emit a false live-process warning.
            spawned[0].returncode = -signal.SIGKILL
            self.assertTrue(child_alive_at_restore)
            self.assertFalse(any(child_alive_at_restore))
            self.assertEqual(len(os.listdir("/proc/self/fd")), baseline_fds)
        finally:
            for process in spawned:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

    def test_handle_acquisition_failure_keeps_mask_until_child_cleanup(self):
        real_popen = RUNNER.subprocess.Popen
        real_pidfd_open = RUNNER.os.pidfd_open
        real_restore = RUNNER._restore_interrupt_signals
        spawned = []
        child_alive_at_restore = []

        def capture_spawn(*args, **kwargs):
            process = real_popen(*args, **kwargs)
            spawned.append(process)
            return process

        def fail_leader_pidfd(pid, flags=0):
            if spawned and pid == spawned[0].pid:
                raise KeyboardInterrupt("synthetic leader pidfd interrupt")
            return real_pidfd_open(pid, flags)

        def observe_restore(mask):
            if spawned:
                child_alive_at_restore.append(
                    (Path("/proc") / str(spawned[0].pid)).exists()
                )
            return real_restore(mask)

        try:
            with (
                patch.object(RUNNER.subprocess, "Popen", side_effect=capture_spawn),
                patch.object(RUNNER.os, "pidfd_open", side_effect=fail_leader_pidfd),
                patch.object(
                    RUNNER,
                    "_restore_interrupt_signals",
                    side_effect=observe_restore,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                self._run_python("import signal; signal.pause()")

            self.assertEqual(len(spawned), 1)
            with self.assertRaises(ProcessLookupError):
                os.kill(spawned[0].pid, 0)
            self.assertTrue(child_alive_at_restore)
            self.assertFalse(any(child_alive_at_restore))
        finally:
            for process in spawned:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

    def test_stdout_overflow_fails_closed_without_retaining_over_limit(self):
        outcome = self._run_python(
            "import os; os.write(1, b'x' * 129)",
            stdout_limit_bytes=128,
        )

        self.assertEqual(outcome.status, "stdout_overflow")
        self.assertGreater(outcome.stdout.observed_bytes, 128)
        self.assertLessEqual(len(outcome.stdout.retained), 128)
        self.assertTrue(outcome.cleanup_complete)

    def test_stderr_overflow_fails_closed_without_retaining_over_limit(self):
        outcome = self._run_python(
            "import os; os.write(2, b'y' * 129)",
            stderr_limit_bytes=128,
        )

        self.assertEqual(outcome.status, "stderr_overflow")
        self.assertGreater(outcome.stderr.observed_bytes, 128)
        self.assertLessEqual(len(outcome.stderr.retained), 128)
        self.assertTrue(outcome.cleanup_complete)

    def test_zero_and_inclusive_pipe_limits_are_exact(self):
        empty = self._run_python("pass", stdout_limit_bytes=0, stderr_limit_bytes=0)
        inclusive = self._run_python(
            "import os; os.write(1, b'x' * 128); os.write(2, b'y' * 128)",
            stdout_limit_bytes=128,
            stderr_limit_bytes=128,
        )
        overflow = self._run_python(
            "import os; os.write(1, b'x')",
            stdout_limit_bytes=0,
        )

        self.assertEqual(empty.status, "completed")
        self.assertEqual(inclusive.status, "completed")
        self.assertEqual(inclusive.stdout.observed_bytes, 128)
        self.assertEqual(inclusive.stderr.observed_bytes, 128)
        self.assertEqual(overflow.status, "stdout_overflow")

    def test_selector_unregister_oserror_is_bounded_pipe_failure(self):
        real_selector = selectors.DefaultSelector()

        class _UnregisterFailureSelector:
            def register(self, *args):
                return real_selector.register(*args)

            def get_map(self):
                return real_selector.get_map()

            def select(self, timeout):
                return real_selector.select(timeout)

            def unregister(self, _pipe):
                raise OSError("synthetic-unregister-failure")

            def close(self):
                real_selector.close()

        with patch.object(
            RUNNER.selectors,
            "DefaultSelector",
            return_value=_UnregisterFailureSelector(),
        ):
            outcome = self._run_python("pass")

        self.assertEqual(outcome.status, "pipe_failure")
        self.assertTrue(outcome.cleanup_complete)

    def test_selector_close_failure_occurs_only_after_process_cleanup(self):
        real_popen = RUNNER.subprocess.Popen
        spawned = []
        close_returncodes = []

        def capture_spawn(*args, **kwargs):
            process = real_popen(*args, **kwargs)
            spawned.append(process)
            return process

        class _CloseFailureSelector:
            def register(self, *_args):
                return None

            def get_map(self):
                return {"registered": True}

            def select(self, _timeout):
                raise OSError("synthetic-select-failure")

            def close(self):
                close_returncodes.append(spawned[0].returncode)
                raise OSError("synthetic-close-failure")

        try:
            with (
                patch.object(RUNNER.subprocess, "Popen", side_effect=capture_spawn),
                patch.object(
                    RUNNER.selectors,
                    "DefaultSelector",
                    return_value=_CloseFailureSelector(),
                ),
            ):
                outcome = self._run_python("import signal; signal.pause()")

            self.assertEqual(outcome.status, "pipe_failure")
            self.assertFalse(outcome.cleanup_complete)
            self.assertTrue(close_returncodes)
            self.assertTrue(all(value is not None for value in close_returncodes))
            self.assertIsNotNone(spawned[0].returncode)
        finally:
            for process in spawned:
                if process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait(timeout=2)

    def test_a_helper_that_closes_the_pipes_late_does_not_fail_the_command(self):
        outcome = self._run_python(
            "import subprocess; subprocess.Popen(['sleep', '0.3']); print('done')"
        )
        self.assertEqual(outcome.status, "completed")
        self.assertEqual(outcome.stdout.retained, b"done\n")

    def test_descendant_held_pipes_fail_closed_and_process_group_is_killed(self):
        with tempfile.TemporaryDirectory(prefix="runner-descendant-") as temporary:
            pid_path = Path(temporary) / "descendant.json"
            source = (
                "import json, subprocess, sys; "
                "child=subprocess.Popen([sys.executable, '-I', '-c', "
                "'import signal; signal.pause()']); "
                f"open({str(pid_path)!r}, 'w', encoding='utf-8').write("
                "json.dumps({'pid': child.pid})); "
                "print('leader-exit')"
            )
            outcome = self._run_python(source)

            self.assertEqual(outcome.status, "descendant_pipe_hold")
            self.assertFalse(outcome.cleanup_complete)
            descendant_pid = json.loads(pid_path.read_text(encoding="utf-8"))["pid"]
            self._wait_for_process_exit(descendant_pid)

    def test_successful_leader_closes_silent_owned_process_group(self):
        with tempfile.TemporaryDirectory(
            prefix="runner-silent-descendant-"
        ) as temporary:
            pid_path = Path(temporary) / "descendant.json"
            source = (
                "import json, os, signal, subprocess, sys; "
                "child=subprocess.Popen([sys.executable, '-I', '-c', "
                "'import signal; signal.pause()'], stdin=subprocess.DEVNULL, "
                "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); "
                f"open({str(pid_path)!r}, 'w', encoding='utf-8').write("
                "json.dumps({'pid': child.pid, 'pgid': os.getpgrp()}))"
            )
            process_ids: dict[str, int] = {}
            try:
                outcome = self._run_python(source)
                process_ids = json.loads(pid_path.read_text(encoding="utf-8"))

                self.assertEqual(outcome.status, "completed")
                self.assertTrue(outcome.cleanup_complete)
                with self.assertRaises(ProcessLookupError):
                    os.kill(process_ids["pid"], 0)
                self.assertTrue(RUNNER._process_group_absent(process_ids["pgid"]))
            finally:
                if process_ids:
                    try:
                        os.killpg(process_ids["pgid"], signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    self._wait_for_process_exit(process_ids["pid"])

    def test_escaped_descendant_is_failed_without_post_reap_group_signal(self):
        with tempfile.TemporaryDirectory(
            prefix="runner-escaped-descendant-"
        ) as temporary:
            pid_path = Path(temporary) / "escaped.json"
            child_source = (
                "import json, os, signal; os.setsid(); "
                f"open({str(pid_path)!r}, 'w', encoding='utf-8').write("
                "json.dumps({'pid': os.getpid(), 'pgid': os.getpgrp()})); "
                "signal.pause()"
            )
            leader_source = (
                "import pathlib, subprocess, sys, time; "
                f"path=pathlib.Path({str(pid_path)!r}); "
                f"subprocess.Popen([sys.executable, '-I', '-c', {child_source!r}]); "
                "deadline=time.monotonic()+2.0\n"
                "while not path.exists():\n"
                "    assert time.monotonic() < deadline\n"
                "    time.sleep(0.01)\n"
            )
            escaped: dict[str, int] = {}
            try:
                outcome = self._run_python(leader_source, cleanup_seconds=0.2)
                escaped = json.loads(pid_path.read_text(encoding="utf-8"))

                self.assertEqual(outcome.status, "descendant_pipe_hold")
                self.assertFalse(outcome.cleanup_complete)
                self._wait_for_process_exit(escaped["pid"])
            finally:
                if escaped:
                    try:
                        os.killpg(escaped["pgid"], signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    self._wait_for_process_exit(escaped["pid"])

    def test_escaped_devnull_descendant_is_killed_and_not_reported_completed(self):
        with tempfile.TemporaryDirectory(prefix="runner-escaped-devnull-") as temporary:
            pid_path = Path(temporary) / "escaped.json"
            child_source = (
                "import json, os, signal; os.setsid(); "
                f"open({str(pid_path)!r} + '.tmp', 'w', encoding='utf-8').write("
                "json.dumps({'pid': os.getpid(), 'pgid': os.getpgrp()})); "
                f"os.replace({str(pid_path)!r} + '.tmp', {str(pid_path)!r}); "
                "signal.pause()"
            )
            leader_source = (
                "import pathlib, subprocess, sys, time; "
                f"path=pathlib.Path({str(pid_path)!r}); "
                "subprocess.Popen([sys.executable, '-I', '-c', "
                f"{child_source!r}], stdin=subprocess.DEVNULL, "
                "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); "
                "deadline=time.monotonic()+20.0\n"
                "while not path.exists():\n"
                "    assert time.monotonic() < deadline\n"
                "    time.sleep(0.01)\n"
            )
            escaped: dict[str, int] = {}
            try:
                outcome = self._run_python(leader_source)
                escaped = json.loads(pid_path.read_text(encoding="utf-8"))

                self.assertEqual(outcome.status, "descendant_cleanup")
                self.assertTrue(outcome.cleanup_complete)
                with self.assertRaises(ProcessLookupError):
                    os.kill(escaped["pid"], 0)
            finally:
                if escaped:
                    try:
                        os.killpg(escaped["pgid"], signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    self._wait_for_process_exit(escaped["pid"])

    def test_an_exited_descendant_is_not_a_containment_escape(self):
        """A terminated process cannot outlive the gate, so it is not an escape.

        Four hosted runs failed this way. Every escaping descendant they named
        was a `git` that had already exited and had not yet been reaped, held
        only as a process-table entry that runs no code and can never run
        again. Counting that as an escape fails a gate for work that does not
        exist. A live escape still fails, which the neighbouring test fixes.
        """

        with tempfile.TemporaryDirectory(prefix="runner-exited-escape-") as tmp:
            pid_path = Path(tmp) / "exited.json"
            child_source = (
                "import json, os; os.setsid(); "
                f"open({str(pid_path)!r}, 'w', encoding='utf-8').write("
                "json.dumps({'pid': os.getpid(), 'pgid': os.getpgrp()}))"
            )
            # The leader never reaps it, so it is a zombie when the leader goes.
            leader_source = (
                "import pathlib, subprocess, sys, time; "
                f"path=pathlib.Path({str(pid_path)!r}); "
                "subprocess.Popen([sys.executable, '-I', '-c', "
                f"{child_source!r}], stdin=subprocess.DEVNULL, "
                "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); "
                "deadline=time.monotonic()+5.0\n"
                "while not path.exists():\n"
                "    assert time.monotonic() < deadline\n"
                "    time.sleep(0.01)\n"
                "time.sleep(0.2)\n"
            )
            outcome = self._run_python(leader_source, cleanup_seconds=0.5)
            self.assertEqual(outcome.status, "completed")
            self.assertEqual(outcome.escaped_descendants, ())
            self.assertTrue(outcome.cleanup_complete)

    def test_escaping_descendant_identity_is_reported(self):
        """A gate that fails on containment has to name what escaped.

        Three hosted runs reported `descendant_cleanup` for the slow gates and
        none of them could be diagnosed, because the result carried the verdict
        without the evidence.  The identity is read at the same moment as the
        group id already consulted, so it is exactly as fresh as the decision
        it explains; a recycled pid is possible and the record is a lead, not a
        proof.
        """

        with tempfile.TemporaryDirectory(prefix="runner-escape-identity-") as tmp:
            pid_path = Path(tmp) / "escaped.json"
            child_source = (
                "import json, os, signal; os.setsid(); "
                f"open({str(pid_path)!r} + '.tmp', 'w', encoding='utf-8').write("
                "json.dumps({'pid': os.getpid(), 'pgid': os.getpgrp()})); "
                f"os.replace({str(pid_path)!r} + '.tmp', {str(pid_path)!r}); "
                "signal.pause()"
            )
            leader_source = (
                "import pathlib, subprocess, sys, time; "
                f"path=pathlib.Path({str(pid_path)!r}); "
                "subprocess.Popen([sys.executable, '-I', '-c', "
                f"{child_source!r}], stdin=subprocess.DEVNULL, "
                "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); "
                "deadline=time.monotonic()+20.0\n"
                "while not path.exists():\n"
                "    assert time.monotonic() < deadline\n"
                "    time.sleep(0.01)\n"
            )
            escaped: dict[str, int] = {}
            try:
                outcome = self._run_python(leader_source)
                escaped = json.loads(pid_path.read_text(encoding="utf-8"))

                self.assertEqual(outcome.status, "descendant_cleanup")
                reported = {entry[0]: entry for entry in outcome.escaped_descendants}
                self.assertIn(escaped["pid"], reported)
                _pid, pgid, command, state = reported[escaped["pid"]]
                self.assertEqual(pgid, escaped["pgid"])
                # Kernel name/state are diagnostic only; arguments stay unread.
                self.assertTrue(command)
                self.assertNotIn(" ", command)
                self.assertIn(
                    state,
                    {"R", "S", "D", "T", "t", "X", "Z", "P", "I", "K", "W", "unknown"},
                )
            finally:
                if escaped:
                    try:
                        os.killpg(escaped["pgid"], signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    self._wait_for_process_exit(escaped["pid"])

    def test_timeout_kills_ready_process_tree(self):
        with tempfile.TemporaryDirectory(prefix="runner-tree-") as temporary:
            pid_path = Path(temporary) / "tree.json"
            source = (
                "import json, os, signal, subprocess, sys; "
                "child=subprocess.Popen([sys.executable, '-I', '-c', "
                "'import signal; signal.pause()']); "
                f"open({str(pid_path)!r}, 'w', encoding='utf-8').write("
                "json.dumps({'leader': os.getpid(), 'child': child.pid})); "
                "signal.pause()"
            )
            real_monotonic = RUNNER.time.monotonic
            virtual_start = real_monotonic()
            barrier_observed = False

            def readiness_gated_clock():
                nonlocal barrier_observed
                try:
                    barrier_observed = pid_path.stat().st_size > 0
                except FileNotFoundError:
                    barrier_observed = False
                return virtual_start + (1.0 if barrier_observed else 0.0)

            with patch.object(
                RUNNER.time, "monotonic", side_effect=readiness_gated_clock
            ):
                outcome = self._run_python(source, timeout_seconds=0.5)

            self.assertEqual(outcome.status, "timeout")
            self.assertTrue(barrier_observed)
            process_ids = json.loads(pid_path.read_text(encoding="utf-8"))
            self._wait_for_process_exit(process_ids["leader"])
            self._wait_for_process_exit(process_ids["child"])

    def test_cleanup_waits_under_one_total_monotonic_deadline(self):
        class _Pipe:
            def __init__(self):
                self.closed = False

            def close(self):
                self.closed = True

        class _Process:
            pid = 424242

            def __init__(self):
                self.stdout = _Pipe()
                self.stderr = _Pipe()
                self.wait_timeouts: list[float] = []
                self.killed = 0

            def poll(self):
                return None

            def kill(self):
                self.killed += 1

            def wait(self, timeout):
                self.wait_timeouts.append(timeout)
                raise subprocess.TimeoutExpired(("synthetic",), timeout)

        process = _Process()
        clock = itertools.chain((10.0, 10.1, 10.2, 10.3, 10.4), itertools.repeat(10.5))
        with (
            patch.object(RUNNER.time, "monotonic", side_effect=lambda: next(clock)),
            patch.object(RUNNER.os, "killpg", side_effect=ProcessLookupError),
        ):
            complete = RUNNER.cleanup_process_group(process, 0.5)

        self.assertFalse(complete)
        self.assertGreaterEqual(len(process.wait_timeouts), 1)
        self.assertTrue(all(value >= 0 for value in process.wait_timeouts))
        self.assertTrue(all(value <= 0.5 for value in process.wait_timeouts))
        self.assertTrue(process.stdout.closed)
        self.assertTrue(process.stderr.closed)

    def test_cleanup_reports_unexpected_process_group_signal_failure(self):
        class _Pipe:
            def close(self):
                return None

        class _Process:
            pid = 424243
            stdout = _Pipe()
            stderr = _Pipe()

            def poll(self):
                return -signal.SIGKILL

            def kill(self):
                return None

        with patch.object(
            RUNNER.os,
            "killpg",
            side_effect=PermissionError("synthetic-permission-failure"),
        ):
            complete = RUNNER.cleanup_process_group(_Process(), 0.5)

        self.assertFalse(complete)

    @staticmethod
    def _clock_that_waits_for(path: Path):
        """Stand still until the child wrote its file, however slowly it starts."""
        real, started, ready_at = time.monotonic, time.monotonic(), None

        def clock() -> float:
            nonlocal ready_at
            if ready_at is None and path.exists() and path.stat().st_size:
                ready_at = real()
            return started if ready_at is None else started + 1 + real() - ready_at

        return clock

    def test_pre_effect_group_interrupt_reuses_deadline_and_finishes_tree(self):
        with tempfile.TemporaryDirectory(prefix="runner-group-interrupt-") as temporary:
            pid_path = Path(temporary) / "child.json"
            source = (
                "import json, os, signal, subprocess, sys, time; "
                # A busy host starts Python this slowly.
                "time.sleep(0.4); "
                "child=subprocess.Popen([sys.executable, '-I', '-c', "
                "'import signal; signal.pause()'], stdin=subprocess.DEVNULL, "
                "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); "
                f"open({str(pid_path)!r}, 'w', encoding='utf-8').write("
                "json.dumps({'pid': child.pid, 'pgid': os.getpgrp()})); "
                "signal.pause()"
            )
            real_cleanup = RUNNER.cleanup_process_group
            real_killpg = RUNNER.os.killpg
            real_popen = RUNNER.subprocess.Popen
            deadlines = []
            signal_returncodes = []
            spawned = []
            child = {}

            def capture_spawn(*args, **kwargs):
                process = real_popen(*args, **kwargs)
                spawned.append(process)
                return process

            def observed_cleanup(*args, **kwargs):
                deadlines.append(kwargs.get("deadline"))
                return real_cleanup(*args, **kwargs)

            def interrupt_before_effect(pgid, sig):
                signal_returncodes.append(spawned[0].returncode)
                if len(signal_returncodes) == 1:
                    raise KeyboardInterrupt("synthetic pre-effect interrupt")
                return real_killpg(pgid, sig)

            try:
                with (
                    patch.object(RUNNER.subprocess, "Popen", side_effect=capture_spawn),
                    patch.object(
                        RUNNER, "cleanup_process_group", side_effect=observed_cleanup
                    ),
                    patch.object(
                        RUNNER.os, "killpg", side_effect=interrupt_before_effect
                    ),
                    patch.object(
                        RUNNER.time,
                        "monotonic",
                        side_effect=self._clock_that_waits_for(pid_path),
                    ),
                    self.assertRaises(KeyboardInterrupt),
                ):
                    self._run_python(source, timeout_seconds=0.2)

                child = json.loads(pid_path.read_text(encoding="utf-8"))
                self.assertGreaterEqual(len(signal_returncodes), 2)
                self.assertTrue(all(value is None for value in signal_returncodes))
                self.assertGreaterEqual(len(deadlines), 2)
                self.assertIsNotNone(deadlines[0])
                self.assertTrue(all(value == deadlines[0] for value in deadlines))
                with self.assertRaises(ProcessLookupError):
                    os.kill(child["pid"], 0)
                self.assertTrue(RUNNER._process_group_absent(child["pgid"]))
            finally:
                if child:
                    try:
                        real_killpg(child["pgid"], signal.SIGKILL)
                    except ProcessLookupError:
                        pass

    def test_two_wait_interrupts_still_reap_without_post_reap_group_signal(self):
        process = subprocess.Popen(
            [sys.executable, "-I", "-c", "import signal; signal.pause()"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        real_killpg = RUNNER.os.killpg
        wait_calls = 0
        signal_returncodes = []

        class _InterruptingWaitProcess:
            def __init__(self, delegate):
                self._delegate = delegate
                self.pid = delegate.pid
                self.stdout = delegate.stdout
                self.stderr = delegate.stderr

            @property
            def returncode(self):
                return self._delegate.returncode

            def wait(self, timeout=None):
                nonlocal wait_calls
                wait_calls += 1
                if wait_calls <= 2:
                    raise KeyboardInterrupt("synthetic wait interrupt")
                return self._delegate.wait(timeout=timeout)

        wrapped = _InterruptingWaitProcess(process)

        def observed_killpg(pgid, sig):
            signal_returncodes.append(process.returncode)
            return real_killpg(pgid, sig)

        try:
            with (
                patch.object(RUNNER.os, "killpg", side_effect=observed_killpg),
                self.assertRaises(KeyboardInterrupt),
            ):
                RUNNER.cleanup_process_group(wrapped, 0.5)

            self.assertGreaterEqual(wait_calls, 3)
            self.assertIsNotNone(process.returncode)
            self.assertTrue(signal_returncodes)
            self.assertTrue(all(value is None for value in signal_returncodes))
            self.assertTrue(process.stdout.closed)
            self.assertTrue(process.stderr.closed)
        finally:
            if process.returncode is None:
                try:
                    real_killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait(timeout=2)

    def test_group_signal_precedes_reap_and_is_never_repeated_after_reap(self):
        real_popen = RUNNER.subprocess.Popen
        real_killpg = RUNNER.os.killpg
        events = []

        class _ObservedProcess:
            def __init__(self, process):
                self._process = process
                self.pid = process.pid
                self.stdout = process.stdout
                self.stderr = process.stderr

            @property
            def returncode(self):
                return self._process.returncode

            def poll(self):
                events.append("reap")
                return self._process.poll()

            def wait(self, timeout=None):
                events.append("reap")
                return self._process.wait(timeout=timeout)

            def kill(self):
                return self._process.kill()

        def observed_spawn(*args, **kwargs):
            return _ObservedProcess(real_popen(*args, **kwargs))

        def observed_group_signal(pgid, sig):
            if sig != 0:
                events.append("group-signal")
            return real_killpg(pgid, sig)

        with (
            patch.object(RUNNER.subprocess, "Popen", side_effect=observed_spawn),
            patch.object(RUNNER.os, "killpg", side_effect=observed_group_signal),
        ):
            outcome = self._run_python("pass")

        self.assertEqual(outcome.status, "completed")
        self.assertIn("group-signal", events)
        first_reap = events.index("reap")
        self.assertLess(events.index("group-signal"), first_reap)
        self.assertNotIn("group-signal", events[first_reap + 1 :])

    def test_idempotent_cleanup_never_signals_after_leader_is_reaped(self):
        process = subprocess.Popen(
            [sys.executable, "-I", "-c", "pass"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        process.wait(timeout=2)

        with patch.object(RUNNER.os, "killpg") as group_signal:
            complete = RUNNER.cleanup_process_group(process, 0.5)

        self.assertTrue(complete)
        group_signal.assert_not_called()
        self.assertTrue(process.stdout.closed)
        self.assertTrue(process.stderr.closed)

    def test_reaped_leader_requires_signal_free_group_absence_proof(self):
        process = subprocess.Popen(
            [sys.executable, "-I", "-c", "pass"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        process.wait(timeout=2)

        with (
            patch.object(
                RUNNER, "_process_group_absent", return_value=False
            ) as group_absence,
            patch.object(RUNNER.os, "killpg") as group_signal,
        ):
            complete = RUNNER.cleanup_process_group(process, 0.1)

        self.assertFalse(complete)
        group_absence.assert_called_with(process.pid)
        group_signal.assert_not_called()
        self.assertTrue(process.stdout.closed)
        self.assertTrue(process.stderr.closed)

    def test_subreaper_and_interrupt_mask_are_restored(self):
        before_subreaper = RUNNER._get_subreaper_state()
        before_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())

        outcome = self._run_python("pass")

        after_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())
        self.assertEqual(outcome.status, "completed")
        self.assertEqual(RUNNER._get_subreaper_state(), before_subreaper)
        self.assertEqual(after_mask, before_mask)

    def test_subreaper_restore_failure_cannot_return_success(self):
        with (
            patch.object(RUNNER, "_set_subreaper_state", side_effect=(True, False)),
            self.assertRaisesRegex(RuntimeError, "subreaper state restoration"),
        ):
            self._run_python("pass")

    def test_reaped_leader_numeric_pid_is_not_reused_as_discovery_root(self):
        class _Pipe:
            closed = False

            def close(self):
                self.closed = True

        class _Process:
            pid = 424244

            def __init__(self):
                self.stdout = _Pipe()
                self.stderr = _Pipe()
                self.returncode = None

            def wait(self, timeout=None):
                del timeout
                self.returncode = 0
                return 0

        process = _Process()
        discovery_roots = []

        def observe_discovery(leader_pid, _baseline):
            discovery_roots.append(leader_pid)
            return set()

        with (
            patch.object(RUNNER, "_discover_owned_pids", side_effect=observe_discovery),
            patch.object(RUNNER, "_process_group_absent", return_value=True),
            patch.object(RUNNER.os, "killpg"),
        ):
            complete = RUNNER.cleanup_process_group(process, 0.5)

        self.assertTrue(complete)
        self.assertEqual(discovery_roots[0], process.pid)
        self.assertIn(0, discovery_roots[1:])
        first_adopted_scan = discovery_roots.index(0)
        self.assertNotIn(process.pid, discovery_roots[first_adopted_scan:])

    def test_repeated_cleanup_interrupts_do_not_skip_close_or_reap(self):
        process = subprocess.Popen(
            [sys.executable, "-I", "-c", "import signal; signal.pause()"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        real_killpg = RUNNER.os.killpg

        class _InterruptingPipe:
            def __init__(self, pipe):
                self._pipe = pipe

            @property
            def closed(self):
                return self._pipe.closed

            def fileno(self):
                return self._pipe.fileno()

            def close(self):
                self._pipe.close()
                raise KeyboardInterrupt("synthetic pipe-close interrupt")

        process.stdout = _InterruptingPipe(process.stdout)

        def interrupting_group_signal(pgid, sig):
            real_killpg(pgid, sig)
            raise KeyboardInterrupt("synthetic group-signal interrupt")

        try:
            with (
                patch.object(
                    RUNNER.os, "killpg", side_effect=interrupting_group_signal
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                RUNNER.cleanup_process_group(process, 0.5)

            self.assertIsNotNone(process.returncode)
            self.assertTrue(process.stdout.closed)
            self.assertTrue(process.stderr.closed)
        finally:
            if process.poll() is None:
                try:
                    real_killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait(timeout=2)


class PureAffectedSelectorRunnerTest(unittest.TestCase):
    def test_symlink_only_style_input_is_not_applicable_without_pass_evidence(self):
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)
        output = StringIO()
        observed_results = {}
        with (
            tempfile.TemporaryDirectory(
                prefix="selected-style-only-link-"
            ) as temporary,
            patch.object(RUNNER, "validation_environment", return_value={}),
            patch.object(RUNNER, "resolve_tool", return_value="/usr/bin/python3"),
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result(
                    "STYLE-NOT_APPLICABLE: no selected regular files\n"
                ),
            ),
            redirect_stdout(output),
        ):
            root = Path(temporary)
            (root / "alias.md").symlink_to("missing.md")
            result = RUNNER.run_selected(
                root,
                "staged",
                ["alias.md"],
                contract,
                contract_module,
                validator_ids=["selected-style"],
                observed_results=observed_results,
            )
        self.assertEqual(result, 0)
        self.assertIn("[NOT_APPLICABLE] selected-style", output.getvalue())
        self.assertEqual(observed_results, {"selected-style": "NOT_APPLICABLE"})

    def test_staged_style_forwards_regular_and_symlink_paths_but_not_deletions(self):
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)
        validator = next(
            row for row in contract["validators"] if row["id"] == "selected-style"
        )
        with tempfile.TemporaryDirectory(prefix="selected-style-runner-") as temporary:
            root = Path(temporary)
            (root / "current.md").write_text("current\n", encoding="utf-8")
            (root / "alias.md").symlink_to("current.md")
            actual = RUNNER.validator_argv(
                root,
                "staged",
                ["current.md", "alias.md", "deleted.md"],
                validator,
                contract,
                contract_module,
            )
        self.assertEqual(
            actual[len(validator["argv"]) :],
            ["--include-path=current.md", "--include-path=alias.md"],
        )
        with self.assertRaisesRegex(ValueError, "staged lane"):
            RUNNER.validator_argv(
                ROOT,
                "affected",
                ["README.md"],
                validator,
                contract,
                contract_module,
            )

    def test_deleted_markdown_still_reaches_change_scope_without_current_include(self):
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)
        validator = next(
            row for row in contract["validators"] if row["id"] == "markdown-profiles"
        )
        with tempfile.TemporaryDirectory(prefix="retired-runner-") as temporary:
            with patch.object(
                contract_module,
                "classify_path",
                side_effect=AssertionError("absent document was classified"),
            ) as classify:
                actual = RUNNER.validator_argv(
                    Path(temporary),
                    "affected",
                    ["retired-policy.md"],
                    validator,
                    contract,
                    contract_module,
                )
        self.assertEqual(
            actual[len(validator["argv"]) :],
            ["--change-scope", "--changed-path=retired-policy.md"],
        )
        classify.assert_not_called()

    def test_renamed_document_forwards_old_and_new_names_but_includes_only_new(self):
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)
        validator = next(
            row for row in contract["validators"] if row["id"] == "markdown-profiles"
        )
        old = "docs/05.operations/02.policies/0003-old.md"
        new = "docs/05.operations/02.policies/0004-new.md"
        with tempfile.TemporaryDirectory(prefix="changed-doc-runner-") as temporary:
            root = Path(temporary)
            target = root / new
            target.parent.mkdir(parents=True)
            target.write_text("current\n", encoding="utf-8")
            actual = RUNNER.validator_argv(
                root, "staged", [old, new], validator, contract, contract_module
            )
        self.assertEqual(
            actual[len(validator["argv"]) :],
            [
                "--include-path",
                new,
                "--change-scope",
                f"--changed-path={old}",
                f"--changed-path={new}",
            ],
        )

    def test_changed_document_argument_budget_falls_back_to_full_validation(self):
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)
        validator = next(
            row for row in contract["validators"] if row["id"] == "markdown-profiles"
        )
        paths = [
            f"docs/05.operations/02.policies/{index:04d}-example.md"
            for index in range(600)
        ]
        with tempfile.TemporaryDirectory(prefix="changed-doc-runner-") as temporary:
            actual = RUNNER.validator_argv(
                Path(temporary), "affected", paths, validator, contract, contract_module
            )
        self.assertEqual(actual, validator["argv"])

    def test_malformed_changed_document_path_fails_before_scoped_dispatch(self):
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)
        validator = next(
            row for row in contract["validators"] if row["id"] == "markdown-profiles"
        )
        with self.assertRaises(contract_module.ContractError):
            RUNNER.validator_argv(
                ROOT,
                "affected",
                ["docs/../escaped.md"],
                validator,
                contract,
                contract_module,
            )

    def test_proven_deleted_markdown_keeps_scope_and_validator_failure(self):
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)
        paths = ["retired-policy.md", "retired-policy.md"]
        output = StringIO()
        with (
            tempfile.TemporaryDirectory(prefix="retired-runner-") as temporary,
            patch.object(
                contract_module,
                "select_paths",
                return_value={"validators": ["markdown-profiles"]},
            ) as select,
            patch.object(
                contract_module,
                "classify_path",
                side_effect=AssertionError("absent document was classified"),
            ),
            patch.object(RUNNER.shutil, "which", return_value="/usr/bin/python3"),
            patch.object(RUNNER, "secure_gitleaks_executable", return_value=None),
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result(returncode=7),
            ) as invoked,
            redirect_stdout(output),
        ):
            root = Path(temporary)
            result = RUNNER.run_selected(
                root, "affected", paths, contract, contract_module
            )
            select.assert_called_once_with(contract, paths, "affected", root)
        self.assertEqual(result, 1)
        self.assertIn("[FAIL] markdown-profiles", output.getvalue())
        self.assertIn('scope="affected:paths=2"', output.getvalue())
        self.assertNotIn("--include-path", invoked.call_args.args[0])

    @staticmethod
    def _run(paths: list[str], lane: str = "affected"):
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)

        def completed(argv, **kwargs):
            del kwargs
            if "scripts/validation/platform/assurance.py" in argv:
                report = StructuredPlatformResultTest().complete_report()
                return bounded_result(json.dumps(report))
            return bounded_result(QUALITY_MARKER + "\n")

        output = StringIO()
        with (
            patch.object(RUNNER.shutil, "which", return_value="/usr/bin/bash"),
            patch.object(
                RUNNER, "run_bounded_command", side_effect=completed
            ) as invoked,
            redirect_stdout(output),
        ):
            result = RUNNER.run_selected(
                ROOT,
                lane,
                paths,
                contract,
                contract_module,
            )
        statuses = {
            identifier: status
            for status, identifier in re.findall(
                r"^\[(PASS|FAIL|DEFER|NOT_RUN|NOT_APPLICABLE)\] ([^ ]+) ",
                output.getvalue(),
                re.MULTILINE,
            )
        }
        return result, statuses, output.getvalue(), invoked

    def test_manifest_selector_executes_every_selected_validator(self):
        path = "gitops/platform/headlamp/headlamp-ingress.yaml"
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)
        selected = set(
            contract_module.select_paths(contract, [path], "affected", ROOT)[
                "validators"
            ]
        )
        result, statuses, output, invoked = self._run([path])

        self.assertEqual(result, 0)
        self.assertTrue({"k8s-manifests", "secret-handling"} <= selected)
        self.assertEqual(
            {
                identifier: status
                for identifier, status in statuses.items()
                if identifier in selected
            },
            dict.fromkeys(selected, "PASS"),
        )
        self.assertEqual(statuses.get("platform-assurance-depth"), "DEFER")
        self.assertEqual(invoked.call_count, len(selected))
        self.assertIn('scope="affected:paths=1"', output)

    def test_staged_selector_executes_every_selected_validator(self):
        path = "README.md"
        contract_module = RUNNER.load_contract_module()
        contract = contract_module.validate_contract(ROOT)
        selected = set(
            contract_module.select_paths(contract, [path], "staged", ROOT)["validators"]
        )
        path_input_count = sum(
            row.get("pathInput")
            in {"include-existing-markdown", "include-existing-markdown-and-changed"}
            for row in contract["validators"]
            if row["id"] in selected
        )
        result, statuses, output, invoked = self._run([path], lane="staged")

        self.assertEqual(result, 0)
        self.assertEqual(statuses, dict.fromkeys(selected, "PASS"))
        self.assertEqual(invoked.call_count, len(selected))
        self.assertIn('scope="staged:paths=1"', output)
        propagated = [
            call.args[0] for call in invoked.call_args_list if path in call.args[0]
        ]
        self.assertGreater(path_input_count, 0)
        self.assertEqual(len(propagated), path_input_count)
        for argv in propagated:
            self.assertIn("--include-path", argv)
        changed_argv = [
            call.args[0]
            for call in invoked.call_args_list
            if "--change-scope" in call.args[0]
        ]
        self.assertEqual(len(changed_argv), 2)
        for argv in changed_argv:
            self.assertIn("--changed-path=README.md", argv)


class ValidatorTimeoutBudgetTest(unittest.TestCase):
    """A gate may declare a larger budget than the shared default.

    The default bounds every gate that has no reason to run long. One suite
    legitimately does, and raising the shared constant for it would weaken the
    bound on every other gate, so the budget is declared per gate and the
    default stays where it is.
    """

    def _contract(self, **extra) -> dict:
        validator = {
            "id": "repository-quality",
            "argv": [
                "python3",
                "scripts/validation/repository/quality.py",
                "--root",
                ".",
            ],
            "lanes": ["affected", "staged"],
            "evidenceLane": "repo-static",
            "optional": False,
            "fallback": {"status": "FAIL", "reason": "required"},
        }
        validator.update(extra)
        return {"validators": [validator]}

    def _timeout_for(self, contract: dict) -> float:
        with (
            patch.object(RUNNER.shutil, "which", return_value="/usr/bin/python3"),
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result(QUALITY_MARKER + "\n"),
            ) as invoked,
            redirect_stdout(StringIO()),
        ):
            RUNNER.run_selected(
                ROOT,
                "affected",
                ["scripts/run-validation-lane.py"],
                contract,
                _ContractModule,
            )
        return invoked.call_args.kwargs["timeout_seconds"]

    def test_declared_budget_reaches_the_bounded_runner(self):
        self.assertEqual(self._timeout_for(self._contract(timeoutSeconds=2400)), 2400.0)

    def test_absent_budget_keeps_the_shared_default(self):
        self.assertEqual(
            self._timeout_for(self._contract()),
            RUNNER.VALIDATOR_TIMEOUT_SECONDS,
        )


class FailureSnippetDiagnosabilityTest(unittest.TestCase):
    """A failing gate identifies cases without exposing assertion values."""

    def _snippet(self, stderr: str, stdout: str = "") -> str:
        return RUNNER.failure_snippet(
            bounded_result(stdout=stdout, stderr=stderr, returncode=1)
        )

    UNITTEST_STDERR = (
        "======================================================================\n"
        "FAIL: test_repository_snapshot_is_complete_and_atomic "
        "(tests.test_archive_integrity.ArchivePayloadSecretScanTest."
        "test_repository_snapshot_is_complete_and_atomic)\n"
        "----------------------------------------------------------------------\n"
        "Traceback (most recent call last):\n"
        '  File "/repo/tests/test_archive_integrity.py", line 131, in test_x\n'
        '    self.assertIsNotNone(executable, "required secure Gitleaks")\n'
        "AssertionError: unexpectedly None : required secure Gitleaks\n"
        "\n"
        "FAILED (failures=1, skipped=4)\n"
    )

    def test_unittest_summary_names_module_and_case_without_assertion_values(self):
        snippet = self._snippet(self.UNITTEST_STDERR)

        self.assertIn("tests.test_archive_integrity:1", snippet)
        self.assertIn(
            "ArchivePayloadSecretScanTest.test_repository_snapshot_is_complete_and_atomic",
            snippet,
        )
        self.assertIn("failures=1", snippet)
        self.assertNotIn("AssertionError", snippet)
        self.assertNotIn("required secure Gitleaks", snippet)

    def test_unittest_summary_groups_modules_before_bounded_case_ids(self):
        stderr = (
            "FAIL: test_alpha (tests.test_archive_integrity."
            "ArchivePayloadSecretScanTest.test_alpha)\n"
            "AssertionError: token=synthetic-value\n"
            "ERROR: test_beta (tests.test_qa_runner.SnapshotBoundaryTest.test_beta)\n"
            "Traceback (most recent call last):\n"
            "FAILED (failures=1, errors=1)\n"
        )
        snippet = self._snippet("." * 4096 + "\n" + stderr)
        self.assertIn("tests.test_archive_integrity:1", snippet)
        self.assertIn("tests.test_qa_runner:1", snippet)
        self.assertIn("failures=1", snippet)
        self.assertIn("errors=1", snippet)
        self.assertLess(snippet.index("tests.test_qa_runner:1"), snippet.index("ids="))
        self.assertNotIn("synthetic-value", snippet)
        self.assertNotIn("Traceback", snippet)
        self.assertNotIn("." * 4096, snippet)

    def test_unittest_setup_and_import_errors_have_safe_case_ids(self):
        snippet = self._snippet(
            "ERROR: setUpClass (tests.test_alpha.AlphaTest)\n"
            "Traceback (most recent call last):\n"
            "AssertionError: token=synthetic-private-value\n"
            "ERROR: tearDownClass (tests.test_beta.BetaTest)\n"
            "ERROR: setUpModule (tests.test_gamma)\n"
            "ERROR: tearDownModule (tests.test_delta)\n"
            "ERROR: module_missing (unittest.loader._FailedTest.module_missing)\n"
            "FAILED (errors=5)\n"
        )
        for case_id in (
            "tests.test_alpha.AlphaTest.setUpClass",
            "tests.test_beta.BetaTest.tearDownClass",
            "tests.test_gamma.setUpModule",
            "tests.test_delta.tearDownModule",
            "unittest.loader._FailedTest.module_missing",
        ):
            self.assertIn(case_id, snippet)
        self.assertIn("errors=5", snippet)
        self.assertNotIn("synthetic-private-value", snippet)
        self.assertNotIn("Traceback", snippet)

    def test_malformed_setup_header_does_not_release_error_payload(self):
        snippet = self._snippet(
            "ERROR: setUpClass (tests.test_alpha.AlphaTest) Authorization: Bearer synthetic private tail\n"
            "AssertionError: synthetic-private-value\n"
        )
        self.assertIn("details withheld", snippet)
        self.assertNotIn("synthetic", snippet)
        self.assertNotIn("Authorization", snippet)

    def test_mismatched_unittest_method_header_is_not_attributed(self):
        snippet = self._snippet(
            "ERROR: test_good (tests.test_alpha.AlphaTest.test_other)\n"
            "AssertionError: synthetic-private-value\n"
        )
        self.assertIn("details withheld", snippet)
        self.assertNotIn("test_good", snippet)
        self.assertNotIn("synthetic-private-value", snippet)

    def test_snippet_stays_bounded_and_redacted(self):
        def noisy(count: int) -> str:
            return "".join(
                f"AssertionError: token=abcdef{index:04d} filler {'x' * 200}\n"
                for index in range(count)
            )

        snippet = self._snippet(noisy(200))

        # Boundedness is that the snippet stops growing with its input, not a
        # particular length: the cap applies before escaping expands it.
        self.assertEqual(len(snippet), len(self._snippet(noisy(2000))))
        self.assertNotIn("abcdef0000", snippet)
        self.assertIn("details withheld", snippet)

        key_label = "PRIVATE KEY"
        sensitive = self._snippet(
            f"-----BEGIN {key_label}-----\nERROR: hidden-key-body\n"
            f"-----END {key_label}-----\n"
            + "ERROR: test_sample token=do-not-expose \x1b[31m\n"
            * 200
        )
        self.assertNotIn("hidden-key-body", sensitive)
        self.assertNotIn("do-not-expose", sensitive)
        self.assertNotIn("\x1b", sensitive)
        self.assertLessEqual(len(json.loads(sensitive)), 1024)

    def test_partial_unittest_and_arbitrary_errors_withhold_values(self):
        snippet = self._snippet(
            "FAIL: test_case (tests.test_example.ExampleTest.test_case)\n"
            "AssertionError: Authorization: Bearer synthetic multi word tail\n"
            "ERROR: credentials synthetic-value\n"
        )
        self.assertIn("tests.test_example:1", snippet)
        self.assertIn("terminal-counts-unavailable", snippet)
        self.assertNotIn("synthetic", snippet)
        self.assertNotIn("Authorization", snippet)
        arbitrary = self._snippet(
            "ERROR: Authorization: Bearer synthetic multi word tail\n"
        )
        self.assertIn("details withheld", arbitrary)
        self.assertNotIn("synthetic", arbitrary)
        self.assertNotIn("Authorization", arbitrary)
        generic = self._snippet("validation failed token=hidden\n" + "x" * 2048)
        self.assertIn("details withheld", generic)
        self.assertNotIn("hidden", generic)
        self.assertLessEqual(len(json.loads(generic)), 1024)

    def test_selected_style_rule_label_is_released_without_its_message(self):
        snippet = self._snippet(
            "STYLE-TOOL: pre_commit module unavailable token=synthetic-value\n"
        )
        self.assertIn("rule=STYLE-TOOL", snippet)
        self.assertNotIn("synthetic-value", snippet)
        hook = self._snippet(
            "- hook id: detect-secrets\n- exit code: 3\n"
            "NONSTYLE-HOOK-FAIL: selected non-style hook failed\n"
        )
        self.assertIn("rule=NONSTYLE-HOOK-FAIL", hook)
        self.assertIn("- hook id: detect-secrets", hook)
        long_token = self._snippet("STYLE-" + "A" * 40 + ": private\n")
        self.assertIn("details withheld", long_token)
        self.assertNotIn("A" * 25, long_token)
        other = self._snippet("ARCHIVE-THING: private detail\n")
        self.assertIn("details withheld", other)
        self.assertNotIn("ARCHIVE-THING", other)

    def test_hook_failure_lines_are_still_prioritized(self):
        snippet = self._snippet(
            "harmless warning\n",
            "passing hook........................Passed\n"
            * 80
            + "Detect secrets...Failed\n- hook id: detect-secrets\n"
            "- exit code: 3\nprivate child body\n",
        )

        self.assertIn("- hook id: detect-secrets", snippet)
        self.assertIn("- exit code: 3", snippet)
        self.assertNotIn("Detect secrets", snippet)
        self.assertNotIn("passing hook", snippet)
        self.assertNotIn("private child body", snippet)
        self.assertNotIn("harmless warning", snippet)


if __name__ == "__main__":
    unittest.main()


class PullRequestPlanTest(unittest.TestCase):
    def setUp(self):
        self.owner = RUNNER.load_contract_module()
        self.contract = self.owner.validate_contract(ROOT)

    def plan(self, paths, base_ref="HEAD"):
        return RUNNER.build_pr_plan(ROOT, paths, self.contract, self.owner, base_ref)

    def test_combined_document_leaf_results_stay_independent(self):
        observed = {}
        report = {
            "version": 1,
            "results": {"links-and-owners": 0, "markdown-profiles": 1},
        }
        with (
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result(json.dumps(report), returncode=1),
            ) as run,
            redirect_stdout(StringIO()),
        ):
            result = RUNNER.run_selected(
                ROOT,
                "affected",
                ["docs/README.md"],
                self.contract,
                self.owner,
                validator_ids=["links-and-owners", "markdown-profiles"],
                combine_documents=True,
                observed_results=observed,
            )
        self.assertEqual(result, 1)
        self.assertEqual(
            observed, {"links-and-owners": "PASS", "markdown-profiles": "FAIL"}
        )
        self.assertEqual(run.call_count, 1)

    def test_malformed_combined_report_cannot_pass(self):
        observed = {}
        with (
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result('{"version":1,"results":{}}'),
            ),
            redirect_stdout(StringIO()),
        ):
            result = RUNNER.run_selected(
                ROOT,
                "affected",
                ["docs/README.md"],
                self.contract,
                self.owner,
                validator_ids=["links-and-owners", "markdown-profiles"],
                combine_documents=True,
                observed_results=observed,
            )
        self.assertEqual(result, 1)
        self.assertEqual(set(observed.values()), {"FAIL"})

    def test_combined_documents_disables_when_either_leaf_is_reused(self):
        observed = {}
        with (
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result("ok"),
            ) as run,
            redirect_stdout(StringIO()),
        ):
            result = RUNNER.run_selected(
                ROOT,
                "affected",
                ["docs/README.md"],
                self.contract,
                self.owner,
                validator_ids=["links-and-owners", "markdown-profiles"],
                reuse_candidates={
                    "links-and-owners": {
                        "identity": "a" * 64,
                        "source": "local",
                    }
                },
                combine_documents=True,
                observed_results=observed,
            )
        self.assertEqual(result, 0)
        self.assertEqual(
            observed, {"links-and-owners": "REUSED", "markdown-profiles": "PASS"}
        )
        self.assertEqual(run.call_count, 1)
        self.assertNotIn("--with-profiles", run.call_args.args[0])

    def test_content_and_code_select_consumers_without_repository_full(self):
        plan = self.plan(["docs/03.specs/README.md", "scripts/session_analysis.py"])
        self.assertIn("markdown-profiles", plan["validators"])
        self.assertIn("session-analysis-regressions", plan["validators"])
        self.assertNotIn("work-parallel-regressions", plan["validators"])
        self.assertIn("repository-quality", plan["validators"])
        documents = self.plan(["docs/03.specs/README.md"])
        self.assertNotIn("repository-quality", documents["validators"])

    def test_manifest_lock_and_deleted_or_renamed_documents_keep_old_consumers(self):
        paths = [
            "gitops/platform/namespaces/kustomization.yaml",
            ".github/requirements/ci-validation.txt",
            "docs/05.operations/03.runbooks/0098-removed.md",
            "docs/05.operations/03.runbooks/0099-renamed.md",
        ]
        plan = self.plan(paths)
        self.assertIn("platform-assurance", plan["validators"])
        self.assertIn("ci-python-contract", plan["validators"])
        self.assertIn("links-and-owners", plan["validators"])
        self.assertEqual(plan["paths"], sorted(paths))

    def test_global_document_contract_selects_related_regressions(self):
        plan = self.plan(["scripts/document_contracts.py"])
        self.assertIn("document-contract-tests", plan["validators"])
        self.assertIn("markdown-profiles", plan["validators"])

    def test_a_profile_cannot_exclude_its_own_selector_regressions(self):
        contract = {
            **self.contract,
            "profiles": {
                **self.contract["profiles"],
                "pull-request": ["ci-python-contract"],
            },
        }
        with self.assertRaises(ValueError):
            self.owner.validate_contract(ROOT, raw_contract=contract)

    def test_selector_route_edits_cannot_remove_their_own_regressions(self):
        contract = json.loads(json.dumps(self.contract))
        for surface in contract["surfaces"]:
            if any(
                route["value"] == "scripts/validation/registry.json"
                for route in surface["routes"]
            ):
                surface["validators"] = ["ci-python-contract"]
        plan = RUNNER.build_pr_plan(
            ROOT, ["scripts/validation/registry.json"], contract, self.owner, "HEAD"
        )
        self.assertIn("affected-surface-contract", plan["validators"])
        self.assertIn("validation-routing-tests", plan["validators"])

    def test_tooling_config_keeps_an_explicit_hosted_consumer(self):
        self.assertIn(
            "affected-surface-contract", self.plan([".rtk/filters.toml"])["validators"]
        )

    def test_valid_empty_is_distinct_from_missing_base_and_unknown_path(self):
        self.assertEqual(self.plan([])["validators"], [])
        self.assertEqual(
            self.plan([])["tools"],
            {"kustomize": False, "conftest": False, "helm": False},
        )
        with self.assertRaises(ValueError):
            self.plan([], "refs/heads/p01-missing-fixture")
        with self.assertRaises(ValueError):
            self.plan(["unregistered-p01-fixture.xyz"])

    def test_a_chart_or_its_permissions_require_the_render(self):
        for path in (
            "gitops/apps/root/platform-traefik-app.yaml",
            "gitops/clusters/local/appproject-platform.yaml",
            "scripts/render-platform-chart-kinds.sh",
            "scripts/json_schema_validation.py",
            "scripts/validation/platform/schemas/manifest.json",
        ):
            with self.subTest(path=path):
                self.assertTrue(self.plan([path])["tools"]["helm"])
        self.assertFalse(
            self.plan(["gitops/workloads/adminer/rollout.yaml"])["tools"]["helm"]
        )

    def test_deleted_manifests_do_not_require_unused_downloads(self):
        plan = self.plan(["gitops/p01-deleted-root/pod.yaml"])
        self.assertFalse(plan["tools"]["conftest"])
        self.assertFalse(plan["tools"]["kustomize"])

    def test_plan_is_bound_to_paths_registry_and_candidate(self):
        plan = self.plan(["scripts/session_analysis.py"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            path.write_text(json.dumps(plan), encoding="utf-8")
            self.assertEqual(
                RUNNER.read_pr_plan(ROOT, path, self.contract, self.owner), plan
            )
            for key, value in (
                ("head", "0" * 40),
                ("registryDigest", "0" * 64),
                ("validators", []),
            ):
                with self.subTest(key=key):
                    path.write_text(json.dumps({**plan, key: value}), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        RUNNER.read_pr_plan(ROOT, path, self.contract, self.owner)


class ReuseCandidateTest(unittest.TestCase):
    def test_unverified_hosted_candidate_executes_and_failure_is_preserved(self):
        row = dict(
            CONTRACT["validators"][0],
            id="fixture-change-scoped",
            reuse={"mode": "change-scoped"},
        )
        for lane in ("affected", "staged"):
            for source in ("github:30:2:41", "qa-provenance/30/2/41", "REUSED-main"):
                with (
                    self.subTest(lane=lane, source=source),
                    patch.object(
                        RUNNER, "resolve_tool", return_value="/usr/bin/python3"
                    ),
                    patch.object(
                        RUNNER,
                        "run_bounded_command",
                        return_value=bounded_result(returncode=1),
                    ) as child,
                    redirect_stdout(StringIO()) as output,
                ):
                    result = RUNNER.run_selected(
                        ROOT,
                        lane,
                        ["file.txt"],
                        {"validators": [row]},
                        _ContractModule,
                        validator_ids=[row["id"]],
                        reuse_candidates={
                            row["id"]: {"identity": "a" * 64, "source": source}
                        },
                    )
                    self.assertEqual(result, 1)
                    child.assert_called_once()
                    self.assertNotIn("[REUSED]", output.getvalue())

    def test_external_dependency_gate_executes_despite_supplied_candidate(self):
        row = dict(CONTRACT["validators"][0], id="external-service-contracts")
        with (
            patch.object(RUNNER, "resolve_tool", return_value="/usr/bin/python3"),
            patch.object(
                RUNNER, "run_bounded_command", return_value=bounded_result()
            ) as child,
            redirect_stdout(StringIO()) as output,
        ):
            self.assertEqual(
                RUNNER.run_selected(
                    ROOT,
                    "affected",
                    ["file.txt"],
                    {"validators": [row]},
                    _ContractModule,
                    validator_ids=["external-service-contracts"],
                    reuse_candidates={
                        "external-service-contracts": {
                            "identity": "a" * 64,
                            "source": "local",
                        }
                    },
                ),
                0,
            )
        child.assert_called_once()
        self.assertNotIn("[REUSED]", output.getvalue())

    def test_unknown_reuse_metadata_executes(self):
        row = dict(CONTRACT["validators"][0], reuse="unrecognized")
        contract = {"validators": [row]}
        candidate = {"repository-quality": {"identity": "a" * 64, "source": "local"}}
        with (
            patch.object(RUNNER, "resolve_tool", return_value="/usr/bin/python3"),
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result(QUALITY_MARKER + "\n"),
            ) as child,
            redirect_stdout(StringIO()) as output,
        ):
            self.assertEqual(
                RUNNER.run_selected(
                    ROOT,
                    "affected",
                    ["file.txt"],
                    contract,
                    _ContractModule,
                    reuse_candidates=candidate,
                ),
                0,
            )
        child.assert_called_once()
        self.assertNotIn("[REUSED]", output.getvalue())

    def test_local_candidate_cannot_satisfy_hosted_or_missing_tool(self):
        row = dict(CONTRACT["validators"][0], reuse={"mode": "same-lane"})
        contract = {"validators": [row]}
        candidate = {"repository-quality": {"identity": "a" * 64, "source": "local"}}
        with self.assertRaisesRegex(ValueError, "lane"):
            RUNNER.run_selected(
                ROOT,
                "all-files",
                ["file.txt"],
                contract,
                _ContractModule,
                reuse_candidates=candidate,
            )
        candidate = {
            "repository-quality": {
                "identity": "a" * 64,
                "source": "github:30:2:41",
            }
        }
        with (
            patch.object(RUNNER, "resolve_tool", return_value="/usr/bin/python3"),
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result(QUALITY_MARKER + "\n"),
            ) as child,
            redirect_stdout(StringIO()) as output,
        ):
            self.assertEqual(
                RUNNER.run_selected(
                    ROOT,
                    "affected",
                    ["file.txt"],
                    contract,
                    _ContractModule,
                    reuse_candidates=candidate,
                ),
                0,
            )
        child.assert_called_once()
        self.assertNotIn("[REUSED]", output.getvalue())
        with (
            patch.object(RUNNER, "resolve_tool", return_value=None),
            patch.object(RUNNER, "run_bounded_command") as child,
            redirect_stdout(StringIO()) as output,
        ):
            self.assertEqual(
                RUNNER.run_selected(
                    ROOT,
                    "affected",
                    ["file.txt"],
                    contract,
                    _ContractModule,
                    reuse_candidates=candidate,
                ),
                1,
            )
        child.assert_not_called()
        self.assertIn("[FAIL] repository-quality", output.getvalue())

    def test_matching_declared_candidate_skips_child_but_unknown_executes(self):
        row = dict(CONTRACT["validators"][0], reuse={"mode": "same-lane"})
        contract = {"validators": [row]}
        with (
            patch.object(RUNNER, "resolve_tool", return_value="/usr/bin/python3"),
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result(QUALITY_MARKER + "\n"),
            ) as child,
            redirect_stdout(StringIO()) as output,
        ):
            self.assertEqual(
                RUNNER.run_selected(
                    ROOT,
                    "affected",
                    ["file.txt"],
                    contract,
                    _ContractModule,
                    reuse_candidates={
                        "repository-quality": {"identity": "a" * 64, "source": "local"}
                    },
                ),
                0,
            )
        child.assert_not_called()
        self.assertIn("[REUSED] repository-quality", output.getvalue())
        with (
            patch.object(RUNNER, "resolve_tool", return_value="/usr/bin/python3"),
            patch.object(
                RUNNER,
                "run_bounded_command",
                return_value=bounded_result(QUALITY_MARKER + "\n"),
            ) as child,
            redirect_stdout(StringIO()),
        ):
            self.assertEqual(
                RUNNER.run_selected(
                    ROOT,
                    "affected",
                    ["file.txt"],
                    contract,
                    _ContractModule,
                    reuse_candidates={
                        "repository-quality": {"identity": "bad", "source": "local"}
                    },
                ),
                0,
            )
        child.assert_called_once()
