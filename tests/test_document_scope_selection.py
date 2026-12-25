"""Changed document readers select their own contract gates."""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "document_scope_routes", ROOT / "scripts/validate-affected-surfaces.py"
)
assert SPEC is not None and SPEC.loader is not None
ROUTES = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ROUTES
SPEC.loader.exec_module(ROUTES)
import document_contracts as DOCUMENTS  # noqa: E402
from validation import document_content as CONTENT  # noqa: E402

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
    "links-and-owners",
    "markdown-profiles",
    "repository-quality",
}


class DocumentScopeSelectionTests(unittest.TestCase):
    def test_invocation_shares_bounded_text_and_rechecks_changed_identity(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = PurePosixPath("sample.md")
            target = root / path
            target.write_text("first", encoding="utf-8")
            original = DOCUMENTS.read_bounded_utf8
            with mock.patch.object(
                DOCUMENTS, "read_bounded_utf8", wraps=original
            ) as reader:
                with DOCUMENTS.document_invocation():
                    self.assertEqual(
                        DOCUMENTS.read_repository_text(root, path), "first"
                    )
                    self.assertEqual(
                        DOCUMENTS.read_repository_text(root, path), "first"
                    )
                    self.assertEqual(reader.call_count, 1)
                    target.write_text("second value", encoding="utf-8")
                    self.assertEqual(
                        DOCUMENTS.read_repository_text(root, path), "second value"
                    )
                    self.assertEqual(reader.call_count, 2)
                self.assertEqual(
                    DOCUMENTS.read_repository_text(root, path), "second value"
                )
                self.assertEqual(reader.call_count, 3)

    def test_invocation_rejects_symlink_replacing_cached_text(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = PurePosixPath("sample.md")
            target = root / path
            other = root / "other.md"
            target.write_text("safe", encoding="utf-8")
            other.write_text("replacement", encoding="utf-8")
            with DOCUMENTS.document_invocation():
                self.assertEqual(DOCUMENTS.read_repository_text(root, path), "safe")
                target.unlink()
                target.symlink_to(other)
                with self.assertRaises(ValueError):
                    DOCUMENTS.read_repository_text(root, path)

    def test_invocation_parses_one_git_index_for_two_document_readers(self) -> None:
        original = DOCUMENTS._run_git
        calls: list[tuple[str, ...]] = []

        def counted(root: Path, args: tuple[str, ...]) -> bytes:
            calls.append(args)
            return original(root, args)

        with mock.patch.object(DOCUMENTS, "_run_git", side_effect=counted):
            with DOCUMENTS.document_invocation():
                first = DOCUMENTS.enumerate_target_markdown(ROOT)
                second = DOCUMENTS.enumerate_target_markdown(ROOT)
        self.assertEqual(first, second)
        self.assertEqual(calls.count(("ls-files", "--stage", "-z")), 1)

    def test_invocation_shares_registry_parse_without_exposing_mutation(self) -> None:
        original = DOCUMENTS._load_published_contract
        with mock.patch.object(
            DOCUMENTS, "_load_published_contract", wraps=original
        ) as loader:
            with DOCUMENTS.document_invocation():
                first = DOCUMENTS.load_internal_payload(ROOT)
                saved_version = first["schema_version"]
                first["schema_version"] = "changed-by-caller"
                second = DOCUMENTS.load_internal_payload(ROOT)
                self.assertEqual(second["schema_version"], saved_version)
                self.assertEqual(loader.call_count, 1)

    def test_only_an_unchanged_clean_payload_skips_the_schema_evaluation(self) -> None:
        schema = {"properties": {"a": {"type": "array"}, "b": {"type": "boolean"}}}
        with (
            mock.patch.object(DOCUMENTS, "_CLEAN_SCHEMA_PAIRS", set()),
            mock.patch.object(
                DOCUMENTS, "schema_errors", wraps=DOCUMENTS.schema_errors
            ) as evaluate,
        ):
            check = DOCUMENTS._contract_schema_errors
            payload = {"a": ["x"], "b": True}
            self.assertEqual(check(schema, payload), [])
            self.assertEqual(check(schema, json.loads(json.dumps(payload))), [])
            self.assertEqual(evaluate.call_count, 1)
            # Values that compare equal or encode alike are still told apart.
            self.assertTrue(check(schema, {"a": ("x",), "b": True}))
            self.assertTrue(check(schema, {"a": ["x"], "b": 1}))
            # A caller that mutates an accepted payload in place is checked again,
            # and a refused payload is refused every time.
            payload["b"] = "yes"
            for _ in range(2):
                self.assertTrue(check(schema, payload))
            self.assertTrue(check({"required": ["c"]}, {"a": ["x"], "b": True}))
            self.assertEqual(evaluate.call_count, 6)
            # An integer beyond the digit limit has no repr and is still evaluated.
            self.assertEqual(check({}, {"a": 10**5000}), [])
            deep: list = []
            for _ in range(100_000):
                deep = [deep]
            with self.assertRaises(DOCUMENTS.SchemaEvaluationError):
                check(
                    {
                        "$ref": "#/$defs/x",
                        "$defs": {"x": {"items": {"$ref": "#/$defs/x"}}},
                    },
                    deep,
                )

    def test_combined_document_leaf_runs_both_and_preserves_failure_class(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "document_scope_combined_links",
            ROOT / "scripts/validate-links-and-owners.py",
        )
        assert spec is not None and spec.loader is not None
        links = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = links
        spec.loader.exec_module(links)
        with (
            mock.patch.object(links, "_main_single", return_value=1) as first,
            mock.patch.object(links, "_profiles_main", return_value=2) as second,
        ):
            self.assertEqual(links.main(["--with-profiles"]), 2)
        first.assert_called_once_with([])
        second.assert_called_once_with([])

    def test_invocation_shares_heading_parse_across_reader_modules(self) -> None:
        readers = []
        for name in ("document_scope_heading_a", "document_scope_heading_b"):
            spec = importlib.util.spec_from_file_location(
                name, ROOT / "scripts/validate-links-and-owners.py"
            )
            assert spec is not None and spec.loader is not None
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
            readers.append(module)
        text = "# Shared heading parse probe\n\nUnique body.\n"
        with (
            mock.patch.object(
                readers[0],
                "_parse_root_form_structure",
                wraps=readers[0]._parse_root_form_structure,
            ) as first,
            mock.patch.object(
                readers[1],
                "_parse_root_form_structure",
                wraps=readers[1]._parse_root_form_structure,
            ) as second,
            DOCUMENTS.document_invocation(),
        ):
            self.assertEqual(
                readers[0].root_form_structure(text),
                readers[1].root_form_structure(text),
            )
        self.assertEqual(first.call_count, 1)
        self.assertEqual(second.call_count, 0)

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
            "document-contract-tests",
            "document-forms-tests",
            "document-tasks-tests",
            "tooling-ownership-tests",
        }
        self.assertEqual(set(affected["validators"]), readers)
        self.assertEqual(affected["protectedLevel"], "protected")

        staged = ROUTES.select_paths(CONTRACT, DOCUMENT_READERS, "staged")
        self.assertEqual(
            set(staged["validators"]),
            DOCUMENT_GATES | {"selected-nonstyle", "selected-style"},
        )

    def test_acceptance_record_only_change_selects_document_checks_only(self) -> None:
        # An operator acceptance recorded in a Task changes no product
        # behaviour; it must not open product, tooling or review gates.
        task = "docs/03.specs/0999-example/01.tasks/tsk-0001-example.md"
        product = {"k8s-manifests", "gitops-change-set", "platform-assurance"}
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
                        "document-tasks-tests",
                        "document-lifecycle-tests",
                        "tooling-ownership-tests",
                    },
                )
                self.assertNotIn("k8s-manifests", selected["validators"])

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
                self.assertIn("k8s-manifests", surface["validators"])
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
            {"gitops-structure", "k8s-manifests", "secret-handling"}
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
                self.assertIn("k8s-manifests", surface["validators"])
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
                self.assertNotIn("k8s-manifests", selected["validators"])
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


class DocumentContentClosureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = DOCUMENTS.load_registry(ROOT)
        cls.current = DOCUMENTS.enumerate_target_markdown(ROOT).current_paths

    def test_changed_producer_includes_exact_current_matrix_owner(self) -> None:
        cases = (
            ("examples/new-service/kustomization.yaml", "examples/README.md"),
            (".github/workflows/new.yml", ".github/repository-surface.md"),
            (
                "gitops/platform/new-service/kustomization.yaml",
                "gitops/platform/README.md",
            ),
            (
                "gitops/workloads/new-service/kustomization.yaml",
                "gitops/workloads/README.md",
            ),
            ("infrastructure/new-area/config.yaml", "infrastructure/README.md"),
            ("infrastructure/verify/new-check.sh", "infrastructure/verify/README.md"),
            ("gitops/clusters/local/kustomization.yaml", "gitops/README.md"),
            ("gitops/apps/root/kustomization.yaml", "gitops/README.md"),
            (
                "docs/05.operations/02.policies/0002-service-mesh-cert-manager-policy.md",
                "docs/05.operations/02.policies/README.md",
            ),
            (
                "docs/05.operations/03.runbooks/0008-github-app-gitops-onboarding-runbook.md",
                "docs/05.operations/03.runbooks/README.md",
            ),
            (
                "docs/05.operations/04.incidents/2026/inc-2026-new/incident.md",
                "docs/05.operations/04.incidents/README.md",
            ),
        )
        for producer, owner in cases:
            with self.subTest(producer=producer):
                scope = DOCUMENTS.scoped_document_content_paths(
                    self.registry, (producer,), self.current
                )
                self.assertIn(
                    Path(owner).as_posix(), {path.as_posix() for path in scope}
                )

    def test_contract_template_or_reader_change_expands_to_full_document_body(
        self,
    ) -> None:
        for path in (
            "docs/99.templates/registry.json",
            "docs/99.templates/01.contracts/frontmatter.schema.json",
            "docs/99.templates/02.templates/03.specs/task.template.md",
            "scripts/document_language.py",
            "scripts/validation/document_content.py",
        ):
            with self.subTest(path=path):
                self.assertIsNone(
                    DOCUMENTS.scoped_document_content_paths(
                        self.registry, (path,), self.current
                    )
                )

    def test_ordinary_document_limits_body_to_current_changed_path(self) -> None:
        # A current requirement document found by route, not number.
        selected = (
            sorted((ROOT / "docs/01.requirements").glob("[0-9][0-9][0-9][0-9]-*.md"))[0]
            .relative_to(ROOT)
            .as_posix()
        )
        scope = DOCUMENTS.scoped_document_content_paths(
            self.registry, (selected,), self.current
        )
        self.assertEqual({path.as_posix() for path in scope}, {selected})

    def test_new_workload_directory_makes_selected_parent_matrix_fail(self) -> None:
        owner = PurePosixPath("gitops/workloads/README.md")
        reader_spec = importlib.util.spec_from_file_location(
            "p05_matrix_markdown_reader", ROOT / "scripts/validate-markdown-profiles.py"
        )
        assert reader_spec is not None and reader_spec.loader is not None
        reader = importlib.util.module_from_spec(reader_spec)
        sys.modules[reader_spec.name] = reader
        reader_spec.loader.exec_module(reader)
        current_text = (ROOT / owner).read_text(encoding="utf-8")
        source = ROOT / "gitops/workloads"
        with tempfile.TemporaryDirectory() as temporary:
            temporary_root = Path(temporary)
            target = temporary_root / "gitops/workloads"
            target.mkdir(parents=True)
            for child in source.iterdir():
                if child.is_dir():
                    (target / child.name).mkdir()
            matrix = CONTENT.MATRIXES[owner.as_posix()][0]
            baseline = CONTENT._matrix_findings(
                temporary_root, matrix, current_text, reader._document_content_table
            )
            self.assertNotIn("DOC-MATRIX-PARITY", {item[0] for item in baseline})
            (target / "new-workload").mkdir()
            stale = CONTENT._matrix_findings(
                temporary_root, matrix, current_text, reader._document_content_table
            )
            self.assertIn("DOC-MATRIX-PARITY", {item[0] for item in stale})
            scope = DOCUMENTS.scoped_document_content_paths(
                self.registry,
                ("gitops/workloads/new-workload/kustomization.yaml",),
                self.current,
            )
            self.assertIn(owner, scope)

    def test_deleted_last_cluster_child_exposes_missing_service_directory(self) -> None:
        owner = PurePosixPath("gitops/README.md")
        reader_spec = importlib.util.spec_from_file_location(
            "p05_service_matrix_reader", ROOT / "scripts/validate-markdown-profiles.py"
        )
        assert reader_spec is not None and reader_spec.loader is not None
        reader = importlib.util.module_from_spec(reader_spec)
        sys.modules[reader_spec.name] = reader
        reader_spec.loader.exec_module(reader)
        text = (ROOT / owner).read_text(encoding="utf-8")
        matrix = CONTENT.GITOPS_MATRIXES[0]
        with tempfile.TemporaryDirectory() as temporary:
            temporary_root = Path(temporary)
            local = temporary_root / "gitops/clusters/local"
            local.mkdir(parents=True)
            (temporary_root / "gitops/apps/root").mkdir(parents=True)
            baseline = CONTENT._matrix_findings(
                temporary_root, matrix, text, reader._document_content_table
            )
            self.assertNotIn("DOC-MATRIX-TARGET", {item[0] for item in baseline})
            shutil.rmtree(local)
            missing = CONTENT._matrix_findings(
                temporary_root, matrix, text, reader._document_content_table
            )
            self.assertIn("DOC-MATRIX-TARGET", {item[0] for item in missing})
        scope = DOCUMENTS.scoped_document_content_paths(
            self.registry,
            ("gitops/clusters/local/kustomization.yaml",),
            self.current,
        )
        self.assertIn(owner, scope)

    def test_deleted_listed_runbook_fails_unchanged_collection_index(self) -> None:
        # Q07 moved the last Stage 05 guide (GDE-0001) to docs/00.workspace, so
        # the listed-member deletion case reads the runbook collection index.
        owner = PurePosixPath("docs/05.operations/03.runbooks/README.md")
        reader_spec = importlib.util.spec_from_file_location(
            "p05_runbook_index_reader", ROOT / "scripts/validate-markdown-profiles.py"
        )
        assert reader_spec is not None and reader_spec.loader is not None
        reader = importlib.util.module_from_spec(reader_spec)
        sys.modules[reader_spec.name] = reader
        reader_spec.loader.exec_module(reader)
        text = (ROOT / owner).read_text(encoding="utf-8")
        changed = "docs/05.operations/03.runbooks/0008-github-app-gitops-onboarding-runbook.md"
        with tempfile.TemporaryDirectory() as temporary:
            temporary_root = Path(temporary)
            folder = temporary_root / owner.parent
            folder.mkdir(parents=True)
            for path in (ROOT / owner.parent).glob("*.md"):
                (folder / path.name).write_text("", encoding="utf-8")
            navigation = self.registry.readme_navigation

            def findings():
                return CONTENT._index_findings(
                    temporary_root,
                    owner,
                    text,
                    reader._document_content_table,
                    navigation.index_columns,
                )

            self.assertNotIn("DOC-INDEX-PARITY", {item[0] for item in findings()})
            (temporary_root / changed).unlink()
            self.assertIn("DOC-INDEX-PARITY", {item[0] for item in findings()})
        scope = DOCUMENTS.scoped_document_content_paths(
            self.registry, (changed,), self.current
        )
        self.assertIn(owner, scope)

    def test_new_incident_fails_unchanged_absence_router(self) -> None:
        owner = PurePosixPath("docs/05.operations/04.incidents/README.md")
        # The live README lists inc-2026-0001 since PR #386; restore the
        # unchanged absence claim that a new record must contradict.
        text = (
            (ROOT / owner)
            .read_text(encoding="utf-8")
            .replace("| `inc-2026-0001` |", "| No tracked incident records. |")
        )
        self.assertIn("No tracked incident records.", text)
        with tempfile.TemporaryDirectory() as temporary:
            temporary_root = Path(temporary)
            folder = temporary_root / owner.parent
            folder.mkdir(parents=True)
            (folder / "README.md").write_text(text, encoding="utf-8")
            record = folder / "2026/inc-2026-new/incident.md"
            record.parent.mkdir(parents=True)
            record.write_text("incident evidence", encoding="utf-8")
            findings = CONTENT.validate_document_content(
                temporary_root,
                owner,
                text,
                lambda _text, _title: None,
                index_columns=(),
            )
            self.assertIn("DOC-INCIDENT-STATE", {item[0] for item in findings})
        scope = DOCUMENTS.scoped_document_content_paths(
            self.registry,
            ("docs/05.operations/04.incidents/2026/inc-2026-new/incident.md",),
            self.current,
        )
        self.assertIn(owner, scope)


if __name__ == "__main__":
    unittest.main()
