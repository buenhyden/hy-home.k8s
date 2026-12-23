"""Common shell projection keeps role meaning and native bytes intact."""

from __future__ import annotations

import sys
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import common_document_contract as COMMON  # noqa: E402
from common_document_contract import (  # noqa: E402
    CommonDocumentError,
    has_common_envelope,
    metadata_projection,
    payload_markdown,
    relation_rows,
)
import document_contracts  # noqa: E402
from document_contracts import (  # noqa: E402
    DocumentContractError,
    is_criterion_id,
    load_registry,
    task_status,
    validate_registry,
)

ROOT = Path(__file__).resolve().parents[1]
COMMON_PATH = document_contracts.COMMON_DOCUMENT_CONTRACT_PATH


FRONTMATTER = "---\ntitle: Example\nstatus: draft\n---\n"
SHELL = """# Example

## 문서 개요
### 목적과 독자
Purpose.
### 책임과 적용 범위
Scope.
## 내용 계약
### 입력과 전제
Input.
### 본문과 규칙
#### Role section
Body.
##### Detail
Detail.
## 적용과 확인
### 적용 방법
Method.
### 확인 기준
Check.
## 관계와 출처
### 관련 문서
Links.
### 외부 근거
Sources.
"""


class CommonDocumentProjectionTests(unittest.TestCase):
    def test_common_reader_imports_with_only_standard_library(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "-S",
                "-c",
                "import sys; sys.path.insert(0, sys.argv[1]); import common_document_contract",
                str(ROOT / "scripts"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_common_reader_rejects_unsafe_oversized_and_non_utf8_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.json"
            original = COMMON.CONTRACT_PATH.read_bytes()
            with mock.patch.object(COMMON, "CONTRACT_PATH", path):
                path.write_bytes(original)
                self.assertEqual(len(COMMON._headings()), 4)
                for content in (b" " * (1024 * 1024 + 1), b"\xff"):
                    path.write_bytes(content)
                    with self.assertRaises(CommonDocumentError):
                        COMMON._headings()
                path.unlink()
                path.symlink_to(
                    ROOT
                    / "docs/99.templates/01.contracts/common-document-contract.json"
                )
                with self.assertRaises(CommonDocumentError):
                    COMMON._headings()

            real = Path(directory) / "real"
            real.mkdir()
            (real / "contract.json").write_bytes(original)
            alias = Path(directory) / "alias"
            alias.symlink_to(real, target_is_directory=True)
            with mock.patch.object(COMMON, "CONTRACT_PATH", alias / "contract.json"):
                with self.assertRaises(CommonDocumentError):
                    COMMON._headings()

            duplicate = original.replace(
                b'"contract_id":', b'"contract_id": "duplicate", "contract_id":', 1
            )
            with mock.patch.object(COMMON, "CONTRACT_PATH", real / "contract.json"):
                (real / "contract.json").write_bytes(duplicate)
                with self.assertRaises(CommonDocumentError):
                    COMMON._headings()

    def test_task_status_reads_multirow_work_items_inside_common_shell(self) -> None:
        registry = load_registry(ROOT)
        profile = next(p for p in registry.profiles if p.profile_id == "sdlc/task")
        role = (
            "#### Execution Log\n"
            "##### Work Performed\n"
            "| Item | Work Unit | Owner | Status | Blocker |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| WORK-001 | WORK-001 | platform | completed | none |\n"
            "| WORK-002 | WORK-002 | platform | in-progress | none |\n"
            "##### Lifecycle Traceability\n"
            "| Item | Upstream criterion | Result | Evidence |\n"
            "| --- | --- | --- | --- |\n"
            "| WORK-001 | AC-0001 | PASS | focused test |\n"
            "| WORK-002 | AC-0001 | NOT_RUN | none |\n"
        )
        text = SHELL.replace("#### Role section\nBody.\n##### Detail\nDetail.\n", role)
        self.assertEqual(task_status({}, text, profile), "in-progress")
        completed = text.replace("| in-progress |", "| completed |")
        self.assertEqual(task_status({}, completed, profile), "completed")
        self.assertEqual(task_status({"status": "draft"}, text, profile), "draft")

    def test_authored_projection_keeps_frontmatter_and_role_headings(self) -> None:
        text = FRONTMATTER + SHELL
        projected = payload_markdown(text, profile_id="sdlc/spec")
        self.assertTrue(has_common_envelope(text))
        self.assertTrue(projected.startswith(FRONTMATTER))
        self.assertIn("## Role section\nBody.\n### Detail\nDetail.", projected)
        self.assertNotIn("## 문서 개요", projected)

    def test_native_payload_is_exact_including_terminal_newline(self) -> None:
        native = "---\nname: example\n---\n# Native\n\n```text\nexample\n```\n"
        wrapper = FRONTMATTER + SHELL.replace(
            "#### Role section\nBody.\n##### Detail\nDetail.",
            "~~~~~~~native-payload\n" + native + "~~~~~~~",
        )
        self.assertEqual(
            payload_markdown(wrapper, profile_id="common/folder-agents-guide"), native
        )

    def test_old_or_duplicate_shell_refuses(self) -> None:
        old = FRONTMATTER + "## Old role\n"
        self.assertFalse(has_common_envelope(old))
        with self.assertRaises(CommonDocumentError):
            payload_markdown(old, profile_id="sdlc/spec")
        with self.assertRaises(CommonDocumentError):
            payload_markdown(
                FRONTMATTER + SHELL + "## 문서 개요\n", profile_id="sdlc/spec"
            )

    def test_a_shell_may_omit_sections_but_never_the_payload(self) -> None:
        short = "# E\n\n## 내용 계약\n### 본문과 규칙\n#### Role section\nBody.\n"
        text = FRONTMATTER + short
        self.assertTrue(has_common_envelope(text))
        self.assertIn(
            "## Role section\nBody.", payload_markdown(text, profile_id="sdlc/spec")
        )
        self.assertEqual(relation_rows(text), ())
        self.assertEqual(
            COMMON.omitted_sections(text),
            tuple(name for name in COMMON.section_rules() if name != "본문과 규칙"),
        )
        self.assertEqual(COMMON.omitted_sections(FRONTMATTER + SHELL), ())
        for name, broken in (
            ("payload", SHELL.replace("### 본문과 규칙\n", "")),
            ("empty H2", short + "## 관계와 출처\n"),
            ("order", short + "## 문서 개요\n### 목적과 독자\nX.\n"),
            ("unknown", short + "## 관계와 출처\n### 기타\nX.\n"),
            ("duplicate", SHELL.replace("### 확인 기준", "### 적용 방법")),
        ):
            with self.subTest(name), self.assertRaises(CommonDocumentError):
                payload_markdown(FRONTMATTER + broken, profile_id="sdlc/spec")

    def test_an_omitted_section_names_a_required_role_section(self) -> None:
        registry = load_registry(ROOT)
        forms = {
            p.document_role: p.form for p in registry.profiles if p.form is not None
        }
        owners = COMMON.section_owners()
        self.assertIn("runbook", owners)
        self.assertNotIn("spec", owners)
        original = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        self.assertLessEqual(set(owners), set(forms))
        for role, change in (
            ("runbook", {"적용 방법": "No Such Heading"}),
            ("runbook", {"본문과 규칙": "Procedure"}),
            ("runbook", {"없는 절": "Procedure"}),
        ):
            with self.subTest(role=role, change=change):
                found = document_contracts._section_owner_faults(
                    original,
                    COMMON._core_contract()
                    | {"omittable_sections": {"owners": {role: change}}},
                )
                self.assertTrue(found)

    def test_native_fence_must_close(self) -> None:
        malformed = FRONTMATTER + SHELL.replace(
            "#### Role section\nBody.\n##### Detail\nDetail.",
            "~~~~~~~native-payload\nbody\n",
        )
        with self.assertRaises(CommonDocumentError):
            payload_markdown(malformed, profile_id="common/folder-agents-guide")

    def test_literal_headings_inside_role_code_fence_are_unchanged(self) -> None:
        text = FRONTMATTER + SHELL.replace(
            "#### Role section\nBody.\n##### Detail\nDetail.",
            "#### Role section\n```md\n#### Literal heading\n```\n##### Detail\nDetail.",
        )
        projected = payload_markdown(text, profile_id="sdlc/spec")
        self.assertIn("## Role section\n```md\n#### Literal heading\n```", projected)

    def test_html_block_headings_are_not_shell_sections(self) -> None:
        text = FRONTMATTER + SHELL.replace(
            "#### Role section\nBody.",
            "<pre>\n## 문서 개요\n```\n</pre>\n#### Role section\nBody.",
        )
        projected = payload_markdown(text, profile_id="sdlc/spec")
        self.assertIn("<pre>\n## 문서 개요\n```\n</pre>", projected)

    def test_h3_under_wrong_h2_is_rejected(self) -> None:
        malformed = FRONTMATTER + SHELL.replace(
            "### 책임과 적용 범위\nScope.\n## 내용 계약",
            "## 내용 계약\n### 책임과 적용 범위\nScope.",
        )
        with self.assertRaises(CommonDocumentError):
            payload_markdown(malformed, profile_id="sdlc/spec")

    def test_authored_profile_cannot_hide_native_payload(self) -> None:
        wrapper = FRONTMATTER + SHELL.replace(
            "#### Role section\nBody.\n##### Detail\nDetail.",
            "~~~~~~~native-payload\nbody\n~~~~~~~",
        )
        with self.assertRaises(CommonDocumentError):
            payload_markdown(wrapper, profile_id="sdlc/spec")

    def test_typed_relation_table_accepts_each_core_kind(self) -> None:
        kinds = (
            "requires",
            "designs",
            "implements",
            "verifies",
            "operates",
            "defines",
            "cites",
        )
        rows = "\n".join(f"| {kind} | [{kind}](../{kind}.md) |" for kind in kinds)
        text = FRONTMATTER + SHELL.replace(
            "### 관련 문서\nLinks.",
            "### 관련 문서\n| Relation | Target |\n| --- | --- |\n" + rows,
        )
        self.assertEqual(
            relation_rows(text), tuple((kind, f"../{kind}.md") for kind in kinds)
        )

    def test_unknown_relation_kind_and_plain_target_are_rejected(self) -> None:
        for row in ("| approves | [x](../x.md) |", "| requires | ../x.md |"):
            with self.subTest(row=row):
                text = FRONTMATTER + SHELL.replace(
                    "### 관련 문서\nLinks.",
                    "### 관련 문서\n| Relation | Target |\n| --- | --- |\n" + row,
                )
                with self.assertRaises(CommonDocumentError):
                    relation_rows(text)

    def test_section_rules_cover_exactly_the_common_subsections(self) -> None:
        rules = COMMON.section_rules()
        expected = [child for _, children in COMMON._headings() for child in children]
        self.assertEqual(list(rules), expected)
        self.assertTrue(all(isinstance(v, str) and v.strip() for v in rules.values()))
        contract = dict(COMMON._core_contract())
        for broken in (
            {k: v for k, v in rules.items() if k != "외부 근거"},
            rules | {"추가 절": "x"},
            rules | {"외부 근거": " "},
        ):
            with self.subTest(keys=len(broken)):
                with mock.patch.object(
                    COMMON,
                    "_core_contract",
                    return_value=contract | {"section_rules": broken},
                ):
                    with self.assertRaises(CommonDocumentError):
                        COMMON.section_rules()

    def test_a_template_leaves_out_what_its_role_sections_hold(self) -> None:
        """A form that still offers a held section asks authors to repeat it.

        Native wrappers describe the template itself in their envelope."""
        raw = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        owners = COMMON.section_owners()
        native = {"agents.template.md", "native-skill.template.md"}
        checked = 0
        for profile in raw["profiles"]:
            held = (
                {
                    name
                    for name, holder in owners.get(profile["document_role"], {}).items()
                    if holder
                }
                if profile.get("document_role")
                else set()
            )
            source = profile.get("template_source")
            if profile["mode"] != "template" or not held or not source:
                continue
            if Path(source).name in native:
                continue
            text = (ROOT / source).read_text(encoding="utf-8")
            with self.subTest(template=source):
                self.assertFalse(held - set(COMMON.omitted_sections(text)))
            checked += 1
        self.assertGreater(checked, 15)

    def test_local_contract_pins_the_adopted_edition(self) -> None:
        # The user adopted 1.3.0 on 2026-12-23; the adoption lives in the
        # binding, while the shared core keeps its own state.
        contract = COMMON._core_contract()
        self.assertEqual(
            (contract["version"], contract["state"]),
            ("1.3.0", "designed-for-local-adoption"),
        )
        binding = json.loads((ROOT / "docs/99.templates/registry.json").read_text())[
            "common_document_contract"
        ]
        self.assertEqual((binding["version"], binding["stage"]), ("1.3.0", "adopted"))
        self.assertEqual(binding["approved_at"], "2026-12-23")

    def test_core_state_is_shared_and_adoption_is_read_from_the_binding(self):
        original = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        shared = "designed-for-local-adoption"
        approved = {
            "approved_by": "buenhyden",
            "approved_at": "2026-11-24",
            "effective_from": "2026-11-24",
        }
        cases = (
            ("core claims adopted", "adopted", {"stage": "adopted"}, set(), True),
            (
                "shared core, adopted, approved",
                shared,
                {"stage": "adopted"},
                set(),
                False,
            ),
            (
                "shared core, adopted, no approver",
                shared,
                {"stage": "adopted"},
                {"approved_by"},
                True,
            ),
            (
                "candidate with approval keys",
                shared,
                {"stage": "candidate"} | approved,
                set(),
                True,
            ),
            (
                "candidate without approval keys",
                shared,
                {"stage": "candidate"},
                set(approved),
                False,
            ),
        )
        for name, state, change, drop, faulty in cases:
            with self.subTest(name):
                raw = json.loads(json.dumps(original))
                binding = raw["common_document_contract"] | approved | change
                for key in drop:
                    binding.pop(key)
                raw["common_document_contract"] = binding
                core = COMMON._core_contract() | {"state": state}
                text = json.dumps(core, indent=2) + "\n"
                binding["content_digest"] = (
                    "sha256:" + hashlib.sha256(text.encode()).hexdigest()
                )
                with tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    target = root / COMMON_PATH
                    target.parent.mkdir(parents=True)
                    target.write_text(text)
                    found = {
                        d.rule_id
                        for d in document_contracts._common_document_binding_diagnostics(
                            root, raw
                        )
                    }
                self.assertEqual(
                    found, {"REGISTRY_COMMON_DOCUMENT"} if faulty else set()
                )

    def test_adopted_binding_needs_its_approval_record_and_matching_state(self):
        original = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        for name, change in (
            ("no approver", {"approved_by": None}),
            ("no date", {"approved_at": None}),
            ("no effective date", {"effective_from": None}),
            ("candidate stage", {"stage": "candidate"}),
        ):
            with self.subTest(name):
                raw = json.loads(json.dumps(original))
                binding = raw["common_document_contract"]
                for key, value in change.items():
                    if value is None:
                        binding.pop(key)
                    else:
                        binding[key] = value
                with self.assertRaises(DocumentContractError):
                    validate_registry(ROOT, raw)

    def test_registry_binding_rejects_unknown_kind_and_digest_drift(self) -> None:
        original = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        for mutation in ("kind", "digest"):
            with self.subTest(mutation=mutation):
                raw = json.loads(json.dumps(original))
                binding = raw["common_document_contract"]
                if mutation == "kind":
                    binding["profile_kinds"]["sdlc/spec"] = "made-up"
                else:
                    binding["content_digest"] = "sha256:" + "0" * 64
                with self.assertRaises(DocumentContractError) as caught:
                    validate_registry(ROOT, raw)
                self.assertIn(
                    "REGISTRY_COMMON_DOCUMENT",
                    {d.rule_id for d in caught.exception.diagnostics},
                )

    def test_workspace_scope_artifact_binding_is_exact_and_unique(self) -> None:
        original = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        ids = original["common_document_contract"]["workspace_scope_artifact_ids"]
        self.assertEqual(
            set(ids),
            {
                "REQ-0003",
                "WS-AD-0001",
                "WS-ENV-0001",
                "WS-ENV-0002",
            },
        )
        for replacement in ("REQ-0999", "WS-AD-0001"):
            with self.subTest(replacement=replacement):
                raw = json.loads(json.dumps(original))
                raw["common_document_contract"]["workspace_scope_artifact_ids"][0] = (
                    replacement
                )
                with self.assertRaises(DocumentContractError):
                    validate_registry(ROOT, raw)

    def test_metadata_adapter_keeps_task_execution_separate_from_document_lifecycle(
        self,
    ) -> None:
        binding = json.loads((ROOT / "docs/99.templates/registry.json").read_text())[
            "common_document_contract"
        ]
        source = {
            "title": "A task",
            "version": "0.1.0",
            "type": "sdlc/task",
            "status": "completed",
            "owner": "platform",
        }
        projected = metadata_projection(
            source,
            profile_id="sdlc/task",
            binding=binding,
            scope_subject="hy-home.k8s",
            scope_layer="workspace",
        )
        self.assertEqual(projected["kind"], "task")
        self.assertEqual(projected["lifecycle"], "draft")
        self.assertEqual(source["status"], "completed")
        with self.assertRaises(CommonDocumentError):
            metadata_projection(
                source,
                profile_id="sdlc/task",
                binding=binding,
                scope_subject="hy-home.k8s",
                scope_layer="workspace",
                document_lifecycle="active",
            )
        active = metadata_projection(
            source,
            profile_id="sdlc/task",
            binding=binding,
            scope_subject="hy-home.k8s",
            scope_layer="workspace",
            document_lifecycle="active",
            adoption_verified=True,
        )
        self.assertEqual(active["lifecycle"], "active")
        without_status = {
            key: value for key, value in source.items() if key != "status"
        }
        self.assertEqual(
            metadata_projection(
                without_status,
                profile_id="sdlc/task",
                binding=binding,
                scope_subject="hy-home.k8s",
                scope_layer="workspace",
            )["lifecycle"],
            "draft",
        )

    def test_metadata_adapter_rejects_unknown_status_or_kind(self) -> None:
        binding = json.loads((ROOT / "docs/99.templates/registry.json").read_text())[
            "common_document_contract"
        ]
        source = {
            "title": "A spec",
            "version": "1.0.0",
            "type": "sdlc/spec",
            "status": "mystery",
            "owner": "platform",
        }
        for profile_id in ("sdlc/spec", "unknown/profile"):
            with (
                self.subTest(profile_id=profile_id),
                self.assertRaises(CommonDocumentError),
            ):
                metadata_projection(
                    source,
                    profile_id=profile_id,
                    binding=binding,
                    scope_subject="hy-home.k8s",
                    scope_layer="workspace",
                )

    def test_spec_local_criterion_id_starts_at_one(self) -> None:
        self.assertTrue(is_criterion_id("AC-0001"))
        self.assertFalse(is_criterion_id("AC-0000"))
        self.assertTrue(is_criterion_id("VAL-FEATURE-001"))


if __name__ == "__main__":
    unittest.main()
