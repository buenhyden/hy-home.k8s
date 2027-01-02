"""Synthetic cases for the document language contract."""

from __future__ import annotations

import dataclasses
import contextlib
import importlib.util
import io
import json
import sys
import unittest
from unittest import mock
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import document_contracts as contracts  # noqa: E402
import document_language as language  # noqa: E402


def load_profiles_validator():
    spec = importlib.util.spec_from_file_location(
        "validate_markdown_profiles_lang",
        ROOT / "scripts/validate-markdown-profiles.py",
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


PROFILES = load_profiles_validator()
FENCE = "`" * 3
KO = "\uc774 \ubb38\uc11c\ub294 \ud50c\ub7ab\ud3fc\uc744 \uc124\uba85\ud55c\ub2e4."
EN = "This paragraph explains the platform bootstrap order in plain English words."


def contract(pending=()):
    return contracts.DocumentLanguage(
        english_only_roots=(".agents/", ".claude/", ".codex/"),
        korean_allowed_markdown_roots=(".agents/",),
        english_only_suffixes=frozenset({".md", ".json", ".yaml"}),
        korean_first_profiles=frozenset(
            {"common/readme-stage-index", "operation/runbook"}
        ),
        english_sections=frozenset({"AI Agent Requirements"}),
        min_latin_words=8,
        pending_paths=frozenset(PurePosixPath(p) for p in pending),
    )


def found(text, kind):
    return sorted({code for code, _ in language.findings(text, kind, contract())})


class ClassifyTests(unittest.TestCase):
    def kind(
        self, path, profile="sdlc/spec", mode="authored", output=None, terminal=False
    ):
        return language.classify(
            PurePosixPath(path), profile, mode, output, terminal, contract()
        )

    def test_readme_under_english_only_root_takes_its_profile(self):
        self.assertEqual(
            self.kind(".agents/roles/README.md", "common/readme-stage-index", "router"),
            "korean-first",
        )
        self.assertEqual(
            self.kind(".agents/roles/architect.md", "governance/role"),
            "korean-allowed",
        )

    def test_english_only_paths_exclude_readmes(self):
        rule = contract()
        self.assertTrue(rule.english_only(PurePosixPath(".codex/bindings.json")))
        self.assertFalse(rule.english_only(PurePosixPath(".agents/roles/architect.md")))
        self.assertTrue(rule.english_only(PurePosixPath(".agents/roles/registry.json")))
        self.assertFalse(rule.english_only(PurePosixPath(".claude/README.md")))
        self.assertFalse(rule.english_only(PurePosixPath(".agents/roles/notes.txt")))
        self.assertFalse(rule.english_only(PurePosixPath("docs/x.md")))

    def test_profiles_pick_the_language(self):
        self.assertEqual(
            self.kind("docs/README.md", "common/readme-stage-index", "router"),
            "korean-first",
        )
        self.assertEqual(self.kind("docs/03.specs/x/spec.md"), "english-first")
        self.assertEqual(
            self.kind(".claude/agents/architect.md", "governance/role"),
            "english-only",
        )

    def test_templates_take_their_output_language(self):
        self.assertEqual(
            self.kind(
                "docs/99.templates/02.templates/05.operations/runbook.template.md",
                "common/template-operation-runbook",
                "template",
                "operation/runbook",
            ),
            "template-korean",
        )
        self.assertEqual(
            self.kind(
                "docs/99.templates/02.templates/03.specs/spec.template.md",
                "common/template-sdlc-spec",
                "template",
                "sdlc/spec",
            ),
            "template-english",
        )

    def test_unchecked_documents(self):
        self.assertIsNone(self.kind("docs/03.specs/x/spec.md", terminal=True))
        self.assertIsNone(
            self.kind("AGENTS.md", "common/folder-agents-guide", "native")
        )
        self.assertIsNone(self.kind("CLAUDE.md", "common/root-provider-shim", "native"))
        self.assertIsNone(self.kind("t.md", "common/template-x", "template", None))


class EnglishTests(unittest.TestCase):
    def test_common_agent_prose_accepts_hangul_without_changing_old_english(self):
        self.assertEqual(found(f"## Overview\n\n{KO}\n", "korean-allowed"), [])
        self.assertEqual(found(f"## Overview\n\n{EN}\n", "korean-allowed"), [])

    def test_common_agent_requirement_section_stays_english(self):
        text = f"## Overview\n\n{KO}\n\n## AI Agent Requirements\n\n{KO}\n"
        self.assertEqual(found(text, "korean-allowed"), ["LANG-ENGLISH-FIRST"])

    def test_hangul_in_prose_fails_and_code_passes(self):
        self.assertEqual(
            found(f"# T\n\n{EN} {KO}\n", "english-first"), ["LANG-ENGLISH-FIRST"]
        )
        code = f"# T\n\nUse `\uc0c1\ud0dc` here.\n\n{FENCE}\n\ud55c\uae00\n{FENCE}\n"
        self.assertEqual(found(code, "english-first"), [])

    def test_a_longer_fence_closes_only_on_its_own_length(self):
        text = f"{FENCE}`md\n{FENCE}\n{FENCE}`\n\n{KO}\n"
        self.assertEqual(found(text, "english-first"), ["LANG-ENGLISH-FIRST"])
        info = f"{FENCE}\n{FENCE}bash\n{KO}\n{FENCE}\n"
        self.assertEqual(found(info, "english-first"), [])

    def test_frontmatter_is_not_judged(self):
        text = f'---\ntitle: "\ud55c\uae00"\n---\n\n{EN}\n'
        self.assertEqual(found(text, "english-first"), [])

    def test_english_only_counts_every_byte(self):
        self.assertEqual(found("x: `\ud55c`\n", "english-only"), ["LANG-ENGLISH-ONLY"])


class KoreanTests(unittest.TestCase):
    def test_english_paragraph_fails_and_korean_passes(self):
        self.assertEqual(found(f"# T\n\n{EN}\n", "korean-first"), ["LANG-KOREAN-FIRST"])
        mixed = f"# T\n\n{KO} ArgoCD bootstrap order and GitOps sync waves.\n"
        self.assertEqual(found(mixed, "korean-first"), [])

    def test_blockquote_paragraph_is_judged(self):
        self.assertEqual(
            found(f"# T\n\n> {EN}\n", "korean-first"), ["LANG-KOREAN-FIRST"]
        )

    def test_headings_tables_lists_comments_and_code_are_not_judged(self):
        text = (
            f"# {EN}\n\n## Overview\n\n| {EN} |\n| --- |\n\n"
            f"- {EN}\n  {EN}\n{EN}\n\n  {EN}\n\n"
            f"1. {EN}\n\n<!-- {EN} -->\n\n{FENCE}\n{EN}\n{FENCE}\n\n{KO}\n"
        )
        self.assertEqual(found(text, "korean-first"), [])

    def test_paragraph_after_a_list_is_judged(self):
        text = f"# T\n\n- {KO}\n\n{EN}\n"
        self.assertEqual(found(text, "korean-first"), ["LANG-KOREAN-FIRST"])

    def test_link_destinations_do_not_count(self):
        link = "[RUN-0001](./runbooks/0001-argocd-platform-bootstrap-runbook-with-long-name.md)"
        self.assertEqual(found(f"# T\n\n{link}\n", "korean-first"), [])

    def test_short_english_line_passes(self):
        self.assertEqual(found("# T\n\nSee the runbook.\n", "korean-first"), [])

    def test_english_section_inside_korean_document(self):
        text = f"# T\n\n{KO}\n\n## AI Agent Requirements\n\n{EN}\n"
        self.assertEqual(found(text, "korean-first"), [])
        bad = f"# T\n\n{KO}\n\n## AI Agent Requirements\n\n{KO}\n"
        self.assertEqual(found(bad, "korean-first"), ["LANG-ENGLISH-FIRST"])

    def test_english_section_judges_lists_tables_and_qualified_headings(self):
        for body in (f"- {KO}\n", f"| a | {KO} |\n| --- | --- |\n"):
            with self.subTest(body=body):
                text = f"# T\n\n## AI Agent Requirements\n\n{body}"
                self.assertEqual(found(text, "korean-first"), ["LANG-ENGLISH-FIRST"])
        qualified = f"# T\n\n## AI Agent Requirements (Optional)\n\n{KO}\n"
        self.assertEqual(found(qualified, "korean-first"), ["LANG-ENGLISH-FIRST"])
        other = f"# T\n\n## AI Agent Requirementsx\n\n{KO}\n"
        self.assertEqual(found(other, "korean-first"), [])

    def test_blockquote_holds_lists_and_fences(self):
        self.assertEqual(found(f"> - {EN}\n", "korean-first"), [])
        fenced = f"> {FENCE}\n> {EN}\n> {FENCE}\n"
        self.assertEqual(found(fenced, "korean-first"), [])

    def test_autolink_and_inline_html_lines_are_prose(self):
        for line in (f"<https://example.com> {EN}", f"<kbd>Ctrl</kbd> {EN}"):
            with self.subTest(line=line):
                self.assertEqual(
                    found(line + "\n", "korean-first"), ["LANG-KOREAN-FIRST"]
                )
        self.assertEqual(found(f"<div>{EN}</div>\n", "korean-first"), [])


class TemplateTests(unittest.TestCase):
    def test_korean_template_prompts_need_hangul(self):
        good = f"## Overview\n\n<!-- Author prompt: {KO} -->\n"
        bad = "## Overview\n\n<!-- Author prompt: explain the reader. -->\n"
        good_kr = f"## Overview\n\n<!-- 작성 규칙: {KO} -->\n"
        bad_kr = "## Overview\n\n<!-- 작성 규칙: explain the reader. -->\n"
        self.assertEqual(found(good, "template-korean"), [])
        self.assertEqual(found(bad, "template-korean"), ["LANG-TEMPLATE"])
        self.assertEqual(found(good_kr, "template-korean"), [])
        self.assertEqual(found(bad_kr, "template-korean"), ["LANG-TEMPLATE"])

    def test_english_template_rejects_hangul(self):
        bad = f"## Overview\n\n<!-- Author prompt: {KO} -->\n"
        self.assertEqual(found(bad, "template-english"), ["LANG-TEMPLATE"])


class ValidatorTests(unittest.TestCase):
    def test_scoped_changed_agent_json_still_checks_english_only_text(self):
        changed = PurePosixPath(".agents/roles/registry.json")
        original_read = PROFILES.read_repository_text
        original_parse = PROFILES._parse_ls_files_stage_z

        def korean_registry(root, path):
            text = original_read(root, path)
            if path == changed:
                return text.replace(
                    '"registry_id": "hy-home.k8s/agents"',
                    '"registry_id": "한글"',
                    1,
                )
            return text

        for indexed in (True, False):
            with self.subTest(indexed=indexed):
                output = io.StringIO()

                def stage_entries(raw):
                    entries = original_parse(raw)
                    return (
                        entries
                        if indexed
                        else tuple(entry for entry in entries if entry.path != changed)
                    )

                with (
                    mock.patch.object(
                        PROFILES, "read_repository_text", side_effect=korean_registry
                    ),
                    mock.patch.object(
                        PROFILES, "_parse_ls_files_stage_z", side_effect=stage_entries
                    ),
                    contextlib.redirect_stdout(output),
                ):
                    result = PROFILES.main(
                        (
                            "--root",
                            str(ROOT),
                            "--format",
                            "json",
                            "--change-scope",
                            f"--changed-path={changed}",
                        )
                    )
                self.assertEqual(result, 1)
                self.assertIn("LANG-ENGLISH-ONLY", output.getvalue())

    @classmethod
    def setUpClass(cls):
        cls.registry = contracts.load_registry(ROOT)
        cls.profiles = {p.profile_id: p for p in cls.registry.profiles}

    def codes(self, docs, pending=(), english_only=None, content_paths=None):
        registry = dataclasses.replace(
            self.registry, document_language=contract(pending)
        )
        items = [
            (PurePosixPath(path), self.profiles[profile], text)
            for path, profile, text in docs
        ]
        return sorted(
            {
                item.rule_id
                for item in PROFILES.document_language_diagnostics(
                    registry, items, english_only or {}, content_paths=content_paths
                )
            }
        )

    def test_pending_document_is_skipped_until_it_passes(self):
        doc = ("docs/README.md", "common/readme-stage-index", f"# D\n\n{EN}\n")
        self.assertEqual(self.codes([doc]), ["LANG-KOREAN-FIRST"])
        self.assertEqual(self.codes([doc], pending=("docs/README.md",)), [])
        fixed = ("docs/README.md", "common/readme-stage-index", f"# D\n\n{KO}\n")
        self.assertEqual(
            self.codes([fixed], pending=("docs/README.md",)), ["LANG-PENDING"]
        )

    def test_untracked_or_unchecked_pending_path_fails(self):
        self.assertEqual(self.codes([], pending=("docs/missing.md",)), ["LANG-PENDING"])

    def test_selected_language_skips_unrelated_prose_but_pending_stays_global(self):
        unrelated = ("docs/README.md", "common/readme-stage-index", f"# D\n\n{EN}\n")
        selected = (
            "docs/03.specs/README.md",
            "common/readme-stage-index",
            f"# D\n\n{KO}\n",
        )
        scope = frozenset({PurePosixPath(selected[0])})
        self.assertEqual(self.codes([unrelated, selected], content_paths=scope), [])
        self.assertEqual(
            self.codes(
                [unrelated, selected], pending=(selected[0],), content_paths=scope
            ),
            ["LANG-PENDING"],
        )

    def test_terminal_document_is_not_checked(self):
        doc = (
            "docs/03.specs/0001-x/spec.md",
            "sdlc/spec",
            f'---\ntitle: "X"\nstatus: "cancelled"\n---\n\n{KO}\n',
        )
        self.assertEqual(self.codes([doc]), [])

    def test_english_only_texts_are_checked(self):
        texts = {PurePosixPath(".agents/x.yaml"): "a: \ud55c\n"}
        self.assertEqual(self.codes([], english_only=texts), ["LANG-ENGLISH-ONLY"])

    def test_korean_common_agent_markdown_keeps_other_surfaces_english(self):
        common_path = PurePosixPath(".agents/governance/agent-execution.md")
        native_path = PurePosixPath(".codex/provider.md")
        texts = {
            common_path: f"## Overview\n\n{KO}\n",
            native_path: f"## Overview\n\n{KO}\n",
            PurePosixPath(".agents/roles/registry.json"): '{"description": "한글"}',
        }
        self.assertEqual(
            self.codes(
                [(str(common_path), "governance/rule", texts[common_path])],
                english_only=texts,
            ),
            ["LANG-ENGLISH-ONLY"],
        )

    def test_stage_03_authored_prose_stays_english(self):
        doc = ("docs/03.specs/x/spec.md", "sdlc/spec", f"## Overview\n\n{KO}\n")
        self.assertEqual(self.codes([doc]), ["LANG-ENGLISH-FIRST"])

    def test_scoped_english_only_keeps_unrelated_content_out(self):
        changed = PurePosixPath(".agents/roles/registry.json")
        unrelated = PurePosixPath(".agents/roles/architect.md")
        registry = dataclasses.replace(
            self.registry,
            document_language=dataclasses.replace(
                self.registry.document_language, pending_paths=frozenset()
            ),
        )
        found = PROFILES.document_language_diagnostics(
            registry,
            (),
            {changed: '{"name":"valid"}', unrelated: "한글"},
            content_paths=frozenset(),
            english_only_paths=frozenset({changed}),
        )
        self.assertEqual(found, [])


class RegistryTests(unittest.TestCase):
    def test_current_registry_requires_local_language_selector(self):
        raw = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        raw["document_language"].pop("korean_allowed_markdown_roots")
        with self.assertRaisesRegex(contracts.DocumentContractError, "REGISTRY_SCHEMA"):
            contracts.validate_registry(ROOT, raw)

    def raw(self, **changes):
        value = {
            "english_only_roots": [".agents/"],
            "korean_allowed_markdown_roots": [".agents/"],
            "english_only_suffixes": [".md"],
            "korean_first_profiles": ["common/readme-stage-index"],
            "english_sections": ["AI Agent Requirements"],
            "min_latin_words": 8,
            "pending_paths": [],
        }
        value.update(changes)
        return {"document_language": value}

    def faults(self, **changes):
        profiles = {
            "common/readme-stage-index": {"mode": "router"},
            "common/root-provider-shim": {"mode": "native"},
        }
        return [
            item.rule_id
            for item in contracts._document_language_registry_diagnostics(
                self.raw(**changes), profiles
            )
        ]

    def test_consistent_contract_passes(self):
        self.assertEqual(self.faults(), [])
        self.assertEqual(self.faults(pending_paths=[".agents/README.md"]), [])
        self.assertEqual(
            self.faults(
                korean_allowed_markdown_roots=[
                    ".agents/",
                    "docs/00.workspace/01.project/",
                ]
            ),
            [],
        )

    def test_contradictions_fail(self):
        for changes in (
            {"korean_first_profiles": ["missing/profile"]},
            {"korean_first_profiles": ["common/root-provider-shim"]},
            {"english_only_roots": [".agents"]},
            {"korean_allowed_markdown_roots": [".codex/"]},
            {"korean_allowed_markdown_roots": [".agents"]},
            {"korean_allowed_markdown_roots": ["docs/00.workspace/"]},
            {"english_only_suffixes": ["md"]},
            {"english_sections": [""]},
            {"min_latin_words": 0},
            {"pending_paths": [".agents/governance/x.md"]},
        ):
            with self.subTest(changes=changes):
                self.assertEqual(
                    set(self.faults(**changes)), {"REGISTRY_DOCUMENT_LANGUAGE"}
                )


if __name__ == "__main__":
    unittest.main()
