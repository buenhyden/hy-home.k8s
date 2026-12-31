"""The A02B workspace and product forms refuse the cases their definitions name.

Each TemplateDefinition of these forms cites this module as its regression: the
template and an authored document pass, a missing required H4 section fails, and
an identity that does not match the folder and the file number fails. The
decision forms also keep one title per meaning.
"""

from __future__ import annotations

import re
import unittest
from pathlib import PurePosixPath

from tests.common_form_tree_support import A02B_FORMS, MARKDOWN, ROOT, load_raw


class A02BFormTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = registry = MARKDOWN.load_registry(ROOT)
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

    def test_each_section_prompt_names_one_content_in_the_form_and_its_template(
        self,
    ) -> None:
        for form_id, (_, template_id) in A02B_FORMS:
            template = (ROOT / self.sources[template_id]).read_text("utf-8")
            for section in self.forms[form_id]["sections"]:
                content = section["content"]
                # A syllable with a final consonant takes the particle 을.
                particle = "을" if (ord(content[-1]) - 0xAC00) % 28 else "를"
                with self.subTest(form=form_id, section=section["section_id"]):
                    self.assertEqual(
                        section["required_content"],
                        [f"{content}{particle} 사실과 근거로 구체적으로 적는다."],
                    )
                    body = template.split(f"\n#### {section['title']}\n", 1)[1]
                    prompt = body.split("<!-- 작성 규칙: ", 1)[1]
                    self.assertTrue(
                        prompt.startswith(
                            f"{content}{particle} 구체적인 사실과 근거로"
                        ),
                        prompt[:80],
                    )
        for path in (ROOT / "docs/99.templates").rglob("*"):
            if path.suffix in (".md", ".json"):
                with self.subTest(path=path.name):
                    self.assertNotIn("을(를)", path.read_text("utf-8"))

    def test_decision_headings_never_repeat_their_parent_in_another_language(
        self,
    ) -> None:
        """The core fixes the section IDs and the options table, not the titles.

        An English child under a Korean parent said the same thing twice, and a
        second table of alternatives left the core one empty."""
        for form_id in (
            "workspace-architecture-decision",
            "product-architecture-decision",
        ):
            form = self.forms[form_id]
            titles = [
                node["title"]
                for section in form["sections"]
                for node in (section, *section["children"])
            ]
            with self.subTest(form=form_id):
                self.assertEqual(len(titles), 12)
                self.assertEqual(len(set(titles)), 12)
                for title in titles:
                    self.assertRegex(title, r"[가-힣]")
                    self.assertNotRegex(title, r"[A-Za-z]")
                template = self.profiles[f"common/template-{form_id}"]
                self.assertEqual(
                    [t["section"] for t in template.template_definition["tables"]],
                    ["decision.options"],
                )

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
        empty_corpus_folders = {
            "workspace/project": PurePosixPath("docs/00.workspace/01.project"),
            "product/architecture-description": PurePosixPath(
                "docs/02.architecture/01.descriptions"
            ),
            "product/architecture-decision": PurePosixPath(
                "docs/02.architecture/02.decisions"
            ),
        }
        for _, (profile_id, template_id) in A02B_FORMS:
            folder = (
                self.documents[profile_id].parent
                if profile_id in self.documents
                else empty_corpus_folders[profile_id]
            )
            name = "glossary" if profile_id == "workspace/glossary" else "example"
            path = folder / f"0072-{name}.md"
            profile = MARKDOWN.classify_path(self.registry, path)
            self.assertEqual(profile.profile_id, profile_id)
            template = (ROOT / self.sources[template_id]).read_text(encoding="utf-8")
            good = MARKDOWN.expected_artifact_id(path, profile)
            for artifact_id, refused in (
                (good, False),
                (good[:-4] + "0073", True),
                ("REQ-0072", True),
            ):
                with self.subTest(profile=profile_id, artifact_id=artifact_id):
                    text = template.replace("{{ARTIFACT_ID}}", artifact_id)
                    self.assertNotEqual(text, template)
                    found = self.rules(text, path, profile_id)
                    self.assertEqual("ARTIFACT-IDENTITY" in found, refused)


if __name__ == "__main__":
    unittest.main()
