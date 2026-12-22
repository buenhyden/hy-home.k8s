"""The A02B workspace and product forms refuse the cases their definitions name.

Each TemplateDefinition of these forms cites this module as its regression: the
template and an authored document pass, a missing required H4 section fails, and
an identity that does not match the folder and the file number fails.
"""

from __future__ import annotations

import re
import unittest
from pathlib import PurePosixPath

from tests.common_form_tree_support import A02B_FORMS, MARKDOWN, ROOT, load_raw


class A02BFormTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        registry = MARKDOWN.load_registry(ROOT)
        cls.profiles = {item.profile_id: item for item in registry.profiles}
        raw = load_raw()
        cls.forms = {form["form_id"]: form for form in raw["common_forms"]["forms"]}
        cls.sources = {item["id"]: item["template_source"] for item in raw["profiles"]}
        # One current document per profile; a profile without one has its template.
        cls.documents: dict[str, PurePosixPath] = {}
        for folder in ("docs/00.workspace", "docs/02.architecture"):
            for path in sorted((ROOT / folder).rglob("[0-9][0-9][0-9][0-9]-*.md")):
                relative = PurePosixPath(path.relative_to(ROOT).as_posix())
                profile = MARKDOWN.classify_path(registry, relative)
                cls.documents.setdefault(profile.profile_id, relative)

    def rules(self, text: str, path: PurePosixPath, profile_id: str) -> set[str]:
        return {
            item.rule_id
            for item in MARKDOWN.validate_document_text(
                text, path, self.profiles[profile_id], "strict"
            )
        }

    def cases(self):
        for form_id, (profile_id, template_id) in A02B_FORMS:
            yield form_id, template_id, PurePosixPath(self.sources[template_id])
            if profile_id in self.documents:
                yield form_id, profile_id, self.documents[profile_id]

    def test_complete_text_passes_and_a_missing_required_section_fails(self) -> None:
        for form_id, profile_id, path in self.cases():
            text = (ROOT / path).read_text(encoding="utf-8")
            with self.subTest(profile=profile_id, case="complete"):
                self.assertEqual(self.rules(text, path, profile_id), set())
            required = [
                item["title"]
                for item in self.forms[form_id]["sections"]
                if item["requiredness"] == "required"
            ]
            self.assertTrue(required, form_id)
            for title in required:
                with self.subTest(profile=profile_id, missing=title):
                    broken, count = re.subn(
                        rf"(?m)^#### {re.escape(title)}$", "Removed heading.", text
                    )
                    self.assertEqual(count, 1)
                    self.assertIn(
                        "BODY-HEADING-REQUIRED", self.rules(broken, path, profile_id)
                    )

    def test_an_identity_of_another_family_or_number_fails(self) -> None:
        for _, (profile_id, _) in A02B_FORMS:
            profile = self.profiles[profile_id]
            path = PurePosixPath("docs/x/0072-example.md")
            good = MARKDOWN.expected_artifact_id(path, profile)
            for artifact_id, refused in (
                (good, False),
                (good[:-4] + "0073", True),
                ("REQ-0072", True),
            ):
                with self.subTest(profile=profile_id, artifact_id=artifact_id):
                    found = MARKDOWN.artifact_identity_diagnostics(
                        path, profile, {"artifact_id": artifact_id}
                    )
                    self.assertEqual(
                        [item.rule_id for item in found],
                        ["ARTIFACT-IDENTITY"] if refused else [],
                    )


if __name__ == "__main__":
    unittest.main()
