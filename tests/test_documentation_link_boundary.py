#!/usr/bin/env python3
"""Focused contract tests for the outside-docs stage link boundary."""

from __future__ import annotations

import importlib.util
import re
import sys
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
from pathlib import Path, PurePosixPath
from types import SimpleNamespace
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validate-links-and-owners.py"
SCRIPTS = str(SCRIPT.parent)
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

SPEC = importlib.util.spec_from_file_location("stage_boundary_validator", SCRIPT)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("link validator is unavailable")
validator = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validator
SPEC.loader.exec_module(validator)


CONSUMER = PurePosixPath("scripts/README.md")
PROFILE = "common/readme-implementation"
HUB = PurePosixPath("docs/README.md")


def _report(source: PurePosixPath, target: str):
    return validator._stage_boundary_diagnostic(source, PROFILE, PurePosixPath(target))


STAGE_PREFIXES = validator._stage_document_prefixes(validator.load_registry(ROOT))


class RetainedLinkAndTemplateTests(unittest.TestCase):
    def test_deleted_target_selects_one_hop_incoming_body_reader(self) -> None:
        deleted = PurePosixPath("docs/05.operations/03.runbooks/deleted.md")
        incoming = PurePosixPath("docs/05.operations/01.guides/0001-incoming.md")
        unrelated = PurePosixPath("docs/05.operations/01.guides/0002-unrelated.md")
        context = validator.Context(
            root=ROOT,
            paths=(incoming, unrelated),
            baseline_paths=frozenset(),
            profiles={
                incoming: SimpleNamespace(
                    profile_id="operation/guide", mode="authored"
                ),
                unrelated: SimpleNamespace(
                    profile_id="operation/guide", mode="authored"
                ),
            },
            texts={
                incoming: "[missing](../03.runbooks/deleted.md#step)",
                unrelated: "[incoming](0001-incoming.md)",
            },
            metadata={},
            adapter_targets={},
            governance_current_paths=(),
            governance_current_states=(),
            tracked_regular_paths=frozenset(),
        )
        with mock.patch.object(
            validator, "scoped_document_content_paths", return_value=frozenset()
        ):
            selected = validator._body_link_scope(
                context, (deleted.as_posix(),), SimpleNamespace()
            )
        self.assertEqual(selected, frozenset({incoming}))

    def test_change_scope_option_rejects_partial_or_audit_invocation(self) -> None:
        from contextlib import redirect_stderr

        for options in (
            ("--change-scope",),
            ("--changed-path=docs/README.md",),
            ("--change-scope", "--changed-path=docs//README.md"),
            (
                "--change-scope",
                "--changed-path=docs/README.md",
                "--body-contracts=audit",
            ),
        ):
            with self.subTest(options=options), redirect_stderr(StringIO()):
                self.assertEqual(validator.main(options), 2)

    def test_a_context_without_navigation_reads_it_from_a_registry(self) -> None:
        context = validator.Context(
            root=ROOT,
            paths=(),
            baseline_paths=frozenset(),
            profiles={},
            texts={},
            metadata={},
            adapter_targets={},
            governance_current_paths=(),
            governance_current_states=(),
            tracked_regular_paths=frozenset(),
            tracked_modes={},
        )
        navigation = object()
        registry = SimpleNamespace(readme_navigation=navigation)
        with (
            mock.patch.object(validator, "load_registry", return_value=registry),
            mock.patch.object(
                validator, "readme_navigation_diagnostics", return_value=[]
            ) as check,
        ):
            self.assertEqual(validator._readme_navigation_diagnostics(context), [])
        self.assertIs(check.call_args.args[0], navigation)

    def test_main_uses_current_context_registry_and_inventory_once(self) -> None:
        registry = SimpleNamespace(profiles=())
        inventory = SimpleNamespace(baseline_paths=(), current_paths=(), new_paths=())
        context = SimpleNamespace(
            root=ROOT,
            current_registry=registry,
            current_inventory=inventory,
        )
        with (
            mock.patch.object(validator, "_build_context", return_value=context),
            mock.patch.object(
                validator,
                "load_registry",
                side_effect=AssertionError("duplicate registry load"),
            ),
            mock.patch.object(
                validator,
                "enumerate_target_markdown",
                side_effect=AssertionError("duplicate inventory scan"),
            ),
            mock.patch.object(validator, "_raw_diagnostics", return_value=[]),
            mock.patch.object(
                sys,
                "argv",
                ["validate-links-and-owners.py", "--root", str(ROOT)],
            ),
            redirect_stdout(StringIO()),
        ):
            self.assertEqual(validator.main(), 0)

    def test_actual_plan_and_task_forms_accept_whole_placeholder_paths_with_fragments(
        self,
    ) -> None:
        forms = (
            PurePosixPath("docs/99.templates/02.templates/03.specs/plan.template.md"),
            PurePosixPath("docs/99.templates/02.templates/03.specs/task.template.md"),
        )
        # LINK-BROKEN comes only from the link pass, so check just the forms
        # instead of every diagnostic over the whole corpus.
        context = replace(validator._build_context(ROOT, forms), paths=forms)
        expected = "{{SPEC_RELATIVE_PATH}}#criteria"
        for path in forms:
            spec_links = [
                raw
                for raw in validator._extract_links(context.texts[path])
                if raw.startswith("{{SPEC_RELATIVE_PATH}}")
            ]
            self.assertTrue(spec_links, path)
            self.assertEqual(set(spec_links), {expected})
        diagnostics = validator._link_diagnostics(context)
        self.assertEqual(
            [
                item
                for item in diagnostics
                if item.rule_id == "LINK-BROKEN" and item.path in forms
            ],
            [],
        )
        for malformed in (
            "{{spec_relative_path}}#success-criteria",
            "{{SPEC_RELATIVE_PATH}}/extra#success-criteria",
            "{{SPEC_RELATIVE_PATH}}?query=value#success-criteria",
        ):
            candidate = replace(
                context,
                texts={
                    **context.texts,
                    forms[0]: context.texts[forms[0]].replace(expected, malformed),
                },
            )
            diagnostics = validator._link_diagnostics(candidate)
            self.assertTrue(
                any(
                    item.rule_id == "LINK-BROKEN" and item.path == forms[0]
                    for item in diagnostics
                ),
                malformed,
            )
        authored = PurePosixPath("docs/03.specs/0140-archive-check-removal/spec.md")
        self.assertEqual(validator._local_destination(authored, expected)[0], "local")

    def test_a_valid_forward_relationship_link_passes_and_a_broken_or_wrong_profile_one_fails(
        self,
    ) -> None:
        # A former Spec kept as a fixture: Stage 03 may be empty, so the test
        # does not depend on an open package in the tree.
        spec = PurePosixPath("docs/03.specs/0001-example/spec.md")
        original = (ROOT / "tests/fixtures/link-boundary-spec.txt").read_text(
            encoding="utf-8"
        )
        parent = re.findall(r"\]\((\.\./\.\./01\.requirements/[^)#]+\.md)\)", original)[
            0
        ]
        registry = validator.load_registry(ROOT)
        profiles = {item.profile_id: item for item in registry.profiles}
        base = validator._build_context(ROOT, ())
        context = replace(
            base,
            paths=(spec, *base.paths),
            profiles={
                **base.profiles,
                spec: validator._profile_view(profiles["sdlc/spec"]),
            },
            texts={**base.texts, spec: original},
            metadata={**base.metadata, spec: {"status": "approved"}},
        )

        def rules(text: str) -> list[str]:
            candidate = replace(context, texts={**context.texts, spec: text})
            return [
                item.rule_id
                for item in validator._body_contract_link_diagnostics(
                    candidate, profiles, "registry", selected_paths=frozenset({spec})
                )
            ]

        self.assertEqual(rules(original), [])
        broken = original.replace(parent, "../../01.requirements/9999-missing.md")
        self.assertIn("BODY-LINK-BROKEN", rules(broken))
        design = "../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md"
        wrong = original.replace(f"]({parent})", f"]({design})")
        self.assertIn("BODY-LINK-SOURCE-PROFILE", rules(wrong))

    def test_full_uppercase_placeholder_is_only_a_template_destination(self) -> None:
        form = PurePosixPath("docs/99.templates/02.templates/03.specs/plan.template.md")
        for variable in (
            "CHILD_RELATIVE_PATH",
            "SPEC_RELATIVE_PATH",
            "TASK_RELATIVE_PATH",
        ):
            raw = "{{" + variable + "}}"
            self.assertEqual(
                validator._local_destination(form, raw, template=True),
                ("template", None),
            )
            self.assertEqual(
                validator._local_destination(
                    PurePosixPath("docs/03.specs/0140-archive-check-removal/spec.md"),
                    raw,
                )[0],
                "local",
            )
        for malformed in (
            "{{task_relative_path}}",
            "{{TASK RELATIVE_PATH}}",
            "{{TASK_RELATIVE_PATH}}/extra",
        ):
            self.assertEqual(
                validator._local_destination(form, malformed, template=True)[0], "local"
            )


