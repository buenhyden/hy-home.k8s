"""Independent fixture tests for affected-surface routing."""

from __future__ import annotations

import copy
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.affected_surface_mutations import apply_mutation

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / "scripts/validate-affected-surfaces.py"
FIXTURE_PATH = ROOT / "tests/fixtures/validation-surfaces.json"


def load_validator():
    spec = importlib.util.spec_from_file_location(
        "validate_affected_surfaces", SCRIPT_PATH
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {SCRIPT_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class AffectedSurfaceFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validator = load_validator()
        cls.contract = cls.validator.validate_contract(ROOT)
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

    def test_surface_cases(self) -> None:
        for case in self.fixture["surfaceCases"]:
            with self.subTest(case=case["name"]):
                self.assertEqual(
                    self.validator.classify_path(self.contract, case["path"])["id"],
                    case["expectedSurface"],
                )

    def test_selection_cases(self) -> None:
        for case in self.fixture["selectionCases"]:
            with self.subTest(case=case["name"]):
                self.assertEqual(
                    self.validator.select_paths(
                        self.contract,
                        case["paths"],
                        case["lane"],
                        ROOT,
                    ),
                    case["expected"],
                )

    def test_authored_task_does_not_run_agent_projection_validator(self) -> None:
        result = self.validator.select_paths(
            self.contract,
            ["docs/03.specs/route-probe/tasks/task.md"],
            "affected",
            ROOT,
        )
        self.assertNotIn("agent-governance", result["validators"])
        self.assertIn("document-lifecycle", result["validators"])
        self.assertNotIn("repository-quality", result["validators"])

    def test_ordinary_documents_route_only_to_document_content_checks(self) -> None:
        expected = [
            "document-contract-registry",
            "document-lifecycle",
            "links-and-owners",
            "markdown-profiles",
            "selected-nonstyle",
            "selected-style",
        ]
        for path in (
            "docs/03.specs/route-probe/spec.md",
            "README.md",
            "infrastructure/README.md",
            "gitops/workloads/README.md",
            "docs/99.templates/README.md",
            ".github/repository-surface.md",
            ".agents/evaluations/README.md",
            ".agents/evaluations/results.md",
            ".agents/evaluations/harnesses/route-probe/task.md",
            ".agents/evaluations/harnesses/route-probe/score.md",
        ):
            with self.subTest(path=path):
                selected = self.validator.select_paths(
                    self.contract, [path], "staged", ROOT
                )
                # An authored Stage 01 to 90 document also runs the residue gate.
                wanted = (
                    expected + ["work-residue-ledger"]
                    if "03.specs" in path
                    else expected
                )
                self.assertEqual(selected["validators"], wanted)

    def test_contract_paths_keep_their_focused_gate_selection(self) -> None:
        for path, required in (
            ("docs/99.templates/registry.json", "agent-governance"),
            (
                "docs/99.templates/02.templates/94.evaluations/evaluation-task.template.md",
                "document-contract-registry",
            ),
            ("docs/00.workspace/04.quality/0001-quality.md", "agent-governance"),
            (".codex/provider.md", "agent-governance"),
            ("gitops/clusters/local/root-application.yaml", "policy-gates"),
        ):
            with self.subTest(path=path):
                selected = self.validator.select_paths(
                    self.contract, [path], "staged", ROOT
                )
                self.assertIn(required, selected["validators"])

        mixed = self.validator.select_paths(
            self.contract,
            ["README.md", "gitops/clusters/local/root-application.yaml"],
            "staged",
            ROOT,
        )
        self.assertIn("document-contract-registry", mixed["validators"])
        self.assertIn("policy-gates", mixed["validators"])

    def test_selected_style_is_global_only_at_the_staged_boundary(self) -> None:
        for path in ("README.md", "gitops/clusters/local/root-application.yaml"):
            with self.subTest(path=path):
                staged = self.validator.select_paths(
                    self.contract, [path], "staged", ROOT
                )
                affected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )
                self.assertIn("selected-style", staged["validators"])
                self.assertIn("selected-nonstyle", staged["validators"])
                self.assertNotIn("selected-style", affected["validators"])
                self.assertNotIn("selected-nonstyle", affected["validators"])
        self.assertIn("selected-style", self.contract["profiles"]["staged"])
        self.assertIn("selected-nonstyle", self.contract["profiles"]["staged"])
        self.assertNotIn("selected-style", self.contract["profiles"]["quick"])
        self.assertNotIn("selected-nonstyle", self.contract["profiles"]["quick"])

    def test_document_contract_tests_follow_their_real_inputs(self) -> None:
        for path in (
            "scripts/document_contracts.py",
            "scripts/run-contract-tests.py",
            "tests/test_task_acceptance_contract.py",
            "tests/git_fixture.py",
            "scripts/validate-markdown-profiles.py",
            "docs/99.templates/registry.json",
            "docs/99.templates/02.templates/03.specs/task.template.md",
        ):
            with self.subTest(path=path):
                affected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )
                staged = self.validator.select_paths(
                    self.contract, [path], "staged", ROOT
                )
                self.assertIn("document-contract-tests", affected["validators"])
                self.assertNotIn("document-contract-tests", staged["validators"])
        for path in (
            "docs/03.specs/README.md",
            "scripts/provider_write_guard.py",
            "tests/test_release.py",
        ):
            with self.subTest(unrelated=path):
                selected = self.validator.select_paths(
                    self.contract, [path], "staged", ROOT
                )
                self.assertNotIn("document-contract-tests", selected["validators"])

    def test_a_deleted_or_moved_file_selects_every_regression(self) -> None:
        """A regression may read the file by name, and no route knows that."""

        def git(*args: str) -> None:
            identity = ("-c", "user.name=t", "-c", "user.email=t@t")
            subprocess.run(
                ["git", *identity, *args], cwd=root, check=True, capture_output=True
            )

        def select(*paths: str, lane: str = "affected", at: str = "HEAD") -> set[str]:
            return set(
                self.validator.select_paths(
                    self.contract, paths, lane, root, tracked_at=at
                )["validators"]
            )

        every = self.validator.regression_gate_ids(self.contract)
        self.assertLessEqual({"document-forms-tests", "cluster-gate-tests"}, every)
        for profile in ("quick", "pull-request"):
            self.assertLessEqual(every, set(self.contract["profiles"][profile]))
        record = "docs/02.architecture/02.decisions/0001-example.md"
        guide = "docs/05.operations/01.guides/0001-example.md"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in (record, guide):
                (root / name).parent.mkdir(parents=True)
                (root / name).write_text("x", encoding="utf-8")
            git("init", "-q")
            git("add", ".")
            git("commit", "-qm", "seed")
            edited = select(record)
            self.assertFalse(every <= edited)
            (root / record).unlink()
            self.assertEqual(select(record), edited | every)
            self.assertEqual(select(guide, record), select(guide) | edited | every)
            self.assertFalse(every & select(record, lane="staged"))
            git("commit", "-qam", "delete")
            # A pull request names its base, because HEAD already lacks the file.
            self.assertEqual(select(record, at="HEAD~1"), edited | every)
            self.assertEqual(select(record), edited)
            moved = guide.replace("0001", "0002")
            git("mv", guide, moved)
            self.assertLessEqual(every, select(guide, moved))

    def test_a_git_failure_never_hides_a_deletion(self) -> None:
        """Without an answer the selection stops instead of leaving gates out."""

        path = "docs/05.operations/01.guides/0001-example.md"
        failed = subprocess.CompletedProcess([], 128, b"", b"")
        with tempfile.TemporaryDirectory() as directory:
            for outcome in ({"side_effect": OSError()}, {"return_value": failed}):
                with (
                    self.subTest(outcome=outcome),
                    mock.patch.object(self.validator, "run_bounded_process", **outcome),
                    self.assertRaises(self.validator.ContractError) as refused,
                ):
                    self.validator.select_paths(
                        self.contract, [path], "affected", Path(directory)
                    )
                self.assertEqual(refused.exception.code, "SURFACE-GIT-HISTORY")

    def test_deleted_unmatched_path_selects_only_regressions(self) -> None:
        def git(root: Path, *args: str) -> None:
            subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            name = "tests/test_unrouted_module.py"
            module = root / name
            module.write_text("", encoding="utf-8")
            git(root, "init", "-q")
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@t",
                "commit",
                "-qm",
                "seed",
            )
            with self.assertRaises(self.validator.ContractError):
                self.validator.select_paths(
                    self.contract, ["tests/test_unrouted_module.py"], "affected", root
                )
            module.unlink()
            deleted = self.validator.select_paths(
                self.contract, ["tests/test_unrouted_module.py"], "affected", root
            )
            self.assertEqual(
                set(deleted["validators"]),
                self.validator.regression_gate_ids(self.contract),
            )
            # In a pull request HEAD already lacks the file; its base has it.
            git(
                root,
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@t",
                "commit",
                "-qam",
                "delete",
            )
            for revision, unmatched in (("HEAD", [name]), ("HEAD~1", [])):
                with self.subTest(tracked_at=revision):
                    self.assertEqual(
                        self.validator.select_paths(
                            self.contract,
                            [name],
                            "affected",
                            root,
                            collect_unmatched=True,
                            tracked_at=revision,
                        )["unmatchedPaths"],
                        unmatched,
                    )
            with self.assertRaises(self.validator.ContractError):
                self.validator.select_paths(
                    self.contract, ["tests/test_never_tracked.py"], "affected", root
                )

    def test_actions_security_inputs_select_their_gate(self) -> None:
        for path in (
            "scripts/validate-github-actions-security.py",
            "tests/test_validate_github_actions_security.py",
            "tests/fixtures/github-actions-security.json",
        ):
            with self.subTest(path=path):
                selected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )
                self.assertIn("github-actions-security", selected["validators"])

    def test_purpose_checks_follow_their_changed_surfaces_without_full_sweep(self):
        cases = (
            (
                ".github/workflows/ci.yml",
                {"ci-python-contract", "github-actions-security"},
            ),
            (
                ".github/workflows/pr-metadata.yml",
                {"ci-python-contract", "github-actions-security"},
            ),
            (".github/requirements/ci-validation.in", {"ci-python-contract"}),
            ("scripts/validate-pr-metadata.py", {"ci-python-contract"}),
            ("scripts/validate-ci-python-contract.py", {"ci-python-contract"}),
            ("tests/test_validate_ci_python_contract.py", {"ci-python-contract"}),
            ("tests/test_ci_branch_metadata.py", {"ci-python-contract"}),
            (
                "docs/98.archive/completed/03.specs/route-probe/spec.md",
                {"repository-quality", "secret-handling"},
            ),
            (
                "docs/98.archive/0016-accepted-decision-retained-form.md",
                {"repository-quality", "secret-handling"},
            ),
            ("docs/99.templates/registry.json", {"affected-surface-contract"}),
            ("gitops/apps/root/kustomization.yaml", {"platform-assurance"}),
            (".gitignore", {"workspace-boundary"}),
        )
        for lane in ("affected", "staged"):
            for path, required in cases:
                with self.subTest(lane=lane, path=path):
                    selected = self.validator.select_paths(
                        self.contract, [path], lane, ROOT
                    )
                    self.assertTrue(required <= set(selected["validators"]))

    def test_only_selected_profiles_and_no_blanket_discovery_gate(self) -> None:
        self.assertEqual(
            set(self.contract["profiles"]), {"quick", "staged", "pull-request"}
        )
        # Local hooks can be bypassed, so the hosted run omits no affected gate.
        self.assertEqual(
            set(self.contract["profiles"]["pull-request"]),
            set(self.contract["profiles"]["quick"]),
        )
        self.assertNotIn("profileAliases", self.contract)
        self.assertFalse(
            {"unit-tests", "pre-commit"}
            & {row["id"] for row in self.contract["validators"]}
        )
        self.assertFalse(any("coveredBy" in row for row in self.contract["validators"]))

    def test_gate_cannot_be_omitted_from_one_of_its_local_profiles(self) -> None:
        for profile in ("quick", "staged"):
            with self.subTest(profile=profile):
                candidate = {
                    **self.contract,
                    "profiles": {
                        **self.contract["profiles"],
                        profile: [
                            gate
                            for gate in self.contract["profiles"][profile]
                            if gate != "document-lifecycle"
                        ],
                    },
                }
                with self.assertRaisesRegex(ValueError, "SURFACE-PROFILE-COVERAGE"):
                    self.validator.validate_contract(ROOT, candidate)

    def test_every_test_module_runs_in_one_gate_selected_by_its_file(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "run_contract_tests", ROOT / "scripts/run-contract-tests.py"
        )
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        owners: dict[str, list[str]] = {}
        for row in self.contract["validators"]:
            argv = row["argv"]
            if argv[1] == "scripts/run-contract-tests.py":
                suite = argv[argv.index("--suite") + 1]
                for module in runner.SUITES[suite]:
                    owners.setdefault(f"{module.replace('.', '/')}.py", []).append(
                        row["id"]
                    )
            for argument in argv[1:]:
                if argument.startswith("tests/test_"):
                    owners.setdefault(argument, []).append(row["id"])
        for path in sorted(ROOT.glob("tests/test_*.py")):
            relative = path.relative_to(ROOT).as_posix()
            with self.subTest(module=relative):
                gates = owners.get(relative, [])
                self.assertEqual(len(gates), 1, gates)
                affected = self.validator.select_paths(
                    self.contract, [relative], "affected", ROOT
                )
                staged = self.validator.select_paths(
                    self.contract, [relative], "staged", ROOT
                )
                self.assertIn(gates[0], affected["validators"])
                self.assertNotIn(gates[0], staged["validators"])
                self.assertIn(gates[0], self.contract["profiles"]["pull-request"])

    def test_suite_registration_selects_its_suite_and_engine_selects_all(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "run_contract_tests", ROOT / "scripts/run-contract-tests.py"
        )
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        suite_gate = {
            row["argv"][row["argv"].index("--suite") + 1]: row["id"]
            for row in self.contract["validators"]
            if row["argv"][1:2] == ["scripts/run-contract-tests.py"]
        }
        self.assertEqual(sorted(suite_gate), sorted(runner.SUITES))
        engine = self.validator.select_paths(
            self.contract, ["scripts/run-contract-tests.py"], "affected", ROOT
        )["validators"]
        for suite, gate in suite_gate.items():
            with self.subTest(suite=suite):
                path = f"scripts/validation/contract-suites/{suite}.json"
                selected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )["validators"]
                self.assertIn(gate, selected)
                # Both read every registration: the routing of the suites, and the
                # files that their modules load.
                checks = {"tooling-ownership-tests", "validation-routing-tests"}
                self.assertLessEqual(checks, set(selected))
                others = set(suite_gate.values()) - {gate, *checks}
                self.assertFalse(others & set(selected), selected)
                # A change to the shared engine still reruns every suite.
                self.assertIn(gate, engine)

    def test_suite_registration_rejects_malformed_module_lists(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "run_contract_tests", ROOT / "scripts/run-contract-tests.py"
        )
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        for body in (
            "[]",
            '["tests.test_a", "tests.test_a"]',
            '["tests/test_a.py"]',
            '{"tests.test_a": 1}',
        ):
            with self.subTest(body=body), tempfile.TemporaryDirectory() as folder:
                (Path(folder) / "bad.json").write_text(body, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "bad.json"):
                    runner.load_suites(Path(folder))
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "no contract suite"):
                runner.load_suites(Path(folder))

    def test_general_workspace_guide_skips_the_full_document_regression(self) -> None:
        leaf = {
            "document-contract-registry",
            "document-lifecycle",
            "links-and-owners",
            "markdown-profiles",
        }
        for path in (
            "docs/00.workspace/05.environment/0003-selective-execution-environment.md",
            "docs/00.workspace/06.maintenance/0001-reference-maintenance-runbook.md",
            "docs/00.workspace/05.environment/0099-future-guide.md",
        ):
            with self.subTest(general=path):
                selected = set(
                    self.validator.select_paths(
                        self.contract, [path], "affected", ROOT
                    )["validators"]
                )
                self.assertTrue(leaf <= selected, selected)
                self.assertNotIn("document-contract-tests", selected)
        # A policy prose edit (PR363 changed .agents/governance/git.md) is
        # checked by the document validators without the full regression.
        for path in (
            ".agents/governance/model-selection.md",
            "docs/00.workspace/04.quality/0001-quality.md",
            ".agents/workflows/work-lifecycle.md",
        ):
            with self.subTest(policy=path):
                selected = set(
                    self.validator.select_paths(
                        self.contract, [path], "affected", ROOT
                    )["validators"]
                )
                self.assertTrue(leaf <= selected, selected)
                self.assertNotIn("document-contract-tests", selected)
        # The Git policy holds the admitted branch prefixes of GIT-R009, so a
        # change there runs the CI contract check that compares them.
        selected = self.validator.select_paths(
            self.contract,
            ["docs/00.workspace/03.process/0004-git.md"],
            "affected",
            ROOT,
        )["validators"]
        self.assertIn("ci-python-contract", selected)
        self.assertNotIn("document-contract-tests", selected)
        # The workspace architecture, which the document suite reads by
        # folder, and the Stage 99 contracts keep the full regression.
        for path in (
            "docs/00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md",
            "docs/99.templates/registry.json",
            "scripts/document_contracts.py",
        ):
            with self.subTest(consumer=path):
                selected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )["validators"]
                self.assertIn("document-contract-tests", selected)

    def test_root_changelog_uses_document_surface(self) -> None:
        self.assertEqual(
            self.validator.classify_path(self.contract, "CHANGELOG.md")["id"],
            "authored-documents",
        )

    def test_stage_agents_guides_use_one_surface(self) -> None:
        for stage in (
            "01.requirements",
            "02.architecture",
            "03.specs",
            "05.operations",
            "90.references",
            "99.templates",
        ):
            path = f"docs/{stage}/AGENTS.md"
            self.assertEqual(
                self.validator.classify_path(self.contract, path)["id"],
                "folder-agents-guides",
                path,
            )

    def test_folder_agents_guides_outside_docs_use_the_guide_surface(self) -> None:
        for folder in (
            ".github",
            "examples",
            "gitops",
            "infrastructure",
            "policy",
            "scripts",
            "scripts/validation/platform",
            "tests",
        ):
            for name in ("AGENTS.md", "CLAUDE.md"):
                path = f"{folder}/{name}"
                with self.subTest(path=path):
                    surface = self.validator.classify_path(self.contract, path)
                    self.assertEqual(surface["id"], "folder-agents-guides")
                    self.assertTrue(
                        {"document-contract-registry", "markdown-profiles"}
                        <= set(surface["validators"])
                    )

    def test_release_tooling_keeps_its_affected_regressions(self) -> None:
        for path in (
            "scripts/release.py",
            "tests/test_release.py",
            "tests/test_commit_contracts.py",
        ):
            with self.subTest(path=path):
                affected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )
                staged = self.validator.select_paths(
                    self.contract, [path], "staged", ROOT
                )
                self.assertEqual(
                    affected["validators"],
                    [
                        "affected-surface-contract",
                        "document-readers-tests",
                        "python-types",
                        "release-tests",
                        "repository-quality",
                        "tooling-ownership-tests",
                    ],
                )
                self.assertEqual(
                    staged["validators"],
                    [
                        "affected-surface-contract",
                        "python-types",
                        "repository-quality",
                        "selected-nonstyle",
                        "selected-style",
                    ],
                )

        generic_script = self.validator.select_paths(
            self.contract, ["scripts/validate-policy-gates.sh"], "affected", ROOT
        )
        generic_test = self.validator.select_paths(
            self.contract, ["tests/__init__.py"], "affected", ROOT
        )
        self.assertIn("policy-gates", generic_script["validators"])
        self.assertIn("repository-quality", generic_test["validators"])

    def test_narrowed_script_surfaces_do_not_select_unrelated_gates(self) -> None:
        cluster = {
            "gitops-structure",
            "infrastructure-contracts",
            "policy-gates",
            "secret-handling",
        }
        for path, forbidden in (
            ("scripts/provider_write_guard.py", cluster),
            ("tests/test_k8s_pre_edit_hook.py", cluster),
        ):
            for lane in ("affected", "staged"):
                with self.subTest(path=path, lane=lane):
                    selected = self.validator.select_paths(
                        self.contract, [path], lane, ROOT
                    )
                    self.assertFalse(forbidden & set(selected["validators"]))

    def test_the_shared_schema_evaluator_selects_every_reader_suite(self) -> None:
        selected = self.validator.select_paths(
            self.contract, ["scripts/json_schema_validation.py"], "affected", ROOT
        )
        self.assertLessEqual(
            {
                "agent-governance",
                "agent-governance-tests",
                "cluster-gate-tests",
                "document-contract-registry",
                "document-contract-tests",
                "document-forms-tests",
                "document-readers-tests",
                "document-lifecycle-tests",
                "document-tasks-tests",
                "markdown-profiles",
                "platform-assurance",
                "qa-runner-tests",
                "tooling-tests",
                "validation-routing-tests",
                "work-residue-ledger",
            },
            set(selected["validators"]),
        )

    def selects(self, path: str, gate: str) -> bool:
        selected = self.validator.select_paths(self.contract, [path], "affected", ROOT)
        return gate in selected["validators"]

    def test_the_session_capture_adapters_select_their_regressions(self) -> None:
        # The test reads them through a path built from the provider name.
        for path in (
            ".claude/hooks/session-capture.sh",
            ".codex/hooks/session-capture.sh",
            ".codex/hooks.json",
        ):
            with self.subTest(path=path):
                self.assertTrue(self.selects(path, "session-capture-regressions"))

    def test_inputs_the_load_trace_cannot_see_select_the_reader_suite(self) -> None:
        # The key contract cases read the model values of the Claude bindings, and
        # every reader in the suite opens its files through the bounded reader.
        for path in (
            ".claude/bindings.json",
            "scripts/validation/repository/bounded_io.py",
        ):
            with self.subTest(path=path):
                self.assertTrue(self.selects(path, "document-readers-tests"))

    def test_the_write_guard_surface_selects_the_guard_regressions(self) -> None:
        # Named here so that these pairs cannot move to `knownRouteGaps`.
        for path in (
            ".claude/hooks/k8s-pre-edit.sh",
            ".claude/settings.json",
            ".codex/hooks/pre-tool-use.sh",
            ".codex/hooks.json",
            "scripts/provider_write_guard.py",
            "scripts/select-affected-surfaces.py",
        ):
            with self.subTest(path=path):
                self.assertTrue(self.selects(path, "tooling-tests"))

    def test_validation_routing_cases_keep_their_affected_owner(self) -> None:
        for path in (
            "tests/test_validate_affected_surfaces.py",
            "tests/fixtures/validation-surfaces.json",
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    self.validator.classify_path(self.contract, path)["id"],
                    "validation-surface-contract",
                )
                affected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )
                self.assertIn("validation-routing-tests", affected["validators"])
                self.assertIn("tooling-ownership-tests", affected["validators"])
                selected = self.validator.select_paths(
                    self.contract, [path], "staged", ROOT
                )
                self.assertEqual(
                    selected["validators"],
                    [
                        "affected-surface-contract",
                        "repository-quality",
                        "selected-nonstyle",
                        "selected-style",
                    ],
                )

    def test_agent_implementation_and_its_regressions_use_agent_contract_gates(
        self,
    ) -> None:
        paths = (
            "scripts/validate-agent-governance.py",
            "tests/test_validate_agent_registry.py",
            "tests/test_agent_governance.py",
        )
        required = {
            "affected-surface-contract",
            "agent-governance",
            "repository-quality",
        }
        unrelated = {
            "gitops-structure",
            "infrastructure-contracts",
            "policy-gates",
            "secret-handling",
        }
        for path in paths:
            for lane in ("affected", "staged"):
                with self.subTest(path=path, lane=lane):
                    selected = self.validator.select_paths(
                        self.contract, [path], lane, ROOT
                    )
                    self.assertEqual(
                        self.validator.classify_path(self.contract, path)["id"],
                        "agent-implementation-contract",
                    )
                    self.assertTrue(required <= set(selected["validators"]))
                    self.assertFalse(unrelated & set(selected["validators"]))

        for path, expected in (("scripts/validate-policy-gates.sh", "policy-gates"),):
            with self.subTest(control=path):
                self.assertIn(
                    expected,
                    self.validator.select_paths(
                        self.contract, [path], "affected", ROOT
                    )["validators"],
                )

    def test_rejection_cases(self) -> None:
        for case in self.fixture["rejectionCases"]:
            with self.subTest(case=case["name"]):
                root = ROOT
                temporary = None
                if case["name"] in {"unmatched-tracked-path", "symlink-traversal"}:
                    temporary = tempfile.TemporaryDirectory(
                        prefix="affected-unmatched-"
                    )
                    self.addCleanup(temporary.cleanup)
                    root = Path(temporary.name)
                    target = root / case["paths"][0]
                    if case["name"] == "symlink-traversal":
                        target.parent.parent.mkdir(parents=True)
                        target.parent.symlink_to("../outside")
                    else:
                        target.parent.mkdir(parents=True)
                        target.write_text("unmatched\n", encoding="utf-8")
                with self.assertRaises(self.validator.ContractError) as raised:
                    self.validator.select_paths(
                        self.contract, case["paths"], "affected", root
                    )
                self.assertEqual(raised.exception.code, case["expectedError"])

    def test_direct_script_argv_cases(self) -> None:
        for case in self.fixture["argvPositiveCases"]:
            with self.subTest(case=case["name"]):
                mutated = copy.deepcopy(self.contract)
                apply_mutation(
                    mutated,
                    {
                        "kind": "replace-argv",
                        "validatorId": case["validatorId"],
                        "argv": case["argv"],
                    },
                )
                self.validator.validate_contract(ROOT, mutated)

    def test_mutation_cases(self) -> None:
        for case in self.fixture["mutationCases"]:
            with self.subTest(case=case["name"]):
                mutated = copy.deepcopy(self.contract)
                apply_mutation(mutated, case["mutation"])
                with self.assertRaises(self.validator.ContractError) as raised:
                    validated = self.validator.validate_contract(ROOT, mutated)
                    self.validator.select_paths(
                        validated, case["paths"], "affected", ROOT
                    )
                self.assertEqual(raised.exception.code, case["expectedError"])

    def test_optional_tool_requires_defer_and_next_owner(self) -> None:
        contract = copy.deepcopy(self.contract)
        validator = next(
            row for row in contract["validators"] if row["id"] == "ci-python-contract"
        )
        validator.pop("reuse", None)
        validator["optional"] = True
        validator["fallback"] = {
            "status": "DEFER",
            "reason": "tool unavailable",
            "nextOwner": "quality-engineer",
        }
        self.validator.validate_contract(ROOT, contract)
        del validator["fallback"]["nextOwner"]
        with self.assertRaises(self.validator.ContractError) as raised:
            self.validator.validate_contract(ROOT, contract)
        self.assertEqual(raised.exception.code, "SURFACE-FALLBACK")

    def test_ci_rename_range(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix="affected-surface-ci-rename-"
        ) as directory:
            root = Path(directory)

            def git(*arguments: str, capture: bool = False) -> str:
                completed = subprocess.run(
                    ["git", *arguments],
                    cwd=root,
                    check=True,
                    stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=10,
                )
                return completed.stdout.strip() if capture else ""

            git("init", "--quiet")
            old_path = Path("gitops/rename-probe.yaml")
            new_path = Path("docs/03.specs/999-rename-probe/spec.md")
            old_target = root / old_path
            old_target.parent.mkdir(parents=True)
            old_target.write_text("kind: ConfigMap\n", encoding="utf-8")
            git("add", "--", old_path.as_posix())
            git(
                "-c",
                "user.name=CI Rename Probe",
                "-c",
                "user.email=ci-rename-probe@example.invalid",
                "commit",
                "--quiet",
                "-m",
                "base",
            )
            base = git("rev-parse", "HEAD", capture=True)
            new_target = root / new_path
            new_target.parent.mkdir(parents=True)
            old_target.rename(new_target)
            git("add", "-A")
            git(
                "-c",
                "user.name=CI Rename Probe",
                "-c",
                "user.email=ci-rename-probe@example.invalid",
                "commit",
                "--quiet",
                "-m",
                "rename",
            )
            head = git("rev-parse", "HEAD", capture=True)
            completed = subprocess.run(
                ["git", "diff", "--no-renames", "--name-only", "-z", base, head],
                cwd=root,
                check=True,
                capture_output=True,
                timeout=10,
            )
            self.assertTrue(completed.stdout.endswith(b"\0"))
            self.assertEqual(
                {value.decode("utf-8") for value in completed.stdout[:-1].split(b"\0")},
                {old_path.as_posix(), new_path.as_posix()},
            )

    def test_nul_path_transport(self) -> None:
        with tempfile.TemporaryDirectory(prefix="affected-surface-") as directory:
            path = Path(directory) / "paths.nul"
            path.write_bytes(b"README.md\0gitops/README.md\0")
            self.assertEqual(
                self.validator.read_nul_paths(path),
                ["README.md", "gitops/README.md"],
            )
            path.write_bytes(b"README.md\n")
            with self.assertRaises(self.validator.ContractError) as raised:
                self.validator.read_nul_paths(path)
            self.assertEqual(raised.exception.code, "SURFACE-PATH-TRANSPORT")

    def test_nul_path_transport_rejects_fifo_oversize_and_invalid_utf8(self) -> None:
        with tempfile.TemporaryDirectory(prefix="affected-surface-input-") as directory:
            root = Path(directory)
            fifo = root / "paths.fifo"
            if hasattr(os, "mkfifo"):
                os.mkfifo(fifo)
                with self.assertRaises(self.validator.ContractError) as raised:
                    self.validator.read_nul_paths(fifo)
                self.assertEqual(raised.exception.code, "SURFACE-PATH-TRANSPORT")

            oversized = root / "oversized.nul"
            oversized.write_bytes(b"x" * (self.validator.MAX_PATH_INPUT_BYTES + 1))
            with self.assertRaises(self.validator.ContractError) as raised:
                self.validator.read_nul_paths(oversized)
            self.assertEqual(raised.exception.code, "SURFACE-PATH-TRANSPORT")

            invalid = root / "invalid.nul"
            invalid.write_bytes(b"\xff\0")
            with self.assertRaises(self.validator.ContractError) as raised:
                self.validator.read_nul_paths(invalid)
            self.assertEqual(raised.exception.code, "SURFACE-PATH-TRANSPORT")

    def test_registered_claude_skill_mirror_directory_allowed_for_diff_paths(
        self,
    ) -> None:
        self.validator.reject_symlink_traversal(
            ROOT, ".claude/skills/k8s-validate", require_present=False
        )
        with self.assertRaises(self.validator.ContractError) as raised:
            self.validator.reject_symlink_traversal(
                ROOT, ".claude/skills/k8s-validate", require_present=True
            )
        self.assertEqual(raised.exception.code, "SURFACE-PATH-NODE")

        with self.assertRaises(self.validator.ContractError) as raised:
            self.validator.reject_symlink_traversal(
                ROOT, "scripts", require_present=False
            )
        self.assertEqual(raised.exception.code, "SURFACE-PATH-NODE")

        with tempfile.TemporaryDirectory(prefix="affected-skill-dir-") as directory:
            root = Path(directory)
            (root / ".agents/roles").mkdir(parents=True)
            (root / ".agents/roles/registry.json").write_text(
                '{"skills": []}\n', encoding="utf-8"
            )
            (root / ".claude/skills/unregistered-skill").mkdir(parents=True)
            with self.assertRaises(self.validator.ContractError) as raised:
                self.validator.reject_symlink_traversal(
                    root, ".claude/skills/unregistered-skill", require_present=False
                )
            self.assertEqual(raised.exception.code, "SURFACE-PATH-NODE")

    def test_git_inventory_maps_output_limit_and_timeout_to_domain_error(self) -> None:
        for failure in (
            self.validator.BoundedOutputError("stdout exceeds its byte budget"),
            subprocess.TimeoutExpired(["git", "ls-files"], 1),
        ):
            with (
                self.subTest(failure=type(failure).__name__),
                mock.patch.object(
                    self.validator, "run_bounded_process", side_effect=failure
                ),
            ):
                with self.assertRaises(self.validator.ContractError) as raised:
                    self.validator.tracked_paths(ROOT)
                self.assertEqual(raised.exception.code, "SURFACE-GIT-INVENTORY")


if __name__ == "__main__":
    unittest.main()
