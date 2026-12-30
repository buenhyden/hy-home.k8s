"""Changed document readers select their own contract gates.

These cases pin exact gate sets of the validation registry, so they belong to the
suite that runs when the registry changes.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "document_scope_routes", ROOT / "scripts/validate-affected-surfaces.py"
)
assert SPEC is not None and SPEC.loader is not None
ROUTES = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ROUTES
SPEC.loader.exec_module(ROUTES)

CONTRACT = json.loads((ROOT / "scripts/validation/registry.json").read_text())

DOCUMENT_READERS = (
    "scripts/validate-markdown-profiles.py",
    "scripts/validate-links-and-owners.py",
    "scripts/validate-document-contract-registry.py",
    "tests/test_operations_lineage_contract.py",
    "tests/test_shared_contract_binding.py",
    "tests/test_document_scope_selection.py",
    "tests/test_task_acceptance_boundaries.py",
)
HISTORY_READERS = (
    "scripts/document_authority.py",
    "scripts/document_contracts.py",
    "scripts/document_lifecycle.py",
    "scripts/validate-document-lifecycle.py",
    "tests/test_task_acceptance_contract.py",
    "tests/test_task_execution_contract.py",
)
DOCUMENT_GATES = {
    "affected-surface-contract",
    "document-contract-registry",
    "document-lifecycle",
    "knowledge-surface",
    "links-and-owners",
    "markdown-profiles",
    "repository-quality",
    "work-residue-ledger",
}


class DocumentRouteTests(unittest.TestCase):
    def test_document_reader_paths_have_one_explicit_owner(self) -> None:
        ROUTES.validate_contract(ROOT, CONTRACT)
        for path in DOCUMENT_READERS:
            with self.subTest(path=path):
                self.assertEqual(
                    ROUTES.classify_path(CONTRACT, path)["id"],
                    "document-reader-implementation",
                )

    def test_document_only_paths_skip_unrelated_product_gates(self) -> None:
        affected = ROUTES.select_paths(CONTRACT, DOCUMENT_READERS, "affected")
        # Reader code and its tests also select the whole-tree ownership checks.
        readers = DOCUMENT_GATES | {
            "agent-governance",
            "document-contract-tests",
            "document-forms-tests",
            "document-readers-tests",
            "document-lifecycle-tests",
            "document-tasks-tests",
            "python-types",
            "release-tests",
            "tooling-ownership-tests",
            "tooling-tests",
        }
        self.assertEqual(set(affected["validators"]), readers)
        self.assertEqual(affected["protectedLevel"], "protected")

        staged = ROUTES.select_paths(CONTRACT, DOCUMENT_READERS, "staged")
        self.assertEqual(
            set(staged["validators"]),
            DOCUMENT_GATES
            | {
                "agent-governance",
                "python-types",
                "selected-nonstyle",
                "selected-style",
            },
        )

    def test_acceptance_record_only_change_selects_document_checks_only(self) -> None:
        # An operator acceptance recorded in a Task changes no product
        # behaviour; it must not open product, tooling or review gates.
        task = "docs/03.specs/0999-example/01.tasks/tsk-0001-example.md"
        product = {"policy-gates", "gitops-change-set", "platform-assurance"}
        for lane in ("affected", "staged"):
            with self.subTest(lane=lane):
                selected = ROUTES.select_paths(CONTRACT, (task,), lane)
                self.assertFalse(product & set(selected["validators"]))
                self.assertFalse(
                    {name for name in selected["validators"] if name.endswith("-tests")}
                )
                self.assertEqual(selected["protectedLevel"], "review")
        # The same change with a product file selects the product gates again.
        mixed = ROUTES.select_paths(
            CONTRACT, (task, "gitops/apps/root/kustomization.yaml"), "affected"
        )
        self.assertTrue(product <= set(mixed["validators"]))

    def test_shared_history_readers_keep_document_guards(self) -> None:
        for path in HISTORY_READERS:
            with self.subTest(path=path):
                self.assertEqual(
                    ROUTES.classify_path(CONTRACT, path)["id"],
                    "shared-document-history-readers",
                )
                selected = ROUTES.select_paths(CONTRACT, (path,), "affected")
                self.assertEqual(
                    set(selected["validators"]),
                    DOCUMENT_GATES
                    | {
                        "document-contract-tests",
                        "document-forms-tests",
                        "document-readers-tests",
                        "document-tasks-tests",
                        "document-lifecycle-tests",
                        "python-types",
                        "release-tests",
                        "tooling-ownership-tests",
                        "tooling-tests",
                    },
                )
                self.assertNotIn("policy-gates", selected["validators"])

    def test_registry_definition_has_its_own_selector_gate(self) -> None:
        surface = ROUTES.classify_path(CONTRACT, "scripts/validation/registry.json")
        self.assertEqual(surface["id"], "validation-surface-contract")
        selected = ROUTES.select_paths(
            CONTRACT, ("scripts/validation/registry.json",), "affected"
        )
        self.assertEqual(
            set(selected["validators"]),
            {
                "affected-surface-contract",
                "repository-quality",
                "tooling-ownership-tests",
                "validation-routing-tests",
            },
        )
        # The slow QA runner suite is not paid for registry edits.
        self.assertNotIn("qa-runner-tests", selected["validators"])

    def test_qa_entrypoint_and_its_regression_have_the_runner_owner(self) -> None:
        for path in ("scripts/qa.py", "tests/test_qa_runner.py"):
            with self.subTest(path=path):
                surface = ROUTES.classify_path(CONTRACT, path)
                self.assertEqual(surface["id"], "qa-runner")
                selected = ROUTES.select_paths(CONTRACT, (path,), "affected")
                self.assertTrue(
                    {
                        "affected-surface-contract",
                        "qa-runner-tests",
                        "validation-routing-tests",
                    }
                    <= set(selected["validators"])
                )

    def test_shared_validation_consumers_keep_broad_gate_closure(self) -> None:
        for path, owner in (
            ("scripts/run-validation-lane.py", "lane-runner"),
            ("scripts/validate-affected-surfaces.py", "validation-routing-scripts"),
            ("scripts/select-affected-surfaces.py", "validation-routing-scripts"),
        ):
            with self.subTest(path=path):
                surface = ROUTES.classify_path(CONTRACT, path)
                self.assertEqual(surface["id"], owner)
                self.assertIn("policy-gates", surface["validators"])
                self.assertIn("validation-routing-tests", surface["validators"])

    def test_reader_helpers_have_the_document_gate_owner(self) -> None:
        for path in (
            "scripts/document_language.py",
            "scripts/validation/document_content.py",
        ):
            with self.subTest(path=path):
                surface = ROUTES.classify_path(CONTRACT, path)
                self.assertEqual(surface["id"], "document-reader-implementation")
                self.assertIn("markdown-profiles", surface["validators"])

    def test_english_only_provider_sources_select_language_reader(self) -> None:
        for path in (
            ".agents/roles/registry.json",
            ".claude/agents/quality-engineer.md",
            ".codex/agents/quality-engineer.toml",
        ):
            with self.subTest(path=path):
                selected = ROUTES.select_paths(CONTRACT, (path,), "affected")
                self.assertIn("markdown-profiles", selected["validators"])

    def test_non_markdown_matrix_producers_select_document_content_gate(self) -> None:
        examples = (
            "examples/new-service/kustomization.yaml",
            ".github/workflows/new.yml",
            "gitops/platform/new-service/kustomization.yaml",
            "gitops/workloads/new-service/kustomization.yaml",
            "infrastructure/new-area/config.yaml",
            "infrastructure/verify/new-check.sh",
            "gitops/platform/eso/vault-secret-store.yaml",
            "infrastructure/vault/policies/eso-read.hcl",
            "gitops/clusters/local/kustomization.yaml",
            "gitops/apps/root/kustomization.yaml",
        )
        for path in examples:
            with self.subTest(path=path):
                selected = ROUTES.select_paths(CONTRACT, (path,), "affected")
                self.assertIn("markdown-profiles", selected["validators"])

    def test_workspace_stage_paths_route_to_one_surface_each(self) -> None:
        # Q07: the workspace gateway is only a folder guide, while its policies
        # are governance documents that select the knowledge gate.
        gateway = ROUTES.select_paths(
            CONTRACT, ("docs/00.workspace/AGENTS.md",), "affected"
        )
        self.assertEqual(
            gateway["validators"],
            [
                "document-contract-registry",
                "links-and-owners",
                "markdown-profiles",
                "repository-quality",
            ],
        )
        policy = ROUTES.select_paths(
            CONTRACT, ("docs/00.workspace/04.quality/0001-quality.md",), "affected"
        )
        self.assertIn("knowledge-surface", policy["validators"])
        self.assertEqual(policy["unmatchedPaths"], [])

    def test_operation_record_paths_select_the_content_reader(self) -> None:
        for path in (
            "docs/00.workspace/04.quality/0004-ci-cd-qa-reference-guide.md",
            "docs/05.operations/02.policies/0002-service-mesh-cert-manager-policy.md",
            "docs/00.workspace/03.process/0005-main-release-preparation-runbook.md",
            "docs/05.operations/04.incidents/2026/inc-2026-new/incident.md",
        ):
            with self.subTest(path=path):
                selected = ROUTES.select_paths(CONTRACT, (path,), "affected")
                self.assertIn("markdown-profiles", selected["validators"])

    def test_mixed_infrastructure_change_adds_its_product_gates(self) -> None:
        selected = ROUTES.select_paths(
            CONTRACT,
            ("scripts/validate-markdown-profiles.py", "gitops/platform/sample.yaml"),
            "affected",
        )
        self.assertTrue(DOCUMENT_GATES <= set(selected["validators"]))
        self.assertTrue(
            {"gitops-structure", "policy-gates", "secret-handling"}
            <= set(selected["validators"])
        )

    def test_other_scripts_and_tests_keep_broad_registered_routes(self) -> None:
        for path in (
            "scripts/validate-gitops-structure.py",
            "scripts/document_contracts.py.backup",
            "scripts/document_lifecycle.py.backup",
        ):
            with self.subTest(path=path):
                surface = ROUTES.classify_path(CONTRACT, path)
                self.assertEqual(surface["id"], "scripts")
                self.assertIn("policy-gates", surface["validators"])
        for path in (
            "tests/test_operations_section_contract.py.backup",
            "tests/test_task_acceptance_contract.py.backup",
        ):
            with self.subTest(path=path):
                surface = ROUTES.classify_path(CONTRACT, path)
                self.assertEqual(surface["id"], "tests")
                self.assertIn("repository-quality", surface["validators"])
        # A new test module must be routed to its purpose gate, not left on
        # the catch-all where no gate runs it.
        with self.assertRaisesRegex(ROUTES.ContractError, "SURFACE-PATH-UNMATCHED"):
            ROUTES.classify_path(CONTRACT, "tests/test_k8s_contract.py")

    def test_memory_and_hook_changes_select_their_own_regressions(self) -> None:
        cases = (
            (
                "scripts/workspace_memory.py",
                "workspace-memory-implementation",
                "workspace-memory-regressions",
            ),
            (
                "tests/test_workspace_memory.py",
                "workspace-memory-tests",
                "workspace-memory-regressions",
            ),
            (
                "scripts/githooks/chained-hook.sh",
                "git-hook-implementation",
                "git-hook-chain-regressions",
            ),
            (
                "tests/test_chained_git_hooks.py",
                "git-hook-tests",
                "git-hook-chain-regressions",
            ),
        )
        for path, surface_id, gate in cases:
            with self.subTest(path=path):
                surface = ROUTES.classify_path(CONTRACT, path)
                self.assertEqual(surface["id"], surface_id)
                selected = ROUTES.select_paths(CONTRACT, (path,), "affected")
                self.assertIn(gate, selected["validators"])
                self.assertNotIn("policy-gates", selected["validators"])
                if path.startswith("scripts/"):
                    self.assertIn("secret-handling", selected["validators"])

    def test_old_name_and_shared_config_inputs_keep_direct_gates(self) -> None:
        cases = (
            (("scripts/workspace_memory.py",), "workspace-memory-regressions"),
            (
                ("scripts/workspace_memory.py", "scripts/workspace_memory_v2.py"),
                "workspace-memory-regressions",
            ),
            (
                ("scripts/githooks/chained-hook.sh", ".pre-commit-config.yaml"),
                "git-hook-chain-regressions",
            ),
        )
        for paths, gate in cases:
            with self.subTest(paths=paths):
                selected = ROUTES.select_paths(CONTRACT, paths, "affected")
                self.assertIn(gate, selected["validators"])


if __name__ == "__main__":
    unittest.main()