def _grammar(
    text: str,
    *,
    source: PurePosixPath = CONSUMER,
    profile: str = PROFILE,
    exists=lambda target: False,
):
    return validator._stage_grammar_diagnostics(
        source, profile, text, STAGE_PREFIXES, exists
    )


class StageLinkBoundaryTests(unittest.TestCase):
    def test_reports_every_numbered_stage_target_written_outside_docs(self) -> None:
        for target in (
            "docs/02.architecture/02.decisions/0031-validation-ownership.md",
            "docs/03.specs/0140-archive-check-removal/spec.md",
            "docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md",
            "docs/99.templates/registry.json",
        ):
            with self.subTest(target=target):
                diagnostic = _report(CONSUMER, target)

                self.assertIsNotNone(diagnostic)
                assert diagnostic is not None
                self.assertEqual(diagnostic.rule_id, "LINK-STAGE-BOUNDARY")
                self.assertEqual(diagnostic.path, CONSUMER)
                self.assertEqual(diagnostic.actual, target)

    def test_stage_readmes_are_navigation_not_individual_authority(self) -> None:
        for target in (
            "docs/01.requirements/README.md",
            "docs/03.specs/README.md",
            "docs/99.templates/README.md",
        ):
            with self.subTest(target=target):
                self.assertIsNone(_report(CONSUMER, target))

    def test_normalized_reference_forms_cannot_hide_individual_documents(self) -> None:
        self.assertTrue(hasattr(validator, "_stage_reference_diagnostics"))
        forms = (
            "<https://github.com/buenhyden/hy-home.k8s/blob/main/docs/03.specs/0140-archive-check-removal/spec.md>",
            "Follow `../docs/03.specs/0140-archive-check-removal/spec.md`.",
            "Follow `/checkout/docs/03.specs/0140-archive-check-removal/spec.md`.",
            "[rule](../docs/03.specs/0140-archive-check-removal/spec.md)",
            "[rule][x]\n\n[x]: ../docs/03.specs/0140-archive-check-removal/spec.md",
            '<a href="../docs/03.specs/0140-archive-check-removal/spec.md">rule</a>',
            "<a href=../docs/03.specs/0140-archive-check-removal/spec.md>rule</a>",
            "[[docs/03.specs/0140-archive-check-removal/spec.md|rule]]",
            "[rule](https://github.com/buenhyden/hy-home.k8s/blob/main/docs/03.specs/0140-archive-check-removal/spec.md)",
            "[rule](https://raw.githubusercontent.com/buenhyden/hy-home.k8s/main/docs/03.specs/0140-archive-check-removal/spec.md)",
            "[rule](/checkout/docs/03.specs/0140-archive-check-removal/spec.md)",
            "[rule](../DOCS/03.SPECS/0140-archive-check-removal/SPEC.MD)",
            r"[[..\docs\03.specs\0008-current-local-gitops-platform\spec.md]]",
            "[rule](../docs%252f03.specs%252f0008-current-local-gitops-platform%252fspec.md)",
            "Follow `docs/03.specs/0140-archive-check-removal/spec.md` as current policy.",
        )
        for text in forms:
            with self.subTest(text=text):
                result = validator._stage_reference_diagnostics(CONSUMER, PROFILE, text)
                self.assertTrue(result)
                self.assertEqual(result[0].rule_id, "LINK-STAGE-BOUNDARY")
        for text in (
            "[index](../docs/03.specs/README.md)",
            "[source](https://example.org/docs/03.specs/example.md)",
        ):
            self.assertEqual(
                validator._stage_reference_diagnostics(CONSUMER, PROFILE, text), []
            )
        self.assertEqual(
            validator._stage_reference_diagnostics(HUB, PROFILE, forms[0]), []
        )

    def test_machine_exception_is_exact_in_all_three_dimensions(self) -> None:
        self.assertTrue(hasattr(validator, "_stage_machine_reference_allowed"))
        check = validator._stage_machine_reference_allowed
        source = PurePosixPath(".agents/skills/docs-stage-routing/SKILL.md")
        target = PurePosixPath("docs/99.templates/registry.json")
        self.assertTrue(check(source, target, "machine-read"))
        self.assertFalse(check(CONSUMER, target, "machine-read"))
        self.assertFalse(
            check(source, PurePosixPath("docs/99.templates/other.json"), "machine-read")
        )
        self.assertFalse(check(source, target, "link"))

    def test_leaves_the_documentation_hub_reachable_from_outside(self) -> None:
        self.assertIsNone(_report(CONSUMER, "docs/README.md"))

    def test_leaves_links_between_documents_inside_docs_alone(self) -> None:
        self.assertIsNone(
            validator._stage_boundary_diagnostic(
                HUB, PROFILE, PurePosixPath("docs/02.architecture/README.md")
            )
        )
        self.assertIsNone(
            validator._stage_boundary_diagnostic(
                PurePosixPath("docs/02.architecture/README.md"),
                PROFILE,
                PurePosixPath("docs/99.templates/README.md"),
            )
        )

    def test_leaves_targets_outside_the_numbered_stage_tree_alone(self) -> None:
        for target in (
            "scripts/README.md",
            "docs/00.workspace/04.quality/0001-quality.md",
            "docs-extra/notes.md",
        ):
            with self.subTest(target=target):
                self.assertIsNone(_report(CONSUMER, target))


