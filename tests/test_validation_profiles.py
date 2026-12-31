"""QA routes keep common agent authority inside the existing static gates."""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "profile_routes", ROOT / "scripts/validate-affected-surfaces.py"
)
ROUTES = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ROUTES
SPEC.loader.exec_module(ROUTES)


class ValidationProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = json.loads(
            (ROOT / "scripts/validation/registry.json").read_text()
        )

    def test_skill_checker_requires_registered_owner_and_regular_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            package = root / ".agents/skills/example"
            (package / "scripts").mkdir(parents=True)
            (package / "SKILL.md").write_text("scripts/check.py")
            checker = package / "scripts/check.py"
            checker.write_text("# checker")
            registry = root / ".agents/roles/registry.json"
            registry.parent.mkdir()
            registry.write_text(json.dumps({"skills": []}))
            path = ".agents/skills/example/scripts/check.py"
            with self.assertRaises(ROUTES.ContractError):
                ROUTES.validate_skill_checker(root, path)
            registry.write_text(
                json.dumps(
                    {
                        "skills": [
                            {"id": "example", "path": ".agents/skills/example/SKILL.md"}
                        ]
                    }
                )
            )
            ROUTES.validate_skill_checker(root, path)
            checker.unlink()
            checker.symlink_to(package / "SKILL.md")
            with self.assertRaises(ROUTES.ContractError):
                ROUTES.validate_skill_checker(root, path)

    def test_common_and_provider_authority_select_all_document_gates(self):
        cases = {
            "docs/00.workspace/04.quality/0001-quality.md": "governance-documents",
            ".agents/workflows/work-lifecycle.md": "governance-documents",
            ".agents/evaluations/harnesses/example-pair/baseline.md": "evaluation-evidence",
            ".agents/roles/registry.json": "agent-shared",
            ".agents/skills/k8s-validate/SKILL.md": "agent-shared",
            ".agents/skills/k8s-validate/agents/openai.yaml": "agent-shared",
            ".claude/provider.md": "agent-claude",
            ".codex/provider.md": "agent-codex",
        }
        expected = {
            "agent-governance",
            "document-contract-registry",
            "document-lifecycle",
            "knowledge-surface",
            "links-and-owners",
            "markdown-profiles",
            "repository-quality",
        }
        for path, owner in cases.items():
            with self.subTest(path=path):
                surface = ROUTES.classify_path(self.contract, path)
                self.assertEqual(surface["id"], owner)
                self.assertEqual(
                    set(surface["validators"]),
                    (
                        expected - {"knowledge-surface"}
                        if owner == "evaluation-evidence"
                        else expected
                    )
                    | (
                        {"external-service-contracts"}
                        if owner == "agent-shared"
                        else set()
                    ),
                    # A governance prose edit is checked by the document
                    # validators; the document contract regressions are not
                    # selected for it (K26-06).
                )
                self.assertEqual(surface["protectedLevel"], "protected")

        # The document contract regressions read the workspace AD and ADRs by
        # folder, and the shared reader regressions read the local validation
        # guide by name; those keep both.
        for path in (
            "docs/00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md",
            "docs/00.workspace/02.architecture/02.decisions/0003-common-document-contract-v9.md",
            "docs/00.workspace/05.environment/0001-local-validation-environment.md",
        ):
            with self.subTest(path=path):
                surface = ROUTES.classify_path(self.contract, path)
                self.assertEqual(surface["id"], "governance-named-reads")
                self.assertEqual(
                    set(surface["validators"]),
                    expected | {"document-contract-tests", "document-readers-tests"},
                )
                self.assertEqual(surface["protectedLevel"], "protected")

        for path in (
            ".agents/evaluations/results.md",
            ".agents/evaluations/harnesses/example-pair/task.md",
            ".agents/evaluations/harnesses/example-pair/score.md",
        ):
            with self.subTest(path=path):
                surface = ROUTES.classify_path(self.contract, path)
                self.assertEqual(surface["id"], "evaluation-authored-documents")
                self.assertEqual(
                    surface["validators"],
                    [
                        "document-contract-registry",
                        "document-lifecycle",
                        "links-and-owners",
                        "markdown-profiles",
                    ],
                )
                self.assertEqual(surface["protectedLevel"], "protected")

    def test_staged_adds_style_and_defers_regressions_to_affected(self):
        """Commit checks add style while implementation suites run in quick and PR."""

        quick = set(self.contract["profiles"]["quick"])
        staged = set(self.contract["profiles"]["staged"])
        regressions = {
            row["id"]
            for row in self.contract["validators"]
            if "scripts/run-contract-tests.py" in row["argv"]
            or any(arg.rpartition("/")[2].startswith("test_") for arg in row["argv"])
        }
        self.assertEqual(staged - quick, {"selected-style", "selected-nonstyle"})
        self.assertEqual(quick - staged, regressions)
        self.assertTrue(regressions <= set(self.contract["profiles"]["pull-request"]))
        self.assertTrue(
            all(
                row["lanes"] == ["affected"]
                for row in self.contract["validators"]
                if row["id"] in regressions
            )
        )

    def test_unknown_profile_fails_with_named_error(self):
        with self.assertRaises(ROUTES.ContractError) as unknown:
            ROUTES.profile_gate_ids(self.contract, "no-such-profile")
        self.assertEqual(unknown.exception.code, "SURFACE-PROFILE-ALIAS")

    def test_bounded_io_has_only_stdlib_imports(self):
        import ast
        import sys

        for path, expected_local in (
            (ROOT / "scripts/validation/repository/bounded_io.py", set()),
        ):
            source = path.read_text()
            imports = {
                alias.name.split(".")[0]
                for node in ast.walk(ast.parse(source))
                if isinstance(node, ast.Import)
                for alias in node.names
            } | {
                node.module.split(".")[0]
                for node in ast.walk(ast.parse(source))
                if isinstance(node, ast.ImportFrom) and node.module
            }
            self.assertEqual(imports - sys.stdlib_module_names, expected_local)

    def test_reuse_declaration_is_opt_in_and_invalid_forms_fail(self):
        reusable = [row for row in self.contract["validators"] if "reuse" in row]
        # Each opt-in gate is pure Python (and bounded Git reads) over the
        # repository bytes, Git and the date that the reuse identity binds;
        # external-binary tools outside it never opt in.
        self.assertEqual(
            [row["id"] for row in reusable],
            [
                "affected-surface-contract",
                "agent-governance",
                "workspace-memory-regressions",
                "session-capture-regressions",
                "session-analysis-regressions",
                "template-feedback-regressions",
                "work-forecast-regressions",
                "work-observe-regressions",
                "work-parallel-regressions",
                "review-delta-regressions",
                "git-hook-chain-regressions",
                "ci-python-contract",
                "document-contract-registry",
                "document-contract-tests",
                "document-forms-tests",
                "document-readers-tests",
                "document-tasks-tests",
                "document-lifecycle-tests",
                "tooling-ownership-tests",
                "ci-metadata-tests",
                "release-tests",
                "agent-governance-tests",
                "tooling-tests",
                "document-lifecycle",
                "work-residue-ledger",
                "github-actions-security",
                "gitops-change-set",
                "knowledge-surface",
                "links-and-owners",
                "markdown-profiles",
                "repository-quality",
                "vault-eso-contracts",
                "workspace-boundary",
                "external-service-contracts",
            ],
        )
        self.assertEqual(
            {row["id"]: row["reuse"]["mode"] for row in reusable},
            {
                "affected-surface-contract": "change-scoped",
                "agent-governance": "change-scoped",
                "workspace-memory-regressions": "same-lane",
                "session-capture-regressions": "same-lane",
                "session-analysis-regressions": "same-lane",
                "template-feedback-regressions": "same-lane",
                "work-forecast-regressions": "same-lane",
                "work-observe-regressions": "same-lane",
                "work-parallel-regressions": "same-lane",
                "review-delta-regressions": "same-lane",
                "git-hook-chain-regressions": "same-lane",
                "ci-python-contract": "change-scoped",
                "document-contract-registry": "change-scoped",
                "document-contract-tests": "same-lane",
                "document-forms-tests": "same-lane",
                "document-readers-tests": "same-lane",
                "document-tasks-tests": "same-lane",
                "document-lifecycle-tests": "same-lane",
                "tooling-ownership-tests": "same-lane",
                "ci-metadata-tests": "same-lane",
                "release-tests": "same-lane",
                "agent-governance-tests": "same-lane",
                "tooling-tests": "same-lane",
                "document-lifecycle": "change-scoped",
                "work-residue-ledger": "change-scoped",
                "github-actions-security": "change-scoped",
                "gitops-change-set": "change-scoped",
                "knowledge-surface": "change-scoped",
                "links-and-owners": "change-scoped",
                "markdown-profiles": "change-scoped",
                "repository-quality": "change-scoped",
                "vault-eso-contracts": "change-scoped",
                "workspace-boundary": "change-scoped",
                "external-service-contracts": "change-scoped",
            },
        )

        def synthetic_contract(reuse):
            contract = copy.deepcopy(self.contract)
            row = copy.deepcopy(
                next(
                    entry
                    for entry in contract["validators"]
                    if entry["id"] == "repository-quality"
                )
            )
            row["id"] = "synthetic-reuse"
            row["reuse"] = reuse
            contract["validators"].append(row)
            for gates in contract["profiles"].values():
                gates.append(row["id"])
            return contract, row

        valid, _ = synthetic_contract({"mode": "change-scoped"})
        ROUTES.validate_contract(ROOT, valid)
        for change in (
            {"mode": "unknown"},
            {"mode": "change-scoped", "extra": True},
            {"mode": "change-scoped", "hosted": {}},
        ):
            contract, _ = synthetic_contract(change)
            with self.assertRaises(ROUTES.ContractError):
                ROUTES.validate_contract(ROOT, contract)
        contract, row = synthetic_contract({"mode": "change-scoped"})
        row["optional"] = True
        with self.assertRaises(ROUTES.ContractError):
            ROUTES.validate_contract(ROOT, contract)

        contract, row = synthetic_contract({"mode": "same-lane"})
        row["lanes"] = ["affected"]
        contract["profiles"]["staged"].remove(row["id"])
        ROUTES.validate_contract(ROOT, contract)
        row["reuse"] = {"mode": "change-scoped"}
        with self.assertRaisesRegex(ROUTES.ContractError, "SURFACE-REUSE"):
            ROUTES.validate_contract(ROOT, contract)

    def test_document_gate_uses_identical_effective_argv_for_change_lanes(self):
        specification = importlib.util.spec_from_file_location(
            "validation_argv_tested", ROOT / "scripts/run-validation-lane.py"
        )
        assert specification is not None and specification.loader is not None
        runner = importlib.util.module_from_spec(specification)
        sys.modules[specification.name] = runner
        specification.loader.exec_module(runner)
        gate = next(
            row
            for row in self.contract["validators"]
            if row["id"] == "document-contract-registry"
        )
        paths = ["docs/99.templates/README.md"]
        affected = runner.validator_argv(
            ROOT, "affected", paths, gate, self.contract, ROUTES, "HEAD"
        )
        staged = runner.validator_argv(
            ROOT, "staged", paths, gate, self.contract, ROUTES, "HEAD"
        )
        self.assertEqual(affected, staged)
        self.assertEqual(affected[: len(gate["argv"])], gate["argv"])
        self.assertIn("docs/99.templates/README.md", affected)
        self.assertEqual(affected.count("--include-path"), 1)

    def test_central_registry_may_select_a_skill_owned_checker(self):
        self.assertEqual(
            ROUTES._validate_direct_script_argv(
                "synthetic", ["python3", ".agents/skills/k8s-validate/scripts/check.py"]
            ),
            ".agents/skills/k8s-validate/scripts/check.py",
        )
        for path in (
            ".agents/skills/k8s-validate/assets/check.py",
            ".agents/skills/k8s-validate/scripts/../check.py",
        ):
            with self.subTest(path=path), self.assertRaises(ROUTES.ContractError):
                ROUTES._validate_direct_script_argv("synthetic", ["python3", path])

    def test_shell_hooks_only_select_existing_shell_owners(self):
        config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
        hooks = {hook["id"]: hook for repo in config["repos"] for hook in repo["hooks"]}
        for identifier in ("shellcheck", "shfmt"):
            with self.subTest(hook=identifier):
                pattern = hooks[identifier]["files"]
                for path in (
                    "scripts/validate-gitops-structure.sh",
                    "infrastructure/bootstrap-local.sh",
                ):
                    self.assertIsNotNone(re.search(pattern, path))
                for path in (
                    ".agents/skills/test/example.sh",
                    "docs/example.sh",
                ):
                    self.assertIsNone(re.search(pattern, path))


class SkillAdapterPathTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="skill-route-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.skill = self.root / ".agents/skills/example/SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text("# Example\n")
        registry = self.root / ".agents/roles/registry.json"
        registry.parent.mkdir(parents=True)
        registry.write_text(
            json.dumps(
                {
                    "skills": [
                        {"id": "example", "path": ".agents/skills/example/SKILL.md"}
                    ]
                }
            )
        )
        self.link = self.root / ".claude/skills/example"
        self.link.parent.mkdir(parents=True)
        self.link.symlink_to("../../.agents/skills/example")

    def test_registered_individual_skill_adapter_is_a_supported_tracked_path(self):
        ROUTES.reject_symlink_traversal(
            self.root, ".claude/skills/example", require_present=True
        )

    def assert_registry_swap_rejected(self, *, parent):
        temporary = tempfile.TemporaryDirectory(prefix="registry-outside-")
        self.addCleanup(temporary.cleanup)
        outside = Path(temporary.name)
        registry = self.root / ".agents/roles/registry.json"
        sentinel = outside / registry.name
        sentinel.write_bytes(registry.read_bytes())
        checked = ROUTES.reject_symlink_traversal
        swapped = False

        def check(root, path, **kwargs):
            nonlocal swapped
            checked(root, path, **kwargs)
            if path == ".agents/roles/registry.json" and not swapped:
                swapped = True
                replaced = registry.parent if parent else registry
                replaced.rename(replaced.with_name(replaced.name + "-original"))
                replaced.symlink_to(outside if parent else sentinel)

        with mock.patch.object(ROUTES, "reject_symlink_traversal", side_effect=check):
            with self.assertRaises(ROUTES.ContractError):
                ROUTES.reject_symlink_traversal(self.root, ".claude/skills/example")
        self.assertTrue(swapped)

    def test_registry_leaf_swap_after_path_check_is_rejected(self):
        self.assert_registry_swap_rejected(parent=False)

    def test_registry_parent_swap_after_path_check_is_rejected(self):
        self.assert_registry_swap_rejected(parent=True)

    def test_registry_duplicate_keys_are_rejected(self):
        registry = self.root / ".agents/roles/registry.json"
        original = json.loads(registry.read_text())
        registry.write_text(
            '{"skills":[],"skills":' + json.dumps(original["skills"]) + "}"
        )
        with self.assertRaises(ROUTES.ContractError) as raised:
            ROUTES.reject_symlink_traversal(self.root, ".claude/skills/example")
        self.assertEqual(raised.exception.code, "SURFACE-JSON-DUPLICATE-KEY")

    def test_registry_read_has_a_finite_byte_budget(self):
        with mock.patch.object(ROUTES, "MAX_JSON_INPUT_BYTES", 8):
            with self.assertRaises(ROUTES.ContractError) as raised:
                ROUTES.reject_symlink_traversal(self.root, ".claude/skills/example")
        self.assertEqual(raised.exception.code, "SURFACE-JSON")

    def test_adapter_rejects_escape_alias_and_unregistered_package(self):
        for path, target in (
            ("example", "/tmp/outside"),
            ("alias", "../../.agents/skills/example"),
            ("unregistered", "../../.agents/skills/unregistered"),
        ):
            with self.subTest(path=path, target=target):
                link = self.link.parent / path
                if link.is_symlink():
                    link.unlink()
                link.symlink_to(target)
                with self.assertRaises(ROUTES.ContractError) as raised:
                    ROUTES.reject_symlink_traversal(
                        self.root, link.relative_to(self.root).as_posix()
                    )
                self.assertEqual(raised.exception.code, "SURFACE-PATH-SYMLINK")

    def test_whole_directory_adapter_is_rejected(self):
        self.link.unlink()
        self.link.parent.rmdir()
        self.link.parent.symlink_to("../.agents/skills")
        with self.assertRaises(ROUTES.ContractError) as raised:
            ROUTES.reject_symlink_traversal(self.root, ".claude/skills")
        self.assertEqual(raised.exception.code, "SURFACE-PATH-SYMLINK")

    def test_registered_target_must_exist_without_symlink_parents(self):
        self.skill.unlink()
        with self.assertRaises(ROUTES.ContractError):
            ROUTES.reject_symlink_traversal(self.root, ".claude/skills/example")
        self.skill.parent.rmdir()
        self.skill.parent.symlink_to("../../outside")
        with self.assertRaises(ROUTES.ContractError):
            ROUTES.reject_symlink_traversal(self.root, ".claude/skills/example")


if __name__ == "__main__":
    unittest.main()
