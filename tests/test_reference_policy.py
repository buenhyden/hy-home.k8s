#!/usr/bin/env python3
"""Focused tests for the adopted WORKSPACE-REFERENCE-POLICY reference checker."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path, PurePosixPath
from types import SimpleNamespace
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validate-links-and-owners.py"
if str(SCRIPT.parent) not in sys.path:
    sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("reference_policy_validator", SCRIPT)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("link validator is unavailable")
validator = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validator
SPEC.loader.exec_module(validator)

CONTRACT_RELATIVE = "docs/99.templates/01.contracts/reference-contract.json"
CONTRACT_BYTES = (ROOT / CONTRACT_RELATIVE).read_bytes()
FAKE_ROOT = Path()


def setUpModule() -> None:
    global FAKE_ROOT
    FAKE_ROOT = Path(tempfile.mkdtemp())
    target = FAKE_ROOT / CONTRACT_RELATIVE
    target.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / CONTRACT_RELATIVE, target)


def tearDownModule() -> None:
    shutil.rmtree(FAKE_ROOT, ignore_errors=True)


def line_hash(line: str) -> str:
    return "sha256:" + hashlib.sha256(line.encode("utf-8")).hexdigest()


def entry(source: str, line: str, target: str, anchor: str | None = None) -> dict:
    return {
        "source_path": source,
        "source_content_hash": line_hash(line),
        "normalized_target": target,
        "anchor": anchor,
        "owner": "platform",
        "disposition_authority": "P17 removes the completed Spec package (C05/C06 transition set)",
        "remove_at": "P17",
    }


def binding(phase: str = "precutover", pending: tuple = ()) -> dict:
    return {
        "contract_id": "WORKSPACE-REFERENCE-POLICY",
        "version": "1.1.0",
        "source": CONTRACT_RELATIVE,
        "content_digest": "sha256:" + hashlib.sha256(CONTRACT_BYTES).hexdigest(),
        "stage": "adopted",
        "approved_by": "buenhyden",
        "approved_at": "2026-12-02",
        "effective_from": "2026-12-02",
        "approval_ref": "user request 2026-12-02",
        "phase": phase,
        "navigation_routers": ["docs/README.md"],
        "not_applicable": [{"rule": "REF-007", "reason": "no public content"}],
        "pending_disposition": list(pending),
    }


def scan(
    source: str,
    text: str,
    *,
    mode: str = "authored",
    reference_binding: dict | None = None,
):
    path = PurePosixPath(source)
    context = validator.Context(
        root=FAKE_ROOT,
        paths=(path,),
        baseline_paths=frozenset(),
        profiles={
            path: SimpleNamespace(
                profile_id="common/test", profile_class="x", mode=mode
            )
        },
        texts={path: text},
        metadata={path: validator.frontmatter_mapping(text)},
        adapter_targets={},
        governance_current_paths=(),
        governance_current_states=(),
        tracked_regular_paths=frozenset(),
        reference_binding=reference_binding or binding(),
    )
    return validator._reference_scan(context)


def codes(source: str, text: str, **kwargs) -> list[str]:
    return [item.rule_id for item in scan(source, text, **kwargs).diagnostics]


DURABLE = "docs/00.workspace/03.process/x.md"
PKG_SPEC = "docs/03.specs/0001-alpha/spec.md"
ARCH = "docs/02.architecture/02.decisions/0001-a.md"
ROUTER = "docs/README.md"
STAGE_README = "docs/03.specs/README.md"
SCAFFOLD = "docs/03.specs/AGENTS.md"
REFERENCE = "docs/90.references/01.research/0001-a/m0001-b.md"


class DecisionTests(unittest.TestCase):
    def test_ref_001_durable_to_temporary_denied(self) -> None:
        for target in (
            "../../03.specs/0001-alpha/spec.md",
            "../../03.specs/0001-alpha/",
            "../../03.specs/AGENTS.md",
            "../../03.specs/work-residue-ledger.json",
            "../../02.architecture/02.decisions/0001-a.md",
            "../../03.specs/README.md",
            "../../02.architecture/README.md",
        ):
            with self.subTest(target=target):
                self.assertEqual(codes(DURABLE, f"[x]({target})"), ["REF-001"])

    def test_reference_evidence_to_temporary_denied(self) -> None:
        for target in (
            "../../../03.specs/0001-alpha/spec.md",
            "../../../02.architecture/02.decisions/0001-a.md",
            "../../../03.specs/README.md",
        ):
            with self.subTest(target=target):
                self.assertEqual(codes(REFERENCE, f"[x]({target})"), ["REF-001"])

    def test_durable_to_durable_is_not_a_reference_finding(self) -> None:
        self.assertEqual(codes(DURABLE, "[x](../01.a/y.md#z)"), [])

    def test_ref_002_package_to_own_package_or_durable_allowed(self) -> None:
        text = "[p](plan.md) [t](01.tasks/a.md#x) [d](../../00.workspace/y.md) [f](../0001-alpha/)"
        self.assertEqual(codes(PKG_SPEC, text), [])

    def test_ref_008_package_to_other_package_scaffold_or_root_denied(self) -> None:
        for target in (
            "../0002-beta/spec.md",
            "../0002-beta/",
            "../AGENTS.md",
            "../README.md",
            "../work-residue-ledger.json",
        ):
            with self.subTest(target=target):
                self.assertEqual(codes(PKG_SPEC, f"[x]({target})"), ["REF-008"])

    def test_ref_010_outside_the_bundle_to_architecture_denied(self) -> None:
        for source, prefix in (
            (PKG_SPEC, "../../"),
            (STAGE_README, "../"),
            (SCAFFOLD, "../"),
        ):
            for target in (
                "02.architecture/02.decisions/0001-a.md",
                "02.architecture/README.md",
            ):
                with self.subTest(source=source, target=target):
                    self.assertEqual(
                        codes(source, f"[x]({prefix}{target})"), ["REF-010"]
                    )

    def test_ref_009_architecture_to_same_bundle_or_durable_allowed(self) -> None:
        text = "[a](0002-b.md) [r](../README.md) [d](../../00.workspace/y.md) [x](../01.descriptions/a.md#h)"
        self.assertEqual(codes(ARCH, text), [])

    def test_ref_008_architecture_to_specs_denied(self) -> None:
        for target in (
            "../../03.specs/0001-alpha/spec.md",
            "../../03.specs/0001-alpha/",
            "../../03.specs/README.md",
            "../../03.specs/AGENTS.md",
        ):
            with self.subTest(target=target):
                self.assertEqual(codes(ARCH, f"[x]({target})"), ["REF-008"])

    def test_ref_003_workspace_denied_from_every_source(self) -> None:
        for source, prefix in (
            (DURABLE, "../../../"),
            (PKG_SPEC, "../../../"),
            (ARCH, "../../../"),
            (STAGE_README, "../../"),
        ):
            with self.subTest(source=source):
                self.assertEqual(
                    codes(source, f"[x]({prefix}.workspace/request-1/a.md)"),
                    ["REF-003"],
                )

    def test_ref_004_git_history_content_denied_only_for_durable(self) -> None:
        sha = "0a1b2c3d"
        for url in (
            f"https://github.com/buenhyden/hy-home.k8s/blob/{sha}/docs/a.md",
            f"https://github.com/buenhyden/hy-home.k8s/commit/{sha}",
            f"https://github.com/buenhyden/hy-home.k8s/tree/{sha}/docs",
            f"https://raw.githubusercontent.com/buenhyden/hy-home.k8s/{sha}/a.md",
        ):
            with self.subTest(url=url):
                self.assertEqual(codes(DURABLE, f"[x]({url})"), ["REF-004"])
                self.assertEqual(codes(PKG_SPEC, f"[x]({url})"), [])
                self.assertEqual(codes(REFERENCE, f"[x]({url})"), [])
        for url in (
            "https://github.com/buenhyden/hy-home.k8s/blob/main/docs/a.md",
            "https://github.com/buenhyden/hy-home.k8s/pulls",
            "https://example.org/blob/0a1b2c3d/a.md",
        ):
            with self.subTest(url=url):
                self.assertEqual(codes(DURABLE, f"[x]({url})"), [])

    def test_ref_005_router_exact_stage_root_without_anchor_allowed(self) -> None:
        for target in (
            "02.architecture/README.md",
            "02.architecture/",
            "02.architecture",
            "03.specs/README.md",
            "03.specs/",
            "03.specs",
        ):
            with self.subTest(target=target):
                self.assertEqual(codes(ROUTER, f"[x]({target})"), [])

    def test_ref_005_router_root_with_anchor_or_content_denied(self) -> None:
        for target in (
            "03.specs/README.md#paths",
            "02.architecture/#x",
            "03.specs/0001-alpha/README.md",
            "03.specs/0001-alpha/",
            "02.architecture/02.decisions/0001-a.md",
            "03.specs/AGENTS.md",
        ):
            with self.subTest(target=target):
                self.assertEqual(codes(ROUTER, f"[x]({target})"), ["REF-001"])

    def test_non_router_readme_to_stage_root_denied(self) -> None:
        for source in ("docs/00.workspace/README.md", "docs/05.operations/README.md"):
            with self.subTest(source=source):
                self.assertEqual(
                    codes(source, "[x](../03.specs/README.md)"), ["REF-001"]
                )
        self.assertEqual(
            codes("docs/00.workspace/README.md", "[x](../02.architecture/)"),
            ["REF-001"],
        )

    def test_stage_readme_allows_package_folders_and_own_scaffold_only(self) -> None:
        for target in (
            "0001-alpha/",
            "0001-alpha",
            "../03.specs/0001-alpha/",
            "AGENTS.md",
            "work-residue-ledger.json",
        ):
            with self.subTest(target=target):
                self.assertEqual(codes(STAGE_README, f"[x]({target})"), [])
        for target in (
            "0001-alpha/spec.md",
            "0001-alpha/README.md",
            "0001-alpha/#x",
            "AGENTS.md#scope",
        ):
            with self.subTest(target=target):
                self.assertEqual(codes(STAGE_README, f"[x]({target})"), ["REF-008"])
        self.assertEqual(codes(STAGE_README, "[x](../00.workspace/y.md)"), [])

    def test_protected_unclassified_target_or_source_is_an_error(self) -> None:
        self.assertEqual(
            codes(DURABLE, "[x](../../03.specs/loose/file.md)"), ["REF-UNCLASSIFIED"]
        )
        self.assertEqual(
            codes("docs/03.specs/loose/file.md", "[x](../../00.workspace/y.md)"),
            ["REF-UNCLASSIFIED"],
        )

    def test_rule_array_order_does_not_decide(self) -> None:
        contract = json.loads(CONTRACT_BYTES)
        self.assertFalse(contract["evaluation"]["rule_array_order_defines_priority"])


class ParserTests(unittest.TestCase):
    TEMP = "../../03.specs/0001-alpha/spec.md"

    def test_each_parser_finds_a_forbidden_reference(self) -> None:
        cases = {
            "html href": f'<a href="{self.TEMP}">x</a>',
            "html unquoted href": f"<a href={self.TEMP}>x</a>",
            "html src": f'<img src="{self.TEMP}" alt="x">',
            "autolink": "<https://github.com/buenhyden/hy-home.k8s/blob/0a1b2c3d/a.md>",
            "wikilink": "[[docs/03.specs/0001-alpha/spec]]",
            "wikilink alias": "[[docs/03.specs/0001-alpha/spec.md#h|label]]",
            "embed": "![[docs/03.specs/0001-alpha/spec.md]]",
            "mdx import": f"import Spec from '{self.TEMP}'",
            "mdx bare import": f'import "{self.TEMP}"',
            "reference definition": f"[x][r]\n\n[r]: {self.TEMP}",
            "frontmatter": f'---\ntitle: "T"\nsource: "{self.TEMP}"\n---\n\nbody\n',
            "nested frontmatter": f'---\nrelated:\n  - "{self.TEMP}"\n---\n\nbody\n',
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                found = codes(DURABLE, text)
                self.assertEqual(len(found), 1, found)
                self.assertIn(found[0], {"REF-001", "REF-004"})

    def test_examples_and_unrelated_values_are_not_references(self) -> None:
        for text in (
            f"```\n[x]({self.TEMP})\n```\n",
            f"Use `[x]({self.TEMP})` inline.",
            '---\ntitle: "see docs/03.specs/0001-alpha/spec.md for more"\n---\n',
            '---\nsource: "../../03.specs/0001-alpha/spec.txt"\n---\n',
            "import x from 'react'",
        ):
            with self.subTest(text=text):
                self.assertEqual(codes(DURABLE, text), [])

    def test_archive_source_is_not_checked(self) -> None:
        self.assertEqual(codes("docs/98.archive/a.md", f"[x]({self.TEMP})"), [])

    def test_markdown_destination_with_anchor_keeps_the_anchor(self) -> None:
        diagnostics = scan(DURABLE, f"[x]({self.TEMP}#top)").diagnostics
        self.assertEqual(diagnostics[0].rule_id, "REF-001")
        self.assertEqual(diagnostics[0].actual, "docs/03.specs/0001-alpha/spec.md#top")


class TemplateTests(unittest.TestCase):
    def test_ref_006_template_names_no_real_spec_id_or_trial_ledger(self) -> None:
        path = "docs/99.templates/t.md"
        self.assertEqual(codes(path, "see SPEC-0123", mode="template"), ["REF-006"])
        self.assertEqual(codes(path, "trial ledger", mode="template"), ["REF-006"])
        self.assertEqual(codes(path, "{{SPEC_ID}} SPEC-ID", mode="template"), [])
        self.assertEqual(codes(DURABLE, "see SPEC-0123"), [])


class PendingTests(unittest.TestCase):
    LINE = "| a | [spec](../0002-beta/spec.md) |"
    TARGET = "docs/03.specs/0002-beta/spec.md"

    def test_matched_reference_is_pending_not_pass_and_not_error(self) -> None:
        result = scan(
            PKG_SPEC,
            f"intro\n{self.LINE}\n",
            reference_binding=binding(
                pending=(entry(PKG_SPEC, self.LINE, self.TARGET),)
            ),
        )
        self.assertEqual(result.diagnostics, [])
        self.assertEqual(result.pending, 1)

    def test_unmatched_reference_beside_pending_stays_an_error(self) -> None:
        result = scan(
            PKG_SPEC,
            f"{self.LINE}\n[new](../0003-gamma/spec.md)\n",
            reference_binding=binding(
                pending=(entry(PKG_SPEC, self.LINE, self.TARGET),)
            ),
        )
        self.assertEqual([d.rule_id for d in result.diagnostics], ["REF-008"])
        self.assertEqual(result.pending, 1)

    def test_edited_line_invalidates_the_entry(self) -> None:
        result = scan(
            PKG_SPEC,
            self.LINE + " edited",
            reference_binding=binding(
                pending=(entry(PKG_SPEC, self.LINE, self.TARGET),)
            ),
        )
        self.assertEqual(
            sorted(d.rule_id for d in result.diagnostics),
            ["REF-008", "REF-PENDING-STALE"],
        )
        self.assertEqual(result.pending, 0)

    def test_appended_lines_do_not_invalidate_the_entry(self) -> None:
        result = scan(
            PKG_SPEC,
            f"{self.LINE}\n| later | row |\n",
            reference_binding=binding(
                pending=(entry(PKG_SPEC, self.LINE, self.TARGET),)
            ),
        )
        self.assertEqual(result.diagnostics, [])

    def test_anchor_must_match(self) -> None:
        line = "[x](../0002-beta/spec.md#top)"
        good = scan(
            PKG_SPEC,
            line,
            reference_binding=binding(
                pending=(entry(PKG_SPEC, line, self.TARGET, "top"),)
            ),
        )
        self.assertEqual(good.diagnostics, [])
        bad = scan(
            PKG_SPEC,
            line,
            reference_binding=binding(pending=(entry(PKG_SPEC, line, self.TARGET),)),
        )
        self.assertIn("REF-PENDING-STALE", [d.rule_id for d in bad.diagnostics])
        self.assertIn("REF-008", [d.rule_id for d in bad.diagnostics])

    def test_stale_entry_is_an_error(self) -> None:
        result = scan(
            PKG_SPEC,
            "nothing here",
            reference_binding=binding(
                pending=(entry(PKG_SPEC, self.LINE, self.TARGET),)
            ),
        )
        self.assertEqual([d.rule_id for d in result.diagnostics], ["REF-PENDING-STALE"])

    def test_scope_non_package_or_durable_source_is_an_error(self) -> None:
        for source in (DURABLE, STAGE_README, SCAFFOLD, ARCH):
            with self.subTest(source=source):
                result = scan(
                    source,
                    self.LINE,
                    reference_binding=binding(
                        pending=(entry(source, self.LINE, self.TARGET),)
                    ),
                )
                self.assertIn(
                    "REF-PENDING-SCOPE", [d.rule_id for d in result.diagnostics]
                )
                self.assertEqual(result.pending, 0)

    def test_phase_current_with_any_entry_is_an_error(self) -> None:
        result = scan(
            PKG_SPEC,
            self.LINE,
            reference_binding=binding(
                "current", (entry(PKG_SPEC, self.LINE, self.TARGET),)
            ),
        )
        ids = [d.rule_id for d in result.diagnostics]
        self.assertIn("REF-PENDING-PHASE", ids)
        self.assertIn("REF-008", ids)
        self.assertEqual(result.pending, 0)

    def test_duplicate_entry_is_an_error(self) -> None:
        one = entry(PKG_SPEC, self.LINE, self.TARGET)
        result = scan(
            PKG_SPEC, self.LINE, reference_binding=binding(pending=(one, dict(one)))
        )
        self.assertIn("REF-PENDING-DUPLICATE", [d.rule_id for d in result.diagnostics])

    def test_directory_wide_or_glob_entry_is_an_error(self) -> None:
        for source in (
            "docs/03.specs/0001-alpha/",
            "docs/03.specs/*/spec.md",
            "docs/03.specs/0001-alpha",
        ):
            with self.subTest(source=source):
                result = scan(
                    PKG_SPEC,
                    self.LINE,
                    reference_binding=binding(
                        pending=(entry(source, self.LINE, self.TARGET),)
                    ),
                )
                self.assertIn(
                    "REF-PENDING-SHAPE", [d.rule_id for d in result.diagnostics]
                )

    def test_entry_with_extra_or_missing_field_is_an_error(self) -> None:
        extra = dict(entry(PKG_SPEC, self.LINE, self.TARGET), note="x")
        missing = entry(PKG_SPEC, self.LINE, self.TARGET)
        del missing["owner"]
        for item in (extra, missing):
            with self.subTest(item=sorted(item)):
                result = scan(
                    PKG_SPEC, self.LINE, reference_binding=binding(pending=(item,))
                )
                self.assertIn(
                    "REF-PENDING-SHAPE", [d.rule_id for d in result.diagnostics]
                )


class BindingTests(unittest.TestCase):
    def test_binding_identity_version_and_digest_must_match_the_file(self) -> None:
        for field, value in (
            ("contract_id", "OTHER"),
            ("version", "1.0.1"),
            ("content_digest", "sha256:" + "0" * 64),
            ("source", "docs/99.templates/01.contracts/missing.json"),
            ("phase", "later"),
            ("navigation_routers", ["docs/*.md"]),
            ("navigation_routers", ["docs/03.specs/README.md"]),
            ("not_applicable", []),
        ):
            with self.subTest(field=field, value=value):
                bad = dict(binding(), **{field: value})
                self.assertIn(
                    "REF-BINDING", codes(DURABLE, "text", reference_binding=bad)
                )

    def test_registered_binding_is_valid_for_the_real_registry(self) -> None:
        raw = json.loads((ROOT / "docs/99.templates/registry.json").read_text("utf-8"))
        registered = raw["reference_contract"]
        self.assertEqual(registered["navigation_routers"], ["docs/README.md"])
        self.assertEqual(registered["not_applicable"][0]["rule"], "REF-007")
        self.assertEqual(registered["phase"], "current")
        self.assertEqual(registered["pending_disposition"], [])
        self.assertEqual(validator._reference_binding_diagnostics(ROOT, registered), [])


class ReportTests(unittest.TestCase):
    def test_json_envelope_carries_the_pending_count(self) -> None:
        envelope = validator._envelope("strict", {}, [], [], pending=3)
        self.assertEqual(envelope["pendingDisposition"], 3)
        self.assertEqual(envelope["outcome"], "PASS")

    def test_text_mode_prints_one_pending_summary_to_stderr(self) -> None:
        context = SimpleNamespace(
            root=ROOT,
            current_registry=SimpleNamespace(profiles=()),
            current_inventory=SimpleNamespace(
                baseline_paths=(), current_paths=(), new_paths=()
            ),
            reference_scan=SimpleNamespace(pending=2),
        )
        errors = StringIO()
        with (
            mock.patch.object(validator, "_build_context", return_value=context),
            mock.patch.object(validator, "_raw_diagnostics", return_value=[]),
            redirect_stdout(StringIO()),
            redirect_stderr(errors),
        ):
            self.assertEqual(validator.main(["--root", str(ROOT)]), 0)
        self.assertEqual(
            errors.getvalue().splitlines(),
            ["PENDING_DISPOSITION 2 references (remove_at P17)"],
        )


if __name__ == "__main__":
    unittest.main()