class StagePathGrammarTests(unittest.TestCase):
    """A plain-text stage path names a document, never a second path pattern.

    The stage boundary above sends a file outside `docs/` to plain text instead
    of a link. These tests cover what that plain text may then say: the
    collection a profile owns, or a document that exists. A route written out
    as a grammar is a copy of the registry's `path_pattern` that no gate reads
    and nothing keeps current."""

    def test_derives_its_prefixes_from_the_registry(self) -> None:
        """A literal list here would be the same defect the rule exists to stop."""

        self.assertIn("docs/05.operations/04.incidents/", STAGE_PREFIXES)
        self.assertIn("docs/03.specs/", STAGE_PREFIXES)
        self.assertIn("docs/05.operations/03.runbooks/", STAGE_PREFIXES)
        self.assertNotIn(
            "docs/99.templates/02.templates/05.operations/", STAGE_PREFIXES
        )

    def test_a_pattern_that_opens_on_a_branch_contributes_no_prefix(self) -> None:
        """Two roots share one profile, so no single directory literal holds."""

        self.assertEqual(
            validator._fixed_directory_prefix(
                r"^(?:docs/03\.specs|docs/05\.operations)"
                r"/[0-9]{4}-[a-z]+/spec\.md$"
            ),
            "",
        )
        self.assertEqual(
            validator._fixed_directory_prefix(
                r"^docs/05\.operations/04\.incidents/[0-9]{4}/inc-[0-9]{4}-[a-z]+/incident\.md$"
            ),
            "docs/05.operations/04.incidents/",
        )

    def test_a_leading_root_group_contributes_one_prefix_per_root(self) -> None:
        """A pattern may name several roots that share one profile."""

        self.assertEqual(
            validator._fixed_directory_prefixes(
                r"^(?:docs/05\.operations|docs/90\.references)"
                r"/incidents/[0-9]{4}/inc-[0-9]{4}-[a-z]+/incident\.md$"
            ),
            (
                "docs/05.operations/incidents/",
                "docs/90.references/incidents/",
            ),
        )

    def test_a_heading_anchor_does_not_hide_an_existing_document(self) -> None:
        # Q07 moved policies under docs/00.workspace; their `#anchor` citations
        # from outside docs/ name an existing document, while a missing one is
        # still reported without its anchor.
        present = "docs/03.specs/0140-archive-check-removal/spec.md"
        body = (
            f"See `{present}#criteria` and `docs/03.specs/0141-gone/spec.md#criteria`."
        )
        diagnostics = _grammar(body, exists=lambda target: target == present)

        self.assertEqual(
            [item.actual for item in diagnostics], ["docs/03.specs/0141-gone/spec.md"]
        )

    def test_reports_a_route_written_out_as_a_grammar(self) -> None:
        body = (
            "Durable incident bundles live under\n"
            "`docs/05.operations/04.incidents/YYYY/INC-###-<title>/`: the fact record is\n"
            "`INC-###-<title>.md`.\n"
        )
        diagnostics = _grammar(body)

        self.assertEqual([item.rule_id for item in diagnostics], ["PATH-STAGE-GRAMMAR"])
        self.assertEqual(
            diagnostics[0].actual,
            "docs/05.operations/04.incidents/YYYY/INC-###-<title>/",
        )

    def test_reports_each_distinct_grammar_once(self) -> None:
        body = (
            "records in `docs/05.operations/04.incidents/YYYY/INC-###-x/`\n"
            "reports in `docs/05.operations/04.incidents/YYYY/INC-###-x/`\n"
        )

        self.assertEqual(len(_grammar(body)), 1)

    def test_admits_the_collection_a_profile_owns(self) -> None:
        """Naming the collection couples nothing; the registry still owns the route."""

        for body in (
            "Save the file under `docs/05.operations/03.runbooks/`.",
            "Runbooks live in docs/05.operations/03.runbooks and nowhere else.",
        ):
            with self.subTest(body=body):
                self.assertEqual(_grammar(body), [])

    def test_admits_a_path_that_resolves_to_a_document(self) -> None:
        body = "See `docs/05.operations/03.runbooks/0002-argocd-eso-vault-recovery-runbook.md`."

        self.assertEqual(_grammar(body, exists=lambda target: True), [])
        self.assertEqual(len(_grammar(body, exists=lambda target: False)), 1)

    def test_ignores_a_target_no_profile_prefix_covers(self) -> None:
        body = (
            "Read `docs/99.templates/registry.json` and `docs/05.operations/README.md`."
        )

        self.assertEqual(_grammar(body), [])

    def test_leaves_documents_inside_docs_to_their_own_contracts(self) -> None:
        body = "`docs/05.operations/04.incidents/YYYY/INC-###-<title>/incident.md`"
        source = PurePosixPath("docs/02.architecture/02.decisions/0024-terminal.md")

        self.assertEqual(_grammar(body, source=source), [])


