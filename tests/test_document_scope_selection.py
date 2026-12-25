"""Shared document reads of one invocation, and the documents a change selects."""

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
sys.path.insert(0, str(ROOT / "scripts"))
import document_contracts as DOCUMENTS  # noqa: E402
from validation import document_content as CONTENT  # noqa: E402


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
