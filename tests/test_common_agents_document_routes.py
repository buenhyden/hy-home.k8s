"""Common agent authority keeps strict document routing and native metadata."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import document_contracts as contracts  # noqa: E402
from tests.form_headings import form_body  # noqa: E402

SKILL_SECTIONS = {
    "When to Use": ["Use it when a change needs review."],
    "When Not to Use": ["Not for a one-line fix."],
    "Steps": ["1. Run the check."],
    "Failure Handling": ["Stop on a failed check."],
    "Artifacts": ["The request."],
    "Handoff": ["A report."],
    "Checks": ["Run the suite."],
    "Limits": ["Record the result."],
}

SPEC = importlib.util.spec_from_file_location(
    "common_agents_markdown_profiles", ROOT / "scripts/validate-markdown-profiles.py"
)
assert SPEC is not None and SPEC.loader is not None
MARKDOWN = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MARKDOWN
SPEC.loader.exec_module(MARKDOWN)


class CommonAgentsDocumentRoutesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = contracts.load_registry(ROOT)

    def test_common_and_local_glossaries_keep_their_own_forms(self) -> None:
        # A02B: the workspace glossary moved to its folder's own glossary form.
        for path, profile_id, role in (
            (".agents/knowledge/glossary.md", "governance/vocabulary", "vocabulary"),
            (
                "docs/00.workspace/01.project/0001-glossary.md",
                "workspace/glossary",
                "workspace-glossary",
            ),
        ):
            with self.subTest(path=path):
                profile = contracts.classify_path(self.registry, PurePosixPath(path))
                self.assertEqual(profile.profile_id, profile_id)
                self.assertEqual(profile.document_role, role)

    def test_vocabulary_template_names_both_physical_consumers(self) -> None:
        registry = json.loads(
            (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
        )
        definition = next(
            profile["template_definition"]
            for profile in registry["profiles"]
            if profile["id"] == "common/template-governance-vocabulary"
        )
        self.assertIn(".agents/knowledge/glossary.md", definition["consumer_paths"])
        self.assertEqual(
            definition["vocabulary_refs"], [".agents/knowledge/glossary.md"]
        )

    def test_environment_collection_and_guide_have_existing_forms(self) -> None:
        for path, expected in (
            (
                "docs/00.workspace/05.environment/README.md",
                "common/readme-collection-index",
            ),
            (
                "docs/00.workspace/05.environment/0001-local-validation.md",
                "workspace/environment-spec",
            ),
            (
                "docs/00.workspace/04.quality/0001-example.md",
                "workspace/quality-standard",
            ),
            ("docs/05.operations/01.guides/0001-example.md", "operation/guide"),
        ):
            with self.subTest(path=path):
                profile = contracts.classify_path(self.registry, PurePosixPath(path))
                self.assertEqual(profile.profile_id, expected)

    def test_dedicated_nested_resources_have_owned_document_routes(self):
        for path, expected in (
            (
                ".agents/skills/routing/references/nested/detail.md",
                "common/native-skill-reference",
            ),
            (
                ".agents/skills/routing/assets/report.template.md",
                "common/native-skill-asset",
            ),
            (
                ".agents/skills/routing/examples/report.md",
                "common/native-skill-asset",
            ),
        ):
            with self.subTest(path=path):
                profile = contracts.classify_path(self.registry, PurePosixPath(path))
                self.assertEqual(profile.profile_id, expected)

    def test_unowned_and_retired_routes_are_not_catch_all_native_exceptions(
        self,
    ) -> None:
        for path in (
            "docs/00.agent-governance/policies/quality.md",
            "docs/00.agent-governance/skills/docs-stage-routing/SKILL.md",
            ".agents/memory/progress.md",
            ".agents/providers/codex.md",
            ".agents/governance/README.md",
            ".agents/governance/contracts/duplicate.md",
            ".agents/skills/README.md",
            ".agents/skills/routing.md",
            ".agents/skills/routing/nested/SKILL.md",
            ".agents/workflows/unregistered.md",
            ".claude/provider/extra.md",
            ".codex/provider-extra.md",
        ):
            with (
                self.subTest(path=path),
                self.assertRaisesRegex(
                    contracts.DocumentContractError, "REGISTRY_ROUTE_UNCOVERED"
                ),
            ):
                contracts.classify_path(self.registry, PurePosixPath(path))

    def test_tracked_hidden_markdown_is_in_full_document_inventory(self) -> None:
        path = PurePosixPath("docs/00.workspace/04.quality/0001-quality.md")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / path
            target.parent.mkdir(parents=True)
            target.write_text("# Current policy\n", encoding="utf-8")
            record = f"100644 {'1' * 40} 0\t{path}\0".encode()
            with mock.patch.object(contracts, "_run_git", return_value=record):
                inventory = contracts.enumerate_target_markdown(root)
            self.assertIn(path, inventory.current_paths)

    def test_root_changelog_is_classified_once_as_native_markdown(self) -> None:
        path = PurePosixPath("CHANGELOG.md")
        profile = contracts.classify_path(self.registry, path)
        self.assertEqual(profile.profile_id, "common/native-changelog")
        self.assertEqual(profile.frontmatter.mode, "forbidden")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / path).write_text("# Changelog\n", encoding="utf-8")
            record = f"100644 {'1' * 40} 0\t{path}\0".encode()
            with mock.patch.object(contracts, "_run_git", return_value=record):
                inventory = contracts.enumerate_target_markdown(root)
            self.assertEqual(inventory.current_paths.count(path), 1)

    def test_native_skill_metadata_preserves_explicit_typed_invocation_control(
        self,
    ) -> None:
        path = PurePosixPath(".agents/skills/docs-stage-routing/SKILL.md")
        profile = contracts.classify_path(self.registry, path)
        valid = (
            '---\nname: "docs-stage-routing"\n'
            'description: "Route authored documents."\n'
            'metadata:\n  title: "Docs Stage Routing"\n  version: "1.0.0"\n'
            '  type: "governance/skill"\n  status: "active"\n'
            '  owner: "platform"\n  updated: "2026-10-06"\n'
            "disable-model-invocation: true\n---\n\n# Routing\n\n"
            + "\n\n".join(form_body("skill", SKILL_SECTIONS))
            + "\n"
        )
        schema = MARKDOWN.load_frontmatter_schema(ROOT)
        self.assertEqual(
            MARKDOWN.validate_document_text(
                valid, path, profile, "strict", frontmatter_schema=schema
            ),
            [],
        )
        for replacement in ('"true"', "false", "1", "yes", "null"):
            with self.subTest(value=replacement):
                invalid = valid.replace(
                    "disable-model-invocation: true",
                    f"disable-model-invocation: {replacement}",
                )
                self.assertTrue(
                    MARKDOWN.validate_document_text(invalid, path, profile, "strict")
                )
        for invalid in (
            valid.replace("disable-model-invocation: true\n", ""),
            valid.replace("name:", "이름:", 1),
            valid.replace("---\n\n#", "tools: Bash\n---\n\n#"),
            valid.replace("---\n\n#", "disable-model-invocation: true\n---\n\n#"),
        ):
            with self.subTest(invalid=invalid):
                self.assertTrue(
                    MARKDOWN.validate_document_text(invalid, path, profile, "strict")
                )

    def test_common_agent_markdown_allows_korean_but_native_sidecars_do_not(
        self,
    ) -> None:
        paths = (
            ".agents/skills/routing/agents/openai.yaml",
            ".claude/provider.md",
            ".codex/provider.md",
        )
        texts = {
            PurePosixPath(
                path
            ): "English policy.\n\ud55c\uad6d\uc5b4 \uc2e4\ud589 \uacc4\uc57d\n"
            for path in paths
        }
        diagnostics = [
            item
            for item in MARKDOWN.document_language_diagnostics(
                contracts.load_registry(ROOT), [], texts
            )
            if item.rule_id == "LANG-ENGLISH-ONLY"
        ]
        self.assertEqual(
            sorted(item.path.as_posix() for item in diagnostics), sorted(paths)
        )

    def test_translated_common_governance_h2_is_rejected(self) -> None:
        path = PurePosixPath(".agents/governance/agent-execution.md")
        profile = contracts.classify_path(self.registry, path)
        source = (ROOT / path).read_text(encoding="utf-8")
        translated = source.replace("## Purpose", "## 목적", 1)
        diagnostics = MARKDOWN.validate_document_text(
            translated, path, profile, "strict"
        )
        self.assertIn("BODY-HEADING-REQUIRED", {item.rule_id for item in diagnostics})


if __name__ == "__main__":
    unittest.main()