class FragmentLinkTests(unittest.TestCase):
    """A link fragment names a heading slug or an explicit anchor."""

    source = PurePosixPath("docs/README.md")
    target = PurePosixPath("docs/03.specs/README.md")
    archive = "docs/98.archive/README.md"

    @classmethod
    def setUpClass(cls) -> None:
        cls.context = validator._build_context(ROOT, (cls.source, cls.target))

    def fragments(self, source_text: str, target_text: str = "# Target\n") -> list[str]:
        context = replace(
            self.context,
            paths=(self.source,),
            texts={
                **self.context.texts,
                self.source: source_text,
                self.target: target_text,
            },
        )
        return [
            item.actual
            for item in validator._link_diagnostics(context)
            if item.rule_id == "LINK-FRAGMENT"
        ]

    def anchor_shape_rules(self, source_text: str) -> list[str]:
        context = replace(
            self.context,
            paths=(self.source,),
            texts={**self.context.texts, self.source: source_text},
        )
        return [
            item.rule_id
            for item in validator._link_diagnostics(context)
            if item.rule_id == "HTML-ANCHOR-SHAPE"
        ]

    def test_only_visible_empty_id_or_name_anchor_is_allowed(self) -> None:
        visible = '# Example\n\n<a id="old-fragment"></a>\n\n<a name="named"></a>\n'
        literals = (
            '\n```html\n<a href="/literal">example</a>\n```\n'
            '\n`<a onclick="literal()"></a>`\n'
            '\n<!-- <a href="/comment">example</a> -->\n'
            '\n\\<a href="/escaped">example\\</a>\n'
            '\n    <a href="/indented">example</a>\n'
            '\n> ```html\n> <a onclick="literal()">\n> ```\n'
            '\n> <!--\n> <a onclick="literal()">\n> -->\n'
            '\n>     <a onclick="literal()">\n'
            '\n- ```html\n  <a onclick="literal()">\n  ```\n'
        )
        self.assertEqual(self.anchor_shape_rules(visible + literals), [])
        self.assertEqual(
            self.anchor_shape_rules(
                '---\ntitle: "<a href=/metadata>"\n---\n\n' + visible
            ),
            [],
        )
        for source in (
            '<a href="/path">link</a>',
            '<a onclick="run()">',
            '<a href="javascript:alert(1)" onclick="run()">\nClick</a>',
            '> <a onclick="run()">',
            '- <a onclick="run()">',
            '- text\n\n    <a onclick="run()">',
            '> - <a href="javascript:alert(1)" onclick="run()">',
            '<feature-id>\n<a onclick="run()">\n</feature-id>',
            '<feature-or-system>\n<a onclick="run()">\n</feature-or-system>',
            '> <feature-id>\n> <a onclick="run()">\n> </feature-id>',
            '<a\nhref="/path">text</a>',
            '<a id="old-fragment" onclick="run()"></a>',
            '<a id="old-fragment">\ncontent\n</a>',
            '<a id="old-fragment"><b>nested</b></a>',
            '<a id="old-fragment">content</a>',
            "</a>",
        ):
            with self.subTest(source=source):
                self.assertEqual(
                    self.anchor_shape_rules(f"# Example\n\n{source}\n"),
                    ["HTML-ANCHOR-SHAPE"],
                )

    def test_a_broken_same_file_and_cross_file_fragment_fail(self) -> None:
        self.assertEqual(
            self.fragments("# Here\n\n[x](#missing)\n"), ["docs/README.md#missing"]
        )
        self.assertEqual(
            self.fragments("[x](03.specs/README.md#missing)\n"),
            ["docs/03.specs/README.md#missing"],
        )
        self.assertEqual(
            self.fragments("[x](03.specs/README.md#missing)\n[y](#gone)\n"),
            ["docs/03.specs/README.md#missing", "docs/README.md#gone"],
        )

    def test_a_heading_slug_a_numbered_repeat_an_explicit_anchor_and_a_korean_heading_pass(
        self,
    ) -> None:
        target = (
            "# Title\n\n## Success Criteria & Verification Plan\n\n"
            "## Dup\n\n## Dup\n\n## 한글 제목\n\n## Back_tick `code` Part\n\n"
            '<a id="explicit"></a>\n\n<a name="named"></a>\n'
        )
        source = "\n".join(
            f"[x](03.specs/README.md#{fragment})"
            for fragment in (
                "title",
                "success-criteria--verification-plan",
                "dup",
                "dup-1",
                "한글-제목",
                "back_tick-code-part",
                "explicit",
                "named",
            )
        )
        self.assertEqual(self.fragments(source, target), [])
        self.assertEqual(
            self.fragments("[x](03.specs/README.md#dup-2)\n", target),
            ["docs/03.specs/README.md#dup-2"],
        )

    def test_a_fenced_or_indented_heading_is_no_anchor(self) -> None:
        target = "# Title\n\n```md\n## Fenced Heading\n```\n\n    ## Indented\n"
        self.assertEqual(
            self.fragments("[x](03.specs/README.md#fenced-heading)\n", target),
            ["docs/03.specs/README.md#fenced-heading"],
        )
        self.assertEqual(
            self.fragments("[x](03.specs/README.md#indented)\n", target),
            ["docs/03.specs/README.md#indented"],
        )

    def test_a_template_placeholder_an_external_link_and_a_non_markdown_target_are_not_checked(
        self,
    ) -> None:
        for link in (
            "{{SPEC_RELATIVE_PATH}}#anything",
            "https://example.com/page#missing",
            "../scripts/validate-links-and-owners.py#L10",
            "#",
            "03.specs/README.md",
        ):
            with self.subTest(link=link):
                self.assertEqual(self.fragments(f"[x]({link})\n"), [])

    def test_an_archive_target_and_its_fragment_are_not_checked(self) -> None:
        self.assertEqual(self.fragments(f"[x](../{self.archive}#missing)\n"), [])

    def test_a_historical_link_outside_the_archive_is_checked_and_refused(
        self,
    ) -> None:
        # Only the archive is exempt: past content written as a live path to a
        # removed document, not as a commit:path reference, is a broken link.
        context = replace(
            self.context,
            paths=(self.source,),
            texts={
                **self.context.texts,
                self.source: "[x](03.specs/0000-removed/spec.md#gone)\n",
            },
        )
        self.assertIn(
            "LINK-BROKEN",
            {item.rule_id for item in validator._link_diagnostics(context)},
        )


