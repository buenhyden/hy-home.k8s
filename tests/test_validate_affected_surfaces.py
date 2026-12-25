"""Independent fixture tests for affected-surface routing."""

from __future__ import annotations

import ast
import copy
import importlib.util
import json
import os
import posixpath
import re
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


def _loaded_files(path: str, sources: dict[str, str]) -> set[str]:
    """Files one program loads, read from its text.

    Traced in Python: `import` statements at any depth, the positional module
    name of `import_module`, and a literal script path that is itself a call
    argument, a list item, an assigned value or the right side of `/`. Traced in
    shell: a script path as written, without a leading `./`, `$DIR/` or `${DIR}/`,
    read from the root, from `scripts/` or from the program's own folder.

    Any other form is not traced, and neither is a file that is not `.py` or `.sh`.
    """

    def known(name: str) -> set[str]:
        beside = posixpath.normpath(f"{posixpath.dirname(path)}/{name}")
        return {item for item in (name, f"scripts/{name}", beside) if item in sources}

    if path.endswith(".sh"):
        code = re.sub(r"(?m)^\s*#.*$", "", sources[path])
        return {
            item
            for name in re.findall(
                r"(?:\$\{?\w+\}?/|\./)?([\w./-]+\.(?:py|sh))\b", code
            )
            for item in known(name)
        } - {path}

    def module(name: str) -> set[str]:
        parts = name.replace(".", "/").split("/")
        found = known("/".join(parts) + ".py")
        for end in range(1, len(parts) + 1):
            found |= known("/".join(parts[:end]) + "/__init__.py")
        return found

    found: set[str] = set()
    for node in ast.walk(ast.parse(sources[path])):
        values: list[ast.expr | None] = []
        if isinstance(node, ast.Import):
            for alias in node.names:
                found |= module(alias.name)
        elif isinstance(node, ast.ImportFrom):
            package = path.split("/")[: -node.level] if node.level else []
            base = "/".join([*package, *([node.module] if node.module else [])])
            for name in (base, *(f"{base}/{alias.name}" for alias in node.names)):
                found |= module(name)
        elif isinstance(node, ast.Call):
            values = [*node.args, *(keyword.value for keyword in node.keywords)]
            if ast.unparse(node.func).endswith("import_module"):
                for value in node.args:
                    if isinstance(value, ast.Constant) and isinstance(value.value, str):
                        found |= module(value.value)
        elif isinstance(node, ast.BinOp):
            values = [node.right]
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            values = [node.value]
        elif isinstance(node, ast.List):
            values = list(node.elts)
        for value in values:
            if (
                isinstance(value, ast.Constant)
                and isinstance(value.value, str)
                and value.value.endswith((".py", ".sh"))
            ):
                found |= known(value.value)
    return found - {path}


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
            ("gitops/clusters/local/root-application.yaml", "k8s-manifests"),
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
        self.assertIn("k8s-manifests", mixed["validators"])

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

    def test_deleted_unmatched_path_selects_no_gate(self) -> None:
        def git(root: Path, *args: str) -> None:
            subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            module = root / "tests/test_unrouted_module.py"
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
            self.assertEqual(deleted["validators"], [])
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
                {"secret-handling"},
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
                self.assertIn("validation-routing-tests", selected)
                others = set(suite_gate.values()) - {gate, "validation-routing-tests"}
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
            ".agents/governance/git.md",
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

    def test_guides_named_by_the_document_suite_keep_its_regression(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "run_contract_tests", ROOT / "scripts/run-contract-tests.py"
        )
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        # A governance document counts as read by name when a suite module
        # opens it: its path is named within three lines of a file read. A
        # path that only names a classification case is not a read.
        guide = re.compile(
            r"(?:docs/00\.workspace/(?:[0-9a-z.]+/)*[a-z0-9-]+\.md"
            r"|\.agents/(?:governance|workflows|knowledge|prompts)/[a-z0-9-]+\.md)"
        )
        suite_gates = (
            ("document", "document-contract-tests"),
            ("document-forms", "document-forms-tests"),
            ("document-tasks", "document-tasks-tests"),
        )
        found_any = False
        for suite_name, gate_id in suite_gates:
            named = set()
            for module in runner.SUITES[suite_name]:
                lines = (
                    (ROOT / f"{module.replace('.', '/')}.py")
                    .read_text(encoding="utf-8")
                    .splitlines()
                )
                for index, line in enumerate(lines):
                    window = "\n".join(lines[index : index + 4])
                    if "read_text(" in window or "open(" in window:
                        named.update(guide.findall(line))
            for path in sorted(named):
                if (ROOT / path).is_file():
                    found_any = True
                    with self.subTest(suite=suite_name, path=path):
                        selected = self.validator.select_paths(
                            self.contract, [path], "affected", ROOT
                        )["validators"]
                        self.assertIn(gate_id, selected)
        self.assertTrue(found_any)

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
            "examples/azure",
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
                        "release-tests",
                        "repository-quality",
                        "tooling-ownership-tests",
                    ],
                )
                self.assertEqual(
                    staged["validators"],
                    [
                        "affected-surface-contract",
                        "repository-quality",
                        "selected-nonstyle",
                        "selected-style",
                    ],
                )

        generic_script = self.validator.select_paths(
            self.contract, ["scripts/validate-k8s-manifests.sh"], "affected", ROOT
        )
        generic_test = self.validator.select_paths(
            self.contract, ["tests/__init__.py"], "affected", ROOT
        )
        self.assertIn("k8s-manifests", generic_script["validators"])
        self.assertIn("repository-quality", generic_test["validators"])

    def test_narrowed_script_surfaces_do_not_select_unrelated_gates(self) -> None:
        cluster = {
            "gitops-structure",
            "infrastructure-contracts",
            "k8s-manifests",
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

    def test_a_module_other_scripts_import_selects_a_regression_suite(self) -> None:
        # A shared helper on the catch-all route would reach its readers without
        # one regression, so a defect there could pass every selected gate.
        sources = {
            path.relative_to(ROOT).as_posix(): path.read_text(encoding="utf-8")
            for path in sorted((ROOT / "scripts").rglob("*.py"))
        }
        imported = {
            name.rpartition(".")[2]
            for text in sources.values()
            for name in re.findall(r"(?m)^[ \t]*(?:from|import)[ \t]+([\w.]+)", text)
        }
        shared = [path for path in sources if Path(path).stem in imported]
        self.assertIn("scripts/json_schema_validation.py", shared)
        for path in shared:
            with self.subTest(path=path):
                selected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )
                self.assertTrue(
                    [
                        gate
                        for gate in selected["validators"]
                        if gate.endswith(("-tests", "-regressions"))
                        and gate != "tooling-ownership-tests"
                    ],
                    selected["validators"],
                )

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

    def test_a_path_the_ownership_register_names_selects_its_gate(self) -> None:
        # A rename or removal of such a path breaks the register, so the gate
        # that reads the register must run even when nothing else changes.
        register = json.loads(
            (
                ROOT / "docs/99.templates/01.contracts/governance-ownership.json"
            ).read_text(encoding="utf-8")
        )

        def named(value: object) -> set[str]:
            if isinstance(value, dict):
                return set().union(*map(named, value.values()))
            if isinstance(value, list):
                return set().union(*map(named, value))
            return {value} if isinstance(value, str) and "/" in value else set()

        paths = {path for path in named(register) if (ROOT / path).is_file()}
        self.assertIn("scripts/request_brief.py", paths)
        for path in sorted(paths):
            with self.subTest(path=path):
                selected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )
                self.assertIn("document-contract-registry", selected["validators"])

    # Both run in the staged lane only, where they are selected for every path.
    STAGED_ONLY_GATES = {"selected-style", "selected-nonstyle"}

    # A load that runs in one mode of the loader, and the gates that use the mode.
    # Other readers of the loader do not depend on the module through it.
    CONDITIONAL_LOADS = {
        # Only the recovery command reads the owner of another store.
        ("scripts/workspace_memory.py", "scripts/session_analysis.py"): {
            "workspace-memory-regressions"
        },
        ("scripts/workspace_memory.py", "scripts/session_capture.py"): {
            "workspace-memory-regressions"
        },
        # `--manifest-paths`, the mode of k8s-manifests and policy-gates, returns
        # before the schema evaluation.
        (
            "scripts/validation/platform/assurance.py",
            "scripts/json_schema_validation.py",
        ): {"platform-assurance", "cluster-gate-tests"},
    }

    def selects(self, path: str, gate: str) -> bool:
        selected = self.validator.select_paths(self.contract, [path], "affected", ROOT)
        return gate in selected["validators"]

    def gate_programs(self, gate: dict) -> set[str]:
        """The gate's own program, or the test modules of its contract suite."""
        argv = gate["argv"]
        if argv[1] != "scripts/run-contract-tests.py":
            return {argv[1]}
        suite = argv[argv.index("--suite") + 1]
        modules = json.loads(
            (ROOT / f"scripts/validation/contract-suites/{suite}.json").read_text(
                encoding="utf-8"
            )
        )
        return {f"{module.replace('.', '/')}.py" for module in modules}

    def test_a_gate_runs_when_a_file_its_program_loads_changes(self) -> None:
        """A traced load that does not select its gate stands in `knownRouteGaps`
        under that gate, with the reason, after `CONDITIONAL_LOADS` are left out.

        A gate with its own program is traced to the end. A contract suite is
        focused, so it is traced only to the files that its test modules, or a
        helper under `tests/` they use, load themselves. What those files load in
        turn is not required to select the suite, even where a test reaches it.

        A new gap fails here until it is routed or listed, and an entry fails once
        it is routed or no longer loaded. Review decides whether the reason of an
        entry holds; this test cannot. `_loaded_files` states what the trace does
        not read.
        """
        sources = {
            path.relative_to(ROOT).as_posix(): path.read_text(encoding="utf-8")
            for base in (
                "scripts",
                "tests",
                ".agents/skills",
                ".claude/hooks",
                ".codex/hooks",
            )
            for path in (ROOT / base).rglob("*")
            if path.suffix in {".py", ".sh"}
            # A package marker that is empty or one docstring cannot break a reader.
            and not (
                path.name == "__init__.py"
                and all(
                    isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                    for node in ast.parse(path.read_text(encoding="utf-8")).body
                )
            )
        }
        loads = {path: _loaded_files(path, sources) for path in sources}
        for (loader, module), gates in self.CONDITIONAL_LOADS.items():
            self.assertIn(module, loads[loader])
            loads[loader].remove(module)
            for gate in gates:
                with self.subTest(gate=gate, path=module):
                    self.assertTrue(self.selects(module, gate))
        staged_only = set()
        gaps: dict[str, set[str]] = {}
        for gate in self.contract["validators"]:
            if "affected" not in gate["lanes"]:
                staged_only.add(gate["id"])
                continue
            readers = self.gate_programs(gate)
            self.assertLessEqual(readers, set(sources), gate["id"])
            suite = gate["argv"][1] == "scripts/run-contract-tests.py"
            pending = list(readers)
            while pending:
                new = loads[pending.pop()] - readers
                readers |= new
                pending.extend(
                    path for path in new if not suite or path.startswith("tests/")
                )
            missed = {path for path in readers if not self.selects(path, gate["id"])}
            if missed:
                gaps[gate["id"]] = missed
        self.assertEqual(staged_only, self.STAGED_ONLY_GATES)
        listed = self.fixture["knownRouteGaps"]
        self.assertEqual(gaps, {gate: set(paths) for gate, paths in listed.items()})
        for gate, paths in listed.items():
            for path, reason in paths.items():
                with self.subTest(gate=gate, path=path):
                    self.assertTrue(reason.strip())

    def test_the_session_capture_adapters_select_their_regressions(self) -> None:
        # The test reads them through a path built from the provider name.
        for path in (
            ".claude/hooks/session-capture.sh",
            ".codex/hooks/session-capture.sh",
            ".codex/hooks.json",
        ):
            with self.subTest(path=path):
                self.assertTrue(self.selects(path, "session-capture-regressions"))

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

    def test_the_dependency_trace_reads_each_supported_load(self) -> None:
        body = "x = 1\n"
        sources = {
            "scripts/a.py": body,
            "scripts/b-c.py": body,
            "scripts/pkg/__init__.py": body,
            "scripts/pkg/d.py": body,
            "scripts/pkg/e.py": "from .d import x\nfrom . import f\n",
            "scripts/pkg/f.py": body,
            "scripts/g.sh": "python3 scripts/a.py\n",
        }
        for text, expected in (
            ("import a\n", {"scripts/a.py"}),
            ("def late():\n    from a import x\n", {"scripts/a.py"}),
            ("from pkg import d\n", {"scripts/pkg/__init__.py", "scripts/pkg/d.py"}),
            ("import_module('b-c')\n", {"scripts/b-c.py"}),
            ("load('n', 'scripts/a.py')\n", {"scripts/a.py"}),
            ("p = ROOT / 'scripts' / 'b-c.py'\n", {"scripts/b-c.py"}),
            ("load(path='scripts/a.py')\n", {"scripts/a.py"}),
            ("run(['bash', 'scripts/g.sh'])\n", {"scripts/g.sh"}),
            ("SELECTOR = 'scripts/a.py'\n", {"scripts/a.py"}),
            ("NAMES = {'scripts/a.py'}\n", set()),
            ("for name in ('scripts/a.py',):\n    pass\n", set()),
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    _loaded_files("scripts/t.py", {**sources, "scripts/t.py": text}),
                    expected,
                )
        self.assertEqual(
            _loaded_files("scripts/pkg/e.py", sources),
            {"scripts/pkg/__init__.py", "scripts/pkg/d.py", "scripts/pkg/f.py"},
        )
        for command in (
            "python3 scripts/a.py",
            "python3 ./scripts/a.py",
            '"$PY" "$PROJECT_DIR/scripts/a.py" --root .',
            '"$PY" "${SCRIPT_DIR}/a.py"',
            'GUARD="$DIR/../scripts/a.py"',
        ):
            with self.subTest(command=command):
                self.assertEqual(
                    _loaded_files("scripts/g.sh", {**sources, "scripts/g.sh": command}),
                    {"scripts/a.py"},
                )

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
            "k8s-manifests",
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

        for path, expected in (("scripts/validate-k8s-manifests.sh", "k8s-manifests"),):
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
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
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