REQ_PATH = PurePosixPath("docs/01.requirements/9001-synthetic.md")
AD_PATH = PurePosixPath("docs/02.architecture/01.descriptions/9001-synthetic.md")
SPEC_PATH = PurePosixPath("docs/03.specs/9001-synthetic/spec.md")
MEMBER = "REQ-9001-FR-0001"
OTHER = "REQ-9001-NFR-0001"
EXCLUSION = f"- {OTHER}: N/A — no description covers it yet; ADR-9001 decides it."


def _requirement(*, links: str = "", extra: str = "") -> str:
    section = f"\n### Verification Links\n\n{links}\n" if links is not None else ""
    return (
        "## Traceability\n"
        f"{section}\n### Lifecycle Traceability\n\n"
        "| Requirement ID | Acceptance criterion |\n| --- | --- |\n"
        f"| {MEMBER} | The member is accepted. |\n"
        f"| {OTHER} | The quality member is accepted. |\n{extra}"
    )


def _ad(*members: str) -> str:
    rows = "".join(f"| {m} | A boundary. | N/A — none |\n" for m in members)
    return (
        "## 지속 운영 문서 승격 계획\n\n### Lifecycle Traceability\n\n"
        "| Upstream requirement | Quality attribute or boundary | ADR / Spec |\n"
        f"| --- | --- | --- |\n{rows}"
    )


def _spec(*members: str) -> str:
    rows = "".join(f"| {m} | VAL-X-001 | N/A — fixture | Test. |\n" for m in members)
    return (
        "## Acceptance Criteria\n\n### Lifecycle Traceability\n\n"
        "| Requirement ID | Spec criterion | Architecture | Verification method |\n"
        f"| --- | --- | --- | --- |\n{rows}"
    )


class SpecArchitectureLinkTests(unittest.TestCase):
    """The Spec Architecture column is a link column."""

    AD = "../../02.architecture/01.descriptions/9001-synthetic.md"

    @classmethod
    def setUpClass(cls) -> None:
        cls.base = validator._build_context(ROOT, ())
        cls.registry = validator.load_registry(ROOT)
        cls.profiles = {p.profile_id: p for p in cls.registry.profiles}
        cls.views = {
            profile_id: validator._profile_view(cls.profiles[profile_id])
            for profile_id in (
                "sdlc/spec",
                "product/architecture-description",
                "sdlc/requirement",
            )
        }

    def rules(self, cell: str, *, target: str = "product/architecture-description"):
        spec = (
            "## Acceptance Criteria\n\n### Lifecycle Traceability\n\n"
            "| Requirement ID | Spec criterion | Architecture | Verification method |\n"
            f"| --- | --- | --- | --- |\n| N/A — fixture | VAL-X-001 | {cell} | Test. |\n"
        )
        views = {SPEC_PATH: self.views["sdlc/spec"]}
        texts = {SPEC_PATH: spec}
        paths = [SPEC_PATH]
        if target is not None:
            ad = PurePosixPath("docs/02.architecture/01.descriptions/9001-synthetic.md")
            paths.append(ad)
            views[ad] = self.views[target]
            texts[ad] = "# Synthetic\n"
        context = replace(
            self.base,
            paths=tuple(paths),
            profiles=views,
            texts=texts,
            metadata={path: {"status": "approved"} for path in paths},
        )
        return [
            item.rule_id
            for item in validator._body_contract_link_diagnostics(
                context,
                self.profiles,
                "registry",
                selected_paths=frozenset({SPEC_PATH}),
            )
        ]

    def test_spec_architecture_cell_is_a_checked_link_or_an_explicit_exclusion(
        self,
    ) -> None:
        self.assertEqual(self.rules(f"[AD]({self.AD})"), [])
        self.assertEqual(self.rules("N/A — no boundary changes"), [])
        profile = self.profiles["sdlc/spec"]
        self.assertEqual(profile.body_contract.target_link_column, "Architecture")
        self.assertEqual(
            profile.body_contract.allowed_target_profile_ids,
            (
                "workspace/architecture-description",
                "workspace/architecture-decision",
                "product/architecture-description",
                "product/architecture-decision",
            ),
        )

    def test_spec_architecture_cell_without_a_link_or_to_another_profile_fails(
        self,
    ) -> None:
        self.assertIn("BODY-LINK-TARGET", self.rules("None apply"))
        self.assertIn(
            "BODY-LINK-BROKEN",
            self.rules("[AD](../../02.architecture/01.descriptions/9999-missing.md)"),
        )
        self.assertIn(
            "BODY-LINK-TARGET-PROFILE",
            self.rules(f"[AD]({self.AD})", target="sdlc/requirement"),
        )
        self.assertIn("BODY-LINK-EXCLUSION", self.rules("N/A"))


class RequirementCoverageTests(unittest.TestCase):
    """REQUIREMENT-COVERAGE over synthetic documents."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.base = validator._build_context(ROOT, ())
        cls.registry = validator.load_registry(ROOT)
        cls.profiles = {p.profile_id: p for p in cls.registry.profiles}

    def view(self, profile_id: str):
        return validator._profile_view(self.profiles[profile_id])

    def rules(
        self,
        requirement: str,
        *,
        status: str = "approved",
        ad: str | None = None,
        ad_status: str = "active",
        spec: str | None = None,
    ) -> list[tuple[str, str]]:
        paths = [REQ_PATH]
        texts = {REQ_PATH: requirement}
        metadata = {REQ_PATH: {"status": status}}
        views = {REQ_PATH: self.view("sdlc/requirement")}
        if ad is not None:
            paths.append(AD_PATH)
            texts[AD_PATH] = ad
            metadata[AD_PATH] = {"status": ad_status}
            views[AD_PATH] = self.view("product/architecture-description")
        if spec is not None:
            paths.append(SPEC_PATH)
            texts[SPEC_PATH] = spec
            metadata[SPEC_PATH] = {"status": "approved"}
            views[SPEC_PATH] = self.view("sdlc/spec")
        context = replace(
            self.base,
            paths=tuple(paths),
            profiles=views,
            texts=texts,
            metadata=metadata,
        )
        return [
            (item.rule_id, item.actual)
            for item in validator._requirement_coverage_diagnostics(
                context, self.profiles
            )
        ]

    def test_an_uncited_member_of_an_approved_requirement_fails(self) -> None:
        found = self.rules(_requirement(links=EXCLUSION))
        self.assertEqual(found, [("REQUIREMENT-COVERAGE", f"{MEMBER} uncited")])
        self.assertEqual(len(self.rules(_requirement(links="Prose only."))), 2)

    def test_a_member_cited_by_a_description_or_spec_row_or_excluded_passes(
        self,
    ) -> None:
        body = _requirement(links=EXCLUSION)
        self.assertEqual(self.rules(body, ad=_ad(MEMBER)), [])
        self.assertEqual(self.rules(body, spec=_spec(MEMBER)), [])
        both = _requirement(links="Prose only.")
        self.assertEqual(self.rules(both, ad=_ad(MEMBER), spec=_spec(OTHER)), [])

    def test_a_draft_requirement_is_not_checked(self) -> None:
        self.assertEqual(self.rules(_requirement(links=""), status="draft"), [])

    def test_a_citing_document_in_an_unenforced_status_does_not_count(self) -> None:
        body = _requirement(links=EXCLUSION)
        self.assertEqual(
            self.rules(body, ad=_ad(MEMBER), ad_status="retired"),
            [("REQUIREMENT-COVERAGE", f"{MEMBER} uncited")],
        )

    def test_the_explained_exclusion_passes_and_a_bare_one_fails(self) -> None:
        for line in (
            f"- {MEMBER}: N/A — WS-AD-0001 does not cover it.",
            f"{MEMBER}: N/A — a reason.",
        ):
            with self.subTest(line=line):
                body = _requirement(links=f"{line}\n{EXCLUSION}")
                self.assertEqual(self.rules(body), [])
        for line in (
            f"- {MEMBER}: N/A —",
            f"- {MEMBER}: N/A",
            f"- Not {MEMBER}: N/A — a reason.",
            f"- Acceptance criterion 01: N/A — mentions {MEMBER}.",
        ):
            with self.subTest(line=line):
                body = _requirement(links=f"{line}\n{EXCLUSION}")
                self.assertEqual(
                    self.rules(body), [("REQUIREMENT-COVERAGE", f"{MEMBER} uncited")]
                )

    def test_a_requirement_without_downstream_links_names_the_member_and_section(
        self,
    ) -> None:
        found = self.rules(_requirement(links=None), ad=_ad(OTHER))
        self.assertEqual(
            found,
            [
                (
                    "REQUIREMENT-COVERAGE",
                    f"{MEMBER} uncited; no Verification Links section",
                )
            ],
        )

    def test_the_old_three_column_requirement_table_is_not_read_as_a_contract_row(
        self,
    ) -> None:
        profile = self.profiles["sdlc/requirement"]
        old = _requirement(links="").replace(
            "| Requirement ID | Acceptance criterion |\n| --- | --- |",
            "| Requirement ID | Acceptance criterion | Downstream owner |\n| --- | --- | --- |",
        )
        self.assertIsNone(validator._body_contract_rows(old, profile))
        self.assertIsNotNone(
            validator._body_contract_rows(_requirement(links=""), profile)
        )

    def test_a_body_contract_without_a_link_column_is_valid_for_the_link_validator(
        self,
    ) -> None:
        contract = self.profiles["sdlc/requirement"].body_contract
        self.assertIsNone(contract.target_link_column)
        self.assertIsNone(contract.source_link_column)
        self.assertEqual(contract.allowed_target_profile_ids, ())
        context = replace(
            self.base,
            paths=(REQ_PATH,),
            profiles={REQ_PATH: self.view("sdlc/requirement")},
            texts={REQ_PATH: _requirement(links=EXCLUSION)},
            metadata={REQ_PATH: {"status": "approved"}},
        )
        self.assertEqual(
            validator._body_contract_link_diagnostics(
                context, self.profiles, "registry"
            ),
            [],
        )


if __name__ == "__main__":  # pragma: no cover - module entry guard
    unittest.main()


class DurableEphemeralLinkTests(unittest.TestCase):
    """A durable owner never cites a product design or an archived record."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.context = validator._build_context(ROOT, ())

    def report(self, source: str, target: str):
        return validator._durable_ephemeral_diagnostic(
            self.context,
            PurePosixPath(source),
            "governance/rule",
            PurePosixPath(target),
        )

    def test_durable_sources_cannot_cite_product_designs_or_archived_records(
        self,
    ) -> None:
        product = "docs/02.architecture/02.decisions/0001-argocd-helm-install-with-app-of-apps.md"
        archived = "docs/98.archive/superseded/a.md"
        for source in (
            "docs/00.workspace/03.process/0004-git.md",
            "docs/05.operations/03.runbooks/README.md",
            ".agents/governance/agent-execution.md",
        ):
            for target in (product, archived):
                with (
                    self.subTest(source=source, target=target),
                    mock.patch.object(
                        validator,
                        "_path_exists_without_dereference",
                        return_value=True,
                    ),
                ):
                    found = self.report(source, target)
                    assert found is not None
                    self.assertEqual(found.rule_id, "LINK-DURABLE-EPHEMERAL")

    def test_routers_missing_targets_and_other_sources_pass(self) -> None:
        source = "docs/00.workspace/03.process/0004-git.md"
        self.assertIsNone(self.report(source, "docs/98.archive/README.md"))
        self.assertIsNone(self.report(source, "docs/02.architecture/README.md"))
        self.assertIsNone(self.report(source, "docs/02.architecture/missing.md"))
        self.assertIsNone(
            self.report(
                "docs/01.requirements/0004-current-local-gitops-platform.md",
                "docs/02.architecture/02.decisions/0001-argocd-helm-install-with-app-of-apps.md",
            )
        )
